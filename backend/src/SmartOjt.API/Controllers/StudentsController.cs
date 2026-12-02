using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("PROF")]
public sealed class StudentsController : BaseApiController
{
    private readonly IProfileService _profileService;

    public StudentsController(IProfileService profileService) => _profileService = profileService;

    /// <summary>FN-PROF-01: Xem hồ sơ sinh viên và điều kiện OJT kỳ hiện tại (UC-03, SV-02, BR-10).</summary>
    [HttpGet("students/me/profile")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetMyStudentProfile()
        => NotImplementedShell("FN-PROF-01", "Get my student profile");

    /// <summary>FN-PROF-02: Cập nhật hồ sơ cá nhân sinh viên (UC-03, SV-02).</summary>
    [HttpPut("students/me/profile")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult UpdateMyStudentProfile([FromBody] UpdateStudentProfileRequest request)
        => NotImplementedShell("FN-PROF-02", "Update my student profile");

    /// <summary>FN-PROF-03: Tải lên CV PDF (&lt;= 10MB, tên MSSV_HỌ VÀ TÊN) (UC-02, SV-01, BR-STU-CV-001/002).</summary>
    [HttpPost("students/me/cvs")]
    [Authorize(Policy = RolePolicies.Student)]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status201Created)]
    public IActionResult UploadCv(IFormFile file)
        => NotImplementedShell("FN-PROF-03", "Upload CV");

    /// <summary>FN-PROF-04: Danh sách CV chưa xóa mềm của sinh viên (UC-02, SV-01).</summary>
    [HttpGet("students/me/cvs")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ListMyCvs()
        => NotImplementedShell("FN-PROF-04", "List my CVs");

    /// <summary>FN-PROF-05: Xóa mềm CV (UC-02, SV-01, BR-STU-CV-003).</summary>
    [HttpDelete("students/me/cvs/{cvId:int}")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult DeleteCv([FromRoute] int cvId)
        => NotImplementedShell("FN-PROF-05", "Delete CV (soft delete)");

    /// <summary>FN-PROF-06: Lấy signed URL tạm thời để xem bản CV gốc (UC-02, UC-18, BR-06, BR-08).</summary>
    [HttpGet("cvs/{cvId:int}/signed-url")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetCvSignedUrl([FromRoute] int cvId)
        => NotImplementedShell("FN-PROF-06", "Get CV signed URL");
}
