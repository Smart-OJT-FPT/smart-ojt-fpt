using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.API.Contracts;
using SmartOjt.BLL.Common;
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
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    [ProducesResponseType(typeof(ErrorResponse), StatusCodes.Status401Unauthorized)]
    public IActionResult LogInWithGoogle([FromBody] GoogleLoginRequest request)
        => NotImplementedShell("FN-AUTH-01", "Log in with Google");

    /// <summary>FN-AUTH-02: Đăng nhập bằng FEID (MSSV + mật khẩu nội bộ) (UC-39, BR-AUTH-013).</summary>
    [HttpPost("auth/feid/login")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    [ProducesResponseType(typeof(ErrorResponse), StatusCodes.Status401Unauthorized)]
    public IActionResult LogInWithFeid([FromBody] FeidLoginRequest request)
        => NotImplementedShell("FN-AUTH-02", "Log in with FEID");

    /// <summary>FN-AUTH-03: Làm mới access token bằng refresh token rotation (UC-01, BR-AUTH-002).</summary>
    [HttpPost("auth/refresh")]
    [AllowAnonymous]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult RefreshAccessToken([FromBody] RefreshTokenRequest? request)
        => NotImplementedShell("FN-AUTH-03", "Refresh access token");

    /// <summary>FN-AUTH-04: Đăng xuất và thu hồi refresh token (UC-01).</summary>
    [HttpPost("auth/logout")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult LogOut()
        => NotImplementedShell("FN-AUTH-04", "Log out");

    /// <summary>FN-AUTH-05: Đổi mật khẩu FEID (bắt buộc ở lần đăng nhập đầu tiên) (UC-41, BR-AUTH-011/012).</summary>
    [HttpPost("auth/change-password")]
    [Authorize(Policy = RolePolicies.Student)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult ChangePassword([FromBody] ChangePasswordRequest request)
        => NotImplementedShell("FN-AUTH-05", "Change password");

    /// <summary>FN-AUTH-06: Lấy thông tin người dùng hiện tại (UC-01).</summary>
    [HttpGet("auth/me")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult GetCurrentUser()
        => NotImplementedShell("FN-AUTH-06", "Get current user");
}
