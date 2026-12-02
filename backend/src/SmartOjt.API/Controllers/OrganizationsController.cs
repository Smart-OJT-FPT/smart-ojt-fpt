using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("ORG")]
public sealed class OrganizationsController : BaseApiController
{
    private readonly IOrganizationService _organizationService;

    public OrganizationsController(IOrganizationService organizationService) => _organizationService = organizationService;

    /// <summary>FN-ORG-01: Đăng ký đơn vị tiếp nhận qua Google OAuth (chờ Admin duyệt) (UC-38, DN-01, BR-07).</summary>
    [HttpPost("organizations/registrations")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult RegisterOrganization([FromBody] RegisterOrganizationRequest request)
        => NotImplementedShell("FN-ORG-01", "Register organization");

    /// <summary>FN-ORG-02: Xem hồ sơ đơn vị của Recruiter hiện tại (UC-17, DN-01, BR-07).</summary>
    [HttpGet("organizations/me")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetMyOrganizationProfile()
        => NotImplementedShell("FN-ORG-02", "Get my organization profile");

    /// <summary>FN-ORG-03: Cập nhật hồ sơ đơn vị (UC-17, DN-01).</summary>
    [HttpPut("organizations/me")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateMyOrganizationProfile([FromBody] UpdateOrganizationRequest request)
        => NotImplementedShell("FN-ORG-03", "Update my organization profile");

    /// <summary>FN-ORG-04: Danh sách thành viên / người phỏng vấn của đơn vị (UC-20, DN-06, BR-06).</summary>
    [HttpGet("organizations/me/members")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ListOrganizationMembers()
        => NotImplementedShell("FN-ORG-04", "List organization members");

    /// <summary>FN-ORG-05: Thêm thành viên / người phỏng vấn (Account có thể null) (UC-20, DN-06).</summary>
    [HttpPost("organizations/me/members")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult AddOrganizationMember([FromBody] AddOrganizationMemberRequest request)
        => NotImplementedShell("FN-ORG-05", "Add organization member");

    /// <summary>FN-ORG-06: Cập nhật hoặc vô hiệu hóa thành viên đơn vị (UC-20, DN-06).</summary>
    [HttpPut("organizations/me/members/{memberId:int}")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateOrganizationMember([FromRoute] int memberId, [FromBody] UpdateOrganizationMemberRequest request)
        => NotImplementedShell("FN-ORG-06", "Update organization member");
}
