using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class NotificationService : INotificationService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IEmailSender _emailSender;

    public NotificationService(AppDbContext db, IDynamicConfigService config, IEmailSender emailSender)
    {
        _db = db;
        _config = config;
        _emailSender = emailSender;
    }

    public async Task<NotificationListDto> ListMyNotificationsAsync(
        CurrentUserContext user, bool? unreadOnly, int page, int pageSize, CancellationToken ct = default, string? category = null)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        var baseQuery = _db.Notifications.AsNoTracking()
            .Where(n => n.AccountId == user.AccountId && n.NotificationChannel == NotificationChannel.IN_APP);

        var unreadCount = await baseQuery.CountAsync(n => n.ReadAt == null, ct);

        var filtered = unreadOnly == true ? baseQuery.Where(n => n.ReadAt == null) : baseQuery;
        if (category == "interview_offer")
            filtered = filtered.Where(n => n.RelatedEntityType == "INTERVIEW" || n.RelatedEntityType == "OFFER" || n.NotificationType.Contains("INTERVIEW") || n.NotificationType.Contains("OFFER"));
        else if (!string.IsNullOrEmpty(category))
            throw new BusinessException(400, ErrorCodes.Validation, "Loại thông báo không hợp lệ.");
        var total = await filtered.CountAsync(ct);

        var items = await filtered
            .OrderByDescending(n => n.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(n => new NotificationItemDto(
                n.NotificationId,
                n.NotificationType,
                n.TitleText,
                n.BodyText,
                n.RelatedEntityType,
                n.RelatedEntityId,
                n.ReadAt,
                n.CreatedAt))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new NotificationListDto(unreadCount, items, page, pageSize, total, totalPages);
    }

    public async Task<MarkNotificationReadDto> MarkAsReadAsync(CurrentUserContext user, long notificationId, CancellationToken ct = default)
    {
        if (notificationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "notificationId không hợp lệ.");

        var notif = await _db.Notifications.FirstOrDefaultAsync(n => n.NotificationId == notificationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy thông báo.");

        if (notif.AccountId != user.AccountId)
            throw new BusinessException(403, ErrorCodes.Forbidden, "Bạn không có quyền đánh dấu thông báo của người khác.");

        if (notif.ReadAt is null)
        {
            var now = DateTime.UtcNow;
            notif.ReadAt = now;
            notif.UpdatedAt = now;
            await _db.SaveChangesAsync(ct);
        }

        return new MarkNotificationReadDto(notif.NotificationId, notif.ReadAt);
    }

    public async Task<int> MarkAllAsReadAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var now = DateTime.UtcNow;
        return await _db.Notifications
            .Where(n => n.AccountId == user.AccountId && n.NotificationChannel == NotificationChannel.IN_APP && n.ReadAt == null)
            .ExecuteUpdateAsync(setters => setters.SetProperty(n => n.ReadAt, now).SetProperty(n => n.UpdatedAt, now), ct);
    }

    public async Task<int> GenerateRemindersAsync(CancellationToken ct = default)
    {
        var now = DateTime.UtcNow;
        int created = 0;

        var currentTerm = await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);
        var firstHours = currentTerm is null ? 24 : await _config.GetTermIntAsync(currentTerm.OjtTermId, "REMINDER_FIRST_HOURS", 24, ct);
        var secondHours = currentTerm is null ? 1 : await _config.GetTermIntAsync(currentTerm.OjtTermId, "REMINDER_SECOND_HOURS", 1, ct);

        foreach (var (hours, tag) in new[] { (firstHours, "24H"), (secondHours, "1H") })
        {
            var horizon = now.AddHours(hours);
            var interviews = await _db.Interviews.AsNoTracking()
                .Include(i => i.Application).ThenInclude(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
                .Include(i => i.Application).ThenInclude(a => a.JobPosting)
                .Where(i => i.InterviewStatus == InterviewStatus.CONFIRMED && i.StartsAt > now && i.StartsAt <= horizon)
                .ToListAsync(ct);

            foreach (var iv in interviews)
            {
                var dedup = $"REMINDER_INT_{tag}:{iv.InterviewId}";
                if (!await _db.Notifications.AnyAsync(n => n.DeduplicationKey == dedup, ct))
                {
                    _db.Notifications.Add(new Notification
                    {
                        AccountId = iv.Application.TermEnrollment.StudentProfile.AccountId,
                        NotificationChannel = NotificationChannel.IN_APP,
                        NotificationType = "INTERVIEW_REMINDER",
                        RelatedEntityType = "INTERVIEW",
                        RelatedEntityId = iv.InterviewId,
                        TitleText = $"Nhắc lịch phỏng vấn ({tag})",
                        BodyText = $"Ca phỏng vấn vị trí {iv.Application.JobPosting.PostingTitle} sẽ bắt đầu lúc {iv.StartsAt:dd/MM HH:mm} UTC.",
                        DeduplicationKey = dedup,
                        ScheduledAt = now,
                        DeliveryStatus = NotificationDeliveryStatus.PENDING,
                        CreatedAt = now
                    });
                    created++;
                }
            }

            var offers = await _db.Offers.AsNoTracking()
                .Include(o => o.Application).ThenInclude(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
                .Include(o => o.Application).ThenInclude(a => a.JobPosting)
                .Where(o => o.OfferStatus == OfferStatus.OFFERED && o.ExpiresAt > now && o.ExpiresAt <= horizon)
                .ToListAsync(ct);

            foreach (var offer in offers)
            {
                var dedup = $"REMINDER_OFR_{tag}:{offer.OfferId}";
                if (!await _db.Notifications.AnyAsync(n => n.DeduplicationKey == dedup, ct))
                {
                    _db.Notifications.Add(new Notification
                    {
                        AccountId = offer.Application.TermEnrollment.StudentProfile.AccountId,
                        NotificationChannel = NotificationChannel.IN_APP,
                        NotificationType = "OFFER_REMINDER",
                        RelatedEntityType = "OFFER",
                        RelatedEntityId = offer.OfferId,
                        TitleText = $"Offer sắp hết hạn ({tag})",
                        BodyText = $"Offer vị trí {offer.Application.JobPosting.PostingTitle} sẽ hết hạn lúc {offer.ExpiresAt:dd/MM HH:mm} UTC.",
                        DeduplicationKey = dedup,
                        ScheduledAt = now,
                        DeliveryStatus = NotificationDeliveryStatus.PENDING,
                        CreatedAt = now
                    });
                    created++;
                }
            }
        }

        if (created > 0)
            await _db.SaveChangesAsync(ct);
        return created;
    }

    public async Task<int> EscalateNoResponseInterviewsAsync(CancellationToken ct = default)
    {
        var now = DateTime.UtcNow;
        var currentTerm = await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);
        var days = currentTerm is null ? 7 : await _config.GetTermIntAsync(currentTerm.OjtTermId, "NO_RESPONSE_ESCALATION_DAYS", 7, ct);
        var cutoff = now.AddDays(-days);

        var overdueInterviews = await _db.Interviews.AsNoTracking()
            .Include(i => i.Application).ThenInclude(a => a.JobPosting)
            .Where(i => i.InterviewStatus == InterviewStatus.CONFIRMED
                        && i.EndsAt <= cutoff
                        && i.Application.ApplicationStatus == ApplicationStatus.INTERVIEW_SCHEDULED)
            .ToListAsync(ct);

        int created = 0;
        foreach (var iv in overdueInterviews)
        {
            var recAccountIds = await _db.OrganizationMembers.AsNoTracking()
                .Where(m => m.OrganizationId == iv.Application.JobPosting.OrganizationId && m.IsActive && m.DeletedAt == null && m.AccountId != null)
                .Select(m => m.AccountId!.Value)
                .Distinct()
                .ToListAsync(ct);

            foreach (var recId in recAccountIds)
            {
                var dedup = $"ESCALATE_NO_RESP:{iv.InterviewId}:{recId}";
                if (!await _db.Notifications.AnyAsync(n => n.DeduplicationKey == dedup, ct))
                {
                    _db.Notifications.Add(new Notification
                    {
                        AccountId = recId,
                        NotificationChannel = NotificationChannel.IN_APP,
                        NotificationType = "NO_RESPONSE_ESCALATION",
                        RelatedEntityType = "INTERVIEW",
                        RelatedEntityId = iv.InterviewId,
                        TitleText = "Nhắc cập nhật kết quả phỏng vấn",
                        BodyText = $"Ca phỏng vấn #{iv.InterviewId} ({iv.Application.JobPosting.PostingTitle}) đã qua {days} ngày chưa có kết quả.",
                        DeduplicationKey = dedup,
                        ScheduledAt = now,
                        DeliveryStatus = NotificationDeliveryStatus.PENDING,
                        CreatedAt = now
                    });
                    created++;
                }
            }
        }

        if (created > 0)
            await _db.SaveChangesAsync(ct);
        return created;
    }

    public async Task<int> DispatchPendingNotificationsAsync(
        Func<int, object, CancellationToken, Task>? pushInAppAsync = null, CancellationToken ct = default)
    {
        var maxRetry = await _config.GetSystemIntAsync("NOTIFICATION_MAX_RETRY_COUNT", 3, ct);
        var now = DateTime.UtcNow;

        var pending = await _db.Notifications
            .Where(n => n.DeliveryStatus == NotificationDeliveryStatus.PENDING && n.ScheduledAt <= now && n.RetryCount < maxRetry)
            .OrderBy(n => n.ScheduledAt)
            .Take(50)
            .ToListAsync(ct);

        var accountIds = pending.Select(p => p.AccountId).Distinct().ToList();
        var accountEmails = await _db.Accounts.AsNoTracking()
            .Where(a => accountIds.Contains(a.AccountId))
            .ToDictionaryAsync(a => a.AccountId, a => a.Email, ct);

        int sent = 0;
        foreach (var n in pending)
        {
            try
            {
                if (n.NotificationChannel == NotificationChannel.EMAIL)
                {
                    if (accountEmails.TryGetValue(n.AccountId, out var email))
                        await _emailSender.SendAsync(email, n.TitleText, n.BodyText, ct);
                }
                else if (n.NotificationChannel == NotificationChannel.IN_APP && pushInAppAsync is not null)
                {
                    await pushInAppAsync(n.AccountId, new
                    {
                        notificationId = n.NotificationId,
                        titleText = n.TitleText,
                        bodyText = n.BodyText,
                        notificationType = n.NotificationType
                    }, ct);
                }

                var sentAt = DateTime.UtcNow;
                n.DeliveryStatus = NotificationDeliveryStatus.SENT;
                n.SentAt = sentAt;
                n.UpdatedAt = sentAt;
                sent++;
            }
            catch (Exception)
            {
                n.RetryCount += 1;
                if (n.RetryCount >= maxRetry)
                    n.DeliveryStatus = NotificationDeliveryStatus.FAILED;
                n.UpdatedAt = DateTime.UtcNow;
            }
        }

        if (pending.Count > 0)
            await _db.SaveChangesAsync(ct);
        return sent;
    }
}
