using Microsoft.AspNetCore.Mvc;
using SmartOjt.BLL.Common;

namespace SmartOjt.API.Controllers;

[ApiController]
[Route("api/v1")]
[Produces("application/json")]
public abstract class BaseApiController : ControllerBase
{
    protected IActionResult NotImplementedShell(string fnId, string description)
        => StatusCode(
            StatusCodes.Status501NotImplemented,
            new ErrorResponse(
                StatusCodes.Status501NotImplemented,
                ErrorCodes.NotImplemented,
                $"[{fnId}] Endpoint shell '{description}' chưa được cài đặt nghiệp vụ.",
                Array.Empty<ErrorDetail>(),
                HttpContext.TraceIdentifier));
}
