using System.Text.Json;
using SmartOjt.BLL.Common;

namespace SmartOjt.API.Middlewares;

/// <summary>
/// Gắn CorrelationId cho mỗi request (docs/05 §2.2, docs/07 §2.1).
/// </summary>
public sealed class CorrelationIdMiddleware
{
    private const string HeaderName = "X-Correlation-Id";
    private readonly RequestDelegate _next;

    public CorrelationIdMiddleware(RequestDelegate next) => _next = next;

    public async Task InvokeAsync(HttpContext context)
    {
        var cid = context.Request.Headers[HeaderName].FirstOrDefault();
        if (string.IsNullOrWhiteSpace(cid))
            cid = Guid.NewGuid().ToString("N");

        context.TraceIdentifier = cid;
        context.Response.Headers[HeaderName] = cid;
        await _next(context);
    }
}

/// <summary>
/// Bắt toàn bộ ngoại lệ và trả về ErrorResponse chuẩn {statusCode, errorCode, message, details[], correlationId}
/// (docs/05 §2.2, docs/07 §2.1).
/// </summary>
public sealed class ExceptionHandlingMiddleware
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly RequestDelegate _next;
    private readonly ILogger<ExceptionHandlingMiddleware> _logger;

    public ExceptionHandlingMiddleware(RequestDelegate next, ILogger<ExceptionHandlingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await _next(context);
        }
        catch (BusinessException ex)
        {
            await WriteErrorAsync(context, ex.HttpStatus, ex.ErrorCode, ex.Message, ex.Details);
        }
        catch (NotImplementedException ex)
        {
            await WriteErrorAsync(context, StatusCodes.Status501NotImplemented, ErrorCodes.NotImplemented, ex.Message);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Unhandled exception. CorrelationId={CorrelationId}", context.TraceIdentifier);
            await WriteErrorAsync(context, StatusCodes.Status500InternalServerError, ErrorCodes.Internal, "Lỗi hệ thống. Vui lòng thử lại sau.");
        }
    }

    private static async Task WriteErrorAsync(
        HttpContext context,
        int statusCode,
        string errorCode,
        string message,
        IReadOnlyList<ErrorDetail>? details = null)
    {
        if (context.Response.HasStarted) return;
        context.Response.StatusCode = statusCode;
        context.Response.ContentType = "application/json; charset=utf-8";
        var payload = new ErrorResponse(statusCode, errorCode, message, details ?? Array.Empty<ErrorDetail>(), context.TraceIdentifier);
        await context.Response.WriteAsync(JsonSerializer.Serialize(payload, JsonOpts));
    }
}

/// <summary>
/// Chặn 100% endpoint nghiệp vụ nếu tài khoản FEID có pwd_change_req=true (docs/04 SEC-6, BR-AUTH-012).
/// Cho phép đi qua: /api/v1/auth/change-password, /api/v1/auth/logout, /api/v1/auth/me, /health.
/// </summary>
public sealed class MustChangePasswordMiddleware
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly RequestDelegate _next;

    public MustChangePasswordMiddleware(RequestDelegate next) => _next = next;

    public async Task InvokeAsync(HttpContext context)
    {
        if (context.User?.Identity?.IsAuthenticated == true)
        {
            var claim = context.User.FindFirst("pwd_change_req")?.Value;
            if (string.Equals(claim, "true", StringComparison.OrdinalIgnoreCase))
            {
                var path = context.Request.Path.Value ?? string.Empty;
                var allowed = path.StartsWith("/api/v1/auth/change-password", StringComparison.OrdinalIgnoreCase)
                    || path.StartsWith("/api/v1/auth/logout", StringComparison.OrdinalIgnoreCase)
                    || path.StartsWith("/api/v1/auth/me", StringComparison.OrdinalIgnoreCase)
                    || path.StartsWith("/health", StringComparison.OrdinalIgnoreCase);

                if (!allowed)
                {
                    context.Response.StatusCode = StatusCodes.Status403Forbidden;
                    context.Response.ContentType = "application/json; charset=utf-8";
                    var err = new ErrorResponse(
                        StatusCodes.Status403Forbidden,
                        ErrorCodes.AuthPasswordChangeRequired,
                        "Bạn phải đổi mật khẩu trước khi sử dụng hệ thống.",
                        Array.Empty<ErrorDetail>(),
                        context.TraceIdentifier);
                    await context.Response.WriteAsync(JsonSerializer.Serialize(err, JsonOpts));
                    return;
                }
            }
        }

        await _next(context);
    }
}
