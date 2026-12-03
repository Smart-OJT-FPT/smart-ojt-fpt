using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("AUTH")]
public sealed class AuthController : BaseApiController
{
    private readonly IAuthService _authService;

    public AuthController(IAuthService authService) => _authService = authService;

    /// <summary>FN-AUTH-01: Đăng nhập bằng Google OAuth 2.0 (UC-01, UC-38, DN-01, BR-07).</summary>
    [HttpPost("auth/google")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<GoogleLoginResultDto>), StatusCodes.Status200OK)]
    [ProducesResponseType(typeof(ErrorResponse), StatusCodes.Status401Unauthorized)]
    public async Task<IActionResult> LogInWithGoogle([FromBody] GoogleLoginRequest request, CancellationToken ct)
    {
        var ip = HttpContext.Connection.RemoteIpAddress?.ToString();
        var data = await _authService.LogInWithGoogleAsync(request, ip, ct);
        return OkEnvelope(data, data.RegistrationRequired ? "Tài khoản chưa tồn tại; cần đăng ký đơn vị." : "Đăng nhập thành công.");
    }

    /// <summary>BR-AUTH-007: đăng nhập nhanh ở môi trường Development (phục vụ prototype/local dev).</summary>
    [HttpPost("auth/dev-login")]
    [AllowAnonymous]
    [ApiExplorerSettings(IgnoreApi = true)]
    public async Task<IActionResult> DevLogin([FromBody] DevLoginRequest request, [FromServices] IWebHostEnvironment env, CancellationToken ct)
    {
        if (!env.IsDevelopment()) return NotFound();
        return OkEnvelope(await _authService.DevLoginAsync(request.Email, ct), "Đăng nhập thành công.");
    }

    /// <summary>FN-AUTH-02: Đăng nhập bằng FEID (MSSV + mật khẩu nội bộ) (UC-39, BR-AUTH-013).</summary>
    [HttpPost("auth/feid/login")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<FeidLoginResultDto>), StatusCodes.Status200OK)]
    [ProducesResponseType(typeof(ErrorResponse), StatusCodes.Status401Unauthorized)]
    public async Task<IActionResult> LogInWithFeid([FromBody] FeidLoginRequest request, CancellationToken ct)
    {
        var ip = HttpContext.Connection.RemoteIpAddress?.ToString();
        var data = await _authService.LogInWithFeidAsync(request, ip, ct);
        return OkEnvelope(data, "Đăng nhập thành công.");
    }

    /// <summary>FN-AUTH-03: Làm mới access token bằng refresh token rotation (UC-01, BR-AUTH-002).</summary>
    [HttpPost("auth/refresh")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<TokenPairDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> RefreshAccessToken([FromBody] RefreshTokenRequest request, CancellationToken ct)
    {
        var data = await _authService.RefreshAccessTokenAsync(request, ct);
        return OkEnvelope(data, "Làm mới phiên đăng nhập thành công.");
    }

    /// <summary>FN-AUTH-04: Đăng xuất và thu hồi refresh token (UC-01).</summary>
    [HttpPost("auth/logout")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<string>), StatusCodes.Status200OK)]
    public async Task<IActionResult> LogOut([FromBody] LogOutRequest request, CancellationToken ct)
    {
        await _authService.LogOutAsync(GetCurrentUser(), request, ct);
        return OkEnvelope<string>(null, "Đăng xuất thành công.");
    }

    /// <summary>FN-AUTH-05: Đổi mật khẩu FEID (bắt buộc ở lần đăng nhập đầu tiên) (UC-41, BR-AUTH-011/012).</summary>
    [HttpPost("auth/change-password")]
    [Authorize(Policy = RolePolicies.StudentOrRecruiter)]
    [ProducesResponseType(typeof(ApiResponse<TokenPairDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ChangePassword([FromBody] ChangePasswordRequest request, CancellationToken ct)
    {
        var data = await _authService.ChangePasswordAsync(GetCurrentUser(), request, ct);
        return OkEnvelope(data, "Đổi mật khẩu thành công.");
    }

    /// <summary>FN-AUTH-06: Lấy thông tin người dùng hiện tại (UC-01).</summary>
    [HttpGet("auth/me")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<CurrentUserDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> GetCurrentUserInfo(CancellationToken ct)
    {
        var data = await _authService.GetCurrentUserAsync(GetCurrentUser(), ct);
        return OkEnvelope(data, "Lấy thông tin người dùng thành công.");
    }
}
