using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Extensions.Configuration;
using Microsoft.IdentityModel.Tokens;

namespace SmartOjt.BLL.Common;

public interface IJwtSigningKeyProvider
{
    SymmetricSecurityKey SigningKey { get; }
    string Issuer { get; }
    string Audience { get; }
}

public sealed class JwtSigningKeyProvider : IJwtSigningKeyProvider
{
    public SymmetricSecurityKey SigningKey { get; }
    public string Issuer { get; }
    public string Audience { get; }

    public JwtSigningKeyProvider(IConfiguration config, bool isDevelopment)
    {
        Issuer = config["Jwt:Issuer"] ?? "SmartOjt.API";
        Audience = config["Jwt:Audience"] ?? "SmartOjt.Client";

        var configuredSecret = config["Jwt:Secret"];
        byte[] keyBytes;
        if (!string.IsNullOrWhiteSpace(configuredSecret))
        {
            keyBytes = Encoding.UTF8.GetBytes(configuredSecret);
        }
        else if (isDevelopment)
        {
            keyBytes = RandomNumberGenerator.GetBytes(32);
        }
        else
        {
            throw new InvalidOperationException("Jwt:Secret is missing. Configure it via environment variables or local secret storage.");
        }

        SigningKey = new SymmetricSecurityKey(keyBytes);
    }
}

public interface IJwtTokenService
{
    (string AccessToken, int ExpiresInSeconds) GenerateAccessToken(
        int accountId,
        string role,
        int? organizationId,
        bool passwordChangeRequired,
        int expiryMinutes);

    (string RefreshToken, string TokenId, string SecretHash) GenerateRefreshToken(int accountId);
    string HashTokenSecret(string secret);
    bool TryParseRefreshToken(string refreshToken, out int accountId, out string tokenId, out string secret);
}

public sealed class JwtTokenService : IJwtTokenService
{
    private readonly IJwtSigningKeyProvider _keyProvider;

    public JwtTokenService(IJwtSigningKeyProvider keyProvider) => _keyProvider = keyProvider;

    public (string AccessToken, int ExpiresInSeconds) GenerateAccessToken(
        int accountId,
        string role,
        int? organizationId,
        bool passwordChangeRequired,
        int expiryMinutes)
    {
        var claims = new List<Claim>
        {
            new(JwtRegisteredClaimNames.Sub, accountId.ToString()),
            new(ClaimTypes.NameIdentifier, accountId.ToString()),
            new(ClaimTypes.Role, role),
            new("role", role),
            new("pwd_change_req", passwordChangeRequired ? "true" : "false"),
            new(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString("N"))
        };

        if (organizationId.HasValue)
            claims.Add(new Claim("organizationId", organizationId.Value.ToString()));

        var creds = new SigningCredentials(_keyProvider.SigningKey, SecurityAlgorithms.HmacSha256);
        var expires = DateTime.UtcNow.AddMinutes(Math.Max(1, expiryMinutes));

        var token = new JwtSecurityToken(
            issuer: _keyProvider.Issuer,
            audience: _keyProvider.Audience,
            claims: claims,
            expires: expires,
            signingCredentials: creds);

        var jwt = new JwtSecurityTokenHandler().WriteToken(token);
        return (jwt, Math.Max(60, expiryMinutes * 60));
    }

    public (string RefreshToken, string TokenId, string SecretHash) GenerateRefreshToken(int accountId)
    {
        var tokenId = Guid.NewGuid().ToString("N")[..12];
        var secret = Convert.ToBase64String(RandomNumberGenerator.GetBytes(32))
            .Replace("+", "-").Replace("/", "_").TrimEnd('=');
        var fullToken = $"{accountId}.{tokenId}.{secret}";
        return (fullToken, tokenId, HashTokenSecret(secret));
    }

    public string HashTokenSecret(string secret)
    {
        var bytes = SHA256.HashData(Encoding.UTF8.GetBytes(secret));
        return Convert.ToHexString(bytes).ToLowerInvariant();
    }

    public bool TryParseRefreshToken(string refreshToken, out int accountId, out string tokenId, out string secret)
    {
        accountId = 0;
        tokenId = string.Empty;
        secret = string.Empty;

        if (string.IsNullOrWhiteSpace(refreshToken)) return false;
        var parts = refreshToken.Split('.', 3);
        if (parts.Length != 3) return false;
        if (!int.TryParse(parts[0], out accountId) || accountId <= 0) return false;
        if (string.IsNullOrWhiteSpace(parts[1]) || string.IsNullOrWhiteSpace(parts[2])) return false;

        tokenId = parts[1];
        secret = parts[2];
        return true;
    }
}
