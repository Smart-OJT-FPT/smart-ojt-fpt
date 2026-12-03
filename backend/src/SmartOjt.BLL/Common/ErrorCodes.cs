namespace SmartOjt.BLL.Common;

/// <summary>
/// Toàn bộ 42 mã lỗi ERR_* chuẩn hóa của SmartOJT.
/// Nguồn: plan/8. Docs Generators/master_spec/errors.py & docs/01. Business Rules.docx §3.
/// </summary>
public static class ErrorCodes
{
    // Chung (Middleware)
    public const string Validation = "ERR_VALIDATION";
    public const string Unauthorized = "ERR_UNAUTHORIZED";
    public const string Forbidden = "ERR_FORBIDDEN";
    public const string NotFound = "ERR_NOT_FOUND";
    public const string Conflict = "ERR_CONFLICT";
    public const string RateLimited = "ERR_RATE_LIMITED";
    public const string Internal = "ERR_INTERNAL";
    public const string AiUnavailable = "ERR_AI_UNAVAILABLE";
    public const string NotImplemented = "ERR_NOT_IMPLEMENTED";

    // Nghiệp vụ (docs/01 §3 & errors.py)
    public const string AuthInvalidGoogleToken = "ERR_AUTH_INVALID_GOOGLE_TOKEN";
    public const string AuthTokenExpiredOrRevoked = "ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED";
    public const string AuthInvalidCredentials = "ERR_AUTH_INVALID_CREDENTIALS";
    public const string AuthTemporarilyLocked = "ERR_AUTH_TEMPORARILY_LOCKED";
    public const string AuthPasswordChangeRequired = "ERR_AUTH_PASSWORD_CHANGE_REQUIRED";
    public const string AuthWeakPassword = "ERR_AUTH_WEAK_PASSWORD";
    public const string AuthFeidNotEligible = "ERR_AUTH_FEID_NOT_ELIGIBLE";
    public const string AuthCrossTenantAccess = "ERR_AUTH_CROSS_TENANT_ACCESS";
    public const string AuthAccountLockedOrPending = "ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING";
    public const string AuthCurrentPasswordIncorrect = "ERR_AUTH_CURRENT_PASSWORD_INCORRECT";

    public const string OrgNotApproved = "ERR_ORG_NOT_APPROVED";
    public const string OrgAlreadyRegistered = "ERR_ORG_ALREADY_REGISTERED";

    public const string StuNotEligibleOjt = "ERR_STU_NOT_ELIGIBLE_OJT";
    public const string CvInvalidFileOrName = "ERR_CV_INVALID_FILE_OR_NAME";

    public const string AppDuplicatePosting = "ERR_APP_DUPLICATE_POSTING";
    public const string AppMaxConcurrentReached = "ERR_APP_MAX_CONCURRENT_REACHED";
    public const string AppAlreadyPlaced = "ERR_APP_ALREADY_PLACED";

    public const string PosExpiredOrNoQuota = "ERR_POS_EXPIRED_OR_NO_QUOTA";
    public const string PosRegistrationWindowClosed = "ERR_POS_REGISTRATION_WINDOW_CLOSED";

    public const string StateInvalidTransition = "ERR_STATE_INVALID_TRANSITION";

    public const string IntScheduleConflict = "ERR_INT_SCHEDULE_CONFLICT";
    public const string IntReschedulePolicyViolation = "ERR_INT_RESCHEDULE_POLICY_VIOLATION";

    public const string OfrExpiredOrInactive = "ERR_OFR_EXPIRED_OR_INACTIVE";
    public const string OfrAlreadyExists = "ERR_OFR_ALREADY_EXISTS";
    public const string OfrTtlTooShort = "ERR_OFR_TTL_TOO_SHORT";

    public const string AdmLastActiveAdmin = "ERR_ADM_LAST_ACTIVE_ADMIN";
    public const string AdmCatalogDuplicate = "ERR_ADM_CATALOG_DUPLICATE";
    public const string AdmTermCurrentConflict = "ERR_ADM_TERM_CURRENT_CONFLICT";
    public const string AdmImportFormatInvalid = "ERR_ADM_IMPORT_FORMAT_INVALID";

    public const string CfgInvalidValueType = "ERR_CFG_INVALID_VALUE_TYPE";

    public const string RateLimitAiQuotaExceeded = "ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED";
    public const string AiServiceFallbackActive = "ERR_AI_SERVICE_FALLBACK_ACTIVE";

    public const string FapUnavailable = "ERR_FAP_UNAVAILABLE";
    public const string FileStorageUnavailable = "ERR_FILE_STORAGE_UNAVAILABLE";
}
