using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;

namespace SmartOjt.BLL.Services;

public sealed class HealthCheckService : IHealthCheckService
{
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;

    public HealthCheckService(AppDbContext db, IRedisCacheService cache)
    {
        _db = db;
        _cache = cache;
    }

    public async Task<(bool SqlHealthy, bool RedisHealthy)> CheckDependenciesAsync(CancellationToken cancellationToken = default)
    {
        bool sqlOk;
        try
        {
            sqlOk = await _db.Database.CanConnectAsync(cancellationToken);
        }
        catch
        {
            sqlOk = false;
        }

        var redisOk = await _cache.IsConnectedAsync(cancellationToken);
        return (sqlOk, redisOk);
    }
}
