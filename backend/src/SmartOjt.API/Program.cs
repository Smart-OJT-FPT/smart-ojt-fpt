using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi.Models;
using SmartOjt.API.Auth;
using SmartOjt.API.BackgroundJobs;
using SmartOjt.API.Hubs;
using SmartOjt.API.Middlewares;
using SmartOjt.BLL;

var builder = WebApplication.CreateBuilder(args);

// 0. Nạp cấu hình bí mật local (đều bị .gitignore chặn, không bao giờ up lên Git)
builder.Configuration
    .AddJsonFile("appsettings.Local.json", optional: true, reloadOnChange: true)
    .AddJsonFile($"appsettings.{builder.Environment.EnvironmentName}.local.json", optional: true, reloadOnChange: true);

var localEnvPairs = LoadLocalDotEnv(
    Path.Combine(builder.Environment.ContentRootPath, ".env"),
    Path.Combine(builder.Environment.ContentRootPath, ".env.local"),
    Path.GetFullPath(Path.Combine(builder.Environment.ContentRootPath, "..", "..", ".env")),
    Path.GetFullPath(Path.Combine(builder.Environment.ContentRootPath, "..", "..", ".env.local")));
if (localEnvPairs.Count > 0)
{
    builder.Configuration.AddInMemoryCollection(localEnvPairs);
}

// 1. Business Logic & Data Access (API -> BLL -> DAL)
builder.Services.AddBusinessLogic(builder.Configuration, builder.Environment.IsDevelopment());

// 2. Controllers + JSON camelCase + Enum string (docs/07 §2.1, FN_SCHEMA.md)
builder.Services.AddControllers()
    .ConfigureApiBehaviorOptions(o => o.InvalidModelStateResponseFactory = ctx =>
    {
        var details = ctx.ModelState.Where(kv => kv.Value is { Errors.Count: > 0 } && !(kv.Key == "request" && ctx.ModelState.Count > 1))
            .SelectMany(kv => kv.Value!.Errors.Select(e => new SmartOjt.BLL.Common.ErrorDetail(
                string.IsNullOrEmpty(kv.Key) || kv.Key == "$" ? null : char.ToLowerInvariant(kv.Key.TrimStart('$', '.')[0]) + kv.Key.TrimStart('$', '.')[1..],
                string.IsNullOrWhiteSpace(e.ErrorMessage) || e.ErrorMessage.StartsWith("The JSON value") || e.ErrorMessage.Contains("could not be converted") || e.ErrorMessage.StartsWith("A non-empty request body") || e.ErrorMessage.Contains("Path: $")
                    ? "Giá trị không hợp lệ hoặc thiếu." : e.ErrorMessage)))
            .ToList();
        return new Microsoft.AspNetCore.Mvc.ObjectResult(new SmartOjt.BLL.Common.ErrorResponse(400, SmartOjt.BLL.Common.ErrorCodes.Validation, "Dữ liệu gửi lên không hợp lệ.", details, ctx.HttpContext.TraceIdentifier)) { StatusCode = 400 };
    })
    .AddJsonOptions(opts =>
    {
        opts.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter());
        opts.JsonSerializerOptions.Converters.Add(new UtcDateTimeJsonConverter());
    });

builder.Services.AddSignalR();

// 3. CORS theo Cors__AllowedOrigins (docs/05 §2.2, §6.2)
var allowedOrigins = builder.Configuration["Cors:AllowedOrigins"]?
    .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
    ?? new[] { "http://localhost:5173" };

builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
        policy.WithOrigins(allowedOrigins)
              .AllowAnyHeader()
              .AllowAnyMethod()
              .AllowCredentials());
});

// 4. Stateless JWT Bearer + SignalR query token (docs/05 §2.2, docs/07 §2.5)
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer();

builder.Services.AddOptions<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme)
    .Configure<SmartOjt.BLL.Common.IJwtSigningKeyProvider>((options, keyProvider) =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true,
            ValidIssuer = keyProvider.Issuer,
            ValidAudience = keyProvider.Audience,
            IssuerSigningKey = keyProvider.SigningKey
        };
        options.Events = new JwtBearerEvents
        {
            OnMessageReceived = context =>
            {
                var accessToken = context.Request.Query["access_token"];
                var path = context.HttpContext.Request.Path;
                if (!string.IsNullOrEmpty(accessToken) && path.StartsWithSegments("/api/v1/hubs/notifications"))
                {
                    context.Token = accessToken;
                }
                return Task.CompletedTask;
            }
        };
    });

// 5. Role Policies khớp Account.Account_Role
builder.Services.AddAuthorization(options =>
{
    options.AddPolicy(RolePolicies.Student, p => p.RequireRole(RolePolicies.Student));
    options.AddPolicy(RolePolicies.Recruiter, p => p.RequireRole(RolePolicies.Recruiter));
    options.AddPolicy(RolePolicies.Admin, p => p.RequireRole(RolePolicies.Admin));
    options.AddPolicy(RolePolicies.StudentOrRecruiter, p => p.RequireRole(RolePolicies.Student, RolePolicies.Recruiter));
    options.AddPolicy(RolePolicies.StudentOrAdmin, p => p.RequireRole(RolePolicies.Student, RolePolicies.Admin));
    options.AddPolicy(RolePolicies.AuthenticatedAll, p => p.RequireRole(RolePolicies.Student, RolePolicies.Recruiter, RolePolicies.Admin));
});

// 6. Background Jobs (FN-SYS-01..05, docs/05 §4.1)
builder.Services.AddHostedService<ExpirePostingsJob>();
builder.Services.AddHostedService<ExpireOffersJob>();
builder.Services.AddHostedService<ReminderJob>();
builder.Services.AddHostedService<NoResponseEscalationJob>();
builder.Services.AddHostedService<NotificationDispatchJob>();

// 7. OpenAPI / Swagger (tắt ở Production theo docs/05 §1.2)
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(c =>
{
    c.SwaggerDoc("v1", new OpenApiInfo
    {
        Title = "SmartOJT Core Platform API",
        Version = "1.0.0",
        Description = "API shell đồng bộ với docs/07. API Specification.docx & docs/08. OpenAPI Specification.yaml (84 HTTP endpoints + SignalR NotificationHub)."
    });

    c.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Description = "JWT Authorization header: Bearer {accessToken}",
        Name = "Authorization",
        In = ParameterLocation.Header,
        Type = SecuritySchemeType.Http,
        Scheme = "bearer",
        BearerFormat = "JWT"
    });
    c.AddSecurityRequirement(new OpenApiSecurityRequirement
    {
        {
            new OpenApiSecurityScheme
            {
                Reference = new OpenApiReference { Type = ReferenceType.SecurityScheme, Id = "Bearer" }
            },
            Array.Empty<string>()
        }
    });
});

var app = builder.Build();

// Middleware Pipeline theo đúng thứ tự docs/05 §2.2
app.UseMiddleware<ExceptionHandlingMiddleware>();
app.UseForwardedHeaders(new ForwardedHeadersOptions
{
    ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto
});
app.UseMiddleware<CorrelationIdMiddleware>();
app.UseCors();

if (!app.Environment.IsProduction())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseAuthentication();
app.UseAuthorization();
app.UseMiddleware<MustChangePasswordMiddleware>();

app.MapControllers();
app.MapHub<NotificationHub>("/api/v1/hubs/notifications");

app.Run();

static Dictionary<string, string?> LoadLocalDotEnv(params string[] paths)
{
    var result = new Dictionary<string, string?>(StringComparer.OrdinalIgnoreCase);
    foreach (var path in paths)
    {
        if (!File.Exists(path)) continue;
        foreach (var rawLine in File.ReadAllLines(path))
        {
            var line = rawLine.Trim();
            if (string.IsNullOrEmpty(line) || line.StartsWith('#')) continue;
            var sep = line.IndexOf('=');
            if (sep <= 0) continue;
            var key = line[..sep].Trim().Replace("__", ":");
            var value = line[(sep + 1)..].Trim().Trim('"').Trim('\'');
            if (Environment.GetEnvironmentVariable(key.Replace(":", "__")) is null)
            {
                result[key] = value;
            }
        }
    }
    return result;
}

public partial class Program { }

internal sealed class UtcDateTimeJsonConverter : JsonConverter<DateTime>
{
    public override DateTime Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
    {
        var dt = reader.GetDateTime();
        return dt.Kind == DateTimeKind.Unspecified ? DateTime.SpecifyKind(dt, DateTimeKind.Utc) : dt.ToUniversalTime();
    }

    public override void Write(Utf8JsonWriter writer, DateTime value, JsonSerializerOptions options)
    {
        var utc = value.Kind == DateTimeKind.Unspecified
            ? DateTime.SpecifyKind(value, DateTimeKind.Utc)
            : value.ToUniversalTime();
        writer.WriteStringValue(utc);
    }
}
