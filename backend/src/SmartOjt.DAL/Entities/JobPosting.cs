using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng JobPosting (25 cột) — docs/06. Logical Data Model Specification.docx §3.12.
/// Vị trí tuyển của đơn vị trong một kỳ. Thuộc tính lấy từ 50 file PDF doanh nghiệp. Chỉ tiêu còn lại KHÔNG lưu, tính bằng query từ Offer.
/// </summary>
public class JobPosting
{
    /// <summary>Mã định danh vị trí tuyển. (SQL: Job_Posting_ID INT)</summary>
    public int JobPostingId { get; set; }
    /// <summary>Khóa ngoại tới Organization(Organization_ID): đơn vị đăng tin. (SQL: Organization_ID INT)</summary>
    public int OrganizationId { get; set; }
    /// <summary>Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ mà vị trí mở. (SQL: Ojt_Term_ID INT)</summary>
    public int OjtTermId { get; set; }
    /// <summary>Tên vị trí. (SQL: Posting_Title NVARCHAR(200))</summary>
    public string PostingTitle { get; set; } = string.Empty;
    /// <summary>Mô tả công việc. (SQL: Job_Description_Text NVARCHAR(MAX))</summary>
    public string JobDescriptionText { get; set; } = string.Empty;
    /// <summary>Yêu cầu đối với ứng viên. (SQL: Requirement_Text NVARCHAR(MAX))</summary>
    public string RequirementText { get; set; } = string.Empty;
    /// <summary>Quyền lợi của thực tập sinh. (SQL: Benefit_Text NVARCHAR(MAX))</summary>
    public string? BenefitText { get; set; }
    /// <summary>Chỉ tiêu tuyển. Chỉ tiêu còn lại = Quota_Count trừ số Offer ở trạng thái OFFERED hoặc ACCEPTED (tính bằng query, quyết định D1). (SQL: Quota_Count INT)</summary>
    public int QuotaCount { get; set; }
    /// <summary>Hạn nộp đơn. Quá hạn thì tin tự đóng và ngừng nhận đơn mới. (SQL: Deadline_At DATETIME2(7))</summary>
    public DateTime DeadlineAt { get; set; }
    /// <summary>Hình thức làm việc: ONSITE, HYBRID, ONLINE. (SQL: Work_Mode VARCHAR(10))</summary>
    public WorkMode WorkMode { get; set; }
    /// <summary>Địa điểm làm việc. (SQL: Work_Location_Text NVARCHAR(300))</summary>
    public string? WorkLocationText { get; set; }
    /// <summary>Cờ có trợ cấp (bộ lọc của sinh viên). (SQL: Has_Allowance BIT)</summary>
    public bool HasAllowance { get; set; }
    /// <summary>Mức trợ cấp mỗi tháng (VND). NULL khi không có trợ cấp hoặc chưa công bố. (SQL: Allowance_Amount DECIMAL(12,2))</summary>
    public decimal? AllowanceAmount { get; set; }
    /// <summary>Yêu cầu tiếng Anh dạng văn bản ngắn. (SQL: English_Requirement_Text NVARCHAR(100))</summary>
    public string? EnglishRequirementText { get; set; }
    /// <summary>Ngưỡng GPA tối thiểu. (SQL: Minimum_Gpa DECIMAL(3,2))</summary>
    public decimal? MinimumGpa { get; set; }
    /// <summary>Số giờ làm việc mỗi tuần. (SQL: Weekly_Hour_Count INT)</summary>
    public int? WeeklyHourCount { get; set; }
    /// <summary>Người liên hệ của vị trí. (SQL: Contact_Name NVARCHAR(150))</summary>
    public string? ContactName { get; set; }
    /// <summary>Email người liên hệ. (SQL: Contact_Email VARCHAR(254))</summary>
    public string? ContactEmail { get; set; }
    /// <summary>Số điện thoại người liên hệ. (SQL: Contact_Phone VARCHAR(20))</summary>
    public string? ContactPhone { get; set; }
    /// <summary>Trạng thái tin: DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED. Mặc định có duyệt tin: DRAFT sang PENDING_APPROVAL rồi PUBLISHED khi cờ POSTING_REQUIRES_ADMIN_APPROVAL (SystemConfig) bật (D10). (SQL: Posting_Status VARCHAR(20))</summary>
    public PostingStatus PostingStatus { get; set; }
    /// <summary>Thời điểm công bố tin. (SQL: Published_At DATETIME2(7))</summary>
    public DateTime? PublishedAt { get; set; }
    /// <summary>Thời điểm tin đóng (thủ công hoặc tự động khi hết hạn). (SQL: Closed_At DATETIME2(7))</summary>
    public DateTime? ClosedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
    /// <summary>Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực. (SQL: Deleted_At DATETIME2(7))</summary>
    public DateTime? DeletedAt { get; set; }

    public Organization Organization { get; set; } = null!;
    public OjtTerm OjtTerm { get; set; } = null!;
    public ICollection<JobPostingSkill> JobPostingSkills { get; set; } = new List<JobPostingSkill>();
    public ICollection<JobPostingMajor> JobPostingMajors { get; set; } = new List<JobPostingMajor>();
    public ICollection<Application> Applications { get; set; } = new List<Application>();
}
