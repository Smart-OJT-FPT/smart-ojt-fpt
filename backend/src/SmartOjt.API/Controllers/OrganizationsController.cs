using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("ORG")]
public sealed class OrganizationsController : BaseApiController
{
    private readonly IOrganizationService _orgService;

    public OrganizationsController(IOrganizationService orgService) => _orgService = orgService;

    /// <summary>FN-ORG-01: Đăng ký đơn vị tiếp nhận chờ Admin duyệt (UC-38, BR-ADM-ORG-001).</summary>
    [HttpPost("organizations/registrations")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<RegisterOrganizationResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> RegisterOrganization([FromBody] RegisterOrganizationRequest request, CancellationToken ct)
        => CreatedEnvelope(await _orgService.RegisterOrganizationAsync(request, ct), "Đăng ký đơn vị thành công. Hồ sơ đang chờ Quản trị viên phê duyệt.");

    /// <summary>FN-ORG-02: Xem hồ sơ đơn vị của tôi (UC-17, BR-AUTH-004).</summary>
    [HttpGet("organizations/me")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<OrganizationProfileDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetMyOrganizationProfile(CancellationToken ct)
        => OkEnvelope(await _orgService.GetMyOrganizationAsync(GetCurrentUser(), ct), "Lấy thông tin đơn vị thành công.");

    /// <summary>FN-ORG-03: Cập nhật hồ sơ đơn vị (UC-17, BR-AUTH-004).</summary>
    [HttpPut("organizations/me")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<UpdateOrganizationResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateMyOrganizationProfile([FromBody] UpdateOrganizationProfileRequest request, CancellationToken ct)
        => OkEnvelope(await _orgService.UpdateMyOrganizationAsync(GetCurrentUser(), request, ct), "Cập nhật hồ sơ đơn vị thành công.");

    /// <summary>FN-ORG-04: Danh sách thành viên / người phỏng vấn của đơn vị (UC-20).</summary>
    [HttpGet("organizations/me/members")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<OrganizationMemberDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListOrganizationMembers([FromQuery] bool? isActive = null, CancellationToken ct = default)
        => OkEnvelope(await _orgService.ListMembersAsync(GetCurrentUser(), isActive, ct), "Lấy danh sách thành viên đơn vị thành công.");

    /// <summary>FN-ORG-05: Thêm thành viên / người phỏng vấn (UC-20).</summary>
    [HttpPost("organizations/me/members")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<OrganizationMemberDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> AddOrganizationMember([FromBody] AddOrganizationMemberRequest request, CancellationToken ct)
        => CreatedEnvelope(await _orgService.AddMemberAsync(GetCurrentUser(), request, ct), "Thêm thành viên đơn vị thành công.");

    /// <summary>FN-ORG-06: Cập nhật / vô hiệu hóa thành viên (UC-20).</summary>
    [HttpPut("organizations/me/members/{memberId:int}")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<OrganizationMemberDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateOrganizationMember(int memberId, [FromBody] UpdateOrganizationMemberRequest request, CancellationToken ct)
        => OkEnvelope(await _orgService.UpdateMemberAsync(GetCurrentUser(), memberId, request, ct), "Cập nhật thành viên đơn vị thành công.");
}
