using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("AI")]
public sealed class AiController : BaseApiController
{
    private readonly IAiService _aiService;

    public AiController(IAiService aiService) => _aiService = aiService;

    /// <summary>FN-AI-01: Pre-Apply CV Coach — soát CV so với JD (UC-13, BR-08, BR-AI-EVD-001).</summary>
    [HttpPost("ai/cv-coach")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<CvCoachResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> AnalyzeCvCoach([FromBody] CvCoachRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.AnalyzeCvCoachAsync(GetCurrentUser(), request, ct), "Soát CV thành công.");

    /// <summary>FN-AI-02: Evidence-Grounded Matching — chấm độ khớp có dẫn chứng (UC-25, BR-AI-EVD-001).</summary>
    [HttpPost("ai/matching")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<EvidenceMatchingResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> RunEvidenceMatching([FromBody] EvidenceMatchingRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.MatchApplicationAsync(GetCurrentUser(), request, ct), "Matching thành công.");

    /// <summary>FN-AI-03: Gợi ý tối đa NL_RESCHEDULE_TOP_K ca đổi lịch từ ngôn ngữ tự nhiên (UC-14, BR-AI-NLR-001).</summary>
    [HttpPost("ai/reschedule-suggestions")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<NlRescheduleResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> SuggestInterviewReschedule([FromBody] NlRescheduleRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.SuggestRescheduleSlotsAsync(GetCurrentUser(), request, ct), "Đã gợi ý ca phỏng vấn thay thế.");

    /// <summary>FN-AI-04: Tạo phiên chat OJT RAG (UC-11).</summary>
    [HttpPost("chat/sessions")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<ChatSessionDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateChatSession(CancellationToken ct)
        => CreatedEnvelope(await _aiService.CreateChatSessionAsync(GetCurrentUser(), ct), "Đã tạo phiên chat.");

    /// <summary>FN-AI-05: Hỏi chatbot OJT RAG kèm trích nguồn hoặc chuyển tiếp QHDN (UC-11, BR-AI-RAG-001/002).</summary>
    [HttpPost("chat/sessions/{sessionId:long}/messages")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<AskChatbotResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> AskOjtChatbot(long sessionId, [FromBody] AskChatbotRequest request, CancellationToken ct)
        => CreatedEnvelope(await _aiService.AskChatbotAsync(GetCurrentUser(), (int)sessionId, request, ct), "Chatbot đã trả lời.");

    /// <summary>FN-AI-06: Xem lịch sử phiên chat (UC-11).</summary>
    [HttpGet("chat/sessions/{sessionId:long}/messages")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<ChatHistoryItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetChatHistory(
        long sessionId, [FromQuery] int page = 1, [FromQuery] int pageSize = 50, CancellationToken ct = default)
        => OkEnvelope(await _aiService.GetChatHistoryAsync(GetCurrentUser(), (int)sessionId, page, pageSize, ct), "Lấy lịch sử chat thành công.");

    /// <summary>FN-AI-07: Đánh giá câu trả lời chatbot (HELPFUL / NOT_CORRECT) (UC-11).</summary>
    [HttpPut("chat/messages/{messageId:long}/feedback")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<RateChatbotResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> RateChatbotAnswer(long messageId, [FromBody] RateChatbotAnswerRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.RateChatbotAnswerAsync(GetCurrentUser(), messageId, request, ct), "Đã ghi nhận đánh giá.");

    /// <summary>Xem nội dung chi tiết tài liệu nguồn trích dẫn từ Chatbot RAG.</summary>
    [HttpGet("chat/knowledge-documents/{documentId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrAdmin)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetKnowledgeDocument([FromRoute] int documentId, CancellationToken ct = default)
        => OkEnvelope(await _aiService.GetKnowledgeDocumentAsync(documentId, ct), "Lấy tài liệu thành công.");

    /// <summary>Tải hoặc xem trực tiếp tệp gốc (PDF, Excel, Ảnh) của tài liệu nguồn.</summary>
    [HttpGet("chat/knowledge-documents/{documentId:int}/file")]
    [Authorize(Policy = RolePolicies.StudentOrAdmin)]
    public async Task<IActionResult> GetKnowledgeDocumentFile([FromRoute] int documentId, [FromQuery] string? q = null, CancellationToken ct = default)
    {
        var (bytes, fullPath, contentType, fileName, page, count) = await _aiService.GetKnowledgeDocumentHighlightedFileAsync(documentId, q, ct);
        if (bytes is not null)
        {
            Response.Headers["Access-Control-Expose-Headers"] = "X-Highlight-Page, X-Highlight-Count";
            if (!string.IsNullOrEmpty(page)) Response.Headers["X-Highlight-Page"] = page;
            if (!string.IsNullOrEmpty(count)) Response.Headers["X-Highlight-Count"] = count;
            return File(bytes, contentType, fileName, enableRangeProcessing: true);
        }
        return PhysicalFile(fullPath, contentType, fileName, enableRangeProcessing: true);
    }

    /// <summary>FN-AI-08: Sinh câu hỏi phỏng vấn xoáy điểm mờ trong CV (UC-28, BR-AI-INT-001).</summary>
    [HttpPost("ai/interview-questions")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<InterviewQuestionsResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GenerateInterviewQuestions([FromBody] InterviewQuestionsRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.GenerateInterviewQuestionsAsync(GetCurrentUser(), request, ct), "Đã sinh câu hỏi phỏng vấn.");

    /// <summary>FN-AI-09: Soạn nháp rubric chấm điểm &amp; email phản hồi (UC-29, BR-AI-HUM-001).</summary>
    [HttpPost("ai/rubric-email-drafts")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<RubricEmailDraftResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> DraftRubricAndEmail([FromBody] RubricEmailDraftRequest request, CancellationToken ct)
        => CreatedEnvelope(await _aiService.DraftRubricAndEmailAsync(GetCurrentUser(), request, ct), "Đã soạn nháp rubric và email.");

    /// <summary>FN-AI-10: Đánh giá JD so với mặt bằng ứng viên (UC-24, BR-AI-INT-001).</summary>
    [HttpPost("ai/jd-reviews")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<JdReviewResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ReviewJobDescription([FromBody] JdReviewRequest request, CancellationToken ct)
        => OkEnvelope(await _aiService.ReviewJobDescriptionAsync(GetCurrentUser(), request, ct), "Đã đánh giá JD.");
}
