namespace SmartOjt.BLL.Contracts;

// --- APP (FN-APP-01..07) ---
public sealed record SubmitApplicationRequest(int CvId);
public sealed record WithdrawApplicationRequest(string? Reason);
public sealed record ShortlistOrRejectApplicationRequest(string Status, string? Reason);

public sealed record SubmitApplicationResultDto(
    int ApplicationId,
    int PostingId,
    int CvId,
    string ApplicationStatus,
    DateTime SubmittedAt,
    string EnrollmentStatus);

public sealed record StudentApplicationItemDto(
    int ApplicationId,
    int PostingId,
    string PostingTitle,
    string OrganizationName,
    string ApplicationStatus,
    DateTime SubmittedAt,
    DateTime? UpdatedAt,
    decimal? MatchingScore = null,
    int? CvId = null,
    string? CvFileName = null,
    string? WebsiteUrl = null);

public sealed record TimelineEventDto(
    string? FromStatus,
    string ToStatus,
    DateTime ChangedAt,
    string ActorType,
    string? ChangeReason);

public sealed record TimelineInterviewDto(
    int InterviewId,
    int RoundNumber,
    string InterviewStatus,
    DateTime StartsAt,
    DateTime EndsAt,
    string? InterviewResult);

public sealed record TimelineOfferDto(
    int OfferId,
    string OfferStatus,
    DateTime SentAt,
    DateTime ExpiresAt);

public sealed record ApplicationTimelineDto(
    int ApplicationId,
    string ApplicationStatus,
    IReadOnlyList<TimelineEventDto> Events,
    IReadOnlyList<TimelineInterviewDto> Interviews,
    TimelineOfferDto? Offer,
    string? PostingTitle = null,
    string? OrganizationName = null,
    string? WebsiteUrl = null);

public sealed record WithdrawApplicationResultDto(
    int ApplicationId,
    string ApplicationStatus,
    string EnrollmentStatus);

public sealed record PostingApplicantItemDto(
    int ApplicationId,
    int StudentProfileId,
    string FullName,
    string StudentCode,
    decimal? GpaValue,
    string ApplicationStatus,
    DateTime SubmittedAt,
    int CvId,
    decimal? MatchingScore = null,
    IReadOnlyList<string>? MissingSkills = null);

public sealed record ApplicationDetailPostingDto(
    int PostingId,
    string PostingTitle,
    string? OrganizationName = null,
    string? WebsiteUrl = null);

public sealed record ApplicationDetailStudentDto(
    int StudentProfileId,
    string FullName,
    string StudentCode,
    decimal? GpaValue,
    string? SummaryText,
    string? LanguageProficiencyText);

public sealed record ApplicationDetailCvDto(
    int CvId,
    string OriginalFileName,
    string SignedUrl,
    int SignedUrlExpiresInSeconds);

public sealed record ApplicationDetailAiDto(
    long AiAnalysisId,
    string AnalysisType,
    string ReviewStatus,
    decimal? ScoreValue,
    string? SummaryText);

public sealed record ApplicationDetailHistoryDto(
    string? FromStatus,
    string ToStatus,
    DateTime ChangedAt);

public sealed record ApplicationDetailMatchingDto(
    long AnalysisId,
    decimal? Score,
    string? Summary,
    IReadOnlyList<AiEvidenceItemDto> Evidences,
    IReadOnlyList<AiSkillGapItemDto> MissingSkills);

public sealed record ApplicationDetailDto(
    int ApplicationId,
    string ApplicationStatus,
    DateTime SubmittedAt,
    ApplicationDetailPostingDto Posting,
    ApplicationDetailStudentDto Student,
    ApplicationDetailCvDto Cv,
    IReadOnlyList<string> Skills,
    IReadOnlyList<ApplicationDetailAiDto> AiAnalyses,
    IReadOnlyList<ApplicationDetailHistoryDto> History,
    ApplicationDetailMatchingDto? LatestMatching = null);

public sealed record ApplicationStatusChangedDto(
    int ApplicationId,
    string FromStatus,
    string ApplicationStatus,
    DateTime ChangedAt);

// --- INT (FN-INT-01..07) ---
public sealed record ProposeInterviewSlotRequest(
    DateTime StartsAt,
    DateTime EndsAt,
    string InterviewFormat,
    string? LocationText,
    string? MeetingUrl,
    IReadOnlyList<int> InterviewerMemberIds);

public sealed record CheckInterviewConflictsRequest(
    int ApplicationId,
    DateTime StartsAt,
    DateTime EndsAt,
    IReadOnlyList<int> InterviewerMemberIds,
    bool Strict = false);

public sealed record RequestInterviewRescheduleRequest(string Reason);
public sealed record CancelInterviewRequest(string? Reason);
public sealed record RecordInterviewResultRequest(string Result, decimal? ScoreValue, string ResultNote);

public sealed record ProposeInterviewResultDto(
    int InterviewId,
    int ApplicationId,
    int RoundNumber,
    string InterviewStatus);

public sealed record InterviewConflictSlotDto(int InterviewId, DateTime StartsAt, DateTime EndsAt, int? MemberId = null);

public sealed record InterviewConflictsResultDto(
    bool HasConflict,
    IReadOnlyList<InterviewConflictSlotDto> StudentConflicts,
    IReadOnlyList<InterviewConflictSlotDto> InterviewerConflicts);

public sealed record ConfirmInterviewResultDto(int InterviewId, string InterviewStatus, string ApplicationStatus);
public sealed record RescheduleInterviewResultDto(int InterviewId, string InterviewStatus);
public sealed record CancelInterviewResultDto(int InterviewId, string InterviewStatus, string ApplicationStatus);
public sealed record RecordInterviewResultDto(int InterviewId, string InterviewStatus, string InterviewResult, string ApplicationStatus);

public sealed record InterviewListItemDto(
    int InterviewId,
    int ApplicationId,
    string PostingTitle,
    DateTime StartsAt,
    DateTime EndsAt,
    string InterviewFormat,
    string InterviewStatus,
    string? LocationText,
    string? MeetingUrl,
    IReadOnlyList<string> InterviewerNames,
    string? StudentName = null,
    int? RoundNumber = null,
    string? InterviewResult = null,
    decimal? ScoreValue = null,
    string? RescheduleReason = null);

// --- OFR (FN-OFR-01..07) ---
public sealed record SendOfferRequest(int? ExpiresInHours, string OfferConditionText);
public sealed record WithdrawOfferRequest(string? Reason);
public sealed record DeclineOfferRequest(string? Reason);

public sealed record SendOfferResultDto(int OfferId, int ApplicationId, string OfferStatus, DateTime ExpiresAt);
public sealed record WithdrawOfferResultDto(int OfferId, string OfferStatus, string ApplicationStatus);

public sealed record StudentOfferItemDto(
    int OfferId,
    int ApplicationId,
    string PostingTitle,
    string OrganizationName,
    string OfferStatus,
    DateTime ExpiresAt,
    long RemainingSeconds);

public sealed record OfferDetailDto(
    int OfferId,
    int ApplicationId,
    string OfferStatus,
    string OfferConditionText,
    DateTime SentAt,
    DateTime ExpiresAt,
    long RemainingSeconds);

public sealed record AcceptOfferResultDto(
    int OfferId,
    string OfferStatus,
    string ApplicationStatus,
    string EnrollmentStatus);

public sealed record DeclineOfferResultDto(
    int OfferId,
    string OfferStatus,
    string ApplicationStatus);

public sealed record ConfirmedStudentDto(
    string StudentCode,
    string FullName,
    string PostingTitle,
    DateTime? PlacedAt,
    int OfferId);

// --- NOTI (FN-NOTI-01..03) ---
public sealed record NotificationItemDto(
    long NotificationId,
    string NotificationType,
    string TitleText,
    string BodyText,
    string? RelatedEntityType,
    long? RelatedEntityId,
    DateTime? ReadAt,
    DateTime CreatedAt);

public sealed record NotificationListDto(
    int UnreadCount,
    IReadOnlyList<NotificationItemDto> Items,
    int Page,
    int PageSize,
    int TotalItems,
    int TotalPages);

public sealed record MarkNotificationReadDto(long NotificationId, DateTime? ReadAt);
