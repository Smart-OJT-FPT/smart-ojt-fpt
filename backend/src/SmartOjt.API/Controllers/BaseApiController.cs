using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.BLL.Common;

namespace SmartOjt.API.Controllers;

[ApiController]
[Route("api/v1")]
[Produces("application/json")]
public abstract class BaseApiController : ControllerBase
{
    protected CurrentUserContext GetCurrentUser()
    {
        var sub = User.FindFirstValue(ClaimTypes.NameIdentifier)
                  ?? User.FindFirstValue(JwtRegisteredClaimNames.Sub);
        if (!int.TryParse(sub, out var accountId) || accountId <= 0)
            throw new BusinessException(401, ErrorCodes.Unauthorized, "Thiếu thông tin định danh người dùng.");

        var role = User.FindFirstValue(ClaimTypes.Role)
                   ?? User.FindFirstValue("role")
                   ?? string.Empty;

        int? orgId = int.TryParse(User.FindFirstValue("organizationId"), out var oid) ? oid : null;
        var ip = HttpContext.Connection.RemoteIpAddress?.ToString();
        return new CurrentUserContext(accountId, role, orgId, ip);
    }

    protected static IActionResult OkEnvelope<T>(T? data, string message = "Thao tác thực hiện thành công.")
        => new OkObjectResult(ApiResponse<T>.Ok(data, message));

    protected IActionResult CreatedEnvelope<T>(T? data, string message = "Tạo mới thành công.")
        => StatusCode(StatusCodes.Status201Created, ApiResponse<T>.Created(data, message));
}
