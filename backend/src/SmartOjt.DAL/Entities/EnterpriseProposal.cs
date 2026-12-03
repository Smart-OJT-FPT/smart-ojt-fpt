using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng EnterpriseProposal (30 cột) — Đề xuất doanh nghiệp OJT ngoài danh sách (Mục 5 Tài liệu hướng dẫn OJT).
/// </summary>
public class EnterpriseProposal
{
    /// <summary>Mã định danh hồ sơ đề xuất doanh nghiệp. (SQL: Enterprise_Proposal_ID INT)</summary>
    public int EnterpriseProposalId { get; set; }
    /// <summary>Khóa ngoại tới TermEnrollment(Term_Enrollment_ID): lượt tham gia kỳ của sinh viên đề xuất. (SQL: Term_Enrollment_ID INT)</summary>
    public int TermEnrollmentId { get; set; }

    /// <summary>Điều kiện đối tượng DN (Mục 5.1): ACTIVE_PROJECT hoặc VNR500_OR_MNC. (SQL: Condition_Type VARCHAR(30))</summary>
    public ProposalConditionType ConditionType { get; set; }
    /// <summary>Xác nhận điều kiện thời gian thực tập khớp kỳ OJT. (SQL: Time_Condition_Confirmed BIT)</summary>
    public bool TimeConditionConfirmed { get; set; }
    /// <summary>Xác nhận DN đồng thuận hợp tác ký MOU và đánh giá SV. (SQL: Mou_Agreement_Confirmed BIT)</summary>
    public bool MouAgreementConfirmed { get; set; }
    /// <summary>Cờ bổ sung MOU sau khi được P. QHDN phê duyệt. (SQL: Defer_Mou BIT)</summary>
    public bool DeferMou { get; set; }
    /// <summary>Cam kết của SV đã nắm rõ quy định OJT và đã thông tin đầy đủ cho DN. (SQL: Student_Commitment_Confirmed BIT)</summary>
    public bool StudentCommitmentConfirmed { get; set; }

    /// <summary>Tên công ty đề xuất. (SQL: Company_Name NVARCHAR(200))</summary>
    public string CompanyName { get; set; } = string.Empty;
    /// <summary>Vị trí tuyển dụng thực tập OJT. (SQL: Position_Title NVARCHAR(200))</summary>
    public string PositionTitle { get; set; } = string.Empty;
    /// <summary>Nội dung công việc sẽ được giao. (SQL: Job_Description NVARCHAR(2000))</summary>
    public string JobDescription { get; set; } = string.Empty;
    /// <summary>Số giờ làm việc mỗi tuần (1–80). (SQL: Weekly_Hours INT)</summary>
    public int WeeklyHours { get; set; }
    /// <summary>Mức lương / trợ cấp (nếu có). (SQL: Salary_Text NVARCHAR(150))</summary>
    public string? SalaryText { get; set; }

    /// <summary>Địa chỉ doanh nghiệp. (SQL: Company_Address NVARCHAR(300))</summary>
    public string CompanyAddress { get; set; } = string.Empty;
    /// <summary>Website doanh nghiệp. (SQL: Company_Website VARCHAR(300))</summary>
    public string? CompanyWebsite { get; set; }
    /// <summary>Quốc tịch công ty. (SQL: Company_Nationality NVARCHAR(100))</summary>
    public string? CompanyNationality { get; set; }
    /// <summary>Quy mô doanh nghiệp. (SQL: Company_Size NVARCHAR(100))</summary>
    public string? CompanySize { get; set; }
    /// <summary>Lĩnh vực hoạt động. (SQL: Industry_Field NVARCHAR(150))</summary>
    public string IndustryField { get; set; } = string.Empty;
    /// <summary>Họ tên người liên hệ tại DN. (SQL: Contact_Name NVARCHAR(150))</summary>
    public string ContactName { get; set; } = string.Empty;
    /// <summary>Chức danh người liên hệ. (SQL: Contact_Title NVARCHAR(150))</summary>
    public string? ContactTitle { get; set; }
    /// <summary>Số điện thoại người liên hệ. (SQL: Contact_Phone VARCHAR(30))</summary>
    public string ContactPhone { get; set; } = string.Empty;
    /// <summary>Email người liên hệ. (SQL: Contact_Email VARCHAR(254))</summary>
    public string ContactEmail { get; set; } = string.Empty;

    /// <summary>Trạng thái hồ sơ đề xuất. (SQL: Proposal_Status VARCHAR(30))</summary>
    public EnterpriseProposalStatus ProposalStatus { get; set; }
    /// <summary>Ghi chú thẩm định / yêu cầu bổ sung / lý do từ chối của P. QHDN. (SQL: Review_Note NVARCHAR(1000))</summary>
    public string? ReviewNote { get; set; }
    /// <summary>Tài khoản Admin P. QHDN thẩm định. (SQL: Reviewed_By_Account_ID INT)</summary>
    public int? ReviewedByAccountId { get; set; }
    /// <summary>Thời điểm SV nộp hồ sơ. (SQL: Submitted_At DATETIME2(7))</summary>
    public DateTime? SubmittedAt { get; set; }
    /// <summary>Hạn phản hồi SLA (7 ngày làm việc kể từ ngày tiếp nhận). (SQL: Sla_Deadline_At DATETIME2(7))</summary>
    public DateTime? SlaDeadlineAt { get; set; }
    /// <summary>Thời điểm P. QHDN thẩm định. (SQL: Reviewed_At DATETIME2(7))</summary>
    public DateTime? ReviewedAt { get; set; }
    /// <summary>Thời điểm P. QHDN xác nhận đã nhận bản cứng. (SQL: Hardcopy_Received_At DATETIME2(7))</summary>
    public DateTime? HardcopyReceivedAt { get; set; }
    /// <summary>Thời điểm tạo bản ghi. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public TermEnrollment TermEnrollment { get; set; } = null!;
    public Account? ReviewedByAccount { get; set; }
    public ICollection<EnterpriseProposalDocument> Documents { get; set; } = new List<EnterpriseProposalDocument>();
}
