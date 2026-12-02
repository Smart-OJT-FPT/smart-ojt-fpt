using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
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

    public AdminController(
        IOrganizationService orgService,
        IPostingService postingService,
        IAuthService authService,
        ITermService termService,
        IReportService reportService,
        IKnowledgeService knowledgeService)
    {
        _orgService = orgService;
        _postingService = postingService;
        _authService = authService;
        _termService = termService;
        _reportService = reportService;
        _knowledgeService = knowledgeService;
    }

    /// <summary>FN-ADM-01: Danh sách đơn vị theo trạng thái duyệt (UC-30, AD-01, BR-07).</summary>
    [HttpGet("admin/organizations")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListOrganizations([FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-01", "List organizations");

    /// <summary>FN-ADM-02: Duyệt, từ chối hoặc đình chỉ đơn vị (UC-30, AD-01, BR-07).</summary>
    [HttpPatch("admin/organizations/{organizationId:int}/status")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateOrganizationStatus([FromRoute] int organizationId, [FromBody] UpdateOrganizationStatusRequest request)
        => NotImplementedShell("FN-ADM-02", "Approve, reject or suspend organization");

    /// <summary>FN-ADM-03: Danh sách tin tuyển dụng chờ duyệt (UC-30, AD-01, BR-07).</summary>
    [HttpGet("admin/job-postings")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListPostingsPendingApproval([FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-03", "List postings pending approval");

    /// <summary>FN-ADM-04: Duyệt hoặc từ chối tin tuyển dụng (UC-30, AD-01, BR-07).</summary>
    [HttpPatch("admin/job-postings/{postingId:int}/status")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ApproveOrRejectPosting([FromRoute] int postingId, [FromBody] UpdatePostingApprovalRequest request)
        => NotImplementedShell("FN-ADM-04", "Approve or reject posting");

    /// <summary>FN-ADM-05: Danh sách người dùng hệ thống (UC-31, AD-02).</summary>
    [HttpGet("admin/users")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListUsers([FromQuery] string? role, [FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-05", "List users");

    /// <summary>FN-ADM-06: Khóa, mở khóa hoặc phân quyền tài khoản (UC-31, AD-02).</summary>
    [HttpPatch("admin/users/{accountId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateUser([FromRoute] int accountId, [FromBody] UpdateUserAccountRequest request)
        => NotImplementedShell("FN-ADM-06", "Lock, unlock or change role of user");

    /// <summary>FN-ADM-07: Đặt lại mật khẩu FEID và gửi qua Gmail SMTP (UC-31, UC-40, AD-02, BR-AUTH-014).</summary>
    [HttpPost("admin/users/{accountId:int}/reset-feid-password")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ResetFeidPassword([FromRoute] int accountId)
        => NotImplementedShell("FN-ADM-07", "Reset FEID password");

    /// <summary>FN-ADM-08: Danh sách danh mục dùng chung majors | skills (UC-32, AD-03, BR-09).</summary>
    [HttpGet("catalogs/{catalogType}")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ListCatalogItems([FromRoute] string catalogType)
        => NotImplementedShell("FN-ADM-08", "List catalog items");

    /// <summary>FN-ADM-09: Tạo mục danh mục mới (UC-32, AD-03, BR-09).</summary>
    [HttpPost("admin/catalogs/{catalogType}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult CreateCatalogItem([FromRoute] string catalogType, [FromBody] UpsertCatalogItemRequest request)
        => NotImplementedShell("FN-ADM-09", "Create catalog item");

    /// <summary>FN-ADM-10: Cập nhật mục danh mục (UC-32, AD-03, BR-09).</summary>
    [HttpPut("admin/catalogs/{catalogType}/{itemId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateCatalogItem([FromRoute] string catalogType, [FromRoute] int itemId, [FromBody] UpsertCatalogItemRequest request)
        => NotImplementedShell("FN-ADM-10", "Update catalog item");

    /// <summary>FN-ADM-11: Danh sách kỳ OJT kèm mốc thời gian (UC-32, AD-03, BR-09).</summary>
    [HttpGet("admin/terms")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ListOjtTerms()
        => NotImplementedShell("FN-ADM-11", "List OJT terms");

    /// <summary>FN-ADM-12: Tạo kỳ OJT mới (UC-32, AD-03, BR-09).</summary>
    [HttpPost("admin/terms")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult CreateOjtTerm([FromBody] CreateOjtTermRequest request)
        => NotImplementedShell("FN-ADM-12", "Create OJT term");

    /// <summary>FN-ADM-13: Cập nhật kỳ OJT và đặt kỳ hiện tại (UC-32, AD-03, BR-09).</summary>
    [HttpPut("admin/terms/{termId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateOjtTerm([FromRoute] int termId, [FromBody] UpdateOjtTermRequest request)
        => NotImplementedShell("FN-ADM-13", "Update OJT term");

    /// <summary>FN-ADM-14: Cập nhật tham số theo kỳ TermSetting (UC-32, AD-03, BR-09).</summary>
    [HttpPut("admin/terms/{termId:int}/settings")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateTermSettings([FromRoute] int termId, [FromBody] UpdateTermSettingsRequest request)
        => NotImplementedShell("FN-ADM-14", "Update term settings");

    /// <summary>FN-ADM-15: Xem tham số toàn cục SystemConfig (UC-32, AD-03, BR-09).</summary>
    [HttpGet("admin/system-config")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetSystemConfig()
        => NotImplementedShell("FN-ADM-15", "Get system config");

    /// <summary>FN-ADM-16: Cập nhật tham số toàn cục SystemConfig (UC-32, AD-03, BR-09).</summary>
    [HttpPut("admin/system-config/{configCode}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateSystemConfig([FromRoute] string configCode, [FromBody] UpdateSystemConfigRequest request)
        => NotImplementedShell("FN-ADM-16", "Update system config");

    /// <summary>FN-ADM-17: Nhập danh sách SV đủ điều kiện từ FAP giả lập và cấp tài khoản FEID (UC-40, AD-03, BR-10).</summary>
    [HttpPost("admin/terms/{termId:int}/eligible-students/import")]
    [Authorize(Policy = RolePolicies.Admin)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ImportEligibleStudents([FromRoute] int termId, IFormFile file)
        => NotImplementedShell("FN-ADM-17", "Import eligible students and issue FEID accounts");

    /// <summary>FN-ADM-18: Danh sách SV trong kỳ và trạng thái điều kiện (UC-40, AD-03, AD-04, BR-10).</summary>
    [HttpGet("admin/terms/{termId:int}/enrollments")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListTermEnrollments([FromRoute] int termId, [FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-18", "List term enrollments");

    /// <summary>FN-ADM-19: Thống kê tổng quan Dashboard Admin (UC-33, AD-04, BR-01).</summary>
    [HttpGet("admin/statistics/overview")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetDashboardStatistics([FromQuery] int? termId)
        => NotImplementedShell("FN-ADM-19", "Get dashboard statistics");

    /// <summary>FN-ADM-20: Thống kê thiếu hụt kỹ năng (UC-34, AD-05, BR-08 -> POST /internal/skill-gap).</summary>
    [HttpGet("admin/statistics/skill-gap")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetSkillGapAnalytics([FromQuery] int? termId)
        => NotImplementedShell("FN-ADM-20", "Get skill-gap analytics");

    /// <summary>FN-ADM-21: Danh sách tài liệu tri thức RAG (UC-42, SV-AI3, BR-09).</summary>
    [HttpGet("admin/knowledge-documents")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListKnowledgeDocuments([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-21", "List knowledge documents");

    /// <summary>FN-ADM-22: Tải lên và lập chỉ mục tài liệu tri thức RAG (UC-42, SV-AI3 -> POST /internal/knowledge/ingest).</summary>
    [HttpPost("admin/knowledge-documents")]
    [Authorize(Policy = RolePolicies.Admin)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult UploadKnowledgeDocument(IFormFile file, [FromForm] string documentTitle, [FromForm] string documentType)
        => NotImplementedShell("FN-ADM-22", "Upload knowledge document");

    /// <summary>FN-ADM-23: Vô hiệu hóa tài liệu tri thức RAG (UC-42, SV-AI3 -> POST /internal/knowledge/remove).</summary>
    [HttpDelete("admin/knowledge-documents/{documentId:int}")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult DeactivateKnowledgeDocument([FromRoute] int documentId)
        => NotImplementedShell("FN-ADM-23", "Deactivate knowledge document");

    /// <summary>FN-ADM-24: Danh sách câu hỏi Chatbot chuyển tiếp cho QHDN (UC-42, SV-AI3).</summary>
    [HttpGet("admin/chat-escalations")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListEscalatedQuestions([FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-ADM-24", "List escalated chatbot questions");

    /// <summary>FN-ADM-25: Trả lời câu hỏi Chatbot được chuyển tiếp (UC-42, SV-AI3).</summary>
    [HttpPost("admin/chat-escalations/{messageId:long}/answer")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult AnswerEscalatedQuestion([FromRoute] long messageId, [FromBody] AnswerEscalationRequest request)
        => NotImplementedShell("FN-ADM-25", "Answer escalated question");

    /// <summary>FN-ADM-26: Xuất file kết quả OJT sang FAP giả lập (UC-43, AD-04, BR-01).</summary>
    [HttpPost("admin/terms/{termId:int}/fap-exports")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ExportOjtResultsToFap([FromRoute] int termId)
        => NotImplementedShell("FN-ADM-26", "Export OJT results to FAP");
}
