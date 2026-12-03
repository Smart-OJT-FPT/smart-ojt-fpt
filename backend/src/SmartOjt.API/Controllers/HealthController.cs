using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

/// <summary>
/// Endpoint kiểm tra tình trạng kết nối SQL Server và Redis (docs/04 AVL-2, docs/05 §10).
/// </summary>
[ApiController]
[AllowAnonymous]
public sealed class HealthController : ControllerBase
{
    private readonly IHealthCheckService _health;

    public HealthController(IHealthCheckService health) => _health = health;

    [HttpGet("/health")]
    public async Task<IActionResult> GetHealth(CancellationToken cancellationToken)
    {
        var (sqlHealthy, redisHealthy) = await _health.CheckDependenciesAsync(cancellationToken);
        var payload = new
        {
            status = sqlHealthy ? "healthy" : "unhealthy",
            sqlServer = sqlHealthy ? "connected" : "disconnected",
            redis = redisHealthy ? "connected" : "disconnected"
        };
        return sqlHealthy ? Ok(payload) : StatusCode(StatusCodes.Status503ServiceUnavailable, payload);
    }
}
