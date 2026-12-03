using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;

namespace SmartOjt.BLL.Interfaces;

public interface IAuthService
{
    Task<GoogleLoginResultDto> LogInWithGoogleAsync(GoogleLoginRequest request, string? clientIp, CancellationToken ct = default);
    Task<GoogleLoginResultDto> DevLoginAsync(string email, CancellationToken ct = default);
    Task<FeidLoginResultDto> LogInWithFeidAsync(FeidLoginRequest request, string? clientIp, CancellationToken ct = default);
    Task<TokenPairDto> RefreshAccessTokenAsync(RefreshTokenRequest request, CancellationToken ct = default);
    Task LogOutAsync(CurrentUserContext user, LogOutRequest request, CancellationToken ct = default);
    Task<TokenPairDto> ChangePasswordAsync(CurrentUserContext user, ChangePasswordRequest request, CancellationToken ct = default);
    Task<CurrentUserDto> GetCurrentUserAsync(CurrentUserContext user, CancellationToken ct = default);

    // Admin User Management (FN-ADM-05..07)
    Task<PagedResult<AdminUserItemDto>> ListUsersAsync(int page, int pageSize, string? role, string? status, string? loginProvider, string? keyword, CancellationToken ct = default);
    Task<UpdateUserAccountResultDto> UpdateUserAccountAsync(int accountId, UpdateUserAccountRequest request, CancellationToken ct = default);
    Task<ResetFeidPasswordResultDto> ResetFeidPasswordAsync(int accountId, CancellationToken ct = default);
}

public interface IProfileService
{
    Task<StudentProfileDto> GetMyProfileAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<StudentProfileDto> UpdateMyProfileAsync(CurrentUserContext user, UpdateStudentProfileRequest request, CancellationToken ct = default);
    Task<CvDto> UploadCvAsync(CurrentUserContext user, Stream fileStream, string fileName, string contentType, long fileSize, CancellationToken ct = default);
    Task<PagedResult<CvDto>> ListMyCvsAsync(CurrentUserContext user, int page, int pageSize, CancellationToken ct = default);
    Task<DeleteCvResultDto> DeleteCvAsync(CurrentUserContext user, int cvId, CancellationToken ct = default);
    Task<CvSignedUrlDto> GetCvSignedUrlAsync(CurrentUserContext user, int cvId, CancellationToken ct = default);
}

public interface IOrganizationService
{
    Task<RegisterOrganizationResultDto> AdminCreateOrganizationAsync(CurrentUserContext admin, AdminCreateOrganizationRequest request, CancellationToken ct = default);
    Task<OrganizationProfileDto> GetMyOrganizationAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<UpdateOrganizationResultDto> UpdateMyOrganizationAsync(CurrentUserContext user, UpdateOrganizationProfileRequest request, CancellationToken ct = default);
    Task<IReadOnlyList<OrganizationMemberDto>> ListMembersAsync(CurrentUserContext user, bool? isActive, CancellationToken ct = default);
    Task<OrganizationMemberDto> AddMemberAsync(CurrentUserContext user, AddOrganizationMemberRequest request, CancellationToken ct = default);
    Task<OrganizationMemberDto> UpdateMemberAsync(CurrentUserContext user, int memberId, UpdateOrganizationMemberRequest request, CancellationToken ct = default);

    // Admin Org Management (FN-ADM-01..02)
    Task<PagedResult<AdminOrgItemDto>> AdminListOrganizationsAsync(int page, int pageSize, string? status, string? keyword, CancellationToken ct = default);
    Task<UpdateOrganizationStatusResultDto> AdminUpdateOrganizationStatusAsync(CurrentUserContext admin, int organizationId, UpdateOrganizationStatusRequest request, CancellationToken ct = default);
}

public interface IPostingService
{
    Task<PagedResult<PostingSearchItemDto>> SearchPostingsAsync(int page, int pageSize, string? keyword, int? majorId, int? skillId, string? workMode, bool? hasAllowance, bool? onlyRemainingQuota, int? organizationId = null, CancellationToken ct = default);
    Task<PostingDetailDto> GetPostingDetailAsync(CurrentUserContext user, int postingId, CancellationToken ct = default);
    Task<PostingStatusResultDto> CreateDraftAsync(CurrentUserContext user, CreateJobPostingDraftRequest request, CancellationToken ct = default);
    Task<PostingUpdatedResultDto> UpdatePostingAsync(CurrentUserContext user, int postingId, UpdateJobPostingRequest request, CancellationToken ct = default);
    Task<PostingStatusResultDto> SubmitOrPublishPostingAsync(CurrentUserContext user, int postingId, CancellationToken ct = default);
    Task<PostingClosedResultDto> ClosePostingAsync(CurrentUserContext user, int postingId, CancellationToken ct = default);
    Task<PagedResult<OrgPostingItemDto>> ListMyOrganizationPostingsAsync(CurrentUserContext user, int page, int pageSize, string? status, CancellationToken ct = default);

    // Admin Posting Approval (FN-ADM-03..04) & Background Job (FN-SYS-01)
    Task<AdminPostingListDto> AdminListPostingsAsync(int page, int pageSize, string? status, int? organizationId, int? termId, string? keyword, CancellationToken ct = default);
    Task<ApproveOrRejectPostingResultDto> AdminApproveOrRejectPostingAsync(int postingId, ApproveOrRejectPostingRequest request, CancellationToken ct = default);
    Task<int> CloseExpiredPostingsAsync(CancellationToken ct = default);
}

public interface IApplicationService
{
    Task<SubmitApplicationResultDto> SubmitApplicationAsync(CurrentUserContext user, int postingId, SubmitApplicationRequest request, CancellationToken ct = default);
    Task<PagedResult<StudentApplicationItemDto>> ListMyApplicationsAsync(CurrentUserContext user, int page, int pageSize, string? status, int? termId, CancellationToken ct = default);
    Task<ApplicationTimelineDto> GetApplicationTimelineAsync(CurrentUserContext user, int applicationId, CancellationToken ct = default);
    Task<WithdrawApplicationResultDto> WithdrawApplicationAsync(CurrentUserContext user, int applicationId, WithdrawApplicationRequest? request, CancellationToken ct = default);
    Task<PagedResult<PostingApplicantItemDto>> ListPostingApplicationsAsync(CurrentUserContext user, int postingId, int page, int pageSize, string? status, CancellationToken ct = default, string? sort = null);
    Task<ApplicationDetailDto> GetApplicationDetailAsync(CurrentUserContext user, int applicationId, CancellationToken ct = default);
    Task<ApplicationStatusChangedDto> ShortlistOrRejectApplicationAsync(CurrentUserContext user, int applicationId, ShortlistOrRejectApplicationRequest request, CancellationToken ct = default);
}

public interface IInterviewService
{
    Task<ProposeInterviewResultDto> ProposeInterviewAsync(CurrentUserContext user, int applicationId, ProposeInterviewSlotRequest request, CancellationToken ct = default);
    Task<InterviewConflictsResultDto> CheckConflictsAsync(CurrentUserContext user, CheckInterviewConflictsRequest request, CancellationToken ct = default);
    Task<ConfirmInterviewResultDto> ConfirmInterviewAsync(CurrentUserContext user, int interviewId, CancellationToken ct = default);
    Task<RescheduleInterviewResultDto> RequestRescheduleAsync(CurrentUserContext user, int interviewId, RequestInterviewRescheduleRequest request, CancellationToken ct = default);
    Task<CancelInterviewResultDto> CancelInterviewAsync(CurrentUserContext user, int interviewId, CancelInterviewRequest? request, CancellationToken ct = default);
    Task<RecordInterviewResultDto> RecordInterviewResultAsync(CurrentUserContext user, int interviewId, RecordInterviewResultRequest request, CancellationToken ct = default);
    Task<IReadOnlyList<InterviewListItemDto>> ListInterviewsAsync(CurrentUserContext user, string? status, DateTime? from, DateTime? to, CancellationToken ct = default);
}

public interface IOfferService
{
    Task<SendOfferResultDto> SendOfferAsync(CurrentUserContext user, int applicationId, SendOfferRequest request, CancellationToken ct = default);
    Task<WithdrawOfferResultDto> WithdrawOfferAsync(CurrentUserContext user, int offerId, WithdrawOfferRequest? request, CancellationToken ct = default);
    Task<IReadOnlyList<StudentOfferItemDto>> ListMyOffersAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<PagedResult<object>> ListOrganizationOffersAsync(CurrentUserContext user, int page, int pageSize, CancellationToken ct = default);
    Task<OfferDetailDto> GetOfferDetailAsync(CurrentUserContext user, int offerId, CancellationToken ct = default);
    Task<AcceptOfferResultDto> AcceptOfferAsync(CurrentUserContext user, int offerId, CancellationToken ct = default);
    Task<DeclineOfferResultDto> DeclineOfferAsync(CurrentUserContext user, int offerId, DeclineOfferRequest? request, CancellationToken ct = default);
    Task<IReadOnlyList<ConfirmedStudentDto>> ListConfirmedStudentsAsync(CurrentUserContext user, int? termId, CancellationToken ct = default);

    // Background Job (FN-SYS-02)
    Task<int> ExpireOverdueOffersAsync(CancellationToken ct = default);
}

public interface IAiService
{
    Task<CvCoachResultDto> AnalyzeCvCoachAsync(CurrentUserContext user, CvCoachRequest request, CancellationToken ct = default);
    Task<EvidenceMatchingResultDto> MatchApplicationAsync(CurrentUserContext user, EvidenceMatchingRequest request, CancellationToken ct = default);
    Task<NlRescheduleResultDto> SuggestRescheduleSlotsAsync(CurrentUserContext user, NlRescheduleRequest request, CancellationToken ct = default);
    Task<ChatSessionDto> CreateChatSessionAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<AskChatbotResultDto> AskChatbotAsync(CurrentUserContext user, int sessionId, AskChatbotRequest request, CancellationToken ct = default);
    Task<AskChatbotResultDto> EscalateDirectToQhdnAsync(CurrentUserContext user, int sessionId, AskChatbotRequest request, CancellationToken ct = default);
    Task<PagedResult<ChatHistoryItemDto>> GetChatHistoryAsync(CurrentUserContext user, int sessionId, int page, int pageSize, CancellationToken ct = default);
    Task<RateChatbotResultDto> RateChatbotAnswerAsync(CurrentUserContext user, long messageId, RateChatbotAnswerRequest request, CancellationToken ct = default);
    Task<object> GetKnowledgeDocumentAsync(int documentId, CancellationToken ct = default);
    Task<(string FullPath, string ContentType, string FileName)> GetKnowledgeDocumentFileAsync(int documentId, CancellationToken ct = default);
    Task<(byte[]? Bytes, string FullPath, string ContentType, string FileName, string? HighlightPage, string? HighlightCount)> GetKnowledgeDocumentHighlightedFileAsync(int documentId, string? queryText, CancellationToken ct = default);
    Task<InterviewQuestionsResultDto> GenerateInterviewQuestionsAsync(CurrentUserContext user, InterviewQuestionsRequest request, CancellationToken ct = default);
    Task<RubricEmailDraftResultDto> DraftRubricAndEmailAsync(CurrentUserContext user, RubricEmailDraftRequest request, CancellationToken ct = default);
    Task<JdReviewResultDto> ReviewJobDescriptionAsync(CurrentUserContext user, JdReviewRequest request, CancellationToken ct = default);
}

public interface INotificationService
{
    Task<NotificationListDto> ListMyNotificationsAsync(CurrentUserContext user, bool? unreadOnly, int page, int pageSize, CancellationToken ct = default, string? category = null);
    Task<MarkNotificationReadDto> MarkAsReadAsync(CurrentUserContext user, long notificationId, CancellationToken ct = default);
    Task<int> MarkAllAsReadAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<int> GenerateRemindersAsync(CancellationToken ct = default);
    Task<int> EscalateNoResponseInterviewsAsync(CancellationToken ct = default);
    Task<int> DispatchPendingNotificationsAsync(Func<int, object, CancellationToken, Task>? pushInAppAsync = null, CancellationToken ct = default);
}

public interface ITermService
{
    Task<CatalogListDto> ListCatalogItemsAsync(CurrentUserContext user, string catalogType, bool includeInactive, string? category, string? keyword, CancellationToken ct = default);
    Task<CatalogItemResultDto> CreateCatalogItemAsync(string catalogType, CreateCatalogItemRequest request, CancellationToken ct = default);
    Task<CatalogItemResultDto> UpdateCatalogItemAsync(string catalogType, int itemId, UpdateCatalogItemRequest request, CancellationToken ct = default);

    Task<PagedResult<OjtTermDetailDto>> ListOjtTermsAsync(int page, int pageSize, bool? isCurrent, CancellationToken ct = default);
    Task<CreateOjtTermResultDto> CreateOjtTermAsync(CreateOjtTermRequest request, CancellationToken ct = default);
    Task<UpdateOjtTermResultDto> UpdateOjtTermAsync(int termId, UpdateOjtTermRequest request, CancellationToken ct = default);
    Task<UpdateTermSettingsResultDto> UpdateTermSettingsAsync(int termId, UpdateTermSettingsRequest request, CancellationToken ct = default);

    Task<SystemConfigListDto> GetSystemConfigsAsync(string? keyword, CancellationToken ct = default);
    Task<UpdateSystemConfigResultDto> UpdateSystemConfigAsync(CurrentUserContext admin, string configCode, UpdateSystemConfigRequest request, CancellationToken ct = default);

    Task<ImportEligibleStudentsResultDto> ImportEligibleStudentsAsync(int termId, Stream? fileStream, string? fileName, string source, bool issueFeidAccounts, CancellationToken ct = default);
    Task<PagedResult<TermEnrollmentItemDto>> ListTermEnrollmentsAsync(int termId, int page, int pageSize, string? status, int? majorId, string? keyword, CancellationToken ct = default);
}

public interface IReportService
{
    Task<DashboardStatisticsDto> GetDashboardOverviewAsync(int? termId, CancellationToken ct = default);
    Task<SkillGapAnalyticsDto> GetSkillGapAnalyticsAsync(int? termId, int? majorId, bool includeAiSummary, CancellationToken ct = default);
    Task<ExportOjtResultsResultDto> ExportOjtResultsToFapAsync(int termId, ExportOjtResultsRequest request, CancellationToken ct = default);
}

public interface IKnowledgeService
{
    Task<PagedResult<KnowledgeDocumentItemDto>> ListKnowledgeDocumentsAsync(int page, int pageSize, string? documentType, bool? isActive, string? applicableTermCode, string? keyword, CancellationToken ct = default, bool? isMandatory = null);
    Task<UploadKnowledgeDocumentResultDto> UploadKnowledgeDocumentAsync(Stream fileStream, string fileName, long fileSize, string documentTitle, string sourceName, string documentType, string? applicableTermCode, DateTime effectiveFromAt, DateTime? effectiveToAt, string? confidenceLevel, bool isMandatory = false, CancellationToken ct = default);
    Task<DeactivateKnowledgeDocumentResultDto> DeactivateKnowledgeDocumentAsync(int documentId, CancellationToken ct = default);
    Task<DeactivateKnowledgeDocumentResultDto> ReactivateKnowledgeDocumentAsync(int documentId, CancellationToken ct = default);
    Task<KnowledgeDocumentPreviewDto> GetKnowledgeDocumentPreviewAsync(int documentId, CancellationToken ct = default);
    Task<PagedResult<EscalatedQuestionItemDto>> ListEscalatedQuestionsAsync(int page, int pageSize, string? handlingStatus, string? termCode, CancellationToken ct = default);
    Task<AnswerEscalatedQuestionResultDto> AnswerEscalatedQuestionAsync(int messageId, AnswerEscalatedQuestionRequest request, CancellationToken ct = default);
}

public interface IHealthCheckService
{
    Task<(bool SqlHealthy, bool RedisHealthy)> CheckDependenciesAsync(CancellationToken cancellationToken = default);
}

public interface IEnterpriseProposalService
{
    Task<IReadOnlyList<EnterpriseProposalSummaryDto>> ListMyProposalsAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<EnterpriseProposalDto> GetProposalByIdAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default);
    Task<EnterpriseProposalDto> CreateDraftAsync(CurrentUserContext user, SaveEnterpriseProposalRequest request, CancellationToken ct = default);
    Task<EnterpriseProposalDto> UpdateProposalAsync(CurrentUserContext user, int proposalId, SaveEnterpriseProposalRequest request, CancellationToken ct = default);
    Task<ProposalDocumentDto> UploadDocumentAsync(CurrentUserContext user, int proposalId, string documentType, Stream fileStream, string fileName, string contentType, long fileSize, CancellationToken ct = default);
    Task DeleteDocumentAsync(CurrentUserContext user, int proposalId, int documentId, CancellationToken ct = default);
    Task<ProposalDocumentSignedUrlDto> GetDocumentSignedUrlAsync(CurrentUserContext user, int proposalId, int documentId, CancellationToken ct = default);
    Task<EnterpriseProposalDto> SubmitProposalAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default);
    Task<EnterpriseProposalDto> WithdrawProposalAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default);
    Task<PagedResult<EnterpriseProposalSummaryDto>> AdminListProposalsAsync(int page, int pageSize, string? status, string? keyword, CancellationToken ct = default);
    Task<EnterpriseProposalDto> AdminDecideProposalAsync(CurrentUserContext user, int proposalId, AdminProposalDecisionRequest request, CancellationToken ct = default);
}

public interface IAdminWorkflowService
{
    Task<AdminStudentDetailDto> GetStudentDetailAsync(int studentProfileId, CancellationToken ct = default);
    Task<AdminUpdateEnrollmentStatusResultDto> UpdateEnrollmentStatusAsync(CurrentUserContext admin, int termEnrollmentId, AdminUpdateEnrollmentStatusRequest request, CancellationToken ct = default);
    Task<IReadOnlyList<AdminAiRecommendationDto>> GetAiStudentRecommendationsAsync(CurrentUserContext admin, int? termId, CancellationToken ct = default);
    Task<AdminAiRecommendationDto> DecideAiRecommendationAsync(CurrentUserContext admin, long analysisId, AdminAiDecisionRequest request, CancellationToken ct = default);
    Task<IReadOnlyList<AdminStudentWishSummaryDto>> ListStudentWishSummariesAsync(int termId, CancellationToken ct = default);
    Task<AdminAssignFptSoftwareResultDto> AssignFptSoftwareFallbackAsync(CurrentUserContext admin, int termId, AdminAssignFptSoftwareRequest request, CancellationToken ct = default);
    Task<IReadOnlyList<AdminInterviewItemDto>> ListAdminInterviewsAsync(CancellationToken ct = default);
    Task<AdminFapConflictCheckResultDto> CheckFapConflictAsync(AdminFapConflictCheckRequest request, CancellationToken ct = default);
    Task<AdminInterviewItemDto> CreateAdminInterviewAsync(CurrentUserContext admin, AdminCreateInterviewRequest request, CancellationToken ct = default);
    Task<AdminProposalAiReviewDto> ReviewProposalWithAiAsync(int proposalId, CancellationToken ct = default);
}
