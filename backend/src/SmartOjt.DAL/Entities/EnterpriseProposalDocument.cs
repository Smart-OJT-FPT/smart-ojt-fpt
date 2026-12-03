using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng EnterpriseProposalDocument (9 cột) — Tài liệu đính kèm hồ sơ đề xuất doanh nghiệp OJT.
/// </summary>
public class EnterpriseProposalDocument
{
    /// <summary>Mã định danh tài liệu đề xuất. (SQL: Proposal_Document_ID INT)</summary>
    public int ProposalDocumentId { get; set; }
    /// <summary>Khóa ngoại tới EnterpriseProposal(Enterprise_Proposal_ID). (SQL: Enterprise_Proposal_ID INT)</summary>
    public int EnterpriseProposalId { get; set; }
    /// <summary>Loại tài liệu: PROPOSAL_FORM, MOU, EVIDENCE. (SQL: Document_Type VARCHAR(25))</summary>
    public ProposalDocumentType DocumentType { get; set; }
    /// <summary>Tên tệp gốc. (SQL: Original_File_Name NVARCHAR(255))</summary>
    public string OriginalFileName { get; set; } = string.Empty;
    /// <summary>URL lưu trữ tệp. (SQL: Storage_Url VARCHAR(500))</summary>
    public string StorageUrl { get; set; } = string.Empty;
    /// <summary>Public ID trên dịch vụ lưu trữ (nếu có). (SQL: Storage_Public_Id VARCHAR(255))</summary>
    public string? StoragePublicId { get; set; }
    /// <summary>MIME type của tệp. (SQL: Content_Type VARCHAR(100))</summary>
    public string ContentType { get; set; } = string.Empty;
    /// <summary>Dung lượng tệp tính bằng byte (1–10MB). (SQL: File_Size_Byte BIGINT)</summary>
    public long FileSizeByte { get; set; }
    /// <summary>Thời điểm tải lên. (SQL: Uploaded_At DATETIME2(7))</summary>
    public DateTime UploadedAt { get; set; }

    public EnterpriseProposal EnterpriseProposal { get; set; } = null!;
}
