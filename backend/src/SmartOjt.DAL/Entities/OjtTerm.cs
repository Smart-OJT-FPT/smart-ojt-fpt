using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng OjtTerm (8 cột) — docs/06. Logical Data Model Specification.docx §3.7.
/// Kỳ OJT (ví dụ Spring 2027) và thời gian của kỳ.
/// </summary>
public class OjtTerm
{
    /// <summary>Mã định danh kỳ OJT. (SQL: Ojt_Term_ID INT)</summary>
    public int OjtTermId { get; set; }
    /// <summary>Mã kỳ, ví dụ SP2027. (SQL: Term_Code VARCHAR(20))</summary>
    public string TermCode { get; set; } = string.Empty;
    /// <summary>Tên hiển thị của kỳ. (SQL: Term_Name NVARCHAR(100))</summary>
    public string TermName { get; set; } = string.Empty;
    /// <summary>Thời điểm bắt đầu kỳ. (SQL: Starts_At DATETIME2(7))</summary>
    public DateTime StartsAt { get; set; }
    /// <summary>Thời điểm kết thúc kỳ. (SQL: Ends_At DATETIME2(7))</summary>
    public DateTime EndsAt { get; set; }
    /// <summary>Cờ kỳ hiện tại. Chỉ một kỳ có giá trị 1. (SQL: Is_Current BIT)</summary>
    public bool IsCurrent { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public ICollection<TermMilestone> TermMilestones { get; set; } = new List<TermMilestone>();
    public ICollection<TermSetting> TermSettings { get; set; } = new List<TermSetting>();
}
