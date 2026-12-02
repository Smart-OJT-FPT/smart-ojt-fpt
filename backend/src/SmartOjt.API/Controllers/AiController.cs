using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("AI")]
public sealed class AiController : BaseApiController
{
    private readonly IAiService _aiService;

    public AiController(IAiService aiService) => _aiService = aiService;

    /// <summary>FN-AI-01: Pre-Apply CV Coach (UC-13, SV-AI1, BR-08 -> POST /internal/cv-coach).</summary>
    [HttpPost("ai/cv-coach")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult CvCoachAnalysis([FromBody] CvCoachRequest request)
        => NotImplementedShell("FN-AI-01", "CV Coach analysis");

    /// <summary>FN-AI-02: Evidence-Grounded Matching có dẫn chứng trên CV gốc (UC-25, DN-AI1, BR-06, BR-08 -> POST /internal/matching).</summary>
    [HttpPost("ai/matching")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult EvidenceGroundedMatching([FromBody] EvidenceMatchingRequest request)
        => NotImplementedShell("FN-AI-02", "Evidence-grounded matching");

    /// <summary>FN-AI-03: Gợi ý ca thay thế bằng ngôn ngữ tự nhiên (UC-14, SV-AI2, BR-05, BR-08 -> POST /internal/nl-reschedule).</summary>
    [HttpPost("ai/reschedule-suggestions")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult SuggestReschedule([FromBody] NlRescheduleRequest request)
        => NotImplementedShell("FN-AI-03", "Suggest interview reschedule from natural language");

    /// <summary>FN-AI-04: Tạo phiên Chatbot RAG OJT (UC-11, SV-AI3).</summary>
    [HttpPost("chat/sessions")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult CreateChatSession([FromBody] CreateChatSessionRequest? request)
        => NotImplementedShell("FN-AI-04", "Create chat session");

    /// <summary>FN-AI-05: Hỏi Chatbot RAG OJT (UC-11, SV-AI3, BR-08 -> POST /internal/chat).</summary>
    [HttpPost("chat/sessions/{sessionId:long}/messages")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult AskOjtChatbot([FromRoute] long sessionId, [FromBody] AskChatbotRequest request)
        => NotImplementedShell("FN-AI-05", "Ask OJT chatbot");

    /// <summary>FN-AI-06: Xem lịch sử hội thoại Chatbot (UC-11, SV-AI3).</summary>
    [HttpGet("chat/sessions/{sessionId:long}/messages")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetChatHistory([FromRoute] long sessionId)
        => NotImplementedShell("FN-AI-06", "Get chat history");

    /// <summary>FN-AI-07: Đánh giá câu trả lời Chatbot (UC-11, SV-AI3).</summary>
    [HttpPut("chat/messages/{messageId:long}/feedback")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult RateChatbotAnswer([FromRoute] long messageId, [FromBody] ChatFeedbackRequest request)
        => NotImplementedShell("FN-AI-07", "Rate chatbot answer");

    /// <summary>FN-AI-08: Sinh câu hỏi phỏng vấn xoáy điểm mờ trong CV (UC-28, DN-AI4, BR-06, BR-08 -> POST /internal/interview-questions).</summary>
    [HttpPost("ai/interview-questions")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GenerateInterviewQuestions([FromBody] InterviewQuestionsRequest request)
        => NotImplementedShell("FN-AI-08", "Generate interview questions");

    /// <summary>FN-AI-09: Soạn rubric chấm điểm và email phản hồi (UC-29, DN-AI5, BR-06, BR-08 -> POST /internal/rubric-email).</summary>
    [HttpPost("ai/rubric-email-drafts")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult DraftRubricAndReplyEmail([FromBody] RubricEmailDraftRequest request)
        => NotImplementedShell("FN-AI-09", "Draft rubric and reply email");

    /// <summary>FN-AI-10: Đánh giá JD so với mặt bằng sinh viên (UC-24, DN-AI2, BR-08 -> POST /internal/jd-review).</summary>
    [HttpPost("ai/jd-reviews")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ReviewJobDescription([FromBody] JdReviewRequest request)
        => NotImplementedShell("FN-AI-10", "Review job description vs student pool");
}
