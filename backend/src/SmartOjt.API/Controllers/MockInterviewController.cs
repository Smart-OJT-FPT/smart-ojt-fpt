using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("Mock Interview AI")]
[Authorize(Policy = RolePolicies.Student)]
public sealed class MockInterviewController : BaseApiController
{
    private readonly IMockInterviewService _service;

    public MockInterviewController(IMockInterviewService service) => _service = service;

    /// <summary>Danh sách các phiên luyện phỏng vấn giọng nói với AI của sinh viên.</summary>
    [HttpGet("student/mock-interviews/sessions")]
    [ProducesResponseType(typeof(ApiResponse<List<MockInterviewSessionSummaryDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetMySessions(CancellationToken ct)
        => OkEnvelope(await _service.GetMySessionsAsync(GetCurrentUser(), ct), "Lấy danh sách phiên luyện phỏng vấn thành công.");

    /// <summary>Chi tiết phiên luyện phỏng vấn (transcript, acoustic metrics, báo cáo đánh giá).</summary>
    [HttpGet("student/mock-interviews/sessions/{sessionId:long}")]
    [ProducesResponseType(typeof(ApiResponse<MockInterviewSessionDetailDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetSessionDetail(long sessionId, CancellationToken ct)
        => OkEnvelope(await _service.GetSessionDetailAsync(GetCurrentUser(), sessionId, ct), "Lấy chi tiết phiên luyện phỏng vấn thành công.");

    /// <summary>Khởi tạo phiên luyện phỏng vấn giọng nói 2 chiều dựa trên CV và JD.</summary>
    [HttpPost("student/mock-interviews/sessions")]
    [ProducesResponseType(typeof(ApiResponse<StartMockInterviewResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> StartSession([FromBody] StartMockInterviewRequest request, CancellationToken ct)
        => CreatedEnvelope(await _service.StartSessionAsync(GetCurrentUser(), request, ct), "Đã khởi tạo phiên luyện phỏng vấn AI.");

    /// <summary>Gửi audio câu trả lời của sinh viên để STT + chấm độ trôi chảy + sinh câu hỏi tiếp theo (TTS).</summary>
    [HttpPost("student/mock-interviews/sessions/{sessionId:long}/turns")]
    [RequestSizeLimit(10 * 1024 * 1024)]
    [ProducesResponseType(typeof(ApiResponse<MockInterviewTurnResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> SubmitTurn(long sessionId, IFormFile audio, CancellationToken ct)
    {
        if (audio is null || audio.Length == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "Vui lòng gửi tệp âm thanh câu trả lời.");

        await using var ms = new MemoryStream();
        await audio.CopyToAsync(ms, ct);
        var result = await _service.SubmitTurnAsync(
            GetCurrentUser(),
            sessionId,
            ms.ToArray(),
            audio.FileName,
            audio.ContentType ?? "audio/webm",
            ct);
        return OkEnvelope(result, "Đã xử lý lượt phỏng vấn.");
    }

    /// <summary>Kết thúc phiên phỏng vấn và kích hoạt Evaluator Agent chấm điểm độc lập.</summary>
    [HttpPost("student/mock-interviews/sessions/{sessionId:long}/complete")]
    [ProducesResponseType(typeof(ApiResponse<MockEvaluationReportDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> CompleteSession(long sessionId, CancellationToken ct)
        => OkEnvelope(await _service.CompleteSessionAsync(GetCurrentUser(), sessionId, ct), "Đã hoàn tất đánh giá phiên phỏng vấn.");
}
