using System.IdentityModel.Tokens.Jwt;
using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.IdentityModel.Tokens;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.IntegrationTests;

public class JwtAuthVerificationTests : IClassFixture<SmartOjtWebFactory>
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly SmartOjtWebFactory _factory;

    public JwtAuthVerificationTests(SmartOjtWebFactory factory) => _factory = factory;

    [Fact]
    public async Task JwtConfiguredSecret_SignsValidToken_AcceptsAuthorized_RejectsTamperedOrMissing()
    {
        using var client = _factory.CreateClient();
        var config = _factory.Services.GetRequiredService<IConfiguration>();
        var secret = config["Jwt:Secret"];
        Assert.False(string.IsNullOrWhiteSpace(secret));
        Assert.True(secret!.Length >= 32);

        // Seed active account
        int accountId;
        var now = DateTime.UtcNow;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var acc = new Account
            {
                Email = "jwt.verify@fpt.edu.vn",
                DisplayName = "JWT Verify User",
                LoginProvider = LoginProvider.FEID,
                FeidUsername = "SE189999",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("JwtTest123"),
                IsPasswordChangeRequired = false,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.Add(acc);
            await db.SaveChangesAsync();
            accountId = acc.AccountId;
        }

        // 1. Missing token -> 401 Unauthorized
        var noAuthRes = await client.GetAsync("/api/v1/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, noAuthRes.StatusCode);

        // 2. Real FEID login -> gets real HS256 JWT signed by Jwt:Secret
        var loginRes = await client.PostAsJsonAsync("/api/v1/auth/feid/login", new FeidLoginRequest("SE189999", "JwtTest123"));
        Assert.Equal(HttpStatusCode.OK, loginRes.StatusCode);
        var loginEnv = await loginRes.Content.ReadFromJsonAsync<ApiResponse<FeidLoginResultDto>>(JsonOpts);
        var accessToken = loginEnv!.Data!.AccessToken;

        // Verify token signature & claims independently using Jwt:Secret from appsettings.Development.json
        var handler = new JwtSecurityTokenHandler();
        var principal = handler.ValidateToken(accessToken, new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidIssuer = config["Jwt:Issuer"] ?? "SmartOjt.API",
            ValidateAudience = true,
            ValidAudience = config["Jwt:Audience"] ?? "SmartOjt.Client",
            ValidateIssuerSigningKey = true,
            IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(secret)),
            ValidateLifetime = true
        }, out _);
        Assert.NotNull(principal);

        // 3. Call protected endpoint with real JWT -> 200 OK
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", accessToken);
        var meRes = await client.GetAsync("/api/v1/auth/me");
        Assert.Equal(HttpStatusCode.OK, meRes.StatusCode);
        var meEnv = await meRes.Content.ReadFromJsonAsync<ApiResponse<CurrentUserDto>>(JsonOpts);
        Assert.Equal(accountId, meEnv!.Data!.AccountId);

        // 4. Tampered token -> 401 Unauthorized
        var tampered = accessToken[..^4] + "XXXX";
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", tampered);
        var tamperedRes = await client.GetAsync("/api/v1/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, tamperedRes.StatusCode);
    }
}
