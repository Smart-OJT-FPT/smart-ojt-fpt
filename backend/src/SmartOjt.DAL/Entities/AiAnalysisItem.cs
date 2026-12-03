using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng AiAnalysisItem (9 cột) — docs/06. Logical Data Model Specification.docx §3.19.
/// Dòng con của AiAnalysis, lưu thành dòng (đạt 1NF), không lưu JSON.
/// </summary>
public class AiAnalysisItem
{
    /// <summary>Mã định danh dòng kết quả. (SQL: Ai_Analysis_Item_ID BIGINT)</summary>
    public long AiAnalysisItemId { get; set; }
    /// <summary>Khóa ngoại tới AiAnalysis(Ai_Analysis_ID): kết quả phân tích sở hữu dòng. (SQL: Ai_Analysis_ID BIGINT)</summary>
    public long AiAnalysisId { get; set; }
    /// <summary>Loại dòng: EVIDENCE_HIGHLIGHT, MISSING_SKILL, QUESTION, RUBRIC_CRITERION, SUGGESTED_SLOT, REWRITE_TIP. (SQL: Item_Type VARCHAR(30))</summary>
    public AiAnalysisItemType ItemType { get; set; }
    /// <summary>Thứ tự hiển thị trong cùng kết quả. (SQL: Item_Order INT)</summary>
    public int ItemOrder { get; set; }
    /// <summary>Nội dung của dòng (đoạn trích, câu hỏi, tiêu chí rubric, khung giờ gợi ý, mẹo viết lại). (SQL: Content_Text NVARCHAR(MAX))</summary>
    public string ContentText { get; set; } = string.Empty;
    /// <summary>Số trang PDF của đoạn trích dẫn; NULL nếu không áp dụng. (SQL: Source_Page_Number INT)</summary>
    public int? SourcePageNumber { get; set; }
    /// <summary>Vị trí ký tự bắt đầu của đoạn trích trong trang, dùng highlight trên PDF. (SQL: Source_Start_Offset INT)</summary>
    public int? SourceStartOffset { get; set; }
    /// <summary>Vị trí ký tự kết thúc của đoạn trích trong trang. (SQL: Source_End_Offset INT)</summary>
    public int? SourceEndOffset { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
}
