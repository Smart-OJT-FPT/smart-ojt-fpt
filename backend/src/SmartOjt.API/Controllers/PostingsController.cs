using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("POST")]
public sealed class PostingsController : BaseApiController
{
    private readonly IPostingService _postingService;

    public PostingsController(IPostingService postingService) => _postingService = postingService;

    /// <summary>FN-POST-01: Tìm kiếm và lọc tin tuyển dụng PUBLISHED (UC-04, BR-STU-SRC-001/002).</summary>
    [HttpGet("job-postings")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<PostingSearchItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> SearchJobPostings(
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20,
        [FromQuery] string? keyword = null,
        [FromQuery] int? majorId = null,
        [FromQuery] int? skillId = null,
        [FromQuery] string? workMode = null,
        [FromQuery] bool? hasAllowance = null,
        [FromQuery] bool? onlyRemainingQuota = null,
        [FromQuery] int? organizationId = null,
        CancellationToken ct = default)
        => OkEnvelope(await _postingService.SearchPostingsAsync(page, pageSize, keyword, majorId, skillId, workMode, hasAllowance, onlyRemainingQuota, organizationId, ct), "Tìm kiếm tin tuyển dụng thành công.");

    /// <summary>FN-POST-02: Xem chi tiết tin tuyển dụng kèm remainingQuota (UC-05, BR-STU-SRC-002).</summary>
    [HttpGet("job-postings/{postingId:int}")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<PostingDetailDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetJobPostingDetail(int postingId, CancellationToken ct)
        => OkEnvelope(await _postingService.GetPostingDetailAsync(GetCurrentUser(), postingId, ct), "Lấy chi tiết tin tuyển dụng thành công.");

    /// <summary>FN-POST-03: Tạo tin tuyển dụng ở trạng thái DRAFT (UC-17, BR-REC-POS-001/003).</summary>
    [HttpPost("job-postings")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PostingStatusResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateJobPostingDraft([FromBody] CreateJobPostingDraftRequest request, CancellationToken ct)
        => CreatedEnvelope(await _postingService.CreateDraftAsync(GetCurrentUser(), request, ct), "Tạo bản nháp tin tuyển dụng thành công.");

    /// <summary>FN-POST-04: Sửa tin tuyển dụng (UC-17, BR-REC-POS-002/003, BR-ADM-POS-001).</summary>
    [HttpPut("job-postings/{postingId:int}")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PostingUpdatedResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateJobPosting(int postingId, [FromBody] UpdateJobPostingRequest request, CancellationToken ct)
        => OkEnvelope(await _postingService.UpdatePostingAsync(GetCurrentUser(), postingId, request, ct), "Cập nhật tin tuyển dụng thành công.");

    /// <summary>FN-POST-05: Gửi duyệt / công bố tin tuyển dụng (UC-17, BR-ADM-POS-001).</summary>
    [HttpPost("job-postings/{postingId:int}/publish")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PostingStatusResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> SubmitOrPublishJobPosting(int postingId, CancellationToken ct)
        => OkEnvelope(await _postingService.SubmitOrPublishPostingAsync(GetCurrentUser(), postingId, ct), "Đã gửi duyệt / công bố tin tuyển dụng.");

    /// <summary>FN-POST-06: Đóng tin tuyển dụng (UC-17, BR-REC-POS-004).</summary>
    [HttpPost("job-postings/{postingId:int}/close")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PostingClosedResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> CloseJobPosting(int postingId, CancellationToken ct)
        => OkEnvelope(await _postingService.ClosePostingAsync(GetCurrentUser(), postingId, ct), "Đóng tin tuyển dụng thành công.");

    /// <summary>FN-POST-07: Danh sách tin của đơn vị tôi (UC-17).</summary>
    [HttpGet("organizations/me/job-postings")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<OrgPostingItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyOrganizationPostings(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, CancellationToken ct = default)
        => OkEnvelope(await _postingService.ListMyOrganizationPostingsAsync(GetCurrentUser(), page, pageSize, status, ct), "Lấy danh sách tin của đơn vị thành công.");
}
