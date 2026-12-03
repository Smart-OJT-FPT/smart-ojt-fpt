using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class OfferService : IOfferService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;

    public OfferService(AppDbContext db, IDynamicConfigService config)
    {
        _db = db;
        _config = config;
    }

    public async Task<SendOfferResultDto> SendOfferAsync(
        CurrentUserContext user, int applicationId, SendOfferRequest request, CancellationToken ct = default)
    {
        if (applicationId <= 0 || string.IsNullOrWhiteSpace(request.OfferConditionText) || request.OfferConditionText.Length is < 10 or > 2000)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu gửi Offer không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var app = await _db.Applications
            .Include(a => a.JobPosting)
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn thuộc đơn vị khác.");

        var minTtl = await _config.GetTermIntAsync(app.TermEnrollment.OjtTermId, "OFFER_MIN_TTL_HOURS", 24, ct);
        var defaultTtl = await _config.GetTermIntAsync(app.TermEnrollment.OjtTermId, "OFFER_DEFAULT_TTL_HOURS", 72, ct);
        var ttlHours = Br04OfferTtlAndQuotaRestoreRule.ResolveAndValidateTtlHours(request.ExpiresInHours, minTtl, defaultTtl);

        if (app.ApplicationStatus != ApplicationStatus.INTERVIEWED_PASSED)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể gửi Offer cho đơn ở trạng thái INTERVIEWED_PASSED.");

        var hasActiveOffer = await _db.Offers.AnyAsync(
            o => o.ApplicationId == applicationId && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);
        if (hasActiveOffer)
            throw new BusinessException(409, ErrorCodes.OfrAlreadyExists, "Đơn này đã có Offer đang hiệu lực.");

        var heldOffers = await _db.Offers.CountAsync(
            o => o.Application.JobPostingId == app.JobPostingId
                 && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);
        var remainingQuota = Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(app.JobPosting.QuotaCount, heldOffers);
        if (remainingQuota <= 0)
            throw new BusinessException(422, ErrorCodes.PosExpiredOrNoQuota, "Tin tuyển dụng đã hết chỉ tiêu.");

        var now = DateTime.UtcNow;
        var offer = new Offer
        {
            ApplicationId = app.ApplicationId,
            OfferStatus = OfferStatus.OFFERED,
            OfferConditionText = request.OfferConditionText.Trim(),
            SentAt = now,
            ExpiresAt = now.AddHours(ttlHours),
            CreatedAt = now
        };
        _db.Offers.Add(offer);

        app.ApplicationStatus = ApplicationStatus.OFFERED;
        app.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = app.ApplicationId,
            FromStatus = ApplicationStatus.INTERVIEWED_PASSED,
            ToStatus = ApplicationStatus.OFFERED,
            ChangedByAccountId = user.AccountId,
            ChangeReason = "Đơn vị gửi lời mời thực tập (Offer)",
            ChangedAt = now
        });

        await _db.SaveChangesAsync(ct);

        _db.Notifications.Add(new Notification
        {
            AccountId = app.TermEnrollment.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = "OFFER_SENT",
            RelatedEntityType = "OFFER",
            RelatedEntityId = offer.OfferId,
            TitleText = "Bạn nhận được lời mời thực tập mới",
            BodyText = $"Vị trí {app.JobPosting.PostingTitle} đã gửi Offer. Hạn phản hồi đến {offer.ExpiresAt:dd/MM/yyyy HH:mm} UTC.",
            DeduplicationKey = $"OFFER_SENT:{offer.OfferId}",
            ScheduledAt = now,
            DeliveryStatus = NotificationDeliveryStatus.PENDING,
            CreatedAt = now
        });
        await _db.SaveChangesAsync(ct);

        return new SendOfferResultDto(offer.OfferId, offer.ApplicationId, offer.OfferStatus.ToString(), offer.ExpiresAt);
    }

    public async Task<WithdrawOfferResultDto> WithdrawOfferAsync(
        CurrentUserContext user, int offerId, WithdrawOfferRequest? request, CancellationToken ct = default)
    {
        if (offerId <= 0 || request?.Reason?.Length > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu thu hồi Offer không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var offer = await _db.Offers
            .Include(o => o.Application).ThenInclude(a => a.JobPosting)
            .Include(o => o.Application).ThenInclude(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .FirstOrDefaultAsync(o => o.OfferId == offerId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy lời mời (Offer).");

        Br06CrossTenantIsolationRule.EnsureSameOwner(offer.Application.JobPosting.OrganizationId, orgId, "Offer thuộc đơn vị khác.");

        if (offer.OfferStatus != OfferStatus.OFFERED)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể thu hồi Offer đang ở trạng thái OFFERED.");

        var now = DateTime.UtcNow;
        offer.OfferStatus = OfferStatus.WITHDRAWN;
        offer.RespondedAt = now;
        offer.UpdatedAt = now;

        offer.Application.ApplicationStatus = ApplicationStatus.INTERVIEWED_PASSED;
        offer.Application.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = offer.ApplicationId,
            FromStatus = ApplicationStatus.OFFERED,
            ToStatus = ApplicationStatus.INTERVIEWED_PASSED,
            ChangedByAccountId = user.AccountId,
            ChangeReason = string.IsNullOrWhiteSpace(request?.Reason) ? "Đơn vị thu hồi Offer" : request.Reason.Trim(),
            ChangedAt = now
        });

        _db.Notifications.Add(new Notification
        {
            AccountId = offer.Application.TermEnrollment.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = "STATUS_CHANGED",
            RelatedEntityType = "OFFER",
            RelatedEntityId = offer.OfferId,
            TitleText = "Lời mời thực tập đã được thu hồi",
            BodyText = $"Offer cho vị trí {offer.Application.JobPosting.PostingTitle} đã được đơn vị thu hồi.",
            DeduplicationKey = $"OFFER_WITHDRAWN:{offer.OfferId}",
            ScheduledAt = now,
            DeliveryStatus = NotificationDeliveryStatus.PENDING,
            CreatedAt = now
        });

        await _db.SaveChangesAsync(ct);

        return new WithdrawOfferResultDto(offer.OfferId, offer.OfferStatus.ToString(), offer.Application.ApplicationStatus.ToString());
    }

    public async Task<IReadOnlyList<StudentOfferItemDto>> ListMyOffersAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var now = DateTime.UtcNow;
        var raw = await _db.Offers.AsNoTracking()
            .Where(o => o.Application.TermEnrollment.StudentProfileId == profileId)
            .OrderByDescending(o => o.SentAt)
            .Select(o => new
            {
                o.OfferId,
                o.ApplicationId,
                o.Application.JobPosting.PostingTitle,
                o.Application.JobPosting.Organization.OrganizationName,
                o.OfferStatus,
                o.ExpiresAt
            })
            .ToListAsync(ct);

        return raw.Select(o => new StudentOfferItemDto(
            o.OfferId,
            o.ApplicationId,
            o.PostingTitle,
            o.OrganizationName,
            o.OfferStatus.ToString(),
            o.ExpiresAt,
            o.OfferStatus == OfferStatus.OFFERED ? Math.Max(0L, (long)(o.ExpiresAt - now).TotalSeconds) : 0L)).ToList();
    }

    public async Task<OfferDetailDto> GetOfferDetailAsync(CurrentUserContext user, int offerId, CancellationToken ct = default)
    {
        if (offerId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "offerId không hợp lệ.");

        var offer = await _db.Offers.AsNoTracking()
            .Include(o => o.Application).ThenInclude(a => a.TermEnrollment)
            .Include(o => o.Application).ThenInclude(a => a.JobPosting)
            .FirstOrDefaultAsync(o => o.OfferId == offerId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy lời mời (Offer).");

        if (string.Equals(user.Role, "STUDENT", StringComparison.OrdinalIgnoreCase))
        {
            var profileId = await _db.StudentProfiles.AsNoTracking()
                .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
                .Select(s => (int?)s.StudentProfileId)
                .FirstOrDefaultAsync(ct) ?? 0;
            Br06CrossTenantIsolationRule.EnsureSameOwner(offer.Application.TermEnrollment.StudentProfileId, profileId, "Không có quyền xem Offer này.");
        }
        else if (string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase))
        {
            var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);
            Br06CrossTenantIsolationRule.EnsureSameOwner(offer.Application.JobPosting.OrganizationId, orgId, "Không có quyền xem Offer này.");
        }

        var remaining = offer.OfferStatus == OfferStatus.OFFERED
            ? Math.Max(0L, (long)(offer.ExpiresAt - DateTime.UtcNow).TotalSeconds)
            : 0L;

        return new OfferDetailDto(
            offer.OfferId,
            offer.ApplicationId,
            offer.OfferStatus.ToString(),
            offer.OfferConditionText,
            offer.SentAt,
            offer.ExpiresAt,
            remaining);
    }

    public async Task<AcceptOfferResultDto> AcceptOfferAsync(CurrentUserContext user, int offerId, CancellationToken ct = default)
    {
        if (offerId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "offerId không hợp lệ.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var offer = await _db.Offers
            .Include(o => o.Application).ThenInclude(a => a.TermEnrollment)
            .Include(o => o.Application).ThenInclude(a => a.JobPosting)
            .FirstOrDefaultAsync(o => o.OfferId == offerId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy lời mời (Offer).");

        Br06CrossTenantIsolationRule.EnsureSameOwner(offer.Application.TermEnrollment.StudentProfileId, profileId, "Offer không thuộc sinh viên này.");

        var enrollment = offer.Application.TermEnrollment;
        Br01SinglePlacementRule.EnsureNotPlaced(enrollment.EnrollmentStatus);

        var now = DateTime.UtcNow;
        Br04OfferTtlAndQuotaRestoreRule.EnsureRespondable(offer.OfferStatus, offer.ExpiresAt, now);

        offer.OfferStatus = OfferStatus.ACCEPTED;
        offer.RespondedAt = now;
        offer.UpdatedAt = now;

        offer.Application.ApplicationStatus = ApplicationStatus.ACCEPTED;
        offer.Application.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = offer.ApplicationId,
            FromStatus = ApplicationStatus.OFFERED,
            ToStatus = ApplicationStatus.ACCEPTED,
            ChangedByAccountId = user.AccountId,
            ChangeReason = "Sinh viên chấp nhận Offer (chốt vị trí OJT)",
            ChangedAt = now
        });

        enrollment.EnrollmentStatus = EnrollmentStatus.PLACED;
        enrollment.PlacedApplicationId = offer.ApplicationId;
        enrollment.PlacedAt = now;
        enrollment.UpdatedAt = now;

        // BR-01: VOID mọi đơn đang hoạt động khác & WITHDRAWN mọi Offer OFFERED còn lại của TermEnrollment
        var otherApps = await _db.Applications
            .Where(a => a.TermEnrollmentId == enrollment.TermEnrollmentId
                        && a.ApplicationId != offer.ApplicationId
                        && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus))
            .ToListAsync(ct);

        foreach (var other in otherApps)
        {
            var prev = other.ApplicationStatus;
            other.ApplicationStatus = ApplicationStatus.VOIDED;
            other.UpdatedAt = now;
            _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
            {
                ApplicationId = other.ApplicationId,
                FromStatus = prev,
                ToStatus = ApplicationStatus.VOIDED,
                ChangedByAccountId = null,
                ChangeReason = "Tự động vô hiệu hóa do sinh viên đã chốt vị trí OJT khác",
                ChangedAt = now
            });
        }

        var otherOffers = await _db.Offers
            .Where(o => o.Application.TermEnrollmentId == enrollment.TermEnrollmentId
                        && o.OfferId != offer.OfferId
                        && o.OfferStatus == OfferStatus.OFFERED)
            .ToListAsync(ct);
        foreach (var o in otherOffers)
        {
            o.OfferStatus = OfferStatus.WITHDRAWN;
            o.RespondedAt = now;
            o.UpdatedAt = now;
        }

        await _db.SaveChangesAsync(ct);

        return new AcceptOfferResultDto(
            offer.OfferId,
            offer.OfferStatus.ToString(),
            offer.Application.ApplicationStatus.ToString(),
            enrollment.EnrollmentStatus.ToString());
    }

    public async Task<DeclineOfferResultDto> DeclineOfferAsync(
        CurrentUserContext user, int offerId, DeclineOfferRequest? request, CancellationToken ct = default)
    {
        if (offerId <= 0 || request?.Reason?.Length > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu từ chối Offer không hợp lệ.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var offer = await _db.Offers
            .Include(o => o.Application).ThenInclude(a => a.TermEnrollment)
            .FirstOrDefaultAsync(o => o.OfferId == offerId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy lời mời (Offer).");

        Br06CrossTenantIsolationRule.EnsureSameOwner(offer.Application.TermEnrollment.StudentProfileId, profileId, "Offer không thuộc sinh viên này.");

        var now = DateTime.UtcNow;
        Br04OfferTtlAndQuotaRestoreRule.EnsureRespondable(offer.OfferStatus, offer.ExpiresAt, now);

        offer.OfferStatus = OfferStatus.DECLINED;
        offer.RespondedAt = now;
        offer.UpdatedAt = now;

        offer.Application.ApplicationStatus = ApplicationStatus.DECLINED;
        offer.Application.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = offer.ApplicationId,
            FromStatus = ApplicationStatus.OFFERED,
            ToStatus = ApplicationStatus.DECLINED,
            ChangedByAccountId = user.AccountId,
            ChangeReason = string.IsNullOrWhiteSpace(request?.Reason) ? "Sinh viên từ chối Offer" : request.Reason.Trim(),
            ChangedAt = now
        });

        await _db.SaveChangesAsync(ct);

        var enrollment = offer.Application.TermEnrollment;
        var remainingActive = await _db.Applications.CountAsync(
            a => a.TermEnrollmentId == enrollment.TermEnrollmentId
                 && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus), ct);

        if (remainingActive == 0 && enrollment.EnrollmentStatus == EnrollmentStatus.ACTIVE)
        {
            enrollment.EnrollmentStatus = EnrollmentStatus.ELIGIBLE;
            enrollment.UpdatedAt = now;
            await _db.SaveChangesAsync(ct);
        }

        return new DeclineOfferResultDto(offer.OfferId, offer.OfferStatus.ToString(), offer.Application.ApplicationStatus.ToString());
    }

    public async Task<IReadOnlyList<ConfirmedStudentDto>> ListConfirmedStudentsAsync(CurrentUserContext user, int? termId, CancellationToken ct = default)
    {
        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var query = _db.Offers.AsNoTracking()
            .Where(o => o.Application.JobPosting.OrganizationId == orgId
                        && o.OfferStatus == OfferStatus.ACCEPTED
                        && o.Application.TermEnrollment.EnrollmentStatus == EnrollmentStatus.PLACED);

        if (termId.HasValue && termId.Value > 0)
            query = query.Where(o => o.Application.TermEnrollment.OjtTermId == termId.Value);

        return await query
            .OrderByDescending(o => o.Application.TermEnrollment.PlacedAt)
            .Select(o => new ConfirmedStudentDto(
                o.Application.TermEnrollment.StudentProfile.StudentCode,
                o.Application.TermEnrollment.StudentProfile.FullName,
                o.Application.JobPosting.PostingTitle,
                o.Application.TermEnrollment.PlacedAt,
                o.OfferId))
            .ToListAsync(ct);
    }

    public async Task<int> ExpireOverdueOffersAsync(CancellationToken ct = default)
    {
        var now = DateTime.UtcNow;
        var overdue = await _db.Offers
            .Include(o => o.Application).ThenInclude(a => a.TermEnrollment)
            .Where(o => o.OfferStatus == OfferStatus.OFFERED && o.ExpiresAt < now)
            .ToListAsync(ct);

        foreach (var offer in overdue)
        {
            offer.OfferStatus = OfferStatus.EXPIRED;
            offer.UpdatedAt = now;

            if (offer.Application.ApplicationStatus == ApplicationStatus.OFFERED)
            {
                offer.Application.ApplicationStatus = ApplicationStatus.EXPIRED;
                offer.Application.UpdatedAt = now;

                _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
                {
                    ApplicationId = offer.ApplicationId,
                    FromStatus = ApplicationStatus.OFFERED,
                    ToStatus = ApplicationStatus.EXPIRED,
                    ChangedByAccountId = null,
                    ChangeReason = "Tự động hết hạn do quá TTL phản hồi Offer",
                    ChangedAt = now
                });
            }
        }

        if (overdue.Count > 0)
        {
            await _db.SaveChangesAsync(ct);

            var enrollmentIds = overdue.Select(o => o.Application.TermEnrollmentId).Distinct().ToList();
            foreach (var eid in enrollmentIds)
            {
                var enrollment = await _db.TermEnrollments.FirstAsync(e => e.TermEnrollmentId == eid, ct);
                if (enrollment.EnrollmentStatus == EnrollmentStatus.ACTIVE)
                {
                    var activeCount = await _db.Applications.CountAsync(
                        a => a.TermEnrollmentId == eid
                             && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus), ct);
                    if (activeCount == 0)
                    {
                        enrollment.EnrollmentStatus = EnrollmentStatus.ELIGIBLE;
                        enrollment.UpdatedAt = now;
                    }
                }
            }
            await _db.SaveChangesAsync(ct);
        }

        return overdue.Count;
    }

    private async Task<int> RequireRecruiterOrgIdAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
               .Where(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null)
               .Select(m => (int?)m.OrganizationId)
               .FirstOrDefaultAsync(ct)
           ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận nào.");

    public async Task<PagedResult<object>> ListOrganizationOffersAsync(CurrentUserContext user, int page, int pageSize, CancellationToken ct = default)
    {
        page = Math.Max(1, page);
        pageSize = Math.Clamp(pageSize, 1, 100);
        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var query = from o in _db.Offers.AsNoTracking()
                    join a in _db.Applications on o.ApplicationId equals a.ApplicationId
                    join e in _db.TermEnrollments on a.TermEnrollmentId equals e.TermEnrollmentId
                    join s in _db.StudentProfiles on e.StudentProfileId equals s.StudentProfileId
                    join p in _db.JobPostings on a.JobPostingId equals p.JobPostingId
                    where p.OrganizationId == orgId
                    orderby o.OfferId descending
                    select new { o, p.PostingTitle, s.FullName, s.StudentCode };

        var total = await query.CountAsync(ct);
        var rows = await query.Skip((page - 1) * pageSize).Take(pageSize).ToListAsync(ct);
        var now = DateTime.UtcNow;
        var items = rows.Select(x => (object)new
        {
            offerId = x.o.OfferId,
            applicationId = x.o.ApplicationId,
            studentName = x.FullName,
            studentCode = x.StudentCode,
            postingTitle = x.PostingTitle,
            offerStatus = x.o.OfferStatus.ToString(),
            offerConditionText = x.o.OfferConditionText,
            sentAt = x.o.SentAt,
            expiresAt = x.o.ExpiresAt,
            remainingSeconds = x.o.OfferStatus == OfferStatus.OFFERED ? Math.Max(0L, (long)(x.o.ExpiresAt - now).TotalSeconds) : 0L
        }).ToList();

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<object>(items, page, pageSize, total, totalPages);
    }
}
