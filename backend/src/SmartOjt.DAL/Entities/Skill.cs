using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Skill (6 cột) — docs/06. Logical Data Model Specification.docx §3.6.
/// Danh mục kỹ năng dùng chung cho vị trí và CV, để thống kê thiếu hụt kỹ năng chỉ cần JOIN.
/// </summary>
public class Skill
{
    /// <summary>Mã định danh kỹ năng. (SQL: Skill_ID INT)</summary>
    public int SkillId { get; set; }
    /// <summary>Tên kỹ năng chuẩn hóa. (SQL: Skill_Name NVARCHAR(100))</summary>
    public string SkillName { get; set; } = string.Empty;
    /// <summary>Nhóm kỹ năng (ví dụ LANGUAGE, FRAMEWORK, SOFT_SKILL) để gom thống kê. (SQL: Skill_Category VARCHAR(30))</summary>
    public string? SkillCategory { get; set; }
    /// <summary>Cờ kỹ năng còn sử dụng. (SQL: Is_Active BIT)</summary>
    public bool IsActive { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
}
