using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng TermSetting (8 cột) — docs/06. Logical Data Model Specification.docx §3.9.
/// Tham số theo kỳ lưu dạng dòng (mã, giá trị): đổi quyết định không phải đổi schema. Tham số toàn cục nằm ở SystemConfig.
/// </summary>
public class TermSetting
{
    /// <summary>Mã định danh tham số. (SQL: Term_Setting_ID INT)</summary>
    public int TermSettingId { get; set; }
    /// <summary>Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ áp dụng tham số. (SQL: Ojt_Term_ID INT)</summary>
    public int OjtTermId { get; set; }
    /// <summary>Mã tham số, ví dụ MAX_CONCURRENT_APPLICATIONS (BR-02), OFFER_TTL_HOURS (BR-04), REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS (SYS-01, SYS-02). (SQL: Setting_Code VARCHAR(50))</summary>
    public string SettingCode { get; set; } = string.Empty;
    /// <summary>Giá trị tham số dạng văn bản, ép kiểu theo Value_Type. (SQL: Setting_Value NVARCHAR(200))</summary>
    public string SettingValue { get; set; } = string.Empty;
    /// <summary>Kiểu của giá trị: INT, DECIMAL, TEXT, BOOL. (SQL: Value_Type VARCHAR(10))</summary>
    public ConfigValueType ValueType { get; set; }
    /// <summary>Giải thích ý nghĩa tham số. (SQL: Description_Text NVARCHAR(300))</summary>
    public string? DescriptionText { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public OjtTerm OjtTerm { get; set; } = null!;
}
