using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("OFR")]
public sealed class OffersController : BaseApiController
{
    private readonly IOfferService _offerService;

    public OffersController(IOfferService offerService) => _offerService = offerService;

    /// <summary>FN-OFR-01: Gửi lời mời thực tập (Offer) (UC-22, BR-REC-OFR-001..004).</summary>
    [HttpPost("applications/{applicationId:int}/offers")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<SendOfferResultDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> SendOffer(int applicationId, [FromBody] SendOfferRequest request, CancellationToken ct)
        => CreatedEnvelope(await _offerService.SendOfferAsync(GetCurrentUser(), applicationId, request, ct), "Gửi lời mời thực tập thành công.");

    /// <summary>FN-OFR-02: Thu hồi lời mời (Offer) đang OFFERED (UC-22, BR-REC-OFR-004).</summary>
    [HttpPost("offers/{offerId:int}/withdraw")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<WithdrawOfferResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> WithdrawOffer(int offerId, [FromBody] WithdrawOfferRequest? request, CancellationToken ct)
        => OkEnvelope(await _offerService.WithdrawOfferAsync(GetCurrentUser(), offerId, request, ct), "Thu hồi lời mời thành công.");

    /// <summary>FN-OFR-03: Danh sách Offer của sinh viên (UC-09).</summary>
    [HttpGet("students/me/offers")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<StudentOfferItemDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyOffers(CancellationToken ct)
        => OkEnvelope(await _offerService.ListMyOffersAsync(GetCurrentUser(), ct), "Lấy danh sách lời mời thành công.");

    /// <summary>Danh sách Offer đã gửi của đơn vị tiếp nhận.</summary>
    [HttpGet("organizations/me/offers")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListOrganizationOffers([FromQuery] int page = 1, [FromQuery] int pageSize = 20, CancellationToken ct = default)
        => OkEnvelope(await _offerService.ListOrganizationOffersAsync(GetCurrentUser(), page, pageSize, ct), "Lấy danh sách Offer của đơn vị thành công.");

    /// <summary>FN-OFR-04: Xem chi tiết Offer kèm đếm ngược TTL (UC-09, BR-STU-OFR-001).</summary>
    [HttpGet("offers/{offerId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<OfferDetailDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetOfferDetail(int offerId, CancellationToken ct)
        => OkEnvelope(await _offerService.GetOfferDetailAsync(GetCurrentUser(), offerId, ct), "Lấy chi tiết lời mời thành công.");

    /// <summary>FN-OFR-05: Chấp nhận Offer và chốt vị trí duy nhất (UC-09, UC-15, BR-01).</summary>
    [HttpPost("offers/{offerId:int}/accept")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<AcceptOfferResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> AcceptOffer(int offerId, CancellationToken ct)
        => OkEnvelope(await _offerService.AcceptOfferAsync(GetCurrentUser(), offerId, ct), "Chấp nhận lời mời và chốt vị trí OJT thành công.");

    /// <summary>FN-OFR-06: Từ chối Offer (UC-09, BR-STU-OFR-001/003).</summary>
    [HttpPost("offers/{offerId:int}/decline")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<DeclineOfferResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> DeclineOffer(int offerId, [FromBody] DeclineOfferRequest? request, CancellationToken ct)
        => OkEnvelope(await _offerService.DeclineOfferAsync(GetCurrentUser(), offerId, request, ct), "Từ chối lời mời thành công.");

    /// <summary>FN-OFR-07: Danh sách sinh viên đã xác nhận chốt vị trí tại đơn vị (UC-23).</summary>
    [HttpGet("organizations/me/confirmed-students")]
    [Authorize(Policy = RolePolicies.Recruiter)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<ConfirmedStudentDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListConfirmedStudents([FromQuery] int? termId = null, CancellationToken ct = default)
        => OkEnvelope(await _offerService.ListConfirmedStudentsAsync(GetCurrentUser(), termId, ct), "Lấy danh sách sinh viên đã xác nhận thành công.");
}
