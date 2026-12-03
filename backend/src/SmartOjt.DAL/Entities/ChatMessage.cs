using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng ChatMessage (10 cột) — docs/06. Logical Data Model Specification.docx §3.22.
/// Mỗi câu hỏi hoặc trả lời là một dòng. Câu trả lời của Admin cho câu hỏi rủi ro cũng là một dòng ở đây, không cần bảng ticket. Trích nguồn qua ChatMessage_KnowledgeDocument.
/// </summary>
public class ChatMessage
{
    /// <summary>Mã định danh tin nhắn. (SQL: Chat_Message_ID BIGINT)</summary>
    public long ChatMessageId { get; set; }
    /// <summary>Khóa ngoại tới ChatSession(Chat_Session_ID): phiên chứa tin nhắn. (SQL: Chat_Session_ID BIGINT)</summary>
    public long ChatSessionId { get; set; }
    /// <summary>Người gửi: STUDENT, BOT, ADMIN. (SQL: Sender_Role VARCHAR(10))</summary>
    public ChatSenderRole SenderRole { get; set; }
    /// <summary>Nội dung tin nhắn. (SQL: Message_Text NVARCHAR(MAX))</summary>
    public string MessageText { get; set; } = string.Empty;
    /// <summary>Đánh giá của sinh viên cho câu trả lời: HELPFUL hoặc NOT_CORRECT; NULL nếu chưa đánh giá. (SQL: Feedback_Rating VARCHAR(15))</summary>
    public ChatFeedbackRating? FeedbackRating { get; set; }
    /// <summary>Cờ chuyển câu hỏi rủi ro cho phòng Quan hệ doanh nghiệp. (SQL: Is_Escalated BIT)</summary>
    public bool IsEscalated { get; set; }
    /// <summary>Trạng thái xử lý khi đã chuyển: PENDING, ANSWERED, CLOSED. NULL khi không chuyển. (SQL: Handling_Status VARCHAR(10))</summary>
    public ChatHandlingStatus? HandlingStatus { get; set; }
    /// <summary>Thời điểm chuyển cho phòng Quan hệ doanh nghiệp. (SQL: Escalated_At DATETIME2(7))</summary>
    public DateTime? EscalatedAt { get; set; }
    /// <summary>Thời điểm gửi tin nhắn. (SQL: Sent_At DATETIME2(7))</summary>
    public DateTime SentAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public ChatSession ChatSession { get; set; } = null!;
    public ICollection<ChatMessageKnowledgeDocument> Citations { get; set; } = new List<ChatMessageKnowledgeDocument>();
}
