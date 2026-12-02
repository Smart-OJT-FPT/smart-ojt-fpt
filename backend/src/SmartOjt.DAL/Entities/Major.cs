using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Major (6 cột) — docs/06. Logical Data Model Specification.docx §3.5.
/// Danh mục ngành học dùng chung cho sinh viên và vị trí tuyển.
/// </summary>
public class Major
{
    /// <summary>Mã định danh ngành. (SQL: Major_ID INT)</summary>
    public int MajorId { get; set; }
    /// <summary>Mã ngành. (SQL: Major_Code VARCHAR(20))</summary>
    public string MajorCode { get; set; } = string.Empty;
    /// <summary>Tên ngành. (SQL: Major_Name NVARCHAR(150))</summary>
    public string MajorName { get; set; } = string.Empty;
    /// <summary>Cờ ngành còn sử dụng trong danh mục. (SQL: Is_Active BIT)</summary>
    public bool IsActive { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
}
