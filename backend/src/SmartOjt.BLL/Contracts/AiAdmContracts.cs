namespace SmartOjt.BLL.Contracts;

// --- AI (FN-AI-01..10) ---
public sealed record CvCoachRequest(int CvId, int PostingId, bool Refresh = false);
public sealed record EvidenceMatchingRequest(int ApplicationId, bool Refresh = false);
public sealed record NlRescheduleRequest(int InterviewId, string AvailabilityText);
public sealed record AskChatbotRequest(string Message);
public sealed record RateChatbotAnswerRequest(string? Rating);
public sealed record InterviewQuestionsRequest(int ApplicationId, bool Refresh = false);
public sealed record RubricEmailDraftRequest(int InterviewId, string ReplyIntent, string Locale = "vi");
public sealed record JdReviewRequest(int PostingId, bool Refresh = false);

public sealed record AiEvidenceItemDto(int ItemOrder, string Quote, int Page, int StartOffset, int EndOffset);
public sealed record AiSkillGapItemDto(string SkillName);
public sealed record AiTextTipDto(int ItemOrder, string Text);

public sealed record CvCoachResultDto(
    long AnalysisId,
    int CvId,
    int PostingId,
    decimal? Score,
    string Summary,
    IReadOnlyList<AiEvidenceItemDto> Evidences,
    IReadOnlyList<AiSkillGapItemDto> MissingSkills,
    IReadOnlyList<AiTextTipDto> RewriteTips,
    string ModelVersion,
    string PromptVersion,
    string ReviewStatus,
    bool FromCache);

public sealed record EvidenceMatchingResultDto(
    long AnalysisId,
    int ApplicationId,
    decimal? Score,
    string Summary,
    IReadOnlyList<AiEvidenceItemDto> Evidences,
    IReadOnlyList<AiSkillGapItemDto> MissingSkills,
    string ModelVersion,
    string PromptVersion,
    string ReviewStatus,
    bool FromCache);

public sealed record RescheduleSuggestionSlotDto(int ItemOrder, DateTime StartsAt, DateTime EndsAt, string Reason);

public sealed record NlRescheduleResultDto(
    long AnalysisId,
    int InterviewId,
    IReadOnlyList<RescheduleSuggestionSlotDto> Suggestions,
    int TopK,
    string ModelVersion,
    string PromptVersion,
    string ReviewStatus);

public sealed record ChatSessionDto(long SessionId, string? ContextTermCode, bool IsClosed, DateTime CreatedAt);

public sealed record ChatCitationDto(int CitationOrder, int KnowledgeDocumentId, string DocumentTitle, string SourceName, decimal RelevanceScore);

public sealed record AskChatbotResultDto(
    long QuestionMessageId,
    long AnswerMessageId,
    string Answer,
    IReadOnlyList<ChatCitationDto> Citations,
    bool IsEscalated,
    string? HandlingStatus,
    bool FromCache);

public sealed record ChatHistoryItemDto(
    long MessageId,
    string SenderRole,
    string MessageText,
    DateTime SentAt,
    IReadOnlyList<ChatCitationDto> Citations,
    string? FeedbackRating,
    bool IsEscalated,
    string? HandlingStatus);

public sealed record RateChatbotResultDto(long MessageId, string? FeedbackRating);

public sealed record InterviewQuestionItemDto(int ItemOrder, string Question, int? Page, int? StartOffset, int? EndOffset);

public sealed record InterviewQuestionsResultDto(
    long AnalysisId,
    int ApplicationId,
    IReadOnlyList<InterviewQuestionItemDto> Questions,
    string ModelVersion,
    string PromptVersion,
    string ReviewStatus,
    bool FromCache);

public sealed record RubricCriterionDto(int ItemOrder, string Criterion, int MaxScore);

public sealed record RubricEmailDraftResultDto(
    long RubricAnalysisId,
    long EmailAnalysisId,
    IReadOnlyList<RubricCriterionDto> Rubric,
    string EmailSubject,
    string EmailBody,
    string ReviewStatus,
    string ModelVersion,
    string PromptVersion);

public sealed record JdPoolSkillStatDto(string SkillName, int StudentCount);
public sealed record JdPoolStatsDto(int TotalStudents, int GpaQualifiedCount, IReadOnlyList<JdPoolSkillStatDto> Skills);

public sealed record JdReviewResultDto(
    long AnalysisId,
    int PostingId,
    decimal? Score,
    string Summary,
    JdPoolStatsDto PoolStats,
    IReadOnlyList<AiSkillGapItemDto> ScarceSkills,
    IReadOnlyList<AiTextTipDto> RewriteTips,
    string ModelVersion,
    string PromptVersion,
    string ReviewStatus,
    bool FromCache);

// --- ADM (FN-ADM-01..26) ---
public sealed record AdminOrgItemDto(
    int OrganizationId,
    string OrganizationName,
    string? IndustryField,
    string ApprovalStatus,
    string? OwnerEmail,
    int ActiveMemberCount,
    DateTime CreatedAt);

public sealed record UpdateOrganizationStatusRequest(string Status, string? Reason);
public sealed record UpdateOrganizationStatusResultDto(int OrganizationId, string ApprovalStatus, DateTime? ApprovedAt, int ClosedPostingCount);

public sealed record AdminPostingItemDto(
    int PostingId,
    string PostingTitle,
    int OrganizationId,
    string OrganizationName,
    string OrganizationApprovalStatus,
    int OjtTermId,
    int QuotaCount,
    DateTime DeadlineAt,
    string PostingStatus,
    DateTime? UpdatedAt,
    int HeldOffersCount = 0,
    int AcceptedCount = 0,
    int RemainingQuota = 0);

public sealed record AdminPostingListDto(
    bool RequiresAdminApproval,
    IReadOnlyList<AdminPostingItemDto> Items,
    int Page,
    int PageSize,
    int TotalItems,
    int TotalPages);

public sealed record ApproveOrRejectPostingRequest(string Decision, string? Reason);
public sealed record ApproveOrRejectPostingResultDto(int PostingId, string PostingStatus, DateTime? PublishedAt);

public sealed record AdminUserItemDto(
    int AccountId,
    string Email,
    string DisplayName,
    string LoginProvider,
    string? FeidUsername,
    string Role,
    string Status,
    string? LockReason,
    bool IsPasswordChangeRequired,
    int FailedLoginCount,
    DateTime? LockoutEndsAt,
    bool IsTemporarilyLocked,
    string? StudentCode,
    int? OrganizationId,
    DateTime? LastLoginAt);

public sealed record UpdateUserAccountRequest(string? Status, string? Role, string? LockReason);

public sealed record UpdateUserAccountResultDto(
    int AccountId,
    string Email,
    string Role,
    string Status,
    string? LockReason,
    DateTime? UpdatedAt);

public sealed record ResetFeidPasswordResultDto(
    int AccountId,
    string? FeidUsername,
    string SentToEmail,
    bool IsPasswordChangeRequired,
    DateTime ResetAt);

public sealed record CatalogItemDto(int ItemId, string? Code, string Name, string? Category, bool IsActive);
public sealed record CatalogListDto(string CatalogType, IReadOnlyList<CatalogItemDto> Items);
public sealed record CatalogItemResultDto(string CatalogType, int ItemId, string? Code, string Name, string? Category, bool IsActive);
public sealed record CreateCatalogItemRequest(string? Code, string Name, string? Category, bool? IsActive);
public sealed record UpdateCatalogItemRequest(string? Code, string Name, string? Category, bool IsActive);

public sealed record TermMilestoneDto(string MilestoneType, DateTime StartsAt, DateTime? EndsAt, string? DescriptionText);
public sealed record TermSettingDto(string SettingCode, string SettingValue, string ValueType, string? DescriptionText = null);

public sealed record OjtTermDetailDto(
    int TermId,
    string TermCode,
    string TermName,
    DateTime StartsAt,
    DateTime EndsAt,
    bool IsCurrent,
    IReadOnlyList<TermMilestoneDto> Milestones,
    IReadOnlyList<TermSettingDto> Settings);

public sealed record CreateOjtTermRequest(
    string TermCode,
    string TermName,
    DateTime StartsAt,
    DateTime EndsAt,
    bool IsCurrent,
    IReadOnlyList<TermMilestoneDto> Milestones,
    IReadOnlyList<TermSettingDto>? Settings);

public sealed record UpdateOjtTermRequest(
    string TermName,
    DateTime StartsAt,
    DateTime EndsAt,
    bool IsCurrent,
    IReadOnlyList<TermMilestoneDto> Milestones);

public sealed record CreateOjtTermResultDto(int TermId, string TermCode, string TermName, bool IsCurrent);
public sealed record UpdateOjtTermResultDto(int TermId, string TermCode, bool IsCurrent, int MilestoneCount);

public sealed record UpdateTermSettingsRequest(IReadOnlyList<TermSettingInput> Settings);
public sealed record TermSettingInput(string SettingCode, string SettingValue, string? DescriptionText = null);
public sealed record UpdateTermSettingsResultDto(int TermId, IReadOnlyList<TermSettingDto> UpdatedSettings);

public sealed record SystemConfigItemDto(
    string ConfigCode,
    string ConfigValue,
    string ValueType,
    string? DescriptionText,
    string? UpdatedByDisplayName,
    DateTime? UpdatedAt);

public sealed record SystemConfigListDto(IReadOnlyList<SystemConfigItemDto> Items);
public sealed record UpdateSystemConfigRequest(string ConfigValue, string? DescriptionText);
public sealed record UpdateSystemConfigResultDto(string ConfigCode, string ConfigValue, string ValueType, int? UpdatedByAccountId, DateTime? UpdatedAt);

public sealed record SkippedImportItemDto(int RowNumber, string StudentCode, string Reason);

public sealed record ImportEligibleStudentsResultDto(
    int TermId,
    int ImportedCount,
    int IssuedFeidCount,
    int IneligibleCount,
    int SkippedCount,
    IReadOnlyList<SkippedImportItemDto> SkippedItems);

public sealed record TermEnrollmentItemDto(
    int TermEnrollmentId,
    int StudentProfileId,
    string StudentCode,
    string FullName,
    string Email,
    string MajorCode,
    string EnrollmentStatus,
    bool HasAttendedOrientation,
    string? EligibilityNote,
    DateTime? EligibilitySyncedAt,
    string? PlacedOrganizationName,
    DateTime? PlacedAt,
    bool TuitionPaid = true,
    decimal CreditPercent = 95m);

public sealed record DashboardEnrollmentStatsDto(
    int Total,
    int Eligible,
    int Active,
    int Placed,
    int AwaitingAssignment,
    int Ineligible,
    decimal PlacementRatePercent);

public sealed record DashboardPostingStatsDto(int PublishedCount, int TotalQuota, int HeldOffersCount, int RemainingQuota);

public sealed record DashboardApplicationStatsDto(
    int Total,
    int Submitted,
    int UnderReview,
    int Shortlisted,
    int InterviewScheduled,
    int Offered,
    int Accepted);

public sealed record DashboardStatisticsDto(
    int TermId,
    string TermCode,
    DashboardEnrollmentStatsDto Enrollments,
    DashboardPostingStatsDto Postings,
    DashboardApplicationStatsDto Applications);

public sealed record SkillGapItemDto(
    int SkillId,
    string SkillName,
    string? SkillCategory,
    int DemandPostingsCount,
    int SupplyStudentsCount,
    int GapCount);

public sealed record SkillGapAnalyticsDto(
    int TermId,
    int MinSampleSize,
    IReadOnlyList<SkillGapItemDto> Skills,
    string? AiSummary,
    bool FallbackActive);

public sealed record KnowledgeDocumentItemDto(
    int DocumentId,
    string DocumentTitle,
    string SourceName,
    string DocumentType,
    string? ApplicableTermCode,
    DateTime EffectiveFromAt,
    DateTime? EffectiveToAt,
    string ConfidenceLevel,
    bool IsIndexed,
    bool IsActive,
    bool IsMandatory = false);

public sealed record UploadKnowledgeDocumentResultDto(int DocumentId, string DocumentTitle, string? VectorPointId, bool IsActive, bool IsMandatory = false);
public sealed record KnowledgeDocumentPreviewDto(int DocumentId, string DocumentTitle, string SourceName, string DocumentType, string? StoragePath, string? SignedUrl, bool IsPdf);
public sealed record DeactivateKnowledgeDocumentResultDto(int DocumentId, bool IsActive, bool VectorRemoved);

public sealed record EscalatedQuestionItemDto(
    long MessageId,
    long SessionId,
    string StudentCode,
    string StudentName,
    string? ContextTermCode,
    string QuestionText,
    string? HandlingStatus,
    DateTime? EscalatedAt,
    string? AnswerText = null,
    DateTime? AnsweredAt = null);

public sealed record AnswerEscalatedQuestionRequest(
    string AnswerText,
    string? HandlingStatus = "ANSWERED",
    bool SaveAsKnowledge = false,
    string? KnowledgeTitle = null);

public sealed record AnswerEscalatedQuestionResultDto(
    long AnswerMessageId,
    long EscalatedMessageId,
    string HandlingStatus,
    int? CreatedKnowledgeDocumentId);

public sealed record ExportOjtResultsRequest(string? Mode = "DOWNLOAD_FILE", string? Format = "XLSX", bool IncludeAwaitingAssignment = true);

public sealed record ExportOjtResultsResultDto(
    int TermId,
    string TermCode,
    string Mode,
    string Format,
    int TotalRecords,
    int PlacedCount,
    int AwaitingAssignmentCount,
    string FileName);

// --- Admin Student Approvals, AI Screening, 3-Wish FPT Software, Interviews & FAP Check ---
public sealed record AdminStudentDetailDto(
    int StudentProfileId,
    int TermEnrollmentId,
    string StudentCode,
    string FullName,
    string Email,
    string MajorCode,
    decimal? GpaValue,
    string? PhoneNumber,
    IReadOnlyList<string> Skills,
    string? CvFileName,
    string? CvSignedUrl,
    string EnrollmentStatus,
    string? EligibilityNote,
    bool TuitionPaid = true,
    decimal CreditPercent = 95m,
    bool HasAttendedOrientation = true);

public sealed record AdminUpdateEnrollmentStatusRequest(string Decision, string? Reason);
public sealed record AdminUpdateEnrollmentStatusResultDto(int TermEnrollmentId, string EnrollmentStatus, string? EligibilityNote);

public sealed record AdminAiCriteriaBreakdownDto(int SkillsScore, bool MajorMatch, int GpaScore, int WishPriority);
public sealed record AdminAiRecommendationDto(
    long AnalysisId,
    int StudentProfileId,
    string StudentCode,
    string StudentName,
    string MajorCode,
    decimal Gpa,
    int WishOrder,
    int PostingId,
    string PostingTitle,
    string OrganizationName,
    int MatchScore,
    AdminAiCriteriaBreakdownDto CriteriaBreakdown,
    string ReasonVi,
    string ReasonEn,
    string AdminDecision);

public sealed record AdminAiDecisionRequest(string Decision);

public sealed record AdminStudentWishSummaryDto(
    int StudentProfileId,
    string StudentCode,
    string FullName,
    string MajorCode,
    int TotalWishes,
    int RejectedCount,
    string Status,
    DateTime? AssignedInterviewAt);

public sealed record AdminAssignFptSoftwareRequest(IReadOnlyList<int> StudentProfileIds, DateTime InterviewStartsAt, string? MeetingUrl = null);
public sealed record AdminAssignFptSoftwareResultDto(int AssignedCount, string TargetOrganization, DateTime InterviewStartsAt);

public sealed record AdminInterviewItemDto(
    int InterviewId,
    int ApplicationId,
    string StudentCode,
    string StudentName,
    string OrganizationName,
    string PostingTitle,
    DateTime StartsAt,
    DateTime EndsAt,
    string? MeetingUrl,
    bool FapConflictChecked,
    string Status);

public sealed record FapConflictItemDto(string CourseCode, string SlotLabel, DateTime StartsAt, DateTime EndsAt);
public sealed record FapSuggestedSlotDto(DateTime StartsAt, DateTime EndsAt, string Label);
public sealed record AdminFapConflictCheckRequest(string StudentCode, DateTime StartsAt, DateTime EndsAt);
public sealed record AdminFapConflictCheckResultDto(bool HasConflict, IReadOnlyList<FapConflictItemDto> Conflicts, IReadOnlyList<FapSuggestedSlotDto> SuggestedSlots);

public sealed record AdminCreateInterviewRequest(string StudentCode, int? OrganizationId, DateTime StartsAt, DateTime EndsAt, string MeetingUrl, string? Note = null);

public sealed record ProposalPolicyCheckDto(string Criterion, bool Passed, string Detail);
public sealed record AdminProposalAiReviewDto(
    int EnterpriseProposalId,
    int Score,
    string Verdict,
    string MajorFitSummary,
    string Summary,
    bool UsedAiService,
    IReadOnlyList<ProposalPolicyCheckDto> PolicyChecks);
