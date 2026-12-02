using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng CV_Skill (4 cột) — docs/06. Logical Data Model Specification.docx §3.26.
/// Tách M:N CV - Skill: kỹ năng trích từ CV, nguồn dữ liệu cho thống kê thiếu hụt kỹ năng.
/// </summary>
public class CvSkill
{
    /// <summary>Khóa chính tổ hợp 1/2, khóa ngoại tới CV(CV_ID). (SQL: CV_ID INT)</summary>
    public int CvId { get; set; }
    /// <summary>Khóa chính tổ hợp 2/2, khóa ngoại tới Skill(Skill_ID). (SQL: Skill_ID INT)</summary>
    public int SkillId { get; set; }
    /// <summary>Cách xác định kỹ năng: AI_EXTRACTED hoặc MANUAL. (SQL: Extraction_Method VARCHAR(15))</summary>
    public CvExtractionMethod ExtractionMethod { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public Cv Cv { get; set; } = null!;
    public Skill Skill { get; set; } = null!;
}
