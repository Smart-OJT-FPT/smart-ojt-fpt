using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng StudentProfile (12 cột) — docs/06. Logical Data Model Specification.docx §3.2.
/// Thông tin bền theo người của sinh viên (MSSV, ngành, GPA). Quan hệ 0..1 với Account; dữ liệu theo kỳ nằm ở TermEnrollment.
/// </summary>
public class StudentProfile
{
    /// <summary>Mã định danh hồ sơ sinh viên. (SQL: Student_Profile_ID INT)</summary>
    public int StudentProfileId { get; set; }
    /// <summary>Khóa ngoại tới Account(Account_ID): tài khoản sở hữu hồ sơ. Một tài khoản có tối đa một hồ sơ. (SQL: Account_ID INT)</summary>
    public int AccountId { get; set; }
    /// <summary>Khóa ngoại tới Major(Major_ID): ngành đang học. (SQL: Major_ID INT)</summary>
    public int MajorId { get; set; }
    /// <summary>Mã số sinh viên (MSSV), dùng đặt tên file CV theo MSSV_HỌ TÊN. (SQL: Student_Code VARCHAR(20))</summary>
    public string StudentCode { get; set; } = string.Empty;
    /// <summary>Họ và tên chính thức theo hồ sơ nhà trường. (SQL: Full_Name NVARCHAR(150))</summary>
    public string FullName { get; set; } = string.Empty;
    /// <summary>Điểm trung bình tích lũy thang 4, đối chiếu ngưỡng GPA của vị trí. (SQL: Gpa_Value DECIMAL(3,2))</summary>
    public decimal? GpaValue { get; set; }
    /// <summary>Trình độ ngoại ngữ và chứng chỉ dạng văn bản ngắn (mức Should của SV-02). (SQL: Language_Proficiency_Text NVARCHAR(200))</summary>
    public string? LanguageProficiencyText { get; set; }
    /// <summary>Số điện thoại liên hệ. (SQL: Phone_Number VARCHAR(20))</summary>
    public string? PhoneNumber { get; set; }
    /// <summary>Giới thiệu bản thân ngắn. (SQL: Summary_Text NVARCHAR(1000))</summary>
    public string? SummaryText { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public Account Account { get; set; } = null!;
    public Major Major { get; set; } = null!;
    public ICollection<Cv> Cvs { get; set; } = new List<Cv>();
    public ICollection<TermEnrollment> TermEnrollments { get; set; } = new List<TermEnrollment>();
}
