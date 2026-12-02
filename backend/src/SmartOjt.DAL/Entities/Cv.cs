using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng CV (10 cột) — docs/06. Logical Data Model Specification.docx §3.13.
/// File CV của sinh viên. Xóa mềm vì Application phải giữ đúng bản CV đã nộp (BR-08). Sửa CV nghĩa là tạo bản mới. Không lưu nội dung đã che PII (D12).
/// </summary>
public class Cv
{
    /// <summary>Mã định danh bản CV. (SQL: CV_ID INT)</summary>
    public int CvId { get; set; }
    /// <summary>Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên sở hữu CV. (SQL: Student_Profile_ID INT)</summary>
    public int StudentProfileId { get; set; }
    /// <summary>Tên file gốc, theo quy ước MSSV_HỌ TÊN. (SQL: Original_File_Name NVARCHAR(255))</summary>
    public string OriginalFileName { get; set; } = string.Empty;
    /// <summary>Đường dẫn file trong kho lưu trữ đối tượng. (SQL: Storage_Path VARCHAR(500))</summary>
    public string StoragePath { get; set; } = string.Empty;
    /// <summary>Kích thước file tính bằng byte, tối đa 10 MB. (SQL: File_Size_Byte INT)</summary>
    public int FileSizeByte { get; set; }
    /// <summary>Định dạng file, chỉ chấp nhận application/pdf. (SQL: Content_Type VARCHAR(50))</summary>
    public string ContentType { get; set; } = string.Empty;
    /// <summary>Mã điểm vector trong kho vector của CV đã che PII; NULL khi chưa lập chỉ mục. (SQL: Vector_Point_ID VARCHAR(64))</summary>
    public string? VectorPointId { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public StudentProfile StudentProfile { get; set; } = null!;
    public ICollection<CvSkill> CvSkills { get; set; } = new List<CvSkill>();
}
