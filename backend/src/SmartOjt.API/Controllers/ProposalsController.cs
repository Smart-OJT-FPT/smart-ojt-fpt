using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("PRP")]
public sealed class ProposalsController : BaseApiController
{
    private readonly IEnterpriseProposalService _proposalService;

    public ProposalsController(IEnterpriseProposalService proposalService) => _proposalService = proposalService;

    /// <summary>Danh sách hồ sơ đề xuất doanh nghiệp OJT của sinh viên.</summary>
    [HttpGet("students/me/proposals")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<IReadOnlyList<EnterpriseProposalSummaryDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyProposals(CancellationToken ct)
        => OkEnvelope(await _proposalService.ListMyProposalsAsync(GetCurrentUser(), ct), "Lấy danh sách đề xuất doanh nghiệp thành công.");

    /// <summary>Tạo bản nháp hồ sơ đề xuất doanh nghiệp OJT.</summary>
    [HttpPost("students/me/proposals")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> CreateProposalDraft([FromBody] SaveEnterpriseProposalRequest request, CancellationToken ct)
        => CreatedEnvelope(await _proposalService.CreateDraftAsync(GetCurrentUser(), request, ct), "Tạo bản nháp đề xuất doanh nghiệp thành công.");

    /// <summary>Xem chi tiết hồ sơ đề xuất doanh nghiệp OJT (Sinh viên sở hữu hoặc Admin).</summary>
    [HttpGet("proposals/{proposalId:int}")]
    [Authorize(Policy = RolePolicies.StudentOrAdmin)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetProposalById(int proposalId, CancellationToken ct)
        => OkEnvelope(await _proposalService.GetProposalByIdAsync(GetCurrentUser(), proposalId, ct), "Lấy chi tiết đề xuất doanh nghiệp thành công.");

    /// <summary>Cập nhật hồ sơ đề xuất doanh nghiệp OJT (DRAFT hoặc NEED_SUPPLEMENT).</summary>
    [HttpPut("proposals/{proposalId:int}")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateProposal(int proposalId, [FromBody] SaveEnterpriseProposalRequest request, CancellationToken ct)
        => OkEnvelope(await _proposalService.UpdateProposalAsync(GetCurrentUser(), proposalId, request, ct), "Cập nhật hồ sơ đề xuất thành công.");

    /// <summary>Tải lên tài liệu đính kèm (Đơn đề xuất, MOU, Minh chứng).</summary>
    [HttpPost("proposals/{proposalId:int}/documents")]
    [Authorize(Policy = RolePolicies.Student)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<ProposalDocumentDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> UploadProposalDocument(
        int proposalId, [FromForm] string documentType, IFormFile? file, CancellationToken ct)
    {
        if (file is null)
            throw new BusinessException(400, ErrorCodes.Validation, "Thiếu tệp tài liệu (file).");

        await using var stream = file.OpenReadStream();
        var data = await _proposalService.UploadDocumentAsync(
            GetCurrentUser(), proposalId, documentType, stream, file.FileName, file.ContentType, file.Length, ct);
        return CreatedEnvelope(data, "Tải lên tài liệu thành công.");
    }

    /// <summary>Xóa tài liệu đính kèm khỏi hồ sơ đề xuất.</summary>
    [HttpDelete("proposals/{proposalId:int}/documents/{documentId:int}")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public async Task<IActionResult> DeleteProposalDocument(int proposalId, int documentId, CancellationToken ct)
    {
        await _proposalService.DeleteDocumentAsync(GetCurrentUser(), proposalId, documentId, ct);
        return OkEnvelope<object>(null, "Đã xóa tài liệu đính kèm.");
    }

    /// <summary>Lấy URL ký tạm thời để xem tài liệu đính kèm (Sinh viên sở hữu hoặc Admin).</summary>
    [HttpGet("proposals/{proposalId:int}/documents/{documentId:int}/signed-url")]
    [Authorize(Policy = RolePolicies.StudentOrAdmin)]
    [ProducesResponseType(typeof(ApiResponse<ProposalDocumentSignedUrlDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetProposalDocumentSignedUrl(int proposalId, int documentId, CancellationToken ct)
        => OkEnvelope(await _proposalService.GetDocumentSignedUrlAsync(GetCurrentUser(), proposalId, documentId, ct), "Tạo URL xem tài liệu thành công.");

    /// <summary>Nộp hồ sơ đề xuất doanh nghiệp OJT lên P. QHDN (tính SLA 7 ngày làm việc).</summary>
    [HttpPost("proposals/{proposalId:int}/submit")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> SubmitProposal(int proposalId, CancellationToken ct)
        => OkEnvelope(await _proposalService.SubmitProposalAsync(GetCurrentUser(), proposalId, ct), "Đã nộp hồ sơ đề xuất doanh nghiệp OJT.");

    /// <summary>Sinh viên rút hồ sơ đề xuất doanh nghiệp OJT.</summary>
    [HttpPost("proposals/{proposalId:int}/withdraw")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> WithdrawProposal(int proposalId, CancellationToken ct)
        => OkEnvelope(await _proposalService.WithdrawProposalAsync(GetCurrentUser(), proposalId, ct), "Đã rút hồ sơ đề xuất.");

    /// <summary>Admin P. QHDN xem danh sách hồ sơ đề xuất doanh nghiệp OJT.</summary>
    [HttpGet("admin/proposals")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<EnterpriseProposalSummaryDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> AdminListProposals(
        [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? status = null, [FromQuery] string? keyword = null, CancellationToken ct = default)
        => OkEnvelope(await _proposalService.AdminListProposalsAsync(page, pageSize, status, keyword, ct), "Lấy danh sách đề xuất doanh nghiệp thành công.");

    /// <summary>Admin P. QHDN thẩm định hồ sơ đề xuất (APPROVE / NEED_SUPPLEMENT / CONFIRM_HARDCOPY / REJECT).</summary>
    [HttpPatch("admin/proposals/{proposalId:int}/decision")]
    [Authorize(Policy = RolePolicies.Admin)]
    [ProducesResponseType(typeof(ApiResponse<EnterpriseProposalDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> AdminDecideProposal(int proposalId, [FromBody] AdminProposalDecisionRequest request, CancellationToken ct)
        => OkEnvelope(await _proposalService.AdminDecideProposalAsync(GetCurrentUser(), proposalId, request, ct), "Đã cập nhật kết quả thẩm định đề xuất.");
}
