using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Account (18 cột) — docs/06. Logical Data Model Specification.docx §3.1.
/// Tài khoản đăng nhập (Google OAuth hoặc FEID nội bộ do Admin cấp). Chỉ giữ danh tính, thông tin xác thực và vai trò, không chứa dữ liệu riêng của sinh viên hay đơn vị.
/// </summary>
public class Account
{
    /// <summary>Mã định danh duy nhất của tài khoản. (SQL: Account_ID INT)</summary>
    public int AccountId { get; set; }
    /// <summary>Địa chỉ email đăng nhập, duy nhất toàn hệ thống. (SQL: Email VARCHAR(254))</summary>
    public string Email { get; set; } = string.Empty;
    /// <summary>Tên hiển thị lấy từ nhà cung cấp đăng nhập. (SQL: Display_Name NVARCHAR(150))</summary>
    public string DisplayName { get; set; } = string.Empty;
    /// <summary>Cách đăng nhập của tài khoản: GOOGLE (OAuth 2.0) hoặc FEID (tài khoản và mật khẩu nội bộ do Admin cấp cho sinh viên). (SQL: Login_Provider VARCHAR(20))</summary>
    public LoginProvider LoginProvider { get; set; }
    /// <summary>Mã chủ thể do nhà cung cấp đăng nhập ngoài cấp, dùng đối chiếu lần đăng nhập sau (không gắn tên hãng). NULL với tài khoản FEID. (SQL: External_Subject_ID VARCHAR(100))</summary>
    public string? ExternalSubjectId { get; set; }
    /// <summary>Tên đăng nhập FEID (bằng MSSV) do Admin cấp khi nhập danh sách sinh viên đủ điều kiện; NULL với tài khoản Google. (SQL: Feid_Username VARCHAR(50))</summary>
    public string? FeidUsername { get; set; }
    /// <summary>Băm mật khẩu FEID bằng BCrypt (không lưu mật khẩu gốc); NULL với tài khoản Google. (SQL: Password_Hash VARCHAR(255))</summary>
    public string? PasswordHash { get; set; }
    /// <summary>Cờ bắt buộc đổi mật khẩu ở lần đăng nhập FEID kế tiếp (đặt 1 khi Admin cấp hoặc cấp lại mật khẩu). (SQL: Is_Password_Change_Required BIT)</summary>
    public bool IsPasswordChangeRequired { get; set; }
    /// <summary>Số lần đăng nhập FEID sai liên tiếp; về 0 khi đăng nhập thành công. (SQL: Failed_Login_Count INT)</summary>
    public int FailedLoginCount { get; set; }
    /// <summary>Thời điểm hết khóa tạm do sai mật khẩu quá ngưỡng LOGIN_MAX_FAILED_ATTEMPTS. Khóa tạm không đổi Account_Status; LOCKED chỉ dành cho khóa thủ công của Admin. (SQL: Lockout_Ends_At DATETIME2(7))</summary>
    public DateTime? LockoutEndsAt { get; set; }
    /// <summary>Vai trò: STUDENT, RECRUITER, ADMIN. Là căn cứ phân quyền xem dữ liệu. (SQL: Account_Role VARCHAR(20))</summary>
    public AccountRole AccountRole { get; set; }
    /// <summary>Trạng thái tài khoản: ACTIVE, LOCKED, PENDING (chờ kích hoạt hoặc chờ duyệt). (SQL: Account_Status VARCHAR(20))</summary>
    public AccountStatus AccountStatus { get; set; }
    /// <summary>Lý do khóa tài khoản khi Admin thực hiện khóa. (SQL: Lock_Reason NVARCHAR(300))</summary>
    public string? LockReason { get; set; }
    /// <summary>Thời điểm đăng nhập gần nhất. (SQL: Last_Login_At DATETIME2(7))</summary>
    public DateTime? LastLoginAt { get; set; }
    /// <summary>Địa chỉ IP (IPv4 hoặc IPv6) của lần đăng nhập gần nhất, phục vụ truy vết bảo mật. (SQL: Last_Login_IP VARCHAR(45))</summary>
    public string? LastLoginIp { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public StudentProfile? StudentProfile { get; set; }
    public ICollection<OrganizationMember> OrganizationMembers { get; set; } = new List<OrganizationMember>();
}
