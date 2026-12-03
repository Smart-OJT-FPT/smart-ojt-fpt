using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng SystemConfig (8 cột) — docs/06. Logical Data Model Specification.docx §3.10.
/// Tham số vận hành toàn cục lưu dạng dòng (mã, giá trị), không phụ thuộc kỳ OJT. Admin chỉnh trực tiếp, không đặt cố định trong mã nguồn.
/// </summary>
public class SystemConfig
{
    /// <summary>Mã định danh tham số toàn cục. (SQL: System_Config_ID INT)</summary>
    public int SystemConfigId { get; set; }
    /// <summary>Khóa ngoại tới Account(Account_ID): Admin chỉnh giá trị gần nhất; NULL với giá trị seed ban đầu. (SQL: Updated_By_Account_ID INT)</summary>
    public int? UpdatedByAccountId { get; set; }
    /// <summary>Mã tham số, ví dụ POSTING_REQUIRES_ADMIN_APPROVAL, MAX_CV_FILE_SIZE_MB, RAG_MIN_SIMILARITY_SCORE. (SQL: Config_Code VARCHAR(60))</summary>
    public string ConfigCode { get; set; } = string.Empty;
    /// <summary>Giá trị tham số dạng văn bản, ép kiểu theo Value_Type. (SQL: Config_Value NVARCHAR(200))</summary>
    public string ConfigValue { get; set; } = string.Empty;
    /// <summary>Kiểu của giá trị: INT, DECIMAL, TEXT, BOOL. (SQL: Value_Type VARCHAR(10))</summary>
    public ConfigValueType ValueType { get; set; }
    /// <summary>Giải thích ý nghĩa tham số. (SQL: Description_Text NVARCHAR(300))</summary>
    public string? DescriptionText { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }
    /// <summary>Thời điểm cập nhật gần nhất của bản ghi. (SQL: Updated_At DATETIME2(7))</summary>
    public DateTime UpdatedAt { get; set; }

    public Account? UpdatedByAccount { get; set; }
}
