using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Application (8 cột) — docs/06. Logical Data Model Specification.docx §3.14.
/// Đơn ứng tuyển = TermEnrollment x JobPosting x CV. Application_Status là chủ sở hữu duy nhất của giai đoạn hiện tại của đơn.
/// </summary>
public class Application
{
    /// <summary>Mã định danh đơn ứng tuyển. (SQL: Application_ID INT)</summary>
    public int ApplicationId { get; set; }
    /// <summary>Khóa ngoại tới TermEnrollment(Term_Enrollment_ID): lượt tham gia kỳ của sinh viên nộp đơn. (SQL: Term_Enrollment_ID INT)</summary>
    public int TermEnrollmentId { get; set; }
    /// <summary>Khóa ngoại tới JobPosting(Job_Posting_ID): vị trí được ứng tuyển; đơn vị chỉ xem đơn thuộc tin của mình (BR-06). (SQL: Job_Posting_ID INT)</summary>
    public int JobPostingId { get; set; }
    /// <summary>Khóa ngoại tới CV(CV_ID): đúng bản CV đã nộp. (SQL: CV_ID INT)</summary>
    public int CvId { get; set; }
    /// <summary>Giai đoạn hiện tại của đơn (tập đầy đủ ở CHECK). AWAITING_ASSIGNMENT không đặt ở đây mà ở TermEnrollment. (SQL: Application_Status VARCHAR(25))</summary>
    public ApplicationStatus ApplicationStatus { get; set; }
    /// <summary>Thời điểm nộp đơn. (SQL: Submitted_At DATETIME2(7))</summary>
    public DateTime SubmittedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public TermEnrollment TermEnrollment { get; set; } = null!;
    public JobPosting JobPosting { get; set; } = null!;
    public Cv Cv { get; set; } = null!;
    public ICollection<Offer> Offers { get; set; } = new List<Offer>();
    public ICollection<Interview> Interviews { get; set; } = new List<Interview>();
}
