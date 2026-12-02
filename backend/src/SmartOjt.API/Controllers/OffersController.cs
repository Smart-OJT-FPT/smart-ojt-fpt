using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("OFR")]
public sealed class OffersController : BaseApiController
{
    private readonly IOfferService _offerService;

    public OffersController(IOfferService offerService) => _offerService = offerService;

    /// <summary>FN-OFR-01: Gửi lời mời (Offer) kèm TTL cho đơn INTERVIEWED_PASSED (UC-22, DN-08, BR-04).</summary>
    [HttpPost("applications/{applicationId:int}/offers")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult SendOffer([FromRoute] int applicationId, [FromBody] SendOfferRequest request)
        => NotImplementedShell("FN-OFR-01", "Send offer");

    /// <summary>FN-OFR-02: Recruiter thu hồi Offer đang hiệu lực (UC-22, DN-08, BR-04).</summary>
    [HttpPost("offers/{offerId:int}/withdraw")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult WithdrawOffer([FromRoute] int offerId)
        => NotImplementedShell("FN-OFR-02", "Withdraw offer");

    /// <summary>FN-OFR-03: Danh sách Offer của sinh viên (UC-09, SV-09, BR-04).</summary>
    [HttpGet("students/me/offers")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListMyOffers([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-OFR-03", "List my offers");

    /// <summary>FN-OFR-04: Chi tiết Offer kèm đồng hồ đếm ngược TTL (UC-09, SV-09, BR-04, BR-06).</summary>
    [HttpGet("offers/{offerId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetOfferDetail([FromRoute] int offerId)
        => NotImplementedShell("FN-OFR-04", "Get offer detail");

    /// <summary>FN-OFR-05: Sinh viên Accept Offer - chốt 1 vị trí duy nhất (UC-09, UC-15, SV-10, BR-01, BR-04).</summary>
    [HttpPost("offers/{offerId:int}/accept")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult AcceptOffer([FromRoute] int offerId)
        => NotImplementedShell("FN-OFR-05", "Accept offer");

    /// <summary>FN-OFR-06: Sinh viên Decline Offer (UC-09, SV-10, BR-04).</summary>
    [HttpPost("offers/{offerId:int}/decline")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult DeclineOffer([FromRoute] int offerId)
        => NotImplementedShell("FN-OFR-06", "Decline offer");

    /// <summary>FN-OFR-07: Danh sách sinh viên đã xác nhận (ACCEPTED) của đơn vị (UC-23, DN-09, BR-06).</summary>
    [HttpGet("organizations/me/confirmed-students")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListConfirmedStudents([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-OFR-07", "List confirmed students");
}
