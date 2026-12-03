using System.Security.Cryptography;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class AuthService : IAuthService
{
    private const string DummyBcryptHash = "$2a$11$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy";
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;
    private readonly IDynamicConfigService _config;
    private readonly IJwtTokenService _jwt;
    private readonly IGoogleAuthVerifier _google;
    private readonly IEmailSender _emailSender;

    public AuthService(
        AppDbContext db,
        IRedisCacheService cache,
        IDynamicConfigService config,
        IJwtTokenService jwt,
        IGoogleAuthVerifier google,
        IEmailSender emailSender)
    {
        _db = db;
        _cache = cache;
        _config = config;
        _jwt = jwt;
        _google = google;
        _emailSender = emailSender;
    }

    public async Task<GoogleLoginResultDto> LogInWithGoogleAsync(GoogleLoginRequest request, string? clientIp, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.IdToken))
            throw new BusinessException(400, ErrorCodes.Validation, "idToken không được để trống.");

        var googleUser = await _google.VerifyIdTokenAsync(request.IdToken, ct);
        var emailLower = googleUser.Email.Trim().ToLowerInvariant();

        var account = await _db.Accounts
            .FirstOrDefaultAsync(a => a.Email.ToLower() == emailLower && a.DeletedAt == null, ct);

        if (account is null)
        {
            return new GoogleLoginResultDto(null, null, null, null, true, googleUser.Email);
        }

        if (account.AccountRole == AccountRole.STUDENT)
        {
            var allowedDomainsRaw = await _config.GetSystemStringAsync("ALLOWED_STUDENT_EMAIL_DOMAINS", "*", ct);
            var allowedDomains = allowedDomainsRaw.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
            if (!allowedDomains.Contains("*") && !allowedDomains.Any(d => emailLower.EndsWith(d.ToLowerInvariant(), StringComparison.Ordinal)))
                throw new BusinessException(401, ErrorCodes.AuthInvalidGoogleToken, "Email sinh viên không thuộc miền được phép.");
        }

        if (account.AccountStatus is AccountStatus.PENDING or AccountStatus.LOCKED)
            throw new BusinessException(403, ErrorCodes.AuthAccountLockedOrPending, "Tài khoản đang chờ duyệt hoặc đã bị khóa.");

        if (string.IsNullOrWhiteSpace(account.ExternalSubjectId))
            account.ExternalSubjectId = googleUser.SubjectId;
        else if (!string.Equals(account.ExternalSubjectId, googleUser.SubjectId, StringComparison.Ordinal))
            throw new BusinessException(401, ErrorCodes.AuthInvalidGoogleToken, "Định danh Google không khớp với tài khoản đã liên kết.");

        account.FailedLoginCount = 0;
        account.LockoutEndsAt = null;
        account.LastLoginAt = DateTime.UtcNow;
        account.LastLoginIp = clientIp;
        account.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        var (accessToken, refreshToken, expiresIn, orgId) = await IssueSessionTokensAsync(account, ct);
        var userSummary = new AuthUserSummaryDto(
            account.AccountId,
            account.Email,
            account.DisplayName,
            account.AccountRole.ToString(),
            account.AccountStatus.ToString(),
            orgId,
            account.IsPasswordChangeRequired);

        return new GoogleLoginResultDto(accessToken, refreshToken, expiresIn, userSummary, false, null);
    }

    public async Task<GoogleLoginResultDto> DevLoginAsync(string email, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(email))
            throw new BusinessException(400, ErrorCodes.Validation, "Email là bắt buộc.");

        var emailLower = email.Trim().ToLowerInvariant();
        var account = await _db.Accounts.FirstOrDefaultAsync(a => a.Email.ToLower() == emailLower && a.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài khoản.");

        if (account.AccountStatus is AccountStatus.PENDING or AccountStatus.LOCKED)
            throw new BusinessException(403, ErrorCodes.AuthAccountLockedOrPending, "Tài khoản đang chờ duyệt hoặc đã bị khóa.");

        account.LastLoginAt = DateTime.UtcNow;
        account.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        var (accessToken, refreshToken, expiresIn, orgId) = await IssueSessionTokensAsync(account, ct);
        var userSummary = new AuthUserSummaryDto(
            account.AccountId,
            account.Email,
            account.DisplayName,
            account.AccountRole.ToString(),
            account.AccountStatus.ToString(),
            orgId,
            account.IsPasswordChangeRequired);

        return new GoogleLoginResultDto(accessToken, refreshToken, expiresIn, userSummary, false, null);
    }

    public async Task<FeidLoginResultDto> LogInWithFeidAsync(FeidLoginRequest request, string? clientIp, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.Username) || request.Username.Length > 254 || string.IsNullOrWhiteSpace(request.Password))
            throw new BusinessException(400, ErrorCodes.Validation, "Tên đăng nhập và mật khẩu là bắt buộc.");

        var username = request.Username.Trim();
        var account = await _db.Accounts
            .FirstOrDefaultAsync(a => (username.Contains('@') ? a.Email.ToLower() == username.ToLower() : a.FeidUsername == username)
                && a.LoginProvider == LoginProvider.FEID && a.DeletedAt == null, ct);

        if (account is null)
        {
            BCrypt.Net.BCrypt.Verify(request.Password, DummyBcryptHash);
            throw new BusinessException(401, ErrorCodes.AuthInvalidCredentials, "Tên đăng nhập hoặc mật khẩu không đúng.");
        }

        var now = DateTime.UtcNow;
        if (account.LockoutEndsAt.HasValue && account.LockoutEndsAt.Value > now)
            throw new BusinessException(423, ErrorCodes.AuthTemporarilyLocked,
                $"Tài khoản đang bị khóa tạm thời đến {account.LockoutEndsAt.Value:O}.");

        if (account.AccountStatus is AccountStatus.PENDING or AccountStatus.LOCKED)
            throw new BusinessException(403, ErrorCodes.AuthAccountLockedOrPending, "Tài khoản đang chờ duyệt hoặc đã bị khóa.");

        var passwordValid = !string.IsNullOrEmpty(account.PasswordHash)
                            && BCrypt.Net.BCrypt.Verify(request.Password, account.PasswordHash);

        if (!passwordValid)
        {
            var maxAttempts = await _config.GetSystemIntAsync("LOGIN_MAX_FAILED_ATTEMPTS", 5, ct);
            var lockoutMinutes = await _config.GetSystemIntAsync("LOGIN_LOCKOUT_MINUTES", 15, ct);

            account.FailedLoginCount += 1;
            account.UpdatedAt = now;
            if (account.FailedLoginCount >= maxAttempts)
            {
                account.LockoutEndsAt = now.AddMinutes(lockoutMinutes);
                await _db.SaveChangesAsync(ct);
                throw new BusinessException(423, ErrorCodes.AuthTemporarilyLocked,
                    $"Đăng nhập sai {maxAttempts} lần. Tài khoản bị khóa tạm thời trong {lockoutMinutes} phút.");
            }

            await _db.SaveChangesAsync(ct);
            throw new BusinessException(401, ErrorCodes.AuthInvalidCredentials, "Tên đăng nhập hoặc mật khẩu không đúng.");
        }

        account.FailedLoginCount = 0;
        account.LockoutEndsAt = null;
        account.LastLoginAt = now;
        account.LastLoginIp = clientIp;
        account.UpdatedAt = now;
        await _db.SaveChangesAsync(ct);

        var (accessToken, refreshToken, expiresIn, orgId) = await IssueSessionTokensAsync(account, ct);
        var userSummary = new AuthUserSummaryDto(
            account.AccountId,
            account.Email,
            account.DisplayName,
            account.AccountRole.ToString(),
            account.AccountStatus.ToString(),
            orgId,
            account.IsPasswordChangeRequired);

        return new FeidLoginResultDto(accessToken, refreshToken, expiresIn, userSummary);
    }

    public async Task<TokenPairDto> RefreshAccessTokenAsync(RefreshTokenRequest request, CancellationToken ct = default)
    {
        if (!_jwt.TryParseRefreshToken(request.RefreshToken, out var accountId, out var tokenId, out var secret))
            throw new BusinessException(400, ErrorCodes.Validation, "Refresh token không đúng định dạng.");

        var redisKey = RedisKeys.AuthRefresh(accountId, tokenId);
        var storedHash = await _cache.GetStringAsync(redisKey, ct);
        if (storedHash is null)
        {
            // Phát hiện dùng lại refresh token -> thu hồi toàn bộ phiên của tài khoản
            await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(accountId), ct);
            throw new BusinessException(401, ErrorCodes.AuthTokenExpiredOrRevoked, "Refresh token đã hết hạn hoặc bị thu hồi.");
        }

        if (!string.Equals(storedHash, _jwt.HashTokenSecret(secret), StringComparison.Ordinal))
            throw new BusinessException(401, ErrorCodes.AuthTokenExpiredOrRevoked, "Refresh token không hợp lệ.");

        var account = await _db.Accounts.AsNoTracking()
            .FirstOrDefaultAsync(a => a.AccountId == accountId && a.DeletedAt == null, ct);

        if (account is null || account.AccountStatus != AccountStatus.ACTIVE)
        {
            await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(accountId), ct);
            throw new BusinessException(401, ErrorCodes.AuthTokenExpiredOrRevoked, "Tài khoản không hoạt động hoặc đã bị khóa.");
        }

        await _cache.RemoveAsync(redisKey, ct);
        var (accessToken, refreshToken, expiresIn, _) = await IssueSessionTokensAsync(account, ct);
        return new TokenPairDto(accessToken, refreshToken, expiresIn);
    }

    public async Task LogOutAsync(CurrentUserContext user, LogOutRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.RefreshToken) || !_jwt.TryParseRefreshToken(request.RefreshToken, out var tokenAccountId, out var tokenId, out _))
            throw new BusinessException(400, ErrorCodes.Validation, "refreshToken không hợp lệ.");

        if (tokenAccountId != user.AccountId)
            throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Refresh token không thuộc tài khoản hiện tại.");

        if (request.AllSessions)
            await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(user.AccountId), ct);
        else
            await _cache.RemoveAsync(RedisKeys.AuthRefresh(user.AccountId, tokenId), ct);
    }

    public async Task<TokenPairDto> ChangePasswordAsync(CurrentUserContext user, ChangePasswordRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.CurrentPassword) || string.IsNullOrWhiteSpace(request.NewPassword))
            throw new BusinessException(400, ErrorCodes.Validation, "Mật khẩu hiện tại và mật khẩu mới là bắt buộc.");

        var account = await _db.Accounts
            .FirstOrDefaultAsync(a => a.AccountId == user.AccountId && a.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài khoản.");

        if (account.LoginProvider != LoginProvider.FEID || (account.AccountRole != AccountRole.STUDENT && account.AccountRole != AccountRole.RECRUITER))
            throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản này không hỗ trợ đổi mật khẩu.");

        if (string.IsNullOrEmpty(account.PasswordHash) || !BCrypt.Net.BCrypt.Verify(request.CurrentPassword, account.PasswordHash))
            throw new BusinessException(422, ErrorCodes.AuthCurrentPasswordIncorrect, "Mật khẩu hiện tại không chính xác.");

        var minLen = await _config.GetSystemIntAsync("FEID_PASSWORD_MIN_LENGTH", 8, ct);
        if (!IsStrongPassword(request.NewPassword, minLen) || request.NewPassword == request.CurrentPassword)
            throw new BusinessException(422, ErrorCodes.AuthWeakPassword,
                $"Mật khẩu mới phải có ít nhất {minLen} ký tự, gồm chữ cái và chữ số, và khác mật khẩu hiện tại.");

        account.PasswordHash = BCrypt.Net.BCrypt.HashPassword(request.NewPassword);
        account.IsPasswordChangeRequired = false;
        account.FailedLoginCount = 0;
        account.LockoutEndsAt = null;
        account.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(account.AccountId), ct);
        var (accessToken, refreshToken, expiresIn, _) = await IssueSessionTokensAsync(account, ct);
        return new TokenPairDto(accessToken, refreshToken, expiresIn);
    }

    public async Task<CurrentUserDto> GetCurrentUserAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var account = await _db.Accounts.AsNoTracking()
            .FirstOrDefaultAsync(a => a.AccountId == user.AccountId && a.DeletedAt == null, ct);

        if (account is null || account.AccountStatus != AccountStatus.ACTIVE)
            throw new BusinessException(403, ErrorCodes.AuthAccountLockedOrPending, "Tài khoản không ở trạng thái hoạt động.");

        CurrentUserStudentDto? studentDto = null;
        CurrentUserOrganizationDto? orgDto = null;

        if (account.AccountRole == AccountRole.STUDENT)
        {
            var sp = await _db.StudentProfiles.AsNoTracking()
                .FirstOrDefaultAsync(s => s.AccountId == account.AccountId && s.DeletedAt == null, ct);
            if (sp is not null)
                studentDto = new CurrentUserStudentDto(sp.StudentProfileId, sp.StudentCode, sp.FullName, sp.MajorId);
        }
        else if (account.AccountRole == AccountRole.RECRUITER)
        {
            var om = await _db.OrganizationMembers.AsNoTracking()
                .FirstOrDefaultAsync(m => m.AccountId == account.AccountId && m.IsActive && m.DeletedAt == null, ct);
            if (om is not null)
                orgDto = new CurrentUserOrganizationDto(om.OrganizationId, om.OrganizationMemberId, om.MemberRole.ToString());
        }

        return new CurrentUserDto(
            account.AccountId,
            account.Email,
            account.DisplayName,
            account.AccountRole.ToString(),
            account.AccountStatus.ToString(),
            account.LoginProvider.ToString(),
            account.IsPasswordChangeRequired,
            studentDto,
            orgDto);
    }

    public async Task<PagedResult<AdminUserItemDto>> ListUsersAsync(
        int page, int pageSize, string? role, string? status, string? loginProvider, string? keyword, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        AccountRole? parsedRole = null;
        if (!string.IsNullOrWhiteSpace(role))
        {
            if (!Enum.TryParse<AccountRole>(role, true, out var r))
                throw new BusinessException(400, ErrorCodes.Validation, "role không hợp lệ.");
            parsedRole = r;
        }

        AccountStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<AccountStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        LoginProvider? parsedProvider = null;
        if (!string.IsNullOrWhiteSpace(loginProvider))
        {
            if (!Enum.TryParse<LoginProvider>(loginProvider, true, out var p))
                throw new BusinessException(400, ErrorCodes.Validation, "loginProvider không hợp lệ.");
            parsedProvider = p;
        }

        var query = _db.Accounts.AsNoTracking().Where(a => a.DeletedAt == null);
        if (parsedRole.HasValue) query = query.Where(a => a.AccountRole == parsedRole.Value);
        if (parsedStatus.HasValue) query = query.Where(a => a.AccountStatus == parsedStatus.Value);
        if (parsedProvider.HasValue) query = query.Where(a => a.LoginProvider == parsedProvider.Value);

        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(a =>
                a.Email.ToLower().Contains(kw)
                || a.DisplayName.ToLower().Contains(kw)
                || (a.FeidUsername != null && a.FeidUsername.ToLower().Contains(kw))
                || (a.StudentProfile != null && a.StudentProfile.StudentCode.ToLower().Contains(kw)));
        }

        var total = await query.CountAsync(ct);
        var now = DateTime.UtcNow;
        var items = await query
            .OrderByDescending(a => a.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(a => new AdminUserItemDto(
                a.AccountId,
                a.Email,
                a.DisplayName,
                a.LoginProvider.ToString(),
                a.FeidUsername,
                a.AccountRole.ToString(),
                a.AccountStatus.ToString(),
                a.LockReason,
                a.IsPasswordChangeRequired,
                a.FailedLoginCount,
                a.LockoutEndsAt,
                a.LockoutEndsAt.HasValue && a.LockoutEndsAt.Value > now,
                a.StudentProfile != null ? a.StudentProfile.StudentCode : null,
                a.OrganizationMembers.Where(m => m.IsActive && m.DeletedAt == null).Select(m => (int?)m.OrganizationId).FirstOrDefault(),
                a.LastLoginAt))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<AdminUserItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<UpdateUserAccountResultDto> UpdateUserAccountAsync(int accountId, UpdateUserAccountRequest request, CancellationToken ct = default)
    {
        if (accountId <= 0 || (string.IsNullOrWhiteSpace(request.Status) && string.IsNullOrWhiteSpace(request.Role)))
            throw new BusinessException(400, ErrorCodes.Validation, "Cần cung cấp accountId hợp lệ và ít nhất status hoặc role.");

        AccountStatus? targetStatus = null;
        if (!string.IsNullOrWhiteSpace(request.Status))
        {
            if (!Enum.TryParse<AccountStatus>(request.Status, true, out var s) || s == AccountStatus.PENDING)
                throw new BusinessException(400, ErrorCodes.Validation, "status chỉ nhận ACTIVE hoặc LOCKED.");
            targetStatus = s;
        }

        if (targetStatus == AccountStatus.LOCKED && (string.IsNullOrWhiteSpace(request.LockReason) || request.LockReason.Length > 300))
            throw new BusinessException(400, ErrorCodes.Validation, "Khi khóa tài khoản bắt buộc nhập lockReason (1..300 ký tự).");

        AccountRole? targetRole = null;
        if (!string.IsNullOrWhiteSpace(request.Role))
        {
            if (!Enum.TryParse<AccountRole>(request.Role, true, out var r))
                throw new BusinessException(400, ErrorCodes.Validation, "role không hợp lệ.");
            targetRole = r;
        }

        var minActiveAdmins = await _config.GetSystemIntAsync("MIN_ACTIVE_ADMIN_ACCOUNTS", 1, ct);

        var account = await _db.Accounts.FirstOrDefaultAsync(a => a.AccountId == accountId && a.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài khoản.");

        if (account.LoginProvider == LoginProvider.FEID && targetRole.HasValue && targetRole.Value == AccountRole.ADMIN)
            throw new BusinessException(409, ErrorCodes.Conflict, "Tài khoản dùng mật khẩu chỉ hỗ trợ vai trò sinh viên hoặc doanh nghiệp.");

        var losingAdminActive = account.AccountRole == AccountRole.ADMIN && account.AccountStatus == AccountStatus.ACTIVE
            && (targetStatus == AccountStatus.LOCKED || (targetRole.HasValue && targetRole.Value != AccountRole.ADMIN));

        if (losingAdminActive)
        {
            var activeAdmins = await _db.Accounts.CountAsync(
                a => a.AccountRole == AccountRole.ADMIN && a.AccountStatus == AccountStatus.ACTIVE && a.DeletedAt == null, ct);
            if (activeAdmins - 1 < minActiveAdmins)
                throw new BusinessException(409, ErrorCodes.AdmLastActiveAdmin,
                    $"Hệ thống phải duy trì tối thiểu {minActiveAdmins} tài khoản Admin hoạt động.");
        }

        var revokeSessions = targetStatus == AccountStatus.LOCKED || (targetRole.HasValue && targetRole.Value != account.AccountRole);

        if (targetStatus == AccountStatus.LOCKED)
        {
            account.AccountStatus = AccountStatus.LOCKED;
            account.LockReason = request.LockReason!.Trim();
        }
        else if (targetStatus == AccountStatus.ACTIVE)
        {
            account.AccountStatus = AccountStatus.ACTIVE;
            account.LockReason = null;
        }

        if (targetRole.HasValue)
            account.AccountRole = targetRole.Value;

        account.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        if (revokeSessions)
            await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(account.AccountId), ct);

        return new UpdateUserAccountResultDto(
            account.AccountId,
            account.Email,
            account.AccountRole.ToString(),
            account.AccountStatus.ToString(),
            account.LockReason,
            account.UpdatedAt);
    }

    public async Task<ResetFeidPasswordResultDto> ResetFeidPasswordAsync(int accountId, CancellationToken ct = default)
    {
        if (accountId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "accountId không hợp lệ.");

        var account = await _db.Accounts.FirstOrDefaultAsync(a => a.AccountId == accountId && a.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài khoản.");

        if (account.LoginProvider != LoginProvider.FEID || account.AccountRole != AccountRole.STUDENT)
            throw new BusinessException(409, ErrorCodes.Conflict, "Chỉ tài khoản FEID của sinh viên mới hỗ trợ đặt lại mật khẩu.");

        var minLen = await _config.GetSystemIntAsync("FEID_PASSWORD_MIN_LENGTH", 8, ct);
        var generatedPassword = GenerateRandomPassword(minLen);
        var now = DateTime.UtcNow;

        account.PasswordHash = BCrypt.Net.BCrypt.HashPassword(generatedPassword);
        account.IsPasswordChangeRequired = true;
        account.FailedLoginCount = 0;
        account.LockoutEndsAt = null;
        account.UpdatedAt = now;

        var notification = new Notification
        {
            AccountId = account.AccountId,
            NotificationChannel = NotificationChannel.EMAIL,
            NotificationType = "FEID_PASSWORD_RESET",
            RelatedEntityType = "ACCOUNT",
            RelatedEntityId = account.AccountId,
            TitleText = "Đặt lại mật khẩu tài khoản FEID SmartOJT",
            BodyText = $"Mật khẩu tạm mới cho tài khoản {account.FeidUsername} đã được cấp. Vui lòng đổi mật khẩu ngay sau khi đăng nhập.",
            DeduplicationKey = $"FEID_RESET:{account.AccountId}:{now.Ticks}",
            ScheduledAt = now,
            DeliveryStatus = NotificationDeliveryStatus.PENDING,
            CreatedAt = now
        };
        _db.Notifications.Add(notification);
        await _db.SaveChangesAsync(ct);

        await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(account.AccountId), ct);

        await _emailSender.SendAsync(
            account.Email,
            "SmartOJT - Đặt lại mật khẩu FEID",
            $"<p>Chào {account.DisplayName},</p><p>Mật khẩu tạm mới cho tài khoản <b>{account.FeidUsername}</b> là: <code>{generatedPassword}</code></p><p>Vui lòng đổi mật khẩu ở lần đăng nhập kế tiếp.</p>",
            ct);

        notification.DeliveryStatus = NotificationDeliveryStatus.SENT;
        notification.SentAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        return new ResetFeidPasswordResultDto(account.AccountId, account.FeidUsername, account.Email, true, now);
    }

    public static string GenerateRandomPassword(int minLength)
    {
        var len = Math.Max(8, minLength);
        const string letters = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz";
        const string digits = "23456789";
        const string all = letters + digits;
        var chars = new char[len];
        chars[0] = letters[RandomNumberGenerator.GetInt32(letters.Length)];
        chars[1] = digits[RandomNumberGenerator.GetInt32(digits.Length)];
        for (int i = 2; i < len; i++)
            chars[i] = all[RandomNumberGenerator.GetInt32(all.Length)];
        RandomNumberGenerator.Shuffle(chars.AsSpan());
        return new string(chars);
    }

    public static bool IsStrongPassword(string password, int minLength)
        => password.Length >= minLength
           && Regex.IsMatch(password, "[A-Za-z]")
           && Regex.IsMatch(password, "[0-9]");

    private async Task<(string AccessToken, string RefreshToken, int ExpiresInSeconds, int? OrganizationId)> IssueSessionTokensAsync(
        Account account, CancellationToken ct)
    {
        int? orgId = null;
        if (account.AccountRole == AccountRole.RECRUITER)
        {
            orgId = await _db.OrganizationMembers.AsNoTracking()
                .Where(m => m.AccountId == account.AccountId && m.IsActive && m.DeletedAt == null)
                .Select(m => (int?)m.OrganizationId)
                .FirstOrDefaultAsync(ct);
        }

        var accessMinutes = await _config.GetSystemIntAsync("JWT_ACCESS_EXPIRY_MINUTES", 30, ct);
        var refreshDays = await _config.GetSystemIntAsync("JWT_REFRESH_EXPIRY_DAYS", 7, ct);

        var (accessToken, expiresInSeconds) = _jwt.GenerateAccessToken(
            account.AccountId,
            account.AccountRole.ToString(),
            orgId,
            account.IsPasswordChangeRequired,
            accessMinutes);

        var (refreshToken, tokenId, secretHash) = _jwt.GenerateRefreshToken(account.AccountId);
        await _cache.SetStringAsync(
            RedisKeys.AuthRefresh(account.AccountId, tokenId),
            secretHash,
            TimeSpan.FromDays(Math.Max(1, refreshDays)),
            ct);

        return (accessToken, refreshToken, expiresInSeconds, orgId);
    }
}
