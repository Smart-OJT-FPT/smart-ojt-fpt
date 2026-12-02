using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng ChatSession (7 cột) — docs/06. Logical Data Model Specification.docx §3.21.
/// Phiên hội thoại của một sinh viên với chatbot.
/// </summary>
public class ChatSession
{
    /// <summary>Mã định danh phiên hội thoại. (SQL: Chat_Session_ID BIGINT)</summary>
    public long ChatSessionId { get; set; }
    /// <summary>Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên mở phiên. (SQL: Student_Profile_ID INT)</summary>
    public int StudentProfileId { get; set; }
    /// <summary>Mã kỳ làm ngữ cảnh trả lời tại thời điểm mở phiên (ảnh chụp, khớp OjtTerm.Term_Code). (SQL: Context_Term_Code VARCHAR(20))</summary>
    public string? ContextTermCode { get; set; }
    /// <summary>Cờ phiên đã đóng. (SQL: Is_Closed BIT)</summary>
    public bool IsClosed { get; set; }
    /// <summary>Thời điểm đóng phiên. (SQL: Closed_At DATETIME2(7))</summary>
    public DateTime? ClosedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public StudentProfile StudentProfile { get; set; } = null!;
    public ICollection<ChatMessage> ChatMessages { get; set; } = new List<ChatMessage>();
}
