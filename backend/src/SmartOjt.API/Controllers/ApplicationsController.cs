using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("APP")]
public sealed class ApplicationsController : BaseApiController
{
    private readonly IApplicationService _applicationService;

    public ApplicationsController(IApplicationService applicationService) => _applicationService = applicationService;

    /// <summary>FN-APP-01: Nộp đơn ứng tuyển vào vị trí (UC-06, UC-12, SV-05, BR-01/02/03/10).</summary>
    [HttpPost("job-postings/{postingId:int}/applications")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult SubmitApplication([FromRoute] int postingId, [FromBody] SubmitApplicationRequest request)
        => NotImplementedShell("FN-APP-01", "Submit application");

    /// <summary>FN-APP-02: Danh sách đơn ứng tuyển của sinh viên (UC-07, SV-06).</summary>
    [HttpGet("students/me/applications")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListMyApplications([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-APP-02", "List my applications");

    /// <summary>FN-APP-03: Xem dòng thời gian trạng thái đơn (UC-07, SV-06, BR-06).</summary>
    [HttpGet("applications/{applicationId:int}/timeline")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetApplicationTimeline([FromRoute] int applicationId)
        => NotImplementedShell("FN-APP-03", "Get application timeline");

    /// <summary>FN-APP-04: Sinh viên rút đơn ứng tuyển (UC-07, SV-06).</summary>
    [HttpPost("applications/{applicationId:int}/withdraw")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult WithdrawApplication([FromRoute] int applicationId)
        => NotImplementedShell("FN-APP-04", "Withdraw application");

    /// <summary>FN-APP-05: Danh sách ứng viên của một tin tuyển dụng (UC-18, DN-04, BR-06).</summary>
    [HttpGet("job-postings/{postingId:int}/applications")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListApplicantsOfPosting([FromRoute] int postingId, [FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-APP-05", "List applicants of a posting");

    /// <summary>FN-APP-06: Xem chi tiết đơn và hồ sơ ứng viên (UC-18, DN-04, BR-06, BR-08).</summary>
    [HttpGet("applications/{applicationId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetApplicationDetail([FromRoute] int applicationId)
        => NotImplementedShell("FN-APP-06", "Get application detail");

    /// <summary>FN-APP-07: Shortlist hoặc từ chối đơn (UC-19, DN-05, BR-06, BR-08).</summary>
    [HttpPatch("applications/{applicationId:int}/status")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ShortlistOrRejectApplication([FromRoute] int applicationId, [FromBody] UpdateApplicationStatusRequest request)
        => NotImplementedShell("FN-APP-07", "Shortlist or reject application");
}
