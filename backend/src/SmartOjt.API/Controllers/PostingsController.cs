using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("POST")]
public sealed class PostingsController : BaseApiController
{
    private readonly IPostingService _postingService;

    public PostingsController(IPostingService postingService) => _postingService = postingService;

    /// <summary>FN-POST-01: Tìm kiếm và lọc tin tuyển dụng có phân trang (UC-04, SV-03, BR-03).</summary>
    [HttpGet("job-postings")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult SearchJobPostings(
        [FromQuery] string? keyword,
        [FromQuery] int? majorId,
        [FromQuery] int? skillId,
        [FromQuery] string? workMode,
        [FromQuery] bool? hasAllowance,
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-POST-01", "Search job postings");

    /// <summary>FN-POST-02: Chi tiết tin tuyển dụng kèm remainingQuota tính động (UC-05, SV-04, BR-03, BR-06).</summary>
    [HttpGet("job-postings/{postingId:int}")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetJobPostingDetail([FromRoute] int postingId)
        => NotImplementedShell("FN-POST-02", "Get job posting detail");

    /// <summary>FN-POST-03: Tạo tin tuyển dụng nháp (UC-17, DN-02, BR-07).</summary>
    [HttpPost("job-postings")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult CreateJobPostingDraft([FromBody] CreateOrUpdatePostingRequest request)
        => NotImplementedShell("FN-POST-03", "Create job posting draft");

    /// <summary>FN-POST-04: Cập nhật tin tuyển dụng (UC-17, DN-02, BR-07).</summary>
    [HttpPut("job-postings/{postingId:int}")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateJobPosting([FromRoute] int postingId, [FromBody] CreateOrUpdatePostingRequest request)
        => NotImplementedShell("FN-POST-04", "Update job posting");

    /// <summary>FN-POST-05: Gửi duyệt hoặc công bố tin tuyển dụng (UC-17, DN-02, BR-07, D10).</summary>
    [HttpPost("job-postings/{postingId:int}/publish")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult SubmitOrPublishJobPosting([FromRoute] int postingId)
        => NotImplementedShell("FN-POST-05", "Submit or publish job posting");

    /// <summary>FN-POST-06: Đóng tin tuyển dụng thủ công (UC-17, DN-02, BR-03).</summary>
    [HttpPost("job-postings/{postingId:int}/close")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult CloseJobPosting([FromRoute] int postingId)
        => NotImplementedShell("FN-POST-06", "Close job posting");

    /// <summary>FN-POST-07: Danh sách tin tuyển dụng của đơn vị tôi (UC-17, DN-02, BR-06).</summary>
    [HttpGet("organizations/me/job-postings")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListMyOrganizationPostings([FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-POST-07", "List my organization's postings");
}
