using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Offer (9 cột) — docs/06. Logical Data Model Specification.docx §3.17.
/// Lời mời cho một đơn (0..N, gửi lại được sau khi hết hạn). Offer ở trạng thái OFFERED hoặc ACCEPTED đang giữ chỗ (D1).
/// </summary>
public class Offer
{
    /// <summary>Mã định danh lời mời. (SQL: Offer_ID INT)</summary>
    public int OfferId { get; set; }
    /// <summary>Khóa ngoại tới Application(Application_ID): đơn nhận lời mời. (SQL: Application_ID INT)</summary>
    public int ApplicationId { get; set; }
    /// <summary>Điều kiện của lời mời hiển thị cho sinh viên. (SQL: Offer_Condition_Text NVARCHAR(1000))</summary>
    public string OfferConditionText { get; set; } = string.Empty;
    /// <summary>Thời điểm gửi lời mời. (SQL: Sent_At DATETIME2(7))</summary>
    public DateTime SentAt { get; set; }
    /// <summary>Hạn phản hồi (TTL). Quá hạn thì chuyển EXPIRED, tự trả chỉ tiêu. (SQL: Expires_At DATETIME2(7))</summary>
    public DateTime ExpiresAt { get; set; }
    /// <summary>Thời điểm sinh viên Accept hoặc Decline. (SQL: Responded_At DATETIME2(7))</summary>
    public DateTime? RespondedAt { get; set; }
    /// <summary>Trạng thái lời mời: OFFERED, ACCEPTED, DECLINED, EXPIRED, WITHDRAWN. Chủ sở hữu duy nhất của kết quả lời mời. (SQL: Offer_Status VARCHAR(15))</summary>
    public OfferStatus OfferStatus { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public Application Application { get; set; } = null!;
}
