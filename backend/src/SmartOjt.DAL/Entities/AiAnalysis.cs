using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng AiAnalysis (14 cột) — docs/06. Logical Data Model Specification.docx §3.18.
/// Mọi kết quả AI trong một bảng, phân biệt bằng Analysis_Type. Đúng một đích (đơn, vị trí hoặc CV). AI chỉ gợi ý, không chứa quyết định (BR-08).
/// </summary>
public class AiAnalysis
{
    /// <summary>Mã định danh kết quả phân tích AI. (SQL: Ai_Analysis_ID BIGINT)</summary>
    public long AiAnalysisId { get; set; }
    /// <summary>Khóa ngoại tới Application(Application_ID): đích là đơn. NULL nếu đích khác. (SQL: Application_ID INT)</summary>
    public int? ApplicationId { get; set; }
    /// <summary>Khóa ngoại tới JobPosting(Job_Posting_ID): đích là vị trí. NULL nếu đích khác. (SQL: Job_Posting_ID INT)</summary>
    public int? JobPostingId { get; set; }
    /// <summary>Khóa ngoại tới CV(CV_ID): đích là CV. NULL nếu đích khác. (SQL: CV_ID INT)</summary>
    public int? CvId { get; set; }
    /// <summary>Loại phân tích. Thêm tính năng AI là thêm giá trị, không thêm bảng. (SQL: Analysis_Type VARCHAR(30))</summary>
    public AiAnalysisType AnalysisType { get; set; }
    /// <summary>Điểm khớp hoặc điểm đánh giá, thang 0 đến 100. (SQL: Score_Value DECIMAL(5,2))</summary>
    public decimal? ScoreValue { get; set; }
    /// <summary>Tóm tắt kết quả phân tích để người dùng đọc. (SQL: Summary_Text NVARCHAR(MAX))</summary>
    public string SummaryText { get; set; } = string.Empty;
    /// <summary>Phiên bản mô hình đã sinh kết quả, phục vụ truy vết. (SQL: Model_Version VARCHAR(50))</summary>
    public string ModelVersion { get; set; } = string.Empty;
    /// <summary>Phiên bản prompt đã dùng. (SQL: Prompt_Version VARCHAR(50))</summary>
    public string? PromptVersion { get; set; }
    /// <summary>Mã tài khoản yêu cầu phân tích. Tham chiếu logic tới Account, không vẽ quan hệ. (SQL: Requested_By_Account_ID INT)</summary>
    public int? RequestedByAccountId { get; set; }
    /// <summary>Trạng thái duyệt của người: DRAFT, APPROVED, REJECTED. Chỉ APPROVED mới được gửi đi (DN-AI5). (SQL: Review_Status VARCHAR(10))</summary>
    public AiReviewStatus ReviewStatus { get; set; }
    /// <summary>Thời điểm người duyệt hoặc từ chối kết quả. (SQL: Reviewed_At DATETIME2(7))</summary>
    public DateTime? ReviewedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
}
