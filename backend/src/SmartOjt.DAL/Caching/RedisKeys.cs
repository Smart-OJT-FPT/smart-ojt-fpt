namespace SmartOjt.DAL.Caching;

/// <summary>
/// Các mẫu khóa Redis chuẩn hóa theo docs/05. Architecture and Deployment.docx §4 (Table 4).
/// </summary>
public static class RedisKeys
{
    public static string RefreshToken(string tokenHash) => $"refresh:{tokenHash}";
    public static string RefreshFamily(int accountId) => $"refresh_family:{accountId}";
    public static string SessionRevoked(int accountId) => $"session_revoked:{accountId}";
    public static string RateLimitApi(string subject, string minuteBucket) => $"ratelimit:api:{subject}:{minuteBucket}";
    public static string RateLimitAi(int accountId, string yyyyMmDd) => $"ratelimit:ai:{accountId}:{yyyyMmDd}";
    public static string AiResult(string feature, string inputSha256) => $"ai:result:{feature}:{inputSha256}";
    public static string LoginFail(string feidUsername) => $"login:fail:{feidUsername}";
    public static string SystemConfig(string configCode) => $"sysconfig:{configCode}";
    public static string JobLock(string jobName) => $"lock:job:{jobName}";
}

public interface IRedisCacheService
{
    Task<string?> GetStringAsync(string key, CancellationToken cancellationToken = default);
    Task SetStringAsync(string key, string value, TimeSpan? expiry = null, CancellationToken cancellationToken = default);
    Task RemoveAsync(string key, CancellationToken cancellationToken = default);
    Task<bool> IsConnectedAsync(CancellationToken cancellationToken = default);
}
