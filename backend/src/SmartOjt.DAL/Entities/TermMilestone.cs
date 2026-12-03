using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng TermMilestone (8 cột) — docs/06. Logical Data Model Specification.docx §3.8.
/// Mốc thời gian của kỳ (Orientation, mở/đóng đăng ký, kỳ phỏng vấn...). Mọi nơi chỉ đọc ngày từ đây.
/// </summary>
public class TermMilestone
{
    /// <summary>Mã định danh mốc. (SQL: Term_Milestone_ID INT)</summary>
    public int TermMilestoneId { get; set; }
    /// <summary>Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ sở hữu mốc. (SQL: Ojt_Term_ID INT)</summary>
    public int OjtTermId { get; set; }
    /// <summary>Loại mốc: ORIENTATION, REGISTRATION_OPEN, REGISTRATION_CLOSE, INTERVIEW_PERIOD, OFFER_DEADLINE, OJT_START, OJT_END. (SQL: Milestone_Type VARCHAR(40))</summary>
    public MilestoneType MilestoneType { get; set; }
    /// <summary>Thời điểm bắt đầu mốc. (SQL: Starts_At DATETIME2(7))</summary>
    public DateTime StartsAt { get; set; }
    /// <summary>Thời điểm kết thúc mốc; NULL với mốc một thời điểm. (SQL: Ends_At DATETIME2(7))</summary>
    public DateTime? EndsAt { get; set; }
    /// <summary>Ghi chú hiển thị cho mốc. (SQL: Description_Text NVARCHAR(300))</summary>
    public string? DescriptionText { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public OjtTerm OjtTerm { get; set; } = null!;
}
