using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Interview (15 cột) — docs/06. Logical Data Model Specification.docx §3.16.
/// Một vòng/ca phỏng vấn của đơn (0..N mỗi đơn). Đổi ca tạo dòng mới, dòng cũ chuyển CANCELLED. Người phỏng vấn nối qua Interview_OrganizationMember.
/// </summary>
public class Interview
{
    /// <summary>Mã định danh ca phỏng vấn. (SQL: Interview_ID INT)</summary>
    public int InterviewId { get; set; }
    /// <summary>Khóa ngoại tới Application(Application_ID): đơn được phỏng vấn. (SQL: Application_ID INT)</summary>
    public int ApplicationId { get; set; }
    /// <summary>Số thứ tự vòng phỏng vấn của đơn, bắt đầu từ 1. (SQL: Round_Number INT)</summary>
    public int RoundNumber { get; set; }
    /// <summary>Thời điểm bắt đầu ca. Dùng kiểm tra trùng lịch hai chiều (BR-05). (SQL: Starts_At DATETIME2(7))</summary>
    public DateTime StartsAt { get; set; }
    /// <summary>Thời điểm kết thúc ca. (SQL: Ends_At DATETIME2(7))</summary>
    public DateTime EndsAt { get; set; }
    /// <summary>Hình thức: ONSITE hoặc ONLINE. (SQL: Interview_Format VARCHAR(10))</summary>
    public InterviewFormat InterviewFormat { get; set; }
    /// <summary>Địa điểm khi phỏng vấn trực tiếp. (SQL: Location_Text NVARCHAR(300))</summary>
    public string? LocationText { get; set; }
    /// <summary>Đường dẫn họp khi phỏng vấn trực tuyến. (SQL: Meeting_Url VARCHAR(500))</summary>
    public string? MeetingUrl { get; set; }
    /// <summary>Trạng thái ca: PROPOSED, CONFIRMED, RESCHEDULE_REQUESTED, CANCELLED, COMPLETED. (SQL: Interview_Status VARCHAR(25))</summary>
    public InterviewStatus InterviewStatus { get; set; }
    /// <summary>Kết quả của vòng: PASSED hoặc FAILED. Chủ sở hữu duy nhất của kết quả vòng. (SQL: Interview_Result VARCHAR(10))</summary>
    public InterviewResult? InterviewResult { get; set; }
    /// <summary>Điểm tổng của vòng phỏng vấn. (SQL: Score_Value DECIMAL(5,2))</summary>
    public decimal? ScoreValue { get; set; }
    /// <summary>Nhận xét của người phỏng vấn. (SQL: Result_Note NVARCHAR(1000))</summary>
    public string? ResultNote { get; set; }
    /// <summary>Lý do sinh viên đề nghị đổi ca. (SQL: Reschedule_Reason NVARCHAR(500))</summary>
    public string? RescheduleReason { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public Application Application { get; set; } = null!;
    public ICollection<InterviewOrganizationMember> InterviewOrganizationMembers { get; set; } = new List<InterviewOrganizationMember>();
}
