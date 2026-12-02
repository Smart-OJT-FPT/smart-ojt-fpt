using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class OrganizationService : IOrganizationService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IGoogleAuthVerifier _google;
    private readonly IRedisCacheService _cache;
    private readonly IEmailSender _emailSender;

    public OrganizationService(
        AppDbContext db,
        IDynamicConfigService config,
        IGoogleAuthVerifier google,
        IRedisCacheService cache,
        IEmailSender emailSender)
    {
        _db = db;
        _config = config;
        _google = google;
        _cache = cache;
        _emailSender = emailSender;
    }

    public async Task<RegisterOrganizationResultDto> RegisterOrganizationAsync(RegisterOrganizationRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.IdToken)
            || string.IsNullOrWhiteSpace(request.OrganizationName) || request.OrganizationName.Length is < 2 or > 200
            || string.IsNullOrWhiteSpace(request.IndustryField) || request.IndustryField.Length is < 2 or > 100
            || string.IsNullOrWhiteSpace(request.AddressText) || request.AddressText.Length is < 5 or > 300
            || string.IsNullOrWhiteSpace(request.ContactName) || request.ContactName.Length is < 2 or > 100)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu đăng ký đơn vị không hợp lệ.");
        }

        if (!string.IsNullOrWhiteSpace(request.WebsiteUrl) &&
            (!Uri.TryCreate(request.WebsiteUrl, UriKind.Absolute, out var uri) || (uri.Scheme != "http" && uri.Scheme != "https")))
            throw new BusinessException(400, ErrorCodes.Validation, "websiteUrl phải là URL http/https hợp lệ.");

        var googleUser = await _google.VerifyIdTokenAsync(request.IdToken, ct);
        var emailLower = googleUser.Email.Trim().ToLowerInvariant();
        var orgNameLower = request.OrganizationName.Trim().ToLowerInvariant();

        var emailExists = await _db.Accounts.AnyAsync(a => a.Email.ToLower() == emailLower && a.DeletedAt == null, ct);
        var orgExists = await _db.Organizations.AnyAsync(o => o.OrganizationName.ToLower() == orgNameLower && o.DeletedAt == null, ct);
        if (emailExists || orgExists)
            throw new BusinessException(409, ErrorCodes.OrgAlreadyRegistered, "Email hoặc tên đơn vị tiếp nhận đã tồn tại trong hệ thống.");

        var requiresApproval = await _config.GetSystemBoolAsync("ORG_REQUIRES_ADMIN_APPROVAL", true, ct);
        var now = DateTime.UtcNow;

        var account = new Account
        {
            Email = googleUser.Email.Trim(),
            DisplayName = request.ContactName.Trim(),
            LoginProvider = LoginProvider.GOOGLE,
            ExternalSubjectId = googleUser.SubjectId,
            AccountRole = AccountRole.RECRUITER,
            AccountStatus = requiresApproval ? AccountStatus.PENDING : AccountStatus.ACTIVE,
            CreatedAt = now
        };

        var org = new Organization
        {
            OrganizationName = request.OrganizationName.Trim(),
            IndustryField = request.IndustryField.Trim(),
            AddressText = request.AddressText.Trim(),
            WebsiteUrl = request.WebsiteUrl?.Trim(),
            IntroductionText = request.IntroductionText?.Trim(),
            ApprovalStatus = requiresApproval ? OrganizationApprovalStatus.PENDING : OrganizationApprovalStatus.APPROVED,
            ApprovedAt = requiresApproval ? null : now,
            CreatedAt = now
        };

        _db.Accounts.Add(account);
        _db.Organizations.Add(org);
        await _db.SaveChangesAsync(ct);

        var member = new OrganizationMember
        {
            OrganizationId = org.OrganizationId,
            AccountId = account.AccountId,
            FullName = request.ContactName.Trim(),
            Email = account.Email,
            JobTitle = request.JobTitle?.Trim(),
            MemberRole = OrganizationMemberRole.OWNER,
            IsActive = true,
            CreatedAt = now
        };
        _db.OrganizationMembers.Add(member);
        await _db.SaveChangesAsync(ct);

        return new RegisterOrganizationResultDto(org.OrganizationId, account.AccountId, org.ApprovalStatus.ToString());
    }

    public async Task<OrganizationProfileDto> GetMyOrganizationAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var member = await RequireActiveOrgMemberAsync(user.AccountId, ct);
        var org = await _db.Organizations.AsNoTracking()
            .FirstOrDefaultAsync(o => o.OrganizationId == member.OrganizationId && o.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đơn vị.");

        return new OrganizationProfileDto(
            org.OrganizationId,
            org.OrganizationName,
            org.IndustryField,
            org.AddressText,
            org.WebsiteUrl,
            org.IntroductionText,
            org.ApprovalStatus.ToString(),
            org.ApprovedAt);
    }

    public async Task<UpdateOrganizationResultDto> UpdateMyOrganizationAsync(
        CurrentUserContext user, UpdateOrganizationProfileRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.OrganizationName) || request.OrganizationName.Length is < 2 or > 200
            || string.IsNullOrWhiteSpace(request.IndustryField) || request.IndustryField.Length is < 2 or > 100
            || string.IsNullOrWhiteSpace(request.AddressText) || request.AddressText.Length is < 5 or > 300)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu cập nhật đơn vị không hợp lệ.");
        }

        var member = await RequireActiveOrgMemberAsync(user.AccountId, ct);
        var org = await _db.Organizations
            .FirstOrDefaultAsync(o => o.OrganizationId == member.OrganizationId && o.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đơn vị.");

        org.OrganizationName = request.OrganizationName.Trim();
        org.IndustryField = request.IndustryField.Trim();
        org.AddressText = request.AddressText.Trim();
        org.WebsiteUrl = request.WebsiteUrl?.Trim();
        org.IntroductionText = request.IntroductionText?.Trim();
        org.UpdatedAt = DateTime.UtcNow;

        await _db.SaveChangesAsync(ct);
        return new UpdateOrganizationResultDto(org.OrganizationId, org.OrganizationName, org.UpdatedAt);
    }

    public async Task<IReadOnlyList<OrganizationMemberDto>> ListMembersAsync(CurrentUserContext user, bool? isActive, CancellationToken ct = default)
    {
        var member = await RequireActiveOrgMemberAsync(user.AccountId, ct);
        var query = _db.OrganizationMembers.AsNoTracking()
            .Where(m => m.OrganizationId == member.OrganizationId && m.DeletedAt == null);

        if (isActive.HasValue)
            query = query.Where(m => m.IsActive == isActive.Value);

        return await query
            .OrderBy(m => m.MemberRole)
            .ThenBy(m => m.FullName)
            .Select(m => new OrganizationMemberDto(
                m.OrganizationMemberId,
                m.FullName,
                m.Email,
                m.JobTitle,
                m.MemberRole.ToString(),
                m.IsActive))
            .ToListAsync(ct);
    }

    public async Task<OrganizationMemberDto> AddMemberAsync(CurrentUserContext user, AddOrganizationMemberRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.FullName) || request.FullName.Length is < 2 or > 100
            || string.IsNullOrWhiteSpace(request.Email) || !request.Email.Contains('@'))
            throw new BusinessException(400, ErrorCodes.Validation, "Họ tên hoặc email thành viên không hợp lệ.");

        if (!Enum.TryParse<OrganizationMemberRole>(request.MemberRole, true, out var role) || role == OrganizationMemberRole.OWNER)
            throw new BusinessException(400, ErrorCodes.Validation, "memberRole chỉ nhận RECRUITER hoặc INTERVIEWER.");

        var caller = await RequireActiveOrgMemberAsync(user.AccountId, ct);
        if (caller.MemberRole is not (OrganizationMemberRole.OWNER or OrganizationMemberRole.RECRUITER))
            throw new BusinessException(403, ErrorCodes.Forbidden, "Bạn không có quyền thêm thành viên.");

        var emailLower = request.Email.Trim().ToLowerInvariant();
        var duplicate = await _db.OrganizationMembers.AnyAsync(
            m => m.OrganizationId == caller.OrganizationId && m.Email != null && m.Email.ToLower() == emailLower && m.DeletedAt == null, ct);
        if (duplicate)
            throw new BusinessException(409, ErrorCodes.Conflict, "Thành viên với email này đã tồn tại trong đơn vị.");

        var linkedAccountId = await _db.Accounts.AsNoTracking()
            .Where(a => a.Email.ToLower() == emailLower && a.AccountRole == AccountRole.RECRUITER && a.DeletedAt == null)
            .Select(a => (int?)a.AccountId)
            .FirstOrDefaultAsync(ct);

        var entity = new OrganizationMember
        {
            OrganizationId = caller.OrganizationId,
            AccountId = linkedAccountId,
            FullName = request.FullName.Trim(),
            Email = request.Email.Trim(),
            JobTitle = request.JobTitle?.Trim(),
            MemberRole = role,
            IsActive = true,
            CreatedAt = DateTime.UtcNow
        };
        _db.OrganizationMembers.Add(entity);
        await _db.SaveChangesAsync(ct);

        return new OrganizationMemberDto(
            entity.OrganizationMemberId,
            entity.FullName,
            entity.Email,
            entity.JobTitle,
            entity.MemberRole.ToString(),
            entity.IsActive);
    }

    public async Task<OrganizationMemberDto> UpdateMemberAsync(
        CurrentUserContext user, int memberId, UpdateOrganizationMemberRequest request, CancellationToken ct = default)
    {
        if (memberId <= 0 || string.IsNullOrWhiteSpace(request.FullName) || request.FullName.Length is < 2 or > 100
            || !Enum.TryParse<OrganizationMemberRole>(request.MemberRole, true, out var targetRole))
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu cập nhật thành viên không hợp lệ.");

        var caller = await RequireActiveOrgMemberAsync(user.AccountId, ct);
        if (caller.MemberRole is not (OrganizationMemberRole.OWNER or OrganizationMemberRole.RECRUITER))
            throw new BusinessException(403, ErrorCodes.Forbidden, "Bạn không có quyền cập nhật thành viên.");

        var target = await _db.OrganizationMembers.FirstOrDefaultAsync(m => m.OrganizationMemberId == memberId && m.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy thành viên.");

        if (target.OrganizationId != caller.OrganizationId)
            throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Thành viên thuộc đơn vị khác.");

        if (target.MemberRole == OrganizationMemberRole.OWNER && (!request.IsActive || targetRole != OrganizationMemberRole.OWNER))
        {
            var ownerCount = await _db.OrganizationMembers.CountAsync(
                m => m.OrganizationId == caller.OrganizationId && m.MemberRole == OrganizationMemberRole.OWNER && m.IsActive && m.DeletedAt == null, ct);
            if (ownerCount <= 1)
                throw new BusinessException(409, ErrorCodes.Conflict, "Không thể hạ quyền hoặc vô hiệu hóa OWNER duy nhất của đơn vị.");
        }

        target.FullName = request.FullName.Trim();
        target.JobTitle = request.JobTitle?.Trim();
        target.MemberRole = targetRole;
        target.IsActive = request.IsActive;
        target.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        return new OrganizationMemberDto(
            target.OrganizationMemberId,
            target.FullName,
            target.Email,
            target.JobTitle,
            target.MemberRole.ToString(),
            target.IsActive);
    }

    public async Task<PagedResult<AdminOrgItemDto>> AdminListOrganizationsAsync(
        int page, int pageSize, string? status, string? keyword, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        OrganizationApprovalStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<OrganizationApprovalStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        var query = _db.Organizations.AsNoTracking().Where(o => o.DeletedAt == null);
        if (parsedStatus.HasValue)
            query = query.Where(o => o.ApprovalStatus == parsedStatus.Value);

        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(o =>
                o.OrganizationName.ToLower().Contains(kw)
                || (o.IndustryField != null && o.IndustryField.ToLower().Contains(kw)));
        }

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderBy(o => o.ApprovalStatus == OrganizationApprovalStatus.PENDING ? 0 : 1)
            .ThenByDescending(o => o.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(o => new AdminOrgItemDto(
                o.OrganizationId,
                o.OrganizationName,
                o.IndustryField,
                o.ApprovalStatus.ToString(),
                o.Members.Where(m => m.MemberRole == OrganizationMemberRole.OWNER && m.DeletedAt == null).Select(m => m.Email).FirstOrDefault(),
                o.Members.Count(m => m.IsActive && m.DeletedAt == null),
                o.CreatedAt))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<AdminOrgItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<UpdateOrganizationStatusResultDto> AdminUpdateOrganizationStatusAsync(
        CurrentUserContext admin, int organizationId, UpdateOrganizationStatusRequest request, CancellationToken ct = default)
    {
        if (organizationId <= 0 || !Enum.TryParse<OrganizationApprovalStatus>(request.Status, true, out var targetStatus)
            || targetStatus == OrganizationApprovalStatus.PENDING)
            throw new BusinessException(400, ErrorCodes.Validation, "status chỉ nhận APPROVED, REJECTED hoặc SUSPENDED.");

        if (targetStatus is OrganizationApprovalStatus.REJECTED or OrganizationApprovalStatus.SUSPENDED
            && (string.IsNullOrWhiteSpace(request.Reason) || request.Reason.Length > 500))
            throw new BusinessException(400, ErrorCodes.Validation, "Bắt buộc nhập lý do (1..500 ký tự) khi từ chối hoặc đình chỉ đơn vị.");

        var org = await _db.Organizations.FirstOrDefaultAsync(o => o.OrganizationId == organizationId && o.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn vị tiếp nhận.");

        var validTransition = (org.ApprovalStatus, targetStatus) switch
        {
            (OrganizationApprovalStatus.PENDING, OrganizationApprovalStatus.APPROVED) => true,
            (OrganizationApprovalStatus.PENDING, OrganizationApprovalStatus.REJECTED) => true,
            (OrganizationApprovalStatus.APPROVED, OrganizationApprovalStatus.SUSPENDED) => true,
            (OrganizationApprovalStatus.SUSPENDED, OrganizationApprovalStatus.APPROVED) => true,
            _ => false
        };

        if (!validTransition)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition,
                $"Không thể chuyển trạng thái đơn vị từ {org.ApprovalStatus} sang {targetStatus}.");

        var now = DateTime.UtcNow;
        org.ApprovalStatus = targetStatus;
        org.ApprovedByAccountId = admin.AccountId;
        org.ApprovedAt = now;
        org.RejectionReason = targetStatus == OrganizationApprovalStatus.APPROVED ? null : request.Reason!.Trim();
        org.UpdatedAt = now;

        var members = await _db.OrganizationMembers
            .Where(m => m.OrganizationId == org.OrganizationId && m.DeletedAt == null)
            .ToListAsync(ct);

        var accountIds = members.Where(m => m.AccountId.HasValue).Select(m => m.AccountId!.Value).Distinct().ToList();
        var accounts = await _db.Accounts.Where(a => accountIds.Contains(a.AccountId) && a.DeletedAt == null).ToListAsync(ct);

        int closedPostings = 0;
        if (targetStatus == OrganizationApprovalStatus.APPROVED)
        {
            foreach (var acc in accounts.Where(a => a.AccountStatus is AccountStatus.PENDING or AccountStatus.LOCKED))
            {
                acc.AccountStatus = AccountStatus.ACTIVE;
                acc.LockReason = null;
                acc.UpdatedAt = now;
            }
        }
        else
        {
            var openPostings = await _db.JobPostings
                .Where(p => p.OrganizationId == org.OrganizationId
                            && p.DeletedAt == null
                            && (p.PostingStatus == PostingStatus.PENDING_APPROVAL || p.PostingStatus == PostingStatus.PUBLISHED))
                .ToListAsync(ct);

            foreach (var p in openPostings)
            {
                p.PostingStatus = PostingStatus.CLOSED;
                p.ClosedAt = now;
                p.UpdatedAt = now;
            }
            closedPostings = openPostings.Count;

            foreach (var acc in accounts)
            {
                acc.AccountStatus = AccountStatus.LOCKED;
                acc.LockReason = org.RejectionReason;
                acc.UpdatedAt = now;
            }
        }

        await _db.SaveChangesAsync(ct);

        if (targetStatus != OrganizationApprovalStatus.APPROVED)
        {
            foreach (var accId in accountIds)
                await _cache.RemoveByPrefixAsync(RedisKeys.AuthRefreshPrefix(accId), ct);
        }

        var ownerEmail = members.FirstOrDefault(m => m.MemberRole == OrganizationMemberRole.OWNER)?.Email
                         ?? accounts.FirstOrDefault()?.Email;
        if (!string.IsNullOrWhiteSpace(ownerEmail))
        {
            await _emailSender.SendAsync(
                ownerEmail,
                $"SmartOJT - Kết quả xét duyệt đơn vị {org.OrganizationName}",
                $"<p>Đơn vị <b>{org.OrganizationName}</b> đã được cập nhật trạng thái: <b>{targetStatus}</b>.</p>",
                ct);
        }

        return new UpdateOrganizationStatusResultDto(org.OrganizationId, org.ApprovalStatus.ToString(), org.ApprovedAt, closedPostings);
    }

    private async Task<OrganizationMember> RequireActiveOrgMemberAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
               .FirstOrDefaultAsync(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null, ct)
           ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận nào đang hoạt động.");
}
