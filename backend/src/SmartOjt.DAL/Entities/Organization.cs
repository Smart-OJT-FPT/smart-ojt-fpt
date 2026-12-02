using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Organization (13 cột) — docs/06. Logical Data Model Specification.docx §3.3.
/// Đơn vị tiếp nhận thực tập. Nhiều thuộc tính cho phép NULL vì dữ liệu 50 file doanh nghiệp còn trống nhiều trường.
/// </summary>
public class Organization
{
    /// <summary>Mã định danh đơn vị tiếp nhận. (SQL: Organization_ID INT)</summary>
    public int OrganizationId { get; set; }
    /// <summary>Tên đơn vị tiếp nhận. (SQL: Organization_Name NVARCHAR(200))</summary>
    public string OrganizationName { get; set; } = string.Empty;
    /// <summary>Lĩnh vực hoạt động. (SQL: Industry_Field NVARCHAR(150))</summary>
    public string? IndustryField { get; set; }
    /// <summary>Địa chỉ trụ sở hoặc nơi làm việc chính. (SQL: Address_Text NVARCHAR(300))</summary>
    public string? AddressText { get; set; }
    /// <summary>Địa chỉ website của đơn vị. (SQL: Website_Url VARCHAR(300))</summary>
    public string? WebsiteUrl { get; set; }
    /// <summary>Giới thiệu đơn vị hiển thị cho sinh viên. (SQL: Introduction_Text NVARCHAR(2000))</summary>
    public string? IntroductionText { get; set; }
    /// <summary>Trạng thái duyệt: PENDING, APPROVED, REJECTED, SUSPENDED. Chỉ APPROVED mới được đăng tin (BR-07). (SQL: Approval_Status VARCHAR(20))</summary>
    public OrganizationApprovalStatus ApprovalStatus { get; set; }
    /// <summary>Mã tài khoản Admin thực hiện duyệt (tham chiếu logic tới Account, không vẽ quan hệ vì Conceptual không có; xem README mục quyết định). (SQL: Approved_By_Account_ID INT)</summary>
    public int? ApprovedByAccountId { get; set; }
    /// <summary>Thời điểm duyệt hoặc từ chối. (SQL: Approved_At DATETIME2(7))</summary>
    public DateTime? ApprovedAt { get; set; }
    /// <summary>Lý do từ chối hoặc đình chỉ đơn vị. (SQL: Rejection_Reason NVARCHAR(500))</summary>
    public string? RejectionReason { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public ICollection<OrganizationMember> Members { get; set; } = new List<OrganizationMember>();
    public ICollection<JobPosting> JobPostings { get; set; } = new List<JobPosting>();
}
