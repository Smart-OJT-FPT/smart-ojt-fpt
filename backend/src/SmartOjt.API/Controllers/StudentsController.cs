using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("PROF")]
public sealed class StudentsController : BaseApiController
{
    private readonly IProfileService _profileService;

    public StudentsController(IProfileService profileService) => _profileService = profileService;

    /// <summary>FN-PROF-01: Xem hồ sơ sinh viên của tôi (UC-03, BR-AUTH-003).</summary>
    [HttpGet("students/me/profile")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<StudentProfileDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetMyStudentProfile(CancellationToken ct)
        => OkEnvelope(await _profileService.GetMyProfileAsync(GetCurrentUser(), ct), "Lấy hồ sơ sinh viên thành công.");

    /// <summary>FN-PROF-02: Cập nhật hồ sơ sinh viên (UC-03).</summary>
    [HttpPut("students/me/profile")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<StudentProfileDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> UpdateMyStudentProfile([FromBody] UpdateStudentProfileRequest request, CancellationToken ct)
        => OkEnvelope(await _profileService.UpdateMyProfileAsync(GetCurrentUser(), request, ct), "Cập nhật hồ sơ thành công.");

    /// <summary>FN-PROF-03: Tải lên CV PDF (UC-02, BR-STU-CV-001/002, BR-AI-PII-001).</summary>
    [HttpPost("students/me/cvs")]
    [Authorize(Policy = RolePolicies.Student)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<CvDto>), StatusCodes.Status201Created)]
    public async Task<IActionResult> UploadCv(IFormFile? file, CancellationToken ct)
    {
        if (file is null)
            throw new BusinessException(400, ErrorCodes.Validation, "Thiếu tệp CV (file).");

        await using var stream = file.OpenReadStream();
        var data = await _profileService.UploadCvAsync(GetCurrentUser(), stream, file.FileName, file.ContentType, file.Length, ct);
        return CreatedEnvelope(data, "Tải lên CV thành công.");
    }

    /// <summary>FN-PROF-04: Danh sách CV của tôi (UC-02).</summary>
    [HttpGet("students/me/cvs")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<CvDto>>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyCvs([FromQuery] int page = 1, [FromQuery] int pageSize = 20, CancellationToken ct = default)
        => OkEnvelope(await _profileService.ListMyCvsAsync(GetCurrentUser(), page, pageSize, ct), "Lấy danh sách CV thành công.");

    /// <summary>FN-PROF-05: Xóa mềm CV (UC-02, BR-STU-CV-003).</summary>
    [HttpDelete("students/me/cvs/{cvId:int}")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<DeleteCvResultDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> DeleteCvSoftDelete(int cvId, CancellationToken ct)
        => OkEnvelope(await _profileService.DeleteCvAsync(GetCurrentUser(), cvId, ct), "Đã xóa CV.");

    /// <summary>FN-PROF-06: Lấy URL ký tạm thời để xem CV PDF gốc (UC-02, UC-18, BR-AUTH-005).</summary>
    [HttpGet("cvs/{cvId:int}/signed-url")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<CvSignedUrlDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetCvSignedUrl(int cvId, CancellationToken ct)
        => OkEnvelope(await _profileService.GetCvSignedUrlAsync(GetCurrentUser(), cvId, ct), "Tạo URL xem CV thành công.");
}
