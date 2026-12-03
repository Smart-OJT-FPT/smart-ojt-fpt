using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng ChatMessage_KnowledgeDocument (5 cột) — docs/06. Logical Data Model Specification.docx §3.28.
/// Tách M:N ChatMessage - KnowledgeDocument: nguồn được trích dẫn trong câu trả lời.
/// </summary>
public class ChatMessageKnowledgeDocument
{
    /// <summary>Khóa chính tổ hợp 1/2, khóa ngoại tới ChatMessage(Chat_Message_ID). (SQL: Chat_Message_ID BIGINT)</summary>
    public long ChatMessageId { get; set; }
    /// <summary>Khóa chính tổ hợp 2/2, khóa ngoại tới KnowledgeDocument(Knowledge_Document_ID). (SQL: Knowledge_Document_ID INT)</summary>
    public int KnowledgeDocumentId { get; set; }
    /// <summary>Thứ tự hiển thị nguồn trong câu trả lời. (SQL: Citation_Order INT)</summary>
    public int CitationOrder { get; set; }
    /// <summary>Điểm liên quan của đoạn tài liệu với câu hỏi (0 đến 1). (SQL: Relevance_Score DECIMAL(5,4))</summary>
    public decimal? RelevanceScore { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public ChatMessage ChatMessage { get; set; } = null!;
    public KnowledgeDocument KnowledgeDocument { get; set; } = null!;
}
