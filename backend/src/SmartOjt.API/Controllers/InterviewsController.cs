using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("INT")]
public sealed class InterviewsController : BaseApiController
{
    private readonly IInterviewService _interviewService;

    public InterviewsController(IInterviewService interviewService) => _interviewService = interviewService;

    /// <summary>FN-INT-01: Đề xuất ca phỏng vấn kèm kiểm tra trùng hai chiều (UC-20, UC-27, DN-06, BR-05).</summary>
    [HttpPost("applications/{applicationId:int}/interviews")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult ProposeInterviewSlot([FromRoute] int applicationId, [FromBody] ProposeInterviewRequest request)
        => NotImplementedShell("FN-INT-01", "Propose interview slot");

    /// <summary>FN-INT-02: Kiểm tra trùng lịch hai chiều (ứng viên &amp; hội đồng) (UC-27, DN-06, BR-05).</summary>
    [HttpPost("interviews/conflict-checks")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult CheckInterviewConflicts([FromBody] CheckInterviewConflictsRequest request)
        => NotImplementedShell("FN-INT-02", "Check interview conflicts");

    /// <summary>FN-INT-03: Sinh viên xác nhận ca phỏng vấn (UC-08, SV-07, SV-08, BR-05).</summary>
    [HttpPost("interviews/{interviewId:int}/confirm")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ConfirmInterview([FromRoute] int interviewId)
        => NotImplementedShell("FN-INT-03", "Confirm interview");

    /// <summary>FN-INT-04: Sinh viên yêu cầu đổi ca phỏng vấn (UC-08, SV-08, BR-05).</summary>
    [HttpPost("interviews/{interviewId:int}/reschedule-requests")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult RequestReschedule([FromRoute] int interviewId, [FromBody] RescheduleRequest request)
        => NotImplementedShell("FN-INT-04", "Request interview reschedule");

    /// <summary>FN-INT-05: Recruiter hủy ca phỏng vấn (UC-20, DN-06).</summary>
    [HttpPost("interviews/{interviewId:int}/cancel")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult CancelInterview([FromRoute] int interviewId)
        => NotImplementedShell("FN-INT-05", "Cancel interview");

    /// <summary>FN-INT-06: Ghi kết quả phỏng vấn PASSED / FAILED (UC-21, DN-07, BR-08).</summary>
    [HttpPost("interviews/{interviewId:int}/result")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult RecordInterviewResult([FromRoute] int interviewId, [FromBody] RecordInterviewResultRequest request)
        => NotImplementedShell("FN-INT-06", "Record interview result");

    /// <summary>FN-INT-07: Danh sách lịch phỏng vấn theo vai trò (UC-08, UC-20, SV-07, DN-06, BR-06).</summary>
    [HttpGet("interviews")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListInterviews([FromQuery] string? status, [FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-INT-07", "List interviews");
}
