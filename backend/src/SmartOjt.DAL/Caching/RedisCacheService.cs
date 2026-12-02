using StackExchange.Redis;

namespace SmartOjt.DAL.Caching;

public class RedisCacheService : IRedisCacheService
{
    private readonly IConnectionMultiplexer? _redis;

    public RedisCacheService(IConnectionMultiplexer? redis = null) => _redis = redis;

    public async Task<string?> GetStringAsync(string key, CancellationToken cancellationToken = default)
    {
        if (_redis is null || !_redis.IsConnected) return null;
        var val = await _redis.GetDatabase().StringGetAsync(key);
        return val.HasValue ? val.ToString() : null;
    }

    public async Task SetStringAsync(string key, string value, TimeSpan? expiry = null, CancellationToken cancellationToken = default)
    {
        if (_redis is null || !_redis.IsConnected) return;
        await _redis.GetDatabase().StringSetAsync(key, value, expiry);
    }

    public async Task RemoveAsync(string key, CancellationToken cancellationToken = default)
    {
        if (_redis is null || !_redis.IsConnected) return;
        await _redis.GetDatabase().KeyDeleteAsync(key);
    }

    public Task<bool> IsConnectedAsync(CancellationToken cancellationToken = default)
        => Task.FromResult(_redis is not null && _redis.IsConnected);
}
