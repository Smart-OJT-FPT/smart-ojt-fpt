namespace SmartOjt.DAL.Caching;

/// <summary>
/// Các mẫu khóa Redis chuẩn hóa theo docs/05 §4 (Table 4) & docs/07. API Specification.docx.
/// </summary>
public static class RedisKeys
{
    public static string AuthRefresh(int accountId, string tokenId) => $"auth:refresh:{accountId}:{tokenId}";
    public static string AuthRefreshPrefix(int accountId) => $"auth:refresh:{accountId}:";
    public static string RefreshToken(string tokenHash) => $"refresh:{tokenHash}";
    public static string RefreshFamily(int accountId) => $"refresh_family:{accountId}";
    public static string SessionRevoked(int accountId) => $"session_revoked:{accountId}";
    public static string RateLimitApi(string subject, string minuteBucket) => $"ratelimit:api:{subject}:{minuteBucket}";
    public static string RateLimitAi(int accountId, string yyyyMmDd) => $"ratelimit:ai:{accountId}:{yyyyMmDd}";
    public static string AiCvCoach(int cvId, int postingId, string promptVersion) => $"ai:cvcoach:{cvId}:{postingId}:{promptVersion}";
    public static string AiMatch(int applicationId, string promptVersion) => $"ai:match:{applicationId}:{promptVersion}";
    public static string AiNlReschedule(int interviewId, string sha256, string promptVersion) => $"ai:nlresched:{interviewId}:{sha256}:{promptVersion}";
    public static string AiChat(string termCode, string sha256, string promptVersion) => $"ai:chat:{termCode}:{sha256}:{promptVersion}";
    public static string AiChatPrefix => "ai:chat:";
    public static string AiInterviewQuestions(int applicationId, string promptVersion) => $"ai:intq:{applicationId}:{promptVersion}";
    public static string AiJdReview(int postingId, long updatedAtTicks, string promptVersion) => $"ai:jdreview:{postingId}:{updatedAtTicks}:{promptVersion}";
    public static string AiSkillGap(int termId, int? majorId) => $"ai:skillgap:{termId}:{majorId?.ToString() ?? "all"}";
    public static string AiResult(string feature, string inputSha256) => $"ai:result:{feature}:{inputSha256}";
    public static string LoginFail(string feidUsername) => $"login:fail:{feidUsername}";
    public static string SystemConfig(string configCode) => $"sysconfig:{configCode}";
    public static string SystemConfigPrefix => "sysconfig:";
    public static string JobLock(string jobName) => $"lock:job:{jobName}";
}

public interface IRedisCacheService
{
    Task<string?> GetStringAsync(string key, CancellationToken cancellationToken = default);
    Task SetStringAsync(string key, string value, TimeSpan? expiry = null, CancellationToken cancellationToken = default);
    Task RemoveAsync(string key, CancellationToken cancellationToken = default);
    Task RemoveByPrefixAsync(string prefix, CancellationToken cancellationToken = default);
    Task<long> IncrementAsync(string key, TimeSpan? expiry = null, CancellationToken cancellationToken = default);
    Task<bool> TryAcquireLockAsync(string key, TimeSpan expiry, CancellationToken cancellationToken = default);
    Task<bool> IsConnectedAsync(CancellationToken cancellationToken = default);
}
