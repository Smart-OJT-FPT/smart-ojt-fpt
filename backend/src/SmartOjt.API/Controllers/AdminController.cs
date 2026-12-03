using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("ADM")]
public sealed class AdminController : BaseApiController
{
    private readonly IOrganizationService _orgService;
    private readonly IPostingService _postingService;
    private readonly IAuthService _authService;
    private readonly ITermService _termService;
    private readonly IReportService _reportService;
    private readonly IKnowledgeService _knowledgeService;
    private readonly IAdminWorkflowService _workflowService;

    public AdminController(
        IOrganizationService orgService,
        IPostingService postingService,
        IAuthService authService,
        ITermService termService,
        IReportService reportService,
        IKnowledgeService knowledgeService,
        IAdminWorkflowService workflowService)
    {
        _orgService = orgService;
        _postingService = postingService;
        _authService = authService;
        _termService = termService;
        _reportService = reportService;
        _knowledgeService = knowledgeService;
        _workflowService = workflowService;
    }

    /// <summary>FN-ADM-01: Danh sách đơn vị tiếp nhận (UC-30).</summary>
    [HttpGet("admin/organizations")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<AdminOrgItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListOrganizations(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _orgService.AdminListOrganizationsAsync(page, pageSize, status, keyword, ct), "Lấy danh sách đơn vị tiếp nhận thành công.");

    /// <summary>FN-ADM-02: Duyệt, từ chối hoặc đình chỉ đơn vị (UC-30, BR-ADM-ORG-001/002).</summary>
    [HttpPatch("admin/organizations/{organizationId:int}/status")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<UpdateOrganizationStatusResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateOrganizationStatus(int organizationId, [FromBody] UpdateOrganizationStatusRequest request, CancellationToken ct)
        => OkEnvelope(await _orgService.AdminUpdateOrganizationStatusAsync(GetCurrentUser(), organizationId, request, ct), "Cập nhật trạng thái đơn vị tiếp nhận thành công.");

    /// <summary>FN-ADM-03: Danh sách tin tuyển dụng chờ duyệt (UC-30, BR-ADM-POS-001).</summary>
    [HttpGet("admin/job-postings")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminPostingListDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListPostingsPendingApproval(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] int? organizationId = null, [FromQuery] int? termId = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _postingService.AdminListPostingsAsync(page, pageSize, status, organizationId, termId, keyword, ct), "Lấy danh sách tin tuyển dụng thành công.");

    /// <summary>FN-ADM-04: Duyệt hoặc từ chối tin tuyển dụng (UC-30, BR-ADM-POS-001).</summary>
    [HttpPatch("admin/job-postings/{postingId:int}/status")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<ApproveOrRejectPostingResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ApproveOrRejectPosting(int postingId, [FromBody] ApproveOrRejectPostingRequest request, CancellationToken ct)
        => OkEnvelope(await _postingService.AdminApproveOrRejectPostingAsync(postingId, request, ct), "Cập nhật trạng thái kiểm duyệt tin thành công.");

    /// <summary>FN-ADM-05: Danh sách người dùng toàn hệ thống (UC-31).</summary>
    [HttpGet("admin/users")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<AdminUserItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListUsers(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? role = null, [FromQuery] string? status = null, [FromQuery] string? loginProvider = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _authService.ListUsersAsync(page, pageSize, role, status, loginProvider, keyword, ct), "Lấy danh sách người dùng thành công.");

    /// <summary>FN-ADM-06: Khóa, mở khóa hoặc đổi vai trò người dùng (UC-31, BR-ADM-USR-001/002).</summary>
    [HttpPatch("admin/users/{accountId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<UpdateUserAccountResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateUserAccount(int accountId, [FromBody] UpdateUserAccountRequest request, CancellationToken ct)
        => OkEnvelope(await _authService.UpdateUserAccountAsync(accountId, request, ct), "Cập nhật tài khoản người dùng thành công.");

    /// <summary>FN-ADM-07: Đặt lại mật khẩu FEID và gửi qua Gmail SMTP (UC-31, UC-40, AD-02, BR-AUTH-014).</summary>
    [HttpPost("admin/users/{accountId:int}/reset-feid-password")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<ResetFeidPasswordResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ResetFeidPassword(int accountId, CancellationToken ct)
        => OkEnvelope(await _authService.ResetFeidPasswordAsync(accountId, ct), "Đã đặt lại mật khẩu FEID và gửi tới email trường của sinh viên.");

    /// <summary>FN-ADM-08: Danh sách danh mục chuẩn (majors | skills) (UC-32, BR-ADM-CAT-001).</summary>
    [HttpGet("catalogs/{catalogType}")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<CatalogListDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListCatalogItems(
        string catalogType, [FromQuery] bool includeInactive = false, [FromQuery] string? category = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _termService.ListCatalogItemsAsync(GetCurrentUser(), catalogType, includeInactive, category, keyword, ct), "Lấy danh mục thành công.");

    /// <summary>FN-ADM-09: Tạo mục danh mục mới (UC-32, BR-ADM-CAT-001).</summary>
    [HttpPost("admin/catalogs/{catalogType}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<CatalogItemResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateCatalogItem(string catalogType, [FromBody] CreateCatalogItemRequest request, CancellationToken ct)
        => CreatedEnvelope(await _termService.CreateCatalogItemAsync(catalogType, request, ct), "Tạo mục danh mục thành công.");

    /// <summary>FN-ADM-10: Sửa / vô hiệu hóa mục danh mục (UC-32, BR-ADM-CAT-001).</summary>
    [HttpPut("admin/catalogs/{catalogType}/{itemId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<CatalogItemResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateCatalogItem(string catalogType, int itemId, [FromBody] UpdateCatalogItemRequest request, CancellationToken ct)
        => OkEnvelope(await _termService.UpdateCatalogItemAsync(catalogType, itemId, request, ct), "Cập nhật mục danh mục thành công.");

    /// <summary>FN-ADM-11: Danh sách kỳ OJT kèm mốc thời gian (UC-32, BR-ADM-TRM-001/002).</summary>
    [HttpGet("admin/terms")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<OjtTermDetailDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListOjtTerms([FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] bool? isCurrent = null, CancellationToken ct = default)
        => OkEnvelope(await _termService.ListOjtTermsAsync(page, pageSize, isCurrent, ct), "Lấy danh sách kỳ OJT thành công.");

    /// <summary>FN-ADM-12: Tạo kỳ OJT kèm mốc thời gian &amp; cấu hình mặc định (UC-32).</summary>
    [HttpPost("admin/terms")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<CreateOjtTermResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateOjtTerm([FromBody] CreateOjtTermRequest request, CancellationToken ct)
        => CreatedEnvelope(await _termService.CreateOjtTermAsync(request, ct), "Tạo kỳ OJT thành công.");

    /// <summary>FN-ADM-13: Sửa kỳ OJT, mốc thời gian, đặt kỳ hiện tại (UC-32).</summary>
    [HttpPut("admin/terms/{termId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<UpdateOjtTermResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateOjtTerm(int termId, [FromBody] UpdateOjtTermRequest request, CancellationToken ct)
        => OkEnvelope(await _termService.UpdateOjtTermAsync(termId, request, ct), "Cập nhật kỳ OJT và mốc thời gian thành công.");

    /// <summary>FN-ADM-14: Cập nhật tham số theo kỳ (TermSetting) (UC-32, BR-ADM-CFG-001/002).</summary>
    [HttpPut("admin/terms/{termId:int}/settings")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<UpdateTermSettingsResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateTermSettings(int termId, [FromBody] UpdateTermSettingsRequest request, CancellationToken ct)
        => OkEnvelope(await _termService.UpdateTermSettingsAsync(termId, request, ct), "Cập nhật tham số kỳ OJT thành công.");

    /// <summary>FN-ADM-15: Xem tham số hệ thống (SystemConfig) (UC-32, BR-ADM-CFG-001).</summary>
    [HttpGet("admin/system-config")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<SystemConfigListDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetSystemConfig([FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _termService.GetSystemConfigsAsync(keyword, ct), "Lấy danh sách cấu hình hệ thống thành công.");

    /// <summary>FN-ADM-16: Cập nhật tham số hệ thống (SystemConfig) (UC-32, BR-ADM-CFG-001/002).</summary>
    [HttpPut("admin/system-config/{configCode}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<UpdateSystemConfigResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateSystemConfig(string configCode, [FromBody] UpdateSystemConfigRequest request, CancellationToken ct)
        => OkEnvelope(await _termService.UpdateSystemConfigAsync(GetCurrentUser(), configCode, request, ct), "Cập nhật cấu hình hệ thống thành công.");

    /// <summary>FN-ADM-17: Nhập danh sách SV đủ điều kiện từ FAP giả lập &amp; cấp tài khoản FEID (UC-40, BR-AUTH-010).</summary>
    [HttpPost("admin/terms/{termId:int}/eligible-students/import")]
    [Authorize(Policy = RolePolicies.Admin)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<ImportEligibleStudentsResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ImportEligibleStudents(
        int termId, IFormFile? file, [FromForm] string source = "FILE", [FromForm] bool issueFeidAccounts = true, CancellationToken ct = default)
    {
        await using var stream = file?.OpenReadStream();
        var data = await _termService.ImportEligibleStudentsAsync(termId, stream, file?.FileName, source, issueFeidAccounts, ct);
        return OkEnvelope(data, "Nhập danh sách sinh viên và cấp tài khoản FEID hoàn tất.");
    }

    /// <summary>FN-ADM-18: Danh sách sinh viên trong kỳ và trạng thái điều kiện (UC-40, BR-ADM-ELG-001).</summary>
    [HttpGet("admin/terms/{termId:int}/enrollments")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<TermEnrollmentItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListTermEnrollments(
        int termId, [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] int? majorId = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _termService.ListTermEnrollmentsAsync(termId, page, pageSize, status, majorId, keyword, ct), "Lấy danh sách sinh viên trong kỳ OJT thành công.");

    /// <summary>FN-ADM-19: Thống kê tổng quan (tính động) (UC-33, BR-ADM-REP-001).</summary>
    [HttpGet("admin/statistics/overview")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<DashboardStatisticsDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetDashboardStatistics([FromQuery] int? termId = null, CancellationToken ct = default)
        => OkEnvelope(await _reportService.GetDashboardOverviewAsync(termId, ct), "Lấy thống kê tổng quan thành công.");

    /// <summary>FN-ADM-20: Thống kê thiếu hụt kỹ năng + tóm tắt AI (fallback SQL) (UC-34, BR-ADM-REP-002).</summary>
    [HttpGet("admin/statistics/skill-gap")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<SkillGapAnalyticsDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetSkillGapAnalytics(
        [FromQuery] int? termId = null, [FromQuery] int? majorId = null, [FromQuery] bool includeAiSummary = true, CancellationToken ct = default)
        => OkEnvelope(await _reportService.GetSkillGapAnalyticsAsync(termId, majorId, includeAiSummary, ct), "Thống kê thiếu hụt kỹ năng thành công.");

    /// <summary>FN-ADM-21: Danh sách tài liệu tri thức RAG (UC-42).</summary>
    [HttpGet("admin/knowledge-documents")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<KnowledgeDocumentItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListKnowledgeDocuments(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? documentType = null, [FromQuery] bool? isActive = null, [FromQuery] string? applicableTermCode = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _knowledgeService.ListKnowledgeDocumentsAsync(page, pageSize, documentType, isActive, applicableTermCode, keyword, ct), "Lấy danh sách tài liệu tri thức thành công.");

    /// <summary>FN-ADM-22: Tải lên và lập chỉ mục tài liệu tri thức vào Qdrant (UC-42, BR-AI-RAG-001).</summary>
    [HttpPost("admin/knowledge-documents")]
    [Authorize(Policy = RolePolicies.Admin)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<UploadKnowledgeDocumentResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> UploadKnowledgeDocument(
        IFormFile? file,
        [FromForm] string documentTitle,
        [FromForm] string sourceName,
        [FromForm] string documentType,
        [FromForm] string? applicableTermCode,
        [FromForm] DateTime effectiveFromAt,
        [FromForm] DateTime? effectiveToAt,
        [FromForm] string? confidenceLevel,
        [FromForm] bool isMandatory = false,
        CancellationToken ct = default)
    {
        if (file is null)
            throw new BusinessException(400, ErrorCodes.Validation, "Thiếu tệp tài liệu tri thức (file).");

        await using var stream = file.OpenReadStream();
        var data = await _knowledgeService.UploadKnowledgeDocumentAsync(
            stream, file.FileName, file.Length, documentTitle, sourceName, documentType,
            applicableTermCode, effectiveFromAt, effectiveToAt, confidenceLevel, isMandatory, ct);
        return CreatedEnvelope(data, "Tải lên và lập chỉ mục tài liệu tri thức thành công.");
    }

    /// <summary>FN-ADM-23: Vô hiệu hóa tài liệu tri thức (UC-42).</summary>
    [HttpDelete("admin/knowledge-documents/{documentId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<DeactivateKnowledgeDocumentResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> DeactivateKnowledgeDocument(int documentId, CancellationToken ct)
        => OkEnvelope(await _knowledgeService.DeactivateKnowledgeDocumentAsync(documentId, ct), "Đã vô hiệu hóa tài liệu tri thức.");

    /// <summary>Kích hoạt lại tài liệu tri thức đã vô hiệu.</summary>
    [HttpPatch("admin/knowledge-documents/{documentId:int}/reactivate")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<DeactivateKnowledgeDocumentResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ReactivateKnowledgeDocument(int documentId, CancellationToken ct)
        => OkEnvelope(await _knowledgeService.ReactivateKnowledgeDocumentAsync(documentId, ct), "Đã kích hoạt lại tài liệu tri thức.");

    /// <summary>Lấy liên kết xem trước tài liệu tri thức.</summary>
    [HttpGet("admin/knowledge-documents/{documentId:int}/preview")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<KnowledgeDocumentPreviewDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> PreviewKnowledgeDocument(int documentId, CancellationToken ct)
        => OkEnvelope(await _knowledgeService.GetKnowledgeDocumentPreviewAsync(documentId, ct), "Lấy thông tin tài liệu thành công.");

    /// <summary>FN-ADM-24: Danh sách câu hỏi chatbot chuyển tiếp lên QHDN (UC-42, BR-AI-RAG-002).</summary>
    [HttpGet("admin/chat-escalations")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<EscalatedQuestionItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListEscalatedQuestions(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? handlingStatus = null, [FromQuery] string? termCode = null, CancellationToken ct = default)
        => OkEnvelope(await _knowledgeService.ListEscalatedQuestionsAsync(page, pageSize, handlingStatus, termCode, ct), "Lấy danh sách câu hỏi chuyển tiếp thành công.");

    /// <summary>FN-ADM-25: Trả lời câu hỏi chuyển tiếp và tùy chọn lưu thành KnowledgeDocument (UC-42).</summary>
    [HttpPost("admin/chat-escalations/{messageId:long}/answer")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AnswerEscalatedQuestionResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> AnswerEscalatedQuestion(long messageId, [FromBody] AnswerEscalatedQuestionRequest request, CancellationToken ct)
        => CreatedEnvelope(await _knowledgeService.AnswerEscalatedQuestionAsync((int)messageId, request, ct), "Đã gửi câu trả lời cho sinh viên.");

    /// <summary>FN-ADM-26: Xuất kết quả OJT sang FAP giả lập (UC-43, BR-SYS-FAP-001).</summary>
    [HttpPost("admin/terms/{termId:int}/fap-exports")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<ExportOjtResultsResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ExportOjtResultsToFap(int termId, [FromBody] ExportOjtResultsRequest? request, CancellationToken ct)
        => OkEnvelope(await _reportService.ExportOjtResultsToFapAsync(termId, request ?? new ExportOjtResultsRequest(), ct), "Xuất kết quả OJT sang FAP thành công.");

    /// <summary>Xem chi tiết hồ sơ sinh viên & CV cho Admin.</summary>
    [HttpGet("admin/students/{studentProfileId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminStudentDetailDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetAdminStudentDetail(int studentProfileId, CancellationToken ct)
        => OkEnvelope(await _workflowService.GetStudentDetailAsync(studentProfileId, ct), "Lấy hồ sơ sinh viên thành công.");

    /// <summary>Duyệt / Từ chối hồ sơ sinh viên tham gia kỳ OJT kèm thông báo.</summary>
    [HttpPatch("admin/enrollments/{termEnrollmentId:int}/status")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminUpdateEnrollmentStatusResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateEnrollmentStatus(int termEnrollmentId, [FromBody] AdminUpdateEnrollmentStatusRequest request, CancellationToken ct)
        => OkEnvelope(await _workflowService.UpdateEnrollmentStatusAsync(GetCurrentUser(), termEnrollmentId, request, ct), "Đã cập nhật trạng thái hồ sơ sinh viên.");

    /// <summary>AI sàng lọc & gợi ý doanh nghiệp phù hợp cho sinh viên.</summary>
    [HttpPost("admin/ai/student-recommendations")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<AdminAiRecommendationDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetAiStudentRecommendations([FromQuery] int? termId = null, CancellationToken ct = default)
        => OkEnvelope(await _workflowService.GetAiStudentRecommendationsAsync(GetCurrentUser(), termId, ct), "Phân tích gợi ý AI thành công.");

    /// <summary>Admin xác nhận / từ chối kết quả AI sàng lọc.</summary>
    [HttpPatch("admin/ai/student-recommendations/{analysisId:long}/decision")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminAiRecommendationDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> DecideAiRecommendation(long analysisId, [FromBody] AdminAiDecisionRequest request, CancellationToken ct)
        => OkEnvelope(await _workflowService.DecideAiRecommendationAsync(GetCurrentUser(), analysisId, request, ct), "Đã cập nhật quyết định AI.");

    /// <summary>Danh sách nguyện vọng & điều kiện đẩy FPT Software theo kỳ.</summary>
    [HttpGet("admin/terms/{termId:int}/fpt-software-assignments")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<AdminStudentWishSummaryDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListStudentWishSummaries(int termId, CancellationToken ct)
        => OkEnvelope(await _workflowService.ListStudentWishSummariesAsync(termId, ct), "Lấy danh sách nguyện vọng thành công.");

    /// <summary>Đẩy sinh viên trượt 3 nguyện vọng vào FPT Software kèm lịch phỏng vấn.</summary>
    [HttpPost("admin/terms/{termId:int}/fpt-software-assignments")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminAssignFptSoftwareResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> AssignFptSoftwareFallback(int termId, [FromBody] AdminAssignFptSoftwareRequest request, CancellationToken ct)
        => CreatedEnvelope(await _workflowService.AssignFptSoftwareFallbackAsync(GetCurrentUser(), termId, request, ct), "Đã phân bổ sinh viên vào FPT Software.");

    /// <summary>Danh sách lịch phỏng vấn toàn hệ thống cho Admin.</summary>
    [HttpGet("admin/interviews")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<AdminInterviewItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListAdminInterviews(CancellationToken ct)
        => OkEnvelope(await _workflowService.ListAdminInterviewsAsync(ct), "Lấy danh sách lịch phỏng vấn thành công.");

    /// <summary>Kiểm tra trùng lịch học FAP & lịch phỏng vấn của sinh viên.</summary>
    [HttpPost("admin/interviews/fap-conflict-check")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminFapConflictCheckResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> CheckFapConflict([FromBody] AdminFapConflictCheckRequest request, CancellationToken ct)
        => OkEnvelope(await _workflowService.CheckFapConflictAsync(request, ct), "Kiểm tra lịch FAP thành công.");

    /// <summary>Admin tạo lịch phỏng vấn Google Meet & gửi thông báo sinh viên.</summary>
    [HttpPost("admin/interviews")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminInterviewItemDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateAdminInterview([FromBody] AdminCreateInterviewRequest request, CancellationToken ct)
        => CreatedEnvelope(await _workflowService.CreateAdminInterviewAsync(GetCurrentUser(), request, ct), "Đã tạo cuộc họp Google Meet và gửi thông báo.");

    /// <summary>AI thẩm định đề xuất doanh nghiệp theo quy chế OJT và chuyên ngành sinh viên.</summary>
    [HttpPost("admin/proposals/{proposalId:int}/ai-review")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<AdminProposalAiReviewDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ReviewProposalWithAi(int proposalId, CancellationToken ct)
        => OkEnvelope(await _workflowService.ReviewProposalWithAiAsync(proposalId, ct), "AI thẩm định hồ sơ đề xuất thành công.");
}
