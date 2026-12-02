using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng JobPosting_Major (3 cột) — docs/06. Logical Data Model Specification.docx §3.25.
/// Tách M:N JobPosting - Major: ngành phù hợp với vị trí.
/// </summary>
public class JobPostingMajor
{
    /// <summary>Khóa chính tổ hợp 1/2, khóa ngoại tới JobPosting(Job_Posting_ID). (SQL: Job_Posting_ID INT)</summary>
    public int JobPostingId { get; set; }
    /// <summary>Khóa chính tổ hợp 2/2, khóa ngoại tới Major(Major_ID). (SQL: Major_ID INT)</summary>
    public int MajorId { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public JobPosting JobPosting { get; set; } = null!;
    public Major Major { get; set; } = null!;
}
