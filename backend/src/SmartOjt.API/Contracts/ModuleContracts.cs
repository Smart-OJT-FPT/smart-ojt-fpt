using SmartOjt.DAL.Enums;

namespace SmartOjt.API.Contracts;

// Nguồn: docs/07. API Specification.docx & docs/08. OpenAPI Specification.yaml (133 schemas)

// --- AUTH (FN-AUTH-01..06)
public sealed record GoogleLoginRequest(string IdToken);
public sealed record FeidLoginRequest(string FeidUsername, string Password);
public sealed record RefreshTokenRequest(string? RefreshToken);
public sealed record ChangePasswordRequest(string CurrentPassword, string NewPassword);

// --- PROF (FN-PROF-01..06)
public sealed record UpdateStudentProfileRequest(int? MajorId, decimal? GpaValue, string? LanguageProficiencyText, string? PhoneNumber, string? SummaryText);

// --- ORG (FN-ORG-01..06)
public sealed record RegisterOrganizationRequest(string IdToken, string OrganizationName, string? IndustryField, string? AddressText, string? WebsiteUrl, string? IntroductionText);
public sealed record UpdateOrganizationRequest(string OrganizationName, string? IndustryField, string? AddressText, string? WebsiteUrl, string? IntroductionText);
public sealed record AddOrganizationMemberRequest(string FullName, string? Email, string? JobTitle, OrganizationMemberRole MemberRole, int? AccountId);
public sealed record UpdateOrganizationMemberRequest(string FullName, string? Email, string? JobTitle, OrganizationMemberRole MemberRole, bool IsActive);

// --- POST (FN-POST-01..07)
public sealed record CreateOrUpdatePostingRequest(
    int OjtTermId,
    string PostingTitle,
    string JobDescriptionText,
    string RequirementText,
    string? BenefitText,
    int QuotaCount,
    DateTime DeadlineAt,
    WorkMode WorkMode,
    string? WorkLocationText,
    bool HasAllowance,
    decimal? AllowanceAmount,
    string? EnglishRequirementText,
    decimal? MinimumGpa,
    int? WeeklyHourCount,
    string? ContactName,
    string? ContactEmail,
    string? ContactPhone,
    IReadOnlyList<int> MajorIds,
    IReadOnlyList<PostingSkillInput> Skills);

public sealed record PostingSkillInput(int SkillId, bool IsRequired);

// --- APP (FN-APP-01..07)
public sealed record SubmitApplicationRequest(int CvId);
public sealed record UpdateApplicationStatusRequest(ApplicationStatus TargetStatus, string? Reason);

// --- INT (FN-INT-01..07)
public sealed record ProposeInterviewRequest(int RoundNumber, DateTime StartsAt, DateTime EndsAt, InterviewFormat InterviewFormat, string? LocationText, string? MeetingUrl, IReadOnlyList<int> PanelMemberIds);
public sealed record CheckInterviewConflictsRequest(int ApplicationId, DateTime StartsAt, DateTime EndsAt, IReadOnlyList<int> PanelMemberIds);
public sealed record RescheduleRequest(string Reason, DateTime? PreferredStartsAt, DateTime? PreferredEndsAt);
public sealed record RecordInterviewResultRequest(InterviewResult InterviewResult, decimal? ScoreValue, string? ResultNote);

// --- OFR (FN-OFR-01..07)
public sealed record SendOfferRequest(string OfferConditionText, DateTime ExpiresAt);

// --- AI (FN-AI-01..11)
public sealed record CvCoachRequest(int CvId, int JobPostingId);
public sealed record EvidenceMatchingRequest(int ApplicationId);
public sealed record NlRescheduleRequest(int InterviewId, string NaturalLanguageAvailability);
public sealed record CreateChatSessionRequest(string? ContextTermCode);
public sealed record AskChatbotRequest(string MessageText);
public sealed record ChatFeedbackRequest(ChatFeedbackRating FeedbackRating);
public sealed record InterviewQuestionsRequest(int ApplicationId);
public sealed record RubricEmailDraftRequest(int ApplicationId, int? InterviewId, string Purpose);
public sealed record JdReviewRequest(int JobPostingId);
public sealed record GitHubVerifyRequest(int ApplicationId, string RepositoryUrl);

// --- ADM (FN-ADM-01..26)
public sealed record UpdateOrganizationStatusRequest(OrganizationApprovalStatus ApprovalStatus, string? RejectionReason);
public sealed record UpdatePostingApprovalRequest(bool Approved, string? RejectionReason);
public sealed record UpdateUserAccountRequest(AccountStatus? AccountStatus, AccountRole? AccountRole, string? LockReason);
public sealed record UpsertCatalogItemRequest(string Code, string Name, string? Category, bool IsActive);
public sealed record CreateOjtTermRequest(string TermCode, string TermName, DateTime StartsAt, DateTime EndsAt, bool IsCurrent);
public sealed record UpdateOjtTermRequest(string TermName, DateTime StartsAt, DateTime EndsAt, bool IsCurrent);
public sealed record UpdateTermSettingsRequest(IReadOnlyList<TermSettingEntry> Settings);
public sealed record TermSettingEntry(string SettingCode, string SettingValue);
public sealed record UpdateSystemConfigRequest(string ConfigValue);
public sealed record AnswerEscalationRequest(string AnswerText, bool SaveToKnowledgeBase);
