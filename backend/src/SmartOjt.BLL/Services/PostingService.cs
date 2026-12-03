using System.Globalization;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.BLL.StateMachines;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class PostingService : IPostingService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;

    public PostingService(AppDbContext db, IDynamicConfigService config)
    {
        _db = db;
        _config = config;
    }

    public async Task<PagedResult<PostingSearchItemDto>> SearchPostingsAsync(
        int page, int pageSize, string? keyword, int? majorId, int? skillId, string? workMode, bool? hasAllowance, bool? onlyRemainingQuota, int? organizationId = null, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        WorkMode? parsedMode = null;
        if (!string.IsNullOrWhiteSpace(workMode))
        {
            if (!Enum.TryParse<WorkMode>(workMode, true, out var wm))
                throw new BusinessException(400, ErrorCodes.Validation, "workMode không hợp lệ.");
            parsedMode = wm;
        }

        var now = DateTime.UtcNow;
        var query = _db.JobPostings.AsNoTracking()
            .Where(p => p.DeletedAt == null
                        && p.PostingStatus == PostingStatus.PUBLISHED
                        && p.Organization.ApprovalStatus == OrganizationApprovalStatus.APPROVED
                        && p.Organization.DeletedAt == null
                        && p.DeadlineAt >= now);

        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(p => p.PostingTitle.ToLower().Contains(kw)
                                     || p.Organization.OrganizationName.ToLower().Contains(kw));
        }

        if (majorId.HasValue && majorId.Value > 0)
            query = query.Where(p => p.JobPostingMajors.Any(jm => jm.MajorId == majorId.Value));

        if (skillId.HasValue && skillId.Value > 0)
            query = query.Where(p => p.JobPostingSkills.Any(js => js.SkillId == skillId.Value));

        if (parsedMode.HasValue)
            query = query.Where(p => p.WorkMode == parsedMode.Value);

        if (hasAllowance.HasValue)
            query = query.Where(p => p.HasAllowance == hasAllowance.Value);

        if (organizationId.HasValue && organizationId.Value > 0)
            query = query.Where(p => p.OrganizationId == organizationId.Value);

        var rawItems = await query
            .OrderByDescending(p => p.PublishedAt ?? p.CreatedAt)
            .Select(p => new
            {
                p.JobPostingId,
                p.PostingTitle,
                p.Organization.OrganizationName,
                WorkMode = p.WorkMode.ToString(),
                p.HasAllowance,
                p.AllowanceAmount,
                p.BenefitText,
                p.QuotaCount,
                HeldOffersCount = p.Applications.Count(a => a.Offers.Any(o => o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED)),
                p.DeadlineAt
            })
            .ToListAsync(ct);

        var mapped = rawItems
            .Select(p => new PostingSearchItemDto(
                p.JobPostingId,
                p.PostingTitle,
                p.OrganizationName,
                p.WorkMode,
                p.HasAllowance,
                p.AllowanceAmount,
                p.QuotaCount,
                Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(p.QuotaCount, p.HeldOffersCount),
                p.DeadlineAt,
                FormatAllowanceDisplay(p.HasAllowance, p.AllowanceAmount, p.BenefitText)))
            .Where(p => onlyRemainingQuota != true || p.RemainingQuota > 0)
            .ToList();

        var total = mapped.Count;
        var paged = mapped.Skip((page - 1) * pageSize).Take(pageSize).ToList();
        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<PostingSearchItemDto>(paged, page, pageSize, total, totalPages);
    }

    public async Task<PostingDetailDto> GetPostingDetailAsync(CurrentUserContext user, int postingId, CancellationToken ct = default)
    {
        if (postingId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "postingId không hợp lệ.");

        var posting = await _db.JobPostings.AsNoTracking()
            .Include(p => p.Organization)
            .Include(p => p.JobPostingSkills).ThenInclude(js => js.Skill)
            .Include(p => p.JobPostingMajors).ThenInclude(jm => jm.Major)
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        var hasApplied = false;
        int? activeApplicationId = null;
        if (string.Equals(user.Role, "STUDENT", StringComparison.OrdinalIgnoreCase))
        {
            if (posting.PostingStatus != PostingStatus.PUBLISHED || posting.Organization.ApprovalStatus != OrganizationApprovalStatus.APPROVED)
                throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

            var profileId = await _db.StudentProfiles.AsNoTracking()
                .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
                .Select(s => (int?)s.StudentProfileId)
                .FirstOrDefaultAsync(ct);

            if (profileId.HasValue)
            {
                activeApplicationId = await _db.Applications.AsNoTracking()
                    .Where(a => a.JobPostingId == postingId && a.TermEnrollment.StudentProfileId == profileId.Value)
                    .OrderByDescending(a => a.ApplicationId)
                    .Select(a => (int?)a.ApplicationId)
                    .FirstOrDefaultAsync(ct);
                hasApplied = activeApplicationId.HasValue;
            }
        }
        else if (string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase))
        {
            var orgId = await GetRecruiterOrgIdAsync(user.AccountId, ct);
            if (posting.OrganizationId != orgId)
                throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Tin tuyển dụng thuộc đơn vị khác.");
        }

        var heldOffers = await _db.Offers.AsNoTracking()
            .CountAsync(o => o.Application.JobPostingId == postingId
                             && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);

        var remaining = Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(posting.QuotaCount, heldOffers);
        var deadlineSeconds = Math.Max(0L, (long)(posting.DeadlineAt - DateTime.UtcNow).TotalSeconds);

        return new PostingDetailDto(
            posting.JobPostingId,
            posting.PostingTitle,
            posting.JobDescriptionText,
            posting.RequirementText,
            posting.BenefitText,
            posting.PostingStatus.ToString(),
            posting.QuotaCount,
            remaining,
            posting.DeadlineAt,
            deadlineSeconds,
            posting.WorkMode.ToString(),
            posting.WorkLocationText,
            posting.WeeklyHourCount,
            posting.HasAllowance,
            posting.AllowanceAmount,
            posting.MinimumGpa,
            posting.EnglishRequirementText,
            posting.ContactName,
            posting.ContactEmail,
            posting.ContactPhone,
            posting.Organization.OrganizationName,
            posting.JobPostingSkills.Select(s => new PostingSkillDetailDto(s.SkillId, s.Skill.SkillName, s.IsRequired)).ToList(),
            posting.JobPostingMajors.Select(m => new MajorSummaryDto(m.MajorId, m.Major.MajorCode, m.Major.MajorName)).ToList(),
            hasApplied,
            activeApplicationId,
            FormatAllowanceDisplay(posting.HasAllowance, posting.AllowanceAmount, posting.BenefitText));
    }

    public async Task<PostingStatusResultDto> CreateDraftAsync(CurrentUserContext user, CreateJobPostingDraftRequest request, CancellationToken ct = default)
    {
        var orgId = await RequireApprovedOrganizationAsync(user.AccountId, ct);

        if (request.OjtTermId <= 0 || request.QuotaCount < 1 || request.WeeklyHourCount is < 20 or > 48
            || request.DeadlineAt <= DateTime.UtcNow
            || string.IsNullOrWhiteSpace(request.PostingTitle) || request.PostingTitle.Length is < 5 or > 200
            || string.IsNullOrWhiteSpace(request.JobDescriptionText) || request.JobDescriptionText.Length is < 20 or > 5000
            || string.IsNullOrWhiteSpace(request.RequirementText) || request.RequirementText.Length is < 10 or > 3000
            || string.IsNullOrWhiteSpace(request.WorkLocationText) || request.WorkLocationText.Length is < 5 or > 300
            || !Enum.TryParse<WorkMode>(request.WorkMode, true, out var workMode)
            || request.MajorIds.Count == 0)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu tạo tin tuyển dụng không hợp lệ.");
        }

        if (!request.HasAllowance && request.AllowanceAmount.HasValue)
            throw new BusinessException(400, ErrorCodes.Validation, "Khi không có trợ cấp (HasAllowance=false), mức trợ cấp phải để trống.");

        var termExists = await _db.OjtTerms.AnyAsync(t => t.OjtTermId == request.OjtTermId, ct);
        if (!termExists)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        await ValidateActiveMajorsAndSkillsAsync(request.MajorIds, request.Skills.Select(s => s.SkillId), ct);

        var now = DateTime.UtcNow;
        var posting = new JobPosting
        {
            OrganizationId = orgId,
            OjtTermId = request.OjtTermId,
            PostingTitle = request.PostingTitle.Trim(),
            JobDescriptionText = request.JobDescriptionText.Trim(),
            RequirementText = request.RequirementText.Trim(),
            BenefitText = request.BenefitText?.Trim(),
            WorkMode = workMode,
            WorkLocationText = request.WorkLocationText.Trim(),
            WeeklyHourCount = request.WeeklyHourCount,
            QuotaCount = request.QuotaCount,
            DeadlineAt = request.DeadlineAt,
            HasAllowance = request.HasAllowance,
            AllowanceAmount = request.HasAllowance ? request.AllowanceAmount : null,
            MinimumGpa = request.MinimumGpa,
            EnglishRequirementText = request.EnglishRequirementText?.Trim(),
            ContactName = request.ContactName?.Trim(),
            ContactEmail = request.ContactEmail?.Trim(),
            ContactPhone = request.ContactPhone?.Trim(),
            PostingStatus = PostingStatus.DRAFT,
            CreatedAt = now
        };
        _db.JobPostings.Add(posting);
        await _db.SaveChangesAsync(ct);

        foreach (var majorId in request.MajorIds.Distinct())
            _db.JobPostingMajors.Add(new JobPostingMajor { JobPostingId = posting.JobPostingId, MajorId = majorId, CreatedAt = now });

        foreach (var s in request.Skills.GroupBy(x => x.SkillId).Select(g => g.First()))
            _db.JobPostingSkills.Add(new JobPostingSkill { JobPostingId = posting.JobPostingId, SkillId = s.SkillId, IsRequired = s.IsRequired, CreatedAt = now });

        await _db.SaveChangesAsync(ct);
        return new PostingStatusResultDto(posting.JobPostingId, posting.PostingStatus.ToString());
    }

    public async Task<PostingUpdatedResultDto> UpdatePostingAsync(
        CurrentUserContext user, int postingId, UpdateJobPostingRequest request, CancellationToken ct = default)
    {
        if (postingId <= 0 || !Enum.TryParse<WorkMode>(request.WorkMode, true, out var workMode) || request.MajorIds.Count == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu cập nhật tin không hợp lệ.");

        var orgId = await RequireApprovedOrganizationAsync(user.AccountId, ct);

        var posting = await _db.JobPostings
            .Include(p => p.JobPostingMajors)
            .Include(p => p.JobPostingSkills)
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(posting.OrganizationId, orgId, "Tin tuyển dụng thuộc đơn vị khác.");

        var heldOffers = await _db.Offers.CountAsync(
            o => o.Application.JobPostingId == postingId
                 && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);

        if (request.QuotaCount < heldOffers)
            throw new BusinessException(409, ErrorCodes.Conflict, $"Chỉ tiêu mới ({request.QuotaCount}) không được nhỏ hơn số Offer đang giữ chỗ ({heldOffers}).");

        await ValidateActiveMajorsAndSkillsAsync(request.MajorIds, request.Skills.Select(s => s.SkillId), ct);

        var requiresApproval = await _config.GetSystemBoolAsync("POSTING_REQUIRES_ADMIN_APPROVAL", true, ct);
        var now = DateTime.UtcNow;

        posting.PostingTitle = request.PostingTitle.Trim();
        posting.JobDescriptionText = request.JobDescriptionText.Trim();
        posting.RequirementText = request.RequirementText.Trim();
        posting.BenefitText = request.BenefitText?.Trim();
        posting.WorkMode = workMode;
        posting.WorkLocationText = request.WorkLocationText.Trim();
        posting.WeeklyHourCount = request.WeeklyHourCount;
        posting.QuotaCount = request.QuotaCount;
        posting.DeadlineAt = request.DeadlineAt;
        if (request.HasAllowance.HasValue)
        {
            posting.HasAllowance = request.HasAllowance.Value;
            posting.AllowanceAmount = posting.HasAllowance ? request.AllowanceAmount : null;
        }
        if (request.MinimumGpa.HasValue) posting.MinimumGpa = request.MinimumGpa;
        if (request.EnglishRequirementText is not null) posting.EnglishRequirementText = request.EnglishRequirementText.Trim();
        if (request.ContactName is not null) posting.ContactName = request.ContactName.Trim();
        if (request.ContactEmail is not null) posting.ContactEmail = request.ContactEmail.Trim();
        if (request.ContactPhone is not null) posting.ContactPhone = request.ContactPhone.Trim();

        if (posting.PostingStatus == PostingStatus.PUBLISHED && requiresApproval)
            posting.PostingStatus = PostingStatus.PENDING_APPROVAL;

        posting.UpdatedAt = now;

        _db.JobPostingMajors.RemoveRange(posting.JobPostingMajors);
        _db.JobPostingSkills.RemoveRange(posting.JobPostingSkills);

        foreach (var majorId in request.MajorIds.Distinct())
            _db.JobPostingMajors.Add(new JobPostingMajor { JobPostingId = posting.JobPostingId, MajorId = majorId, CreatedAt = now });

        foreach (var s in request.Skills.GroupBy(x => x.SkillId).Select(g => g.First()))
            _db.JobPostingSkills.Add(new JobPostingSkill { JobPostingId = posting.JobPostingId, SkillId = s.SkillId, IsRequired = s.IsRequired, CreatedAt = now });

        await _db.SaveChangesAsync(ct);
        return new PostingUpdatedResultDto(posting.JobPostingId, posting.PostingStatus.ToString(), posting.UpdatedAt);
    }

    public async Task<PostingStatusResultDto> SubmitOrPublishPostingAsync(CurrentUserContext user, int postingId, CancellationToken ct = default)
    {
        if (postingId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "postingId không hợp lệ.");

        var orgId = await RequireApprovedOrganizationAsync(user.AccountId, ct);
        var posting = await _db.JobPostings.Include(p => p.OjtTerm)
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(posting.OrganizationId, orgId, "Tin tuyển dụng thuộc đơn vị khác.");

        if (posting.PostingStatus != PostingStatus.DRAFT)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể gửi duyệt hoặc công bố tin từ trạng thái DRAFT.");

        var now = DateTime.UtcNow;
        if (posting.DeadlineAt <= now || posting.QuotaCount < 1 || posting.OjtTerm.EndsAt < now)
            throw new BusinessException(422, ErrorCodes.PosExpiredOrNoQuota, "Hạn nộp hoặc chỉ tiêu tuyển dụng không hợp lệ.");

        var requiresApproval = await _config.GetSystemBoolAsync("POSTING_REQUIRES_ADMIN_APPROVAL", true, ct);
        posting.PostingStatus = Br07OrgAndPostingApprovalRule.ResolvePublishTarget(requiresApproval);
        if (posting.PostingStatus == PostingStatus.PUBLISHED)
            posting.PublishedAt = now;
        posting.UpdatedAt = now;

        await _db.SaveChangesAsync(ct);
        return new PostingStatusResultDto(posting.JobPostingId, posting.PostingStatus.ToString());
    }

    public async Task<PostingClosedResultDto> ClosePostingAsync(CurrentUserContext user, int postingId, CancellationToken ct = default)
    {
        if (postingId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "postingId không hợp lệ.");

        var orgId = await GetRecruiterOrgIdAsync(user.AccountId, ct)
            ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận.");

        var posting = await _db.JobPostings.FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(posting.OrganizationId, orgId, "Tin tuyển dụng thuộc đơn vị khác.");

        if (posting.PostingStatus is not (PostingStatus.PUBLISHED or PostingStatus.PENDING_APPROVAL))
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Không thể đóng tin từ trạng thái hiện tại.");

        var now = DateTime.UtcNow;
        posting.PostingStatus = PostingStatus.CLOSED;
        posting.ClosedAt = now;
        posting.UpdatedAt = now;
        await _db.SaveChangesAsync(ct);

        return new PostingClosedResultDto(posting.JobPostingId, posting.PostingStatus.ToString(), posting.ClosedAt);
    }

    public async Task<PagedResult<OrgPostingItemDto>> ListMyOrganizationPostingsAsync(
        CurrentUserContext user, int page, int pageSize, string? status, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        PostingStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<PostingStatus>(status, true, out var ps))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = ps;
        }

        var orgId = await GetRecruiterOrgIdAsync(user.AccountId, ct)
            ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận.");

        var query = _db.JobPostings.AsNoTracking().Where(p => p.OrganizationId == orgId && p.DeletedAt == null);
        if (parsedStatus.HasValue) query = query.Where(p => p.PostingStatus == parsedStatus.Value);

        var total = await query.CountAsync(ct);
        var raw = await query
            .OrderByDescending(p => p.UpdatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(p => new
            {
                p.JobPostingId,
                p.PostingTitle,
                PostingStatus = p.PostingStatus.ToString(),
                p.QuotaCount,
                HeldOffersCount = p.Applications.Count(a => a.Offers.Any(o => o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED)),
                ApplicationCount = p.Applications.Count,
                p.DeadlineAt,
                p.UpdatedAt
            })
            .ToListAsync(ct);

        var items = raw.Select(p => new OrgPostingItemDto(
            p.JobPostingId,
            p.PostingTitle,
            p.PostingStatus,
            p.QuotaCount,
            Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(p.QuotaCount, p.HeldOffersCount),
            p.ApplicationCount,
            p.DeadlineAt,
            p.UpdatedAt)).ToList();

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<OrgPostingItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<AdminPostingListDto> AdminListPostingsAsync(
        int page, int pageSize, string? status, int? organizationId, int? termId, string? keyword, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        PostingStatus? parsedStatus = PostingStatus.PENDING_APPROVAL;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<PostingStatus>(status, true, out var ps))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = ps;
        }

        var requiresApproval = await _config.GetSystemBoolAsync("POSTING_REQUIRES_ADMIN_APPROVAL", true, ct);
        var query = _db.JobPostings.AsNoTracking().Where(p => p.DeletedAt == null);
        if (parsedStatus.HasValue) query = query.Where(p => p.PostingStatus == parsedStatus.Value);
        if (organizationId.HasValue && organizationId.Value > 0) query = query.Where(p => p.OrganizationId == organizationId.Value);
        if (termId.HasValue && termId.Value > 0) query = query.Where(p => p.OjtTermId == termId.Value);
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(p => p.PostingTitle.ToLower().Contains(kw) || p.Organization.OrganizationName.ToLower().Contains(kw));
        }

        var total = await query.CountAsync(ct);
        var rawItems = await query
            .OrderByDescending(p => p.UpdatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(p => new
            {
                p.JobPostingId,
                p.PostingTitle,
                p.OrganizationId,
                OrganizationName = p.Organization.OrganizationName,
                OrganizationApprovalStatus = p.Organization.ApprovalStatus.ToString(),
                p.OjtTermId,
                p.QuotaCount,
                p.DeadlineAt,
                PostingStatus = p.PostingStatus.ToString(),
                p.UpdatedAt,
                HeldOffersCount = _db.Offers.Count(o => o.Application.JobPostingId == p.JobPostingId && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED)),
                AcceptedCount = _db.Offers.Count(o => o.Application.JobPostingId == p.JobPostingId && o.OfferStatus == OfferStatus.ACCEPTED),
            })
            .ToListAsync(ct);

        var items = rawItems.Select(p => new AdminPostingItemDto(
            p.JobPostingId,
            p.PostingTitle,
            p.OrganizationId,
            p.OrganizationName,
            p.OrganizationApprovalStatus,
            p.OjtTermId,
            p.QuotaCount,
            p.DeadlineAt,
            p.PostingStatus,
            p.UpdatedAt,
            p.HeldOffersCount,
            p.AcceptedCount,
            Math.Max(0, p.QuotaCount - p.HeldOffersCount))).ToList();

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new AdminPostingListDto(requiresApproval, items, page, pageSize, total, totalPages);
    }

    public async Task<ApproveOrRejectPostingResultDto> AdminApproveOrRejectPostingAsync(
        int postingId, ApproveOrRejectPostingRequest request, CancellationToken ct = default)
    {
        if (postingId <= 0 || string.IsNullOrWhiteSpace(request.Decision))
            throw new BusinessException(400, ErrorCodes.Validation, "postingId và decision là bắt buộc.");

        var decision = request.Decision.Trim().ToUpperInvariant();
        if (decision is not ("APPROVE" or "REJECT"))
            throw new BusinessException(400, ErrorCodes.Validation, "decision chỉ nhận APPROVE hoặc REJECT.");
        if (decision == "REJECT" && (string.IsNullOrWhiteSpace(request.Reason) || request.Reason.Length > 500))
            throw new BusinessException(400, ErrorCodes.Validation, "Khi từ chối tin bắt buộc nhập reason (1..500 ký tự).");

        var posting = await _db.JobPostings.Include(p => p.Organization)
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        if (posting.PostingStatus != PostingStatus.PENDING_APPROVAL)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể kiểm duyệt tin đang ở trạng thái PENDING_APPROVAL.");

        var now = DateTime.UtcNow;
        if (decision == "APPROVE")
        {
            if (posting.Organization.ApprovalStatus != OrganizationApprovalStatus.APPROVED || posting.QuotaCount < 1 || posting.DeadlineAt <= now)
                throw new BusinessException(409, ErrorCodes.Conflict, "Đơn vị chưa APPROVED hoặc tin đã quá hạn nộp.");

            posting.PostingStatus = PostingStatus.PUBLISHED;
            posting.PublishedAt = now;
        }
        else
        {
            posting.PostingStatus = PostingStatus.DRAFT;
        }

        posting.UpdatedAt = now;
        await _db.SaveChangesAsync(ct);

        return new ApproveOrRejectPostingResultDto(posting.JobPostingId, posting.PostingStatus.ToString(), posting.PublishedAt);
    }

    public async Task<int> CloseExpiredPostingsAsync(CancellationToken ct = default)
    {
        var now = DateTime.UtcNow;
        var expired = await _db.JobPostings
            .Where(p => p.DeletedAt == null && p.PostingStatus == PostingStatus.PUBLISHED && p.DeadlineAt < now)
            .ToListAsync(ct);

        foreach (var p in expired)
        {
            p.PostingStatus = PostingStatus.CLOSED;
            p.ClosedAt = now;
            p.UpdatedAt = now;
        }

        if (expired.Count > 0)
            await _db.SaveChangesAsync(ct);
        return expired.Count;
    }

    private async Task<int?> GetRecruiterOrgIdAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
            .Where(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null)
            .Select(m => (int?)m.OrganizationId)
            .FirstOrDefaultAsync(ct);

    private async Task<int> RequireApprovedOrganizationAsync(int accountId, CancellationToken ct)
    {
        var member = await _db.OrganizationMembers.AsNoTracking()
            .Include(m => m.Organization)
            .FirstOrDefaultAsync(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null, ct)
            ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận.");

        if (member.Organization.ApprovalStatus != OrganizationApprovalStatus.APPROVED)
            throw new BusinessException(403, ErrorCodes.OrgNotApproved, "Đơn vị chưa được Admin phê duyệt.");

        return member.OrganizationId;
    }

    private async Task ValidateActiveMajorsAndSkillsAsync(IEnumerable<int> majorIds, IEnumerable<int> skillIds, CancellationToken ct)
    {
        var distinctMajors = majorIds.Distinct().ToList();
        var activeMajors = await _db.Majors.CountAsync(m => distinctMajors.Contains(m.MajorId) && m.IsActive, ct);
        if (activeMajors != distinctMajors.Count)
            throw new BusinessException(400, ErrorCodes.Validation, "Danh sách ngành học chứa mục không tồn tại hoặc đã ngừng hoạt động.");

        var distinctSkills = skillIds.Distinct().ToList();
        if (distinctSkills.Count > 0)
        {
            var activeSkills = await _db.Skills.CountAsync(s => distinctSkills.Contains(s.SkillId) && s.IsActive, ct);
            if (activeSkills != distinctSkills.Count)
                throw new BusinessException(400, ErrorCodes.Validation, "Danh sách kỹ năng chứa mục không tồn tại hoặc đã ngừng hoạt động.");
        }
    }

    private static readonly CultureInfo ViCulture = CultureInfo.GetCultureInfo("vi-VN");
    private static readonly Regex RangeWithUnitRx = new(
        @"(\d+(?:[.,]\d+)*)\s*(M|tr|triệu|k|nghìn)?\s*(?:VNĐ|VND|vnđ|đ)?\s*(?:đến|-|–|to)\s*(\d+(?:[.,]\d+)*)\s*(M|tr|triệu|k|nghìn)?\s*(?:VNĐ|VND|vnđ|đ)?\s*/\s*(giờ|h|ngày|tháng|tuần)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);
    private static readonly Regex SingleWithUnitRx = new(
        @"(\d+(?:[.,]\d+)*)\s*(M|tr|triệu|k|nghìn)?\s*(?:VNĐ|VND|vnđ|đ)?\s*/\s*(giờ|h|ngày|tháng|tuần)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);
    private static readonly Regex RangeCurrencyRx = new(
        @"(\d+(?:[.,]\d+)*)\s*(?:VNĐ|VND|vnđ|đ)\s*(?:đến|-|–|to)\s*(\d+(?:[.,]\d+)*)\s*(?:VNĐ|VND|vnđ|đ)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);

    private static decimal? ParseAmount(string raw, string? scale)
    {
        var s = raw.Trim();
        if (Regex.IsMatch(s, @"^\d{1,3}([.,]\d{3})+$"))
            s = s.Replace(".", "").Replace(",", "");
        else
            s = s.Replace(",", ".");
        if (!decimal.TryParse(s, NumberStyles.Number, CultureInfo.InvariantCulture, out var val))
            return null;
        var sc = (scale ?? "").ToLowerInvariant();
        if (sc is "m" or "tr" or "triệu") val *= 1_000_000m;
        else if (sc is "k" or "nghìn") val *= 1_000m;
        return val;
    }

    private static string NormalizeUnit(string raw) => raw.ToLowerInvariant() switch
    {
        "h" or "giờ" => "giờ",
        "ngày" => "ngày",
        "tuần" => "tuần",
        _ => "tháng"
    };

    private static string FmtVnd(decimal v) => string.Format(ViCulture, "{0:N0}", v);

    private static string? FormatAllowanceDisplay(bool hasAllowance, decimal? allowanceAmount, string? benefitText)
    {
        if (!hasAllowance) return null;
        if (!string.IsNullOrWhiteSpace(benefitText))
        {
            var rm = RangeWithUnitRx.Match(benefitText);
            if (rm.Success)
            {
                var unitScale = rm.Groups[2].Success ? rm.Groups[2].Value : rm.Groups[4].Value;
                var min = ParseAmount(rm.Groups[1].Value, unitScale);
                var max = ParseAmount(rm.Groups[3].Value, rm.Groups[4].Value);
                var unit = NormalizeUnit(rm.Groups[5].Value);
                if (min.HasValue && max.HasValue && max >= min)
                    return min == max ? $"{FmtVnd(min.Value)} VNĐ/{unit}" : $"{FmtVnd(min.Value)} – {FmtVnd(max.Value)} VNĐ/{unit}";
            }

            var singles = SingleWithUnitRx.Matches(benefitText)
                .Select(m => (Val: ParseAmount(m.Groups[1].Value, m.Groups[2].Value), Unit: NormalizeUnit(m.Groups[3].Value)))
                .Where(x => x.Val.HasValue && x.Val.Value > 0)
                .ToList();
            if (singles.Count > 0)
            {
                var firstUnit = singles[0].Unit;
                var sameUnit = singles.Where(x => x.Unit == firstUnit).Select(x => x.Val!.Value).Distinct().OrderBy(x => x).ToList();
                if (sameUnit.Count >= 2)
                    return $"{FmtVnd(sameUnit[0])} – {FmtVnd(sameUnit[^1])} VNĐ/{firstUnit}";
                return $"{FmtVnd(sameUnit[0])} VNĐ/{firstUnit}";
            }

            var rc = RangeCurrencyRx.Match(benefitText);
            if (rc.Success)
            {
                var min = ParseAmount(rc.Groups[1].Value, null);
                var max = ParseAmount(rc.Groups[2].Value, null);
                if (min.HasValue && max.HasValue && max > min)
                    return $"{FmtVnd(min.Value)} – {FmtVnd(max.Value)} VNĐ";
            }
        }

        if (!allowanceAmount.HasValue || allowanceAmount.Value <= 0) return null;
        var amt = allowanceAmount.Value;
        var fallbackUnit = amt < 100_000m ? "giờ" : amt < 500_000m ? "ngày" : "tháng";
        return $"{FmtVnd(amt)} VNĐ/{fallbackUnit}";
    }
}
