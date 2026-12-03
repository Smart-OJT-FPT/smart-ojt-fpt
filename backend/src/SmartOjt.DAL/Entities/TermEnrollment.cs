using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng TermEnrollment (11 cột) — docs/06. Logical Data Model Specification.docx §3.11.
/// Sinh viên x Kỳ. Giữ điều kiện tham gia theo kỳ và con trỏ tới đơn đã chốt (nơi thể hiện BR-01).
/// </summary>
public class TermEnrollment
{
    /// <summary>Mã định danh lượt tham gia kỳ. (SQL: Term_Enrollment_ID INT)</summary>
    public int TermEnrollmentId { get; set; }
    /// <summary>Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên tham gia. (SQL: Student_Profile_ID INT)</summary>
    public int StudentProfileId { get; set; }
    /// <summary>Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ tham gia. (SQL: Ojt_Term_ID INT)</summary>
    public int OjtTermId { get; set; }
    /// <summary>Khóa ngoại tới Application(Application_ID): đơn đã chốt (đã Accept). NULL khi chưa chốt hoặc chốt qua đề xuất DN ngoài. (SQL: Placed_Application_ID INT)</summary>
    public int? PlacedApplicationId { get; set; }
    /// <summary>Khóa ngoại tới EnterpriseProposal(Enterprise_Proposal_ID): hồ sơ đề xuất DN ngoài đã hoàn tất. NULL khi chưa chốt hoặc chốt qua Offer. (SQL: Placed_Proposal_ID INT)</summary>
    public int? PlacedProposalId { get; set; }
    /// <summary>Trạng thái trong kỳ: ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE. ACTIVE khi SV có ít nhất một đơn đang hoạt động, về ELIGIBLE khi không còn đơn nào. AWAITING_ASSIGNMENT chỉ đặt ở cấp này. (SQL: Enrollment_Status VARCHAR(25))</summary>
    public EnrollmentStatus EnrollmentStatus { get; set; }
    /// <summary>Cờ đã dự Orientation, điều kiện ứng tuyển hiển thị cho sinh viên. (SQL: Has_Attended_Orientation BIT)</summary>
    public bool HasAttendedOrientation { get; set; }
    /// <summary>Đã hoàn thành nghĩa vụ học phí kỳ OJT. (SQL: Tuition_Paid BIT)</summary>
    public bool TuitionPaid { get; set; } = true;
    /// <summary>Tỷ lệ phần trăm tín chỉ chuyên môn tích lũy (ngưỡng >= 90%). (SQL: Credit_Percent DECIMAL(5,2))</summary>
    public decimal CreditPercent { get; set; } = 95m;
    /// <summary>Lý do chưa đủ điều kiện (tín chỉ, học phí) nhận từ hệ thống đào tạo. (SQL: Eligibility_Note NVARCHAR(300))</summary>
    public string? EligibilityNote { get; set; }
    /// <summary>Thời điểm đồng bộ điều kiện gần nhất từ hệ thống đào tạo giả lập. (SQL: Eligibility_Synced_At DATETIME2(7))</summary>
    public DateTime? EligibilitySyncedAt { get; set; }
    /// <summary>Thời điểm chốt vị trí. (SQL: Placed_At DATETIME2(7))</summary>
    public DateTime? PlacedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public StudentProfile StudentProfile { get; set; } = null!;
    public OjtTerm OjtTerm { get; set; } = null!;
    public Application? PlacedApplication { get; set; }
    public EnterpriseProposal? PlacedProposal { get; set; }
}
