using SmartOjt.DAL.Enums;

namespace SmartOjt.DAL.Entities;

/// <summary>
/// Bảng Interview_OrganizationMember (4 cột) — docs/06. Logical Data Model Specification.docx §3.27.
/// Tách M:N Interview - OrganizationMember: hội đồng phỏng vấn. BR-05 kiểm tra trùng lịch người phỏng vấn trên bảng này.
/// </summary>
public class InterviewOrganizationMember
{
    /// <summary>Khóa chính tổ hợp 1/2, khóa ngoại tới Interview(Interview_ID). (SQL: Interview_ID INT)</summary>
    public int InterviewId { get; set; }
    /// <summary>Khóa chính tổ hợp 2/2, khóa ngoại tới OrganizationMember(Organization_Member_ID). (SQL: Organization_Member_ID INT)</summary>
    public int OrganizationMemberId { get; set; }
    /// <summary>Vai trò trong hội đồng: LEAD hoặc MEMBER. (SQL: Panel_Role VARCHAR(10))</summary>
    public PanelRole PanelRole { get; set; }
    /// <summary>Thời điểm tạo bản ghi trong cơ sở dữ liệu. (SQL: Created_At DATETIME2(7))</summary>
    public DateTime CreatedAt { get; set; }

    public Interview Interview { get; set; } = null!;
    public OrganizationMember OrganizationMember { get; set; } = null!;
}
