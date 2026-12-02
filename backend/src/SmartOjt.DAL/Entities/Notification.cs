using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Notification (16 cột) — docs/06. Logical Data Model Specification.docx §3.23.
/// Một thực thể cho mọi kênh (in-app, email, push). Deduplication_Key chống gửi trùng; không cần bảng outbox riêng.
/// </summary>
public class Notification
{
    /// <summary>Mã định danh thông báo. (SQL: Notification_ID BIGINT)</summary>
    public long NotificationId { get; set; }
    /// <summary>Khóa ngoại tới Account(Account_ID): người nhận thông báo. (SQL: Account_ID INT)</summary>
    public int AccountId { get; set; }
    /// <summary>Kênh gửi: IN_APP, EMAIL, PUSH. (SQL: Notification_Channel VARCHAR(10))</summary>
    public NotificationChannel NotificationChannel { get; set; }
    /// <summary>Loại thông báo: INTERVIEW_REMINDER, OFFER_REMINDER, STATUS_CHANGED, OFFER_RECEIVED, OFFER_EXPIRED... (SQL: Notification_Type VARCHAR(40))</summary>
    public string NotificationType { get; set; } = string.Empty;
    /// <summary>Loại đối tượng liên quan: APPLICATION, INTERVIEW, OFFER, JOB_POSTING (tham chiếu đa hình, không có khóa ngoại). (SQL: Related_Entity_Type VARCHAR(30))</summary>
    public string? RelatedEntityType { get; set; }
    /// <summary>Mã đối tượng liên quan, đi cùng Related_Entity_Type. (SQL: Related_Entity_ID BIGINT)</summary>
    public long? RelatedEntityId { get; set; }
    /// <summary>Tiêu đề thông báo. (SQL: Title_Text NVARCHAR(200))</summary>
    public string TitleText { get; set; } = string.Empty;
    /// <summary>Nội dung thông báo. (SQL: Body_Text NVARCHAR(1000))</summary>
    public string BodyText { get; set; } = string.Empty;
    /// <summary>Khóa chống gửi trùng, ví dụ INTERVIEW_REMINDER:{Interview_ID}:24H. (SQL: Deduplication_Key VARCHAR(200))</summary>
    public string DeduplicationKey { get; set; } = string.Empty;
    /// <summary>Thời điểm dự kiến gửi (nhắc 24 giờ và 1 giờ trước sự kiện). (SQL: Scheduled_At DATETIME2(7))</summary>
    public DateTime ScheduledAt { get; set; }
    /// <summary>Thời điểm gửi thực tế; NULL khi chưa gửi. (SQL: Sent_At DATETIME2(7))</summary>
    public DateTime? SentAt { get; set; }
    /// <summary>Thời điểm người nhận đọc (kênh trong ứng dụng). (SQL: Read_At DATETIME2(7))</summary>
    public DateTime? ReadAt { get; set; }
    /// <summary>Trạng thái gửi: PENDING, SENT, FAILED. (SQL: Delivery_Status VARCHAR(10))</summary>
    public NotificationDeliveryStatus DeliveryStatus { get; set; }
    /// <summary>Số lần đã thử gửi lại. (SQL: Retry_Count INT)</summary>
    public int RetryCount { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }
}
