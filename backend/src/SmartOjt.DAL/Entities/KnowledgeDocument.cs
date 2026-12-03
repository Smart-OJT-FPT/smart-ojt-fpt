using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng KnowledgeDocument (14 cột) — docs/06. Logical Data Model Specification.docx §3.20.
/// Tài liệu nguồn của chatbot RAG (quy định, FAQ, thông báo). Ngày hiệu lực và mức tin cậy giải quyết xung đột ngày giữa các nguồn (P5).
/// </summary>
public class KnowledgeDocument
{
    /// <summary>Mã định danh tài liệu nguồn. (SQL: Knowledge_Document_ID INT)</summary>
    public int KnowledgeDocumentId { get; set; }
    /// <summary>Tiêu đề tài liệu dùng khi trích nguồn. (SQL: Document_Title NVARCHAR(300))</summary>
    public string DocumentTitle { get; set; } = string.Empty;
    /// <summary>Nơi ban hành hoặc nguồn gốc tài liệu. (SQL: Source_Name NVARCHAR(200))</summary>
    public string SourceName { get; set; } = string.Empty;
    /// <summary>Loại tài liệu: REGULATION, FAQ, ANNOUNCEMENT, ORGANIZATION. (SQL: Document_Type VARCHAR(20))</summary>
    public KnowledgeDocumentType DocumentType { get; set; }
    /// <summary>Mã kỳ tài liệu áp dụng (khớp OjtTerm.Term_Code); NULL nếu dùng chung nhiều kỳ. Không vẽ quan hệ vì Conceptual không có. (SQL: Applicable_Term_Code VARCHAR(20))</summary>
    public string? ApplicableTermCode { get; set; }
    /// <summary>Thời điểm bắt đầu hiệu lực. (SQL: Effective_From_At DATETIME2(7))</summary>
    public DateTime EffectiveFromAt { get; set; }
    /// <summary>Thời điểm hết hiệu lực; NULL nếu chưa có. (SQL: Effective_To_At DATETIME2(7))</summary>
    public DateTime? EffectiveToAt { get; set; }
    /// <summary>Mức tin cậy của nguồn: HIGH, MEDIUM, LOW. (SQL: Confidence_Level VARCHAR(10))</summary>
    public ConfidenceLevel ConfidenceLevel { get; set; }
    /// <summary>Đường dẫn tệp gốc trong kho lưu trữ đối tượng. (SQL: Storage_Path VARCHAR(500))</summary>
    public string? StoragePath { get; set; }
    /// <summary>Mã điểm vector của tài liệu trong kho vector. (SQL: Vector_Point_ID VARCHAR(64))</summary>
    public string? VectorPointId { get; set; }
    /// <summary>Cờ tài liệu còn được chatbot sử dụng. (SQL: Is_Active BIT)</summary>
    public bool IsActive { get; set; }
    /// <summary>Cờ tài liệu bắt buộc sinh viên phải đọc. (SQL: Is_Mandatory BIT)</summary>
    public bool IsMandatory { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }
}
