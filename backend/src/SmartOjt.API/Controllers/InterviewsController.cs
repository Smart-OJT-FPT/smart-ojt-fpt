using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("INT")]
public sealed class InterviewsController : BaseApiController
{
    private readonly IInterviewService _interviewService;

    public InterviewsController(IInterviewService interviewService) => _interviewService = interviewService;

    /// <summary>FN-INT-01: Đề xuất ca phỏng vấn (UC-20, UC-27, BR-REC-INT-001/002/003).</summary>
    [HttpPost("applications/{applicationId:int}/interviews")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<ProposeInterviewResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> ProposeInterviewSlot(int applicationId, [FromBody] ProposeInterviewSlotRequest request, CancellationToken ct)
        => CreatedEnvelope(await _interviewService.ProposeInterviewAsync(GetCurrentUser(), applicationId, request, ct), "Đề xuất ca phỏng vấn thành công.");

    /// <summary>FN-INT-02: Kiểm tra trùng lịch phỏng vấn 2 chiều (UC-27, BR-05).</summary>
    [HttpPost("interviews/conflict-checks")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<InterviewConflictsResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> CheckInterviewConflicts([FromBody] CheckInterviewConflictsRequest request, CancellationToken ct)
        => OkEnvelope(await _interviewService.CheckConflictsAsync(GetCurrentUser(), request, ct), "Kiểm tra trùng lịch hoàn tất.");

    /// <summary>FN-INT-03: Sinh viên xác nhận ca phỏng vấn (UC-08, BR-STU-INT-002).</summary>
    [HttpPost("interviews/{interviewId:int}/confirm")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<ConfirmInterviewResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ConfirmInterview(int interviewId, CancellationToken ct)
        => OkEnvelope(await _interviewService.ConfirmInterviewAsync(GetCurrentUser(), interviewId, ct), "Xác nhận ca phỏng vấn thành công.");

    /// <summary>FN-INT-04: Sinh viên xin đổi ca phỏng vấn (UC-08, BR-STU-INT-001).</summary>
    [HttpPost("interviews/{interviewId:int}/reschedule-requests")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<RescheduleInterviewResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> RequestInterviewReschedule(int interviewId, [FromBody] RequestInterviewRescheduleRequest request, CancellationToken ct)
        => OkEnvelope(await _interviewService.RequestRescheduleAsync(GetCurrentUser(), interviewId, request, ct), "Gửi yêu cầu đổi ca phỏng vấn thành công.");

    /// <summary>FN-INT-05: Hủy ca phỏng vấn (UC-20, BR-REC-INT-003).</summary>
    [HttpPost("interviews/{interviewId:int}/cancel")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<CancelInterviewResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> CancelInterview(int interviewId, [FromBody] CancelInterviewRequest? request, CancellationToken ct)
        => OkEnvelope(await _interviewService.CancelInterviewAsync(GetCurrentUser(), interviewId, request, ct), "Hủy ca phỏng vấn thành công.");

    /// <summary>FN-INT-06: Ghi nhận kết quả phỏng vấn (UC-21, BR-REC-INT-004).</summary>
    [HttpPost("interviews/{interviewId:int}/result")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<RecordInterviewResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> RecordInterviewResult(int interviewId, [FromBody] RecordInterviewResultRequest request, CancellationToken ct)
        => OkEnvelope(await _interviewService.RecordInterviewResultAsync(GetCurrentUser(), interviewId, request, ct), "Ghi nhận kết quả phỏng vấn thành công.");

    /// <summary>FN-INT-07: Xem lịch phỏng vấn theo vai trò (UC-08, UC-20).</summary>
    [HttpGet("interviews")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<InterviewListItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListInterviews(
        [FromQuery] string? status = null, [FromQuery] DateTime? from = null, [FromQuery] DateTime? to = null, CancellationToken ct = default)
        => OkEnvelope(await _interviewService.ListInterviewsAsync(GetCurrentUser(), status, from, to, ct), "Lấy lịch phỏng vấn thành công.");
}
