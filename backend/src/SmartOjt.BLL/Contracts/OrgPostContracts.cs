namespace SmartOjt.BLL.Contracts;

// --- ORG (FN-ORG-01..06) ---
public sealed record RegisterOrganizationRequest(
    string IdToken,
    string OrganizationName,
    string IndustryField,
    string AddressText,
    string? WebsiteUrl,
    string? IntroductionText,
    string ContactName,
    string? JobTitle);

public sealed record RegisterOrganizationResultDto(
    int OrganizationId,
    int AccountId,
    string ApprovalStatus);

public sealed record OrganizationProfileDto(
    int OrganizationId,
    string OrganizationName,
    string? IndustryField,
    string? AddressText,
    string? WebsiteUrl,
    string? IntroductionText,
    string ApprovalStatus,
    DateTime? ApprovedAt);

public sealed record UpdateOrganizationProfileRequest(
    string OrganizationName,
    string IndustryField,
    string AddressText,
    string? WebsiteUrl,
    string? IntroductionText);

public sealed record UpdateOrganizationResultDto(
    int OrganizationId,
    string OrganizationName,
    DateTime? UpdatedAt);

public sealed record OrganizationMemberDto(
    int MemberId,
    string FullName,
    string? Email,
    string? JobTitle,
    string MemberRole,
    bool IsActive);

public sealed record AddOrganizationMemberRequest(
    string FullName,
    string Email,
    string? JobTitle,
    string MemberRole);

public sealed record UpdateOrganizationMemberRequest(
    string FullName,
    string? JobTitle,
    string MemberRole,
    bool IsActive);

// --- POST (FN-POST-01..07) ---
public sealed record PostingSkillInput(int SkillId, bool IsRequired);

public sealed record CreateJobPostingDraftRequest(
    int OjtTermId,
    string PostingTitle,
    string JobDescriptionText,
    string RequirementText,
    string? BenefitText,
    string WorkMode,
    string WorkLocationText,
    int WeeklyHourCount,
    int QuotaCount,
    DateTime DeadlineAt,
    bool HasAllowance,
    decimal? AllowanceAmount,
    decimal? MinimumGpa,
    string? EnglishRequirementText,
    string ContactName,
    string ContactEmail,
    string? ContactPhone,
    IReadOnlyList<int> MajorIds,
    IReadOnlyList<PostingSkillInput> Skills);

public sealed record UpdateJobPostingRequest(
    string PostingTitle,
    string JobDescriptionText,
    string RequirementText,
    string? BenefitText,
    string WorkMode,
    string WorkLocationText,
    int WeeklyHourCount,
    int QuotaCount,
    DateTime DeadlineAt,
    bool? HasAllowance,
    decimal? AllowanceAmount,
    decimal? MinimumGpa,
    string? EnglishRequirementText,
    string? ContactName,
    string? ContactEmail,
    string? ContactPhone,
    IReadOnlyList<int> MajorIds,
    IReadOnlyList<PostingSkillInput> Skills);

public sealed record PostingSearchItemDto(
    int PostingId,
    string PostingTitle,
    string OrganizationName,
    string WorkMode,
    bool HasAllowance,
    decimal? AllowanceAmount,
    int QuotaCount,
    int RemainingQuota,
    DateTime DeadlineAt,
    string? AllowanceDisplay = null);

public sealed record PostingSkillDetailDto(int SkillId, string SkillName, bool IsRequired);

public sealed record PostingDetailDto(
    int PostingId,
    string PostingTitle,
    string JobDescriptionText,
    string RequirementText,
    string? BenefitText,
    string PostingStatus,
    int QuotaCount,
    int RemainingQuota,
    DateTime DeadlineAt,
    long DeadlineRemainingSeconds,
    string WorkMode,
    string? WorkLocationText,
    int? WeeklyHourCount,
    bool HasAllowance,
    decimal? AllowanceAmount,
    decimal? MinimumGpa,
    string? EnglishRequirementText,
    string? ContactName,
    string? ContactEmail,
    string? ContactPhone,
    string OrganizationName,
    IReadOnlyList<PostingSkillDetailDto> Skills,
    IReadOnlyList<MajorSummaryDto> Majors,
    bool HasApplied,
    int? ActiveApplicationId = null,
    string? AllowanceDisplay = null);

public sealed record PostingStatusResultDto(int PostingId, string PostingStatus);
public sealed record PostingUpdatedResultDto(int PostingId, string PostingStatus, DateTime? UpdatedAt);
public sealed record PostingClosedResultDto(int PostingId, string PostingStatus, DateTime? ClosedAt);

public sealed record OrgPostingItemDto(
    int PostingId,
    string PostingTitle,
    string PostingStatus,
    int QuotaCount,
    int RemainingQuota,
    int ApplicationCount,
    DateTime DeadlineAt,
    DateTime? UpdatedAt);
