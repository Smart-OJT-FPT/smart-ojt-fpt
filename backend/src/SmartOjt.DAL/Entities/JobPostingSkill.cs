using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng JobPosting_Skill (4 cột) — docs/06. Logical Data Model Specification.docx §3.24.
/// Tách M:N JobPosting - Skill: kỹ năng mà vị trí yêu cầu.
/// </summary>
public class JobPostingSkill
{
    /// <summary>Khóa chính tổ hợp 1/2, khóa ngoại tới JobPosting(Job_Posting_ID). (SQL: Job_Posting_ID INT)</summary>
    public int JobPostingId { get; set; }
    /// <summary>Khóa chính tổ hợp 2/2, khóa ngoại tới Skill(Skill_ID). (SQL: Skill_ID INT)</summary>
    public int SkillId { get; set; }
    /// <summary>Cờ kỹ năng bắt buộc (1) hay ưu tiên (0). (SQL: Is_Required BIT)</summary>
    public bool IsRequired { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public JobPosting JobPosting { get; set; } = null!;
    public Skill Skill { get; set; } = null!;
}
