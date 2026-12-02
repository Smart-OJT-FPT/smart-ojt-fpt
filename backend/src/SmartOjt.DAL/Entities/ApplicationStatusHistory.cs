using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng ApplicationStatusHistory (7 cột) — docs/06. Logical Data Model Specification.docx §3.15.
/// Mỗi lần đổi giai đoạn của đơn: từ, sang, ai đổi, lúc nào, lý do. Bảng bất biến, chỉ thêm dòng.
/// </summary>
public class ApplicationStatusHistory
{
    /// <summary>Mã định danh dòng lịch sử. (SQL: Application_Status_History_ID BIGINT)</summary>
    public long ApplicationStatusHistoryId { get; set; }
    /// <summary>Khóa ngoại tới Application(Application_ID): đơn có thay đổi trạng thái. (SQL: Application_ID INT)</summary>
    public int ApplicationId { get; set; }
    /// <summary>Trạng thái trước, cùng tập giá trị với Application_Status; NULL ở dòng khởi tạo đơn. (SQL: From_Status VARCHAR(25))</summary>
    public ApplicationStatus? FromStatus { get; set; }
    /// <summary>Trạng thái sau, cùng tập giá trị với Application_Status. (SQL: To_Status VARCHAR(25))</summary>
    public ApplicationStatus ToStatus { get; set; }
    /// <summary>Mã tài khoản thực hiện đổi; NULL nghĩa là hệ thống tự đổi (D11). Tham chiếu logic tới Account, không vẽ quan hệ. (SQL: Changed_By_Account_ID INT)</summary>
    public int? ChangedByAccountId { get; set; }
    /// <summary>Lý do đổi trạng thái (ví dụ đơn bị vô hiệu do sinh viên đã chốt vị trí khác). (SQL: Change_Reason NVARCHAR(500))</summary>
    public string? ChangeReason { get; set; }
    /// <summary>Thời điểm đổi trạng thái, dùng dựng dòng thời gian của đơn. (SQL: Changed_At DATETIME2(7))</summary>
    public DateTime ChangedAt { get; set; }
}
