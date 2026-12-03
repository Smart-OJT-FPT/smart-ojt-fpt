using System.Collections.Concurrent;
using StackExchange.Redis;

namespace SmartOjt.DAL.Caching;

/// <summary>
/// Redis cache service kèm bộ nhớ cục bộ dự phòng khi Redis chưa chạy ở môi trường dev/test.
/// </summary>
public class RedisCacheService : IRedisCacheService
{
    private readonly IConnectionMultiplexer? _redis;
    private readonly ConcurrentDictionary<string, (string Value, DateTime? ExpiresAtUtc)> _memoryFallback = new();

    public RedisCacheService(IConnectionMultiplexer? redis = null) => _redis = redis;

    public async Task<string?> GetStringAsync(string key, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            var val = await _redis.GetDatabase().StringGetAsync(key);
            return val.HasValue ? val.ToString() : null;
        }

        if (_memoryFallback.TryGetValue(key, out var entry))
        {
            if (entry.ExpiresAtUtc is null || entry.ExpiresAtUtc > DateTime.UtcNow)
                return entry.Value;
            _memoryFallback.TryRemove(key, out _);
        }
        return null;
    }

    public async Task SetStringAsync(string key, string value, TimeSpan? expiry = null, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            await _redis.GetDatabase().StringSetAsync(key, value, expiry);
            return;
        }

        var expiresAt = expiry.HasValue ? DateTime.UtcNow.Add(expiry.Value) : (DateTime?)null;
        _memoryFallback[key] = (value, expiresAt);
    }

    public async Task RemoveAsync(string key, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            await _redis.GetDatabase().KeyDeleteAsync(key);
            return;
        }

        _memoryFallback.TryRemove(key, out _);
    }

    public async Task RemoveByPrefixAsync(string prefix, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            var db = _redis.GetDatabase();
            foreach (var endpoint in _redis.GetEndPoints())
            {
                var server = _redis.GetServer(endpoint);
                var keys = server.Keys(pattern: $"{prefix}*").ToArray();
                if (keys.Length > 0)
                    await db.KeyDeleteAsync(keys);
            }
            return;
        }

        foreach (var k in _memoryFallback.Keys.Where(k => k.StartsWith(prefix, StringComparison.Ordinal)).ToList())
        {
            _memoryFallback.TryRemove(k, out _);
        }
    }

    public async Task<long> IncrementAsync(string key, TimeSpan? expiry = null, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            var db = _redis.GetDatabase();
            var next = await db.StringIncrementAsync(key);
            if (next == 1 && expiry.HasValue)
                await db.KeyExpireAsync(key, expiry.Value);
            return next;
        }

        var now = DateTime.UtcNow;
        var updated = _memoryFallback.AddOrUpdate(
            key,
            _ => ("1", expiry.HasValue ? now.Add(expiry.Value) : null),
            (_, existing) =>
            {
                if (existing.ExpiresAtUtc is not null && existing.ExpiresAtUtc <= now)
                    return ("1", expiry.HasValue ? now.Add(expiry.Value) : null);
                var current = long.TryParse(existing.Value, out var n) ? n : 0L;
                return ((current + 1).ToString(), existing.ExpiresAtUtc);
            });
        return long.Parse(updated.Value);
    }

    public async Task<bool> TryAcquireLockAsync(string key, TimeSpan expiry, CancellationToken cancellationToken = default)
    {
        if (_redis is not null && _redis.IsConnected)
        {
            return await _redis.GetDatabase().StringSetAsync(key, Environment.MachineName, expiry, When.NotExists);
        }

        var now = DateTime.UtcNow;
        if (_memoryFallback.TryGetValue(key, out var existing) && existing.ExpiresAtUtc > now)
            return false;
        _memoryFallback[key] = (Environment.MachineName, now.Add(expiry));
        return true;
    }

    public Task<bool> IsConnectedAsync(CancellationToken cancellationToken = default)
        => Task.FromResult(_redis is not null && _redis.IsConnected);
}
