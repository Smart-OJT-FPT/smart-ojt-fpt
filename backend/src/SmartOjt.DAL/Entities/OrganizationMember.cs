using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng OrganizationMember (11 cột) — docs/06. Logical Data Model Specification.docx §3.4.
/// Người thuộc đơn vị (Recruiter, người phỏng vấn). Account có thể trống vì người phỏng vấn không cần đăng nhập.
/// </summary>
public class OrganizationMember
{
    /// <summary>Mã định danh thành viên đơn vị. (SQL: Organization_Member_ID INT)</summary>
    public int OrganizationMemberId { get; set; }
    /// <summary>Khóa ngoại tới Organization(Organization_ID): đơn vị mà thành viên thuộc về. (SQL: Organization_ID INT)</summary>
    public int OrganizationId { get; set; }
    /// <summary>Khóa ngoại tới Account(Account_ID): tài khoản đăng nhập nếu có; NULL với người phỏng vấn không đăng nhập. (SQL: Account_ID INT)</summary>
    public int? AccountId { get; set; }
    /// <summary>Họ và tên thành viên. (SQL: Full_Name NVARCHAR(150))</summary>
    public string FullName { get; set; } = string.Empty;
    /// <summary>Email liên hệ thành viên. (SQL: Email VARCHAR(254))</summary>
    public string? Email { get; set; }
    /// <summary>Chức danh trong đơn vị. (SQL: Job_Title NVARCHAR(100))</summary>
    public string? JobTitle { get; set; }
    /// <summary>Vai trò trong đơn vị: OWNER, RECRUITER, INTERVIEWER. (SQL: Member_Role VARCHAR(20))</summary>
    public OrganizationMemberRole MemberRole { get; set; }
    /// <summary>Cờ còn hoạt động trong đơn vị. (SQL: Is_Active BIT)</summary>
    public bool IsActive { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public Organization Organization { get; set; } = null!;
    public Account? Account { get; set; }
}
