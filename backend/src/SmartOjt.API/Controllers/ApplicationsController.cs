using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("APP")]
public sealed class ApplicationsController : BaseApiController
{
    private readonly IApplicationService _applicationService;

    public ApplicationsController(IApplicationService applicationService) => _applicationService = applicationService;

    /// <summary>FN-APP-01: Nộp đơn ứng tuyển (UC-06, UC-12, BR-01..03, BR-10).</summary>
    [HttpPost("job-postings/{postingId:int}/applications")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<SubmitApplicationResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> SubmitApplication(int postingId, [FromBody] SubmitApplicationRequest request, CancellationToken ct)
        => CreatedEnvelope(await _applicationService.SubmitApplicationAsync(GetCurrentUser(), postingId, request, ct), "Nộp đơn ứng tuyển thành công.");

    /// <summary>FN-APP-02: Danh sách đơn ứng tuyển của tôi (UC-07).</summary>
    [HttpGet("students/me/applications")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<StudentApplicationItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyApplications(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] int? termId = null, CancellationToken ct = default)
        => OkEnvelope(await _applicationService.ListMyApplicationsAsync(GetCurrentUser(), page, pageSize, status, termId, ct), "Lấy danh sách đơn ứng tuyển thành công.");

    /// <summary>FN-APP-03: Xem dòng thời gian trạng thái đơn (UC-07, BR-STU-APP-004).</summary>
    [HttpGet("applications/{applicationId:int}/timeline")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<ApplicationTimelineDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetApplicationTimeline(int applicationId, CancellationToken ct)
        => OkEnvelope(await _applicationService.GetApplicationTimelineAsync(GetCurrentUser(), applicationId, ct), "Lấy dòng thời gian đơn thành công.");

    /// <summary>FN-APP-04: Rút đơn ứng tuyển (UC-07, BR-STU-APP-005).</summary>
    [HttpPost("applications/{applicationId:int}/withdraw")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<WithdrawApplicationResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> WithdrawApplication(int applicationId, [FromBody] WithdrawApplicationRequest? request, CancellationToken ct)
        => OkEnvelope(await _applicationService.WithdrawApplicationAsync(GetCurrentUser(), applicationId, request, ct), "Đã rút đơn ứng tuyển.");

    /// <summary>FN-APP-05: Danh sách ứng viên đã nộp vào tin tuyển dụng (UC-18, BR-AI-HUM-001).</summary>
    [HttpGet("job-postings/{postingId:int}/applications")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<PostingApplicantItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListPostingApplications(
        int postingId, [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] string? sort = null, CancellationToken ct = default)
        => OkEnvelope(await _applicationService.ListPostingApplicationsAsync(GetCurrentUser(), postingId, page, pageSize, status, ct, sort), "Lấy danh sách ứng viên thành công.");

    /// <summary>FN-APP-06: Xem chi tiết đơn / hồ sơ ứng viên (UC-18, BR-REC-SCR-001).</summary>
    [HttpGet("applications/{applicationId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<ApplicationDetailDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetApplicationDetail(int applicationId, CancellationToken ct)
        => OkEnvelope(await _applicationService.GetApplicationDetailAsync(GetCurrentUser(), applicationId, ct), "Lấy chi tiết đơn ứng tuyển thành công.");

    /// <summary>FN-APP-07: Shortlist hoặc từ chối đơn (UC-19, BR-REC-SCR-001, BR-AI-HUM-001).</summary>
    [HttpPatch("applications/{applicationId:int}/status")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<ApplicationStatusChangedDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ShortlistOrRejectApplication(int applicationId, [FromBody] ShortlistOrRejectApplicationRequest request, CancellationToken ct)
        => OkEnvelope(await _applicationService.ShortlistOrRejectApplicationAsync(GetCurrentUser(), applicationId, request, ct), "Cập nhật trạng thái đơn thành công.");
}
