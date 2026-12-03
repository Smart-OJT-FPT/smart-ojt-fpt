using System.Globalization;
using Microsoft.EntityFrameworkCore;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;

namespace SmartOjt.BLL.Common;

/// <summary>
/// Đọc tham số động từ SystemConfig & TermSetting (BR-09 / BR-ADM-CFG-001, Phụ lục A).
/// </summary>
public interface IDynamicConfigService
{
    Task<string> GetSystemStringAsync(string code, string defaultValue, CancellationToken ct = default);
    Task<int> GetSystemIntAsync(string code, int defaultValue, CancellationToken ct = default);
    Task<decimal> GetSystemDecimalAsync(string code, decimal defaultValue, CancellationToken ct = default);
    Task<bool> GetSystemBoolAsync(string code, bool defaultValue, CancellationToken ct = default);

    Task<string> GetTermStringAsync(int termId, string code, string defaultValue, CancellationToken ct = default);
    Task<int> GetTermIntAsync(int termId, string code, int defaultValue, CancellationToken ct = default);
    Task<decimal> GetTermDecimalAsync(int termId, string code, decimal defaultValue, CancellationToken ct = default);
}

public sealed class DynamicConfigService : IDynamicConfigService
{
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;

    public DynamicConfigService(AppDbContext db, IRedisCacheService cache)
    {
        _db = db;
        _cache = cache;
    }

    public async Task<string> GetSystemStringAsync(string code, string defaultValue, CancellationToken ct = default)
    {
        var cacheKey = RedisKeys.SystemConfig(code);
        var cached = await _cache.GetStringAsync(cacheKey, ct);
        if (cached is not null) return cached;

        var entity = await _db.SystemConfigs.AsNoTracking()
            .FirstOrDefaultAsync(x => x.ConfigCode == code, ct);
        if (entity is null) return defaultValue;

        await _cache.SetStringAsync(cacheKey, entity.ConfigValue, TimeSpan.FromMinutes(5), ct);
        return entity.ConfigValue;
    }

    public async Task<int> GetSystemIntAsync(string code, int defaultValue, CancellationToken ct = default)
    {
        var raw = await GetSystemStringAsync(code, defaultValue.ToString(CultureInfo.InvariantCulture), ct);
        return int.TryParse(raw, NumberStyles.Integer, CultureInfo.InvariantCulture, out var val) ? val : defaultValue;
    }

    public async Task<decimal> GetSystemDecimalAsync(string code, decimal defaultValue, CancellationToken ct = default)
    {
        var raw = await GetSystemStringAsync(code, defaultValue.ToString(CultureInfo.InvariantCulture), ct);
        return decimal.TryParse(raw, NumberStyles.Any, CultureInfo.InvariantCulture, out var val) ? val : defaultValue;
    }

    public async Task<bool> GetSystemBoolAsync(string code, bool defaultValue, CancellationToken ct = default)
    {
        var raw = await GetSystemStringAsync(code, defaultValue ? "true" : "false", ct);
        return bool.TryParse(raw, out var val) ? val : defaultValue;
    }

    public async Task<string> GetTermStringAsync(int termId, string code, string defaultValue, CancellationToken ct = default)
    {
        var setting = await _db.TermSettings.AsNoTracking()
            .FirstOrDefaultAsync(x => x.OjtTermId == termId && x.SettingCode == code, ct);
        return setting?.SettingValue ?? defaultValue;
    }

    public async Task<int> GetTermIntAsync(int termId, string code, int defaultValue, CancellationToken ct = default)
    {
        var raw = await GetTermStringAsync(termId, code, defaultValue.ToString(CultureInfo.InvariantCulture), ct);
        return int.TryParse(raw, NumberStyles.Integer, CultureInfo.InvariantCulture, out var val) ? val : defaultValue;
    }

    public async Task<decimal> GetTermDecimalAsync(int termId, string code, decimal defaultValue, CancellationToken ct = default)
    {
        var raw = await GetTermStringAsync(termId, code, defaultValue.ToString(CultureInfo.InvariantCulture), ct);
        return decimal.TryParse(raw, NumberStyles.Any, CultureInfo.InvariantCulture, out var val) ? val : defaultValue;
    }
}
