namespace SmartOjt.BLL.Contracts;

// --- AUTH (FN-AUTH-01..06) ---
public sealed record GoogleLoginRequest(string IdToken);
public sealed record DevLoginRequest(string Email);
public sealed record FeidLoginRequest(string Username, string Password);
public sealed record RefreshTokenRequest(string RefreshToken);
public sealed record LogOutRequest(string RefreshToken, bool AllSessions = false);
public sealed record ChangePasswordRequest(string CurrentPassword, string NewPassword);

public sealed record AuthUserSummaryDto(
    int AccountId,
    string Email,
    string DisplayName,
    string Role,
    string Status,
    int? OrganizationId,
    bool IsPasswordChangeRequired);

public sealed record GoogleLoginResultDto(
    string? AccessToken,
    string? RefreshToken,
    int? ExpiresInSeconds,
    AuthUserSummaryDto? User,
    bool RegistrationRequired,
    string? VerifiedEmail = null);

public sealed record FeidLoginResultDto(
    string AccessToken,
    string RefreshToken,
    int ExpiresInSeconds,
    AuthUserSummaryDto User);

public sealed record TokenPairDto(
    string AccessToken,
    string RefreshToken,
    int ExpiresInSeconds);

public sealed record CurrentUserStudentDto(
    int StudentProfileId,
    string StudentCode,
    string FullName,
    int MajorId);

public sealed record CurrentUserOrganizationDto(
    int OrganizationId,
    int MemberId,
    string MemberRole);

public sealed record CurrentUserDto(
    int AccountId,
    string Email,
    string DisplayName,
    string Role,
    string Status,
    string LoginProvider,
    bool IsPasswordChangeRequired,
    CurrentUserStudentDto? StudentProfile,
    CurrentUserOrganizationDto? Organization);

// --- PROF (FN-PROF-01..06) ---
public sealed record MajorSummaryDto(int MajorId, string MajorCode, string MajorName);

public sealed record EnrollmentSummaryDto(
    int OjtTermId,
    string TermName,
    string EnrollmentStatus,
    bool HasAttendedOrientation,
    string? EligibilityNote,
    DateTime? EligibilitySyncedAt,
    bool CanApply);

public sealed record StudentProfileDto(
    int StudentProfileId,
    string StudentCode,
    string FullName,
    string Email,
    MajorSummaryDto Major,
    decimal? GpaValue,
    string? LanguageProficiencyText,
    string? PhoneNumber,
    string? SummaryText,
    EnrollmentSummaryDto? Enrollment);

public sealed record UpdateStudentProfileRequest(
    int MajorId,
    decimal? GpaValue,
    string? LanguageProficiencyText,
    string? PhoneNumber,
    string? SummaryText);

public sealed record CvSkillDto(int SkillId, string SkillName, string ExtractionMethod);

public sealed record CvDto(
    int CvId,
    string OriginalFileName,
    long FileSizeByte,
    string ContentType,
    string IndexStatus,
    IReadOnlyList<CvSkillDto> Skills,
    DateTime CreatedAt);

public sealed record DeleteCvResultDto(int CvId, int ReferencedByApplications);

public sealed record CvSignedUrlDto(
    int CvId,
    string Url,
    int ExpiresInSeconds,
    DateTime ExpiresAt);
