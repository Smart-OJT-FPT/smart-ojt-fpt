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

public sealed class InterviewService : IInterviewService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;

    public InterviewService(AppDbContext db, IDynamicConfigService config)
    {
        _db = db;
        _config = config;
    }

    public async Task<ProposeInterviewResultDto> ProposeInterviewAsync(
        CurrentUserContext user, int applicationId, ProposeInterviewSlotRequest request, CancellationToken ct = default)
    {
        if (applicationId <= 0 || request.StartsAt >= request.EndsAt || request.StartsAt <= DateTime.UtcNow
            || !Enum.TryParse<InterviewFormat>(request.InterviewFormat, true, out var format)
            || request.InterviewerMemberIds.Count == 0)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Thông tin đề xuất ca phỏng vấn không hợp lệ.");
        }

        if (format == InterviewFormat.ONLINE && string.IsNullOrWhiteSpace(request.MeetingUrl))
            throw new BusinessException(400, ErrorCodes.Validation, "Phỏng vấn ONLINE bắt buộc có meetingUrl.");
        if (format == InterviewFormat.ONSITE && string.IsNullOrWhiteSpace(request.LocationText))
            throw new BusinessException(400, ErrorCodes.Validation, "Phỏng vấn ONSITE bắt buộc có locationText.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var app = await _db.Applications
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .Include(a => a.JobPosting)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn thuộc đơn vị khác.");

        var rescheduleRequests = await _db.Interviews
            .Where(i => i.ApplicationId == applicationId && i.InterviewStatus == InterviewStatus.RESCHEDULE_REQUESTED)
            .ToListAsync(ct);

        if (app.ApplicationStatus != ApplicationStatus.SHORTLISTED && rescheduleRequests.Count == 0)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ được đề xuất ca phỏng vấn cho đơn đang SHORTLISTED.");

        var memberIds = request.InterviewerMemberIds.Distinct().ToList();
        var validMemberCount = await _db.OrganizationMembers.CountAsync(
            m => memberIds.Contains(m.OrganizationMemberId) && m.OrganizationId == orgId && m.IsActive && m.DeletedAt == null, ct);
        if (validMemberCount != memberIds.Count)
            throw new BusinessException(400, ErrorCodes.Validation, "Danh sách người phỏng vấn chứa thành viên không thuộc đơn vị hoặc không hoạt động.");

        var conflicts = await DetectConflictsAsync(app.TermEnrollment.StudentProfileId, request.StartsAt, request.EndsAt, memberIds, ct);
        if (conflicts.HasConflict)
            throw new BusinessException(409, ErrorCodes.IntScheduleConflict, "Khung giờ phỏng vấn bị trùng lịch với sinh viên hoặc người phỏng vấn.");

        var now = DateTime.UtcNow;
        foreach (var oldIv in rescheduleRequests)
        {
            oldIv.InterviewStatus = InterviewStatus.CANCELLED;
            oldIv.UpdatedAt = now;
        }

        var maxRound = await _db.Interviews.Where(i => i.ApplicationId == applicationId)
            .Select(i => (int?)i.RoundNumber).MaxAsync(ct) ?? 0;

        var interview = new Interview
        {
            ApplicationId = applicationId,
            RoundNumber = maxRound + 1,
            StartsAt = request.StartsAt,
            EndsAt = request.EndsAt,
            InterviewFormat = format,
            LocationText = request.LocationText?.Trim(),
            MeetingUrl = request.MeetingUrl?.Trim(),
            InterviewStatus = InterviewStatus.PROPOSED,
            CreatedAt = now
        };
        _db.Interviews.Add(interview);
        await _db.SaveChangesAsync(ct);

        foreach (var memberId in memberIds)
        {
            _db.InterviewOrganizationMembers.Add(new InterviewOrganizationMember
            {
                InterviewId = interview.InterviewId,
                OrganizationMemberId = memberId,
                CreatedAt = now
            });
        }

        _db.Notifications.Add(new Notification
        {
            AccountId = app.TermEnrollment.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = "INTERVIEW_PROPOSED",
            RelatedEntityType = "INTERVIEW",
            RelatedEntityId = interview.InterviewId,
            TitleText = "Lời mời phỏng vấn mới",
            BodyText = $"Đơn vị đề xuất phỏng vấn vị trí {app.JobPosting.PostingTitle} lúc {interview.StartsAt:dd/MM HH:mm}.",
            DeduplicationKey = $"INT_PROPOSED:{interview.InterviewId}",
            ScheduledAt = now,
            DeliveryStatus = NotificationDeliveryStatus.PENDING,
            CreatedAt = now
        });

        await _db.SaveChangesAsync(ct);

        return new ProposeInterviewResultDto(interview.InterviewId, interview.ApplicationId, interview.RoundNumber, interview.InterviewStatus.ToString());
    }

    public async Task<InterviewConflictsResultDto> CheckConflictsAsync(
        CurrentUserContext user, CheckInterviewConflictsRequest request, CancellationToken ct = default)
    {
        if (request.ApplicationId <= 0 || request.StartsAt >= request.EndsAt || request.InterviewerMemberIds.Count == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu kiểm tra trùng lịch không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);
        var app = await _db.Applications.AsNoTracking()
            .Include(a => a.TermEnrollment)
            .Include(a => a.JobPosting)
            .FirstOrDefaultAsync(a => a.ApplicationId == request.ApplicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn thuộc đơn vị khác.");

        var result = await DetectConflictsAsync(app.TermEnrollment.StudentProfileId, request.StartsAt, request.EndsAt, request.InterviewerMemberIds, ct);
        if (request.Strict && result.HasConflict)
            throw new BusinessException(409, ErrorCodes.IntScheduleConflict, "Phát hiện trùng lịch phỏng vấn.");

        return result;
    }

    public async Task<ConfirmInterviewResultDto> ConfirmInterviewAsync(CurrentUserContext user, int interviewId, CancellationToken ct = default)
    {
        if (interviewId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "interviewId không hợp lệ.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var iv = await _db.Interviews
            .Include(i => i.Application).ThenInclude(a => a.TermEnrollment)
            .Include(i => i.Application).ThenInclude(a => a.JobPosting)
            .FirstOrDefaultAsync(i => i.InterviewId == interviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.TermEnrollment.StudentProfileId, profileId, "Ca phỏng vấn không thuộc sinh viên này.");

        if (!InterviewStateMachine.CanTransition(iv.InterviewStatus, InterviewStatus.CONFIRMED)
            || iv.Application.ApplicationStatus is not (ApplicationStatus.SHORTLISTED or ApplicationStatus.INTERVIEW_SCHEDULED))
        {
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Ca phỏng vấn hoặc đơn không ở trạng thái hợp lệ để xác nhận.");
        }

        // Kiểm tra trùng với các ca CONFIRMED khác của sinh viên
        var studentConfirmed = await _db.Interviews.AsNoTracking()
            .Where(i => i.InterviewId != iv.InterviewId
                        && i.InterviewStatus == InterviewStatus.CONFIRMED
                        && i.Application.TermEnrollment.StudentProfileId == profileId)
            .Select(i => new { i.StartsAt, i.EndsAt })
            .ToListAsync(ct);

        if (studentConfirmed.Any(other => Br05TwoWayInterviewConflictRule.IntervalsOverlap(iv.StartsAt, iv.EndsAt, other.StartsAt, other.EndsAt)))
            throw new BusinessException(409, ErrorCodes.IntScheduleConflict, "Ca phỏng vấn này bị trùng với một lịch CONFIRMED khác của bạn.");

        var now = DateTime.UtcNow;
        iv.InterviewStatus = InterviewStatus.CONFIRMED;
        iv.UpdatedAt = now;

        var prevAppStatus = iv.Application.ApplicationStatus;
        if (prevAppStatus != ApplicationStatus.INTERVIEW_SCHEDULED)
        {
            iv.Application.ApplicationStatus = ApplicationStatus.INTERVIEW_SCHEDULED;
            iv.Application.UpdatedAt = now;

            _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
            {
                ApplicationId = iv.ApplicationId,
                FromStatus = prevAppStatus,
                ToStatus = ApplicationStatus.INTERVIEW_SCHEDULED,
                ChangedByAccountId = user.AccountId,
                ChangeReason = "Sinh viên xác nhận ca phỏng vấn",
                ChangedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);

        return new ConfirmInterviewResultDto(iv.InterviewId, iv.InterviewStatus.ToString(), iv.Application.ApplicationStatus.ToString());
    }

    public async Task<RescheduleInterviewResultDto> RequestRescheduleAsync(
        CurrentUserContext user, int interviewId, RequestInterviewRescheduleRequest request, CancellationToken ct = default)
    {
        if (interviewId <= 0 || string.IsNullOrWhiteSpace(request.Reason) || request.Reason.Length is < 5 or > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "reason phải từ 5 đến 500 ký tự.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var iv = await _db.Interviews
            .Include(i => i.Application).ThenInclude(a => a.TermEnrollment)
            .FirstOrDefaultAsync(i => i.InterviewId == interviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.TermEnrollment.StudentProfileId, profileId, "Ca phỏng vấn không thuộc sinh viên này.");

        if (iv.InterviewStatus is not (InterviewStatus.PROPOSED or InterviewStatus.CONFIRMED))
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Trạng thái ca phỏng vấn không cho phép xin đổi ca.");

        var minHours = await _config.GetSystemIntAsync("RESCHEDULE_MIN_HOURS_BEFORE", 12, ct);
        var maxPerApp = await _config.GetSystemIntAsync("MAX_RESCHEDULE_PER_APPLICATION", 2, ct);
        var now = DateTime.UtcNow;

        if ((iv.StartsAt - now).TotalHours < minHours)
            throw new BusinessException(422, ErrorCodes.IntReschedulePolicyViolation, $"Chỉ được xin đổi ca trước giờ phỏng vấn ít nhất {minHours} giờ.");

        var rescheduleCount = await _db.Interviews.CountAsync(
            i => i.ApplicationId == iv.ApplicationId
                 && (i.InterviewStatus == InterviewStatus.RESCHEDULE_REQUESTED || i.RescheduleReason != null), ct);

        if (rescheduleCount >= maxPerApp)
            throw new BusinessException(422, ErrorCodes.IntReschedulePolicyViolation, $"Đã vượt quá giới hạn tối đa {maxPerApp} lần xin đổi ca cho đơn này.");

        iv.InterviewStatus = InterviewStatus.RESCHEDULE_REQUESTED;
        iv.RescheduleReason = request.Reason.Trim();
        iv.UpdatedAt = now;
        await _db.SaveChangesAsync(ct);

        return new RescheduleInterviewResultDto(iv.InterviewId, iv.InterviewStatus.ToString());
    }

    public async Task<CancelInterviewResultDto> CancelInterviewAsync(
        CurrentUserContext user, int interviewId, CancelInterviewRequest? request, CancellationToken ct = default)
    {
        if (interviewId <= 0 || request?.Reason?.Length > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu hủy ca không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var iv = await _db.Interviews
            .Include(i => i.Application).ThenInclude(a => a.JobPosting)
            .FirstOrDefaultAsync(i => i.InterviewId == interviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.JobPosting.OrganizationId, orgId, "Ca phỏng vấn thuộc đơn vị khác.");

        if (iv.InterviewStatus is InterviewStatus.COMPLETED or InterviewStatus.CANCELLED)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Ca phỏng vấn đã hoàn tất hoặc đã hủy trước đó.");

        var now = DateTime.UtcNow;
        iv.InterviewStatus = InterviewStatus.CANCELLED;
        iv.ResultNote = request?.Reason?.Trim();
        iv.UpdatedAt = now;

        if (iv.Application.ApplicationStatus == ApplicationStatus.INTERVIEW_SCHEDULED)
        {
            iv.Application.ApplicationStatus = ApplicationStatus.SHORTLISTED;
            iv.Application.UpdatedAt = now;
            _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
            {
                ApplicationId = iv.ApplicationId,
                FromStatus = ApplicationStatus.INTERVIEW_SCHEDULED,
                ToStatus = ApplicationStatus.SHORTLISTED,
                ChangedByAccountId = user.AccountId,
                ChangeReason = request?.Reason?.Trim() ?? "Hủy ca phỏng vấn",
                ChangedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);
        return new CancelInterviewResultDto(iv.InterviewId, iv.InterviewStatus.ToString(), iv.Application.ApplicationStatus.ToString());
    }

    public async Task<RecordInterviewResultDto> RecordInterviewResultAsync(
        CurrentUserContext user, int interviewId, RecordInterviewResultRequest request, CancellationToken ct = default)
    {
        if (interviewId <= 0
            || !Enum.TryParse<InterviewResult>(request.Result, true, out var result)
            || request.ScoreValue is < 0 or > 10
            || string.IsNullOrWhiteSpace(request.ResultNote) || request.ResultNote.Length is < 5 or > 2000)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Kết quả hoặc nhận xét phỏng vấn không hợp lệ.");
        }

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var iv = await _db.Interviews
            .Include(i => i.Application).ThenInclude(a => a.JobPosting)
            .Include(i => i.Application).ThenInclude(a => a.TermEnrollment)
            .FirstOrDefaultAsync(i => i.InterviewId == interviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.JobPosting.OrganizationId, orgId, "Ca phỏng vấn thuộc đơn vị khác.");

        if (iv.InterviewStatus != InterviewStatus.CONFIRMED)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể ghi kết quả cho ca phỏng vấn đang CONFIRMED.");

        var now = DateTime.UtcNow;
        iv.InterviewStatus = InterviewStatus.COMPLETED;
        iv.InterviewResult = result;
        iv.ScoreValue = request.ScoreValue;
        iv.ResultNote = request.ResultNote.Trim();
        iv.UpdatedAt = now;

        var prevAppStatus = iv.Application.ApplicationStatus;
        var nextAppStatus = result == InterviewResult.PASSED
            ? ApplicationStatus.INTERVIEWED_PASSED
            : ApplicationStatus.INTERVIEWED_FAILED;

        iv.Application.ApplicationStatus = nextAppStatus;
        iv.Application.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = iv.ApplicationId,
            FromStatus = prevAppStatus,
            ToStatus = nextAppStatus,
            ChangedByAccountId = user.AccountId,
            ChangeReason = request.ResultNote.Trim(),
            ChangedAt = now
        });

        await _db.SaveChangesAsync(ct);

        if (nextAppStatus == ApplicationStatus.INTERVIEWED_FAILED)
        {
            var enrollment = iv.Application.TermEnrollment;
            var threshold = await _config.GetTermIntAsync(enrollment.OjtTermId, "AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT", 2, ct);
            var failCount = await _db.Applications.CountAsync(
                a => a.TermEnrollmentId == enrollment.TermEnrollmentId
                     && (a.ApplicationStatus == ApplicationStatus.REJECTED || a.ApplicationStatus == ApplicationStatus.INTERVIEWED_FAILED), ct);

            if (failCount >= threshold && enrollment.EnrollmentStatus != EnrollmentStatus.PLACED)
            {
                enrollment.EnrollmentStatus = EnrollmentStatus.AWAITING_ASSIGNMENT;
                enrollment.UpdatedAt = now;
                await _db.SaveChangesAsync(ct);
            }
        }

        return new RecordInterviewResultDto(iv.InterviewId, iv.InterviewStatus.ToString(), iv.InterviewResult.ToString()!, iv.Application.ApplicationStatus.ToString());
    }

    public async Task<IReadOnlyList<InterviewListItemDto>> ListInterviewsAsync(
        CurrentUserContext user, string? status, DateTime? from, DateTime? to, CancellationToken ct = default)
    {
        InterviewStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<InterviewStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        var query = _db.Interviews.AsNoTracking().AsQueryable();

        if (string.Equals(user.Role, "STUDENT", StringComparison.OrdinalIgnoreCase))
        {
            var profileId = await _db.StudentProfiles.AsNoTracking()
                .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
                .Select(s => (int?)s.StudentProfileId)
                .FirstOrDefaultAsync(ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");
            query = query.Where(i => i.Application.TermEnrollment.StudentProfileId == profileId);
        }
        else if (string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase))
        {
            var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);
            query = query.Where(i => i.Application.JobPosting.OrganizationId == orgId);
        }

        if (parsedStatus.HasValue) query = query.Where(i => i.InterviewStatus == parsedStatus.Value);
        if (from.HasValue) query = query.Where(i => i.StartsAt >= from.Value);
        if (to.HasValue) query = query.Where(i => i.EndsAt <= to.Value);

        return await query
            .OrderBy(i => i.StartsAt)
            .Select(i => new InterviewListItemDto(
                i.InterviewId,
                i.ApplicationId,
                i.Application.JobPosting.PostingTitle,
                i.StartsAt,
                i.EndsAt,
                i.InterviewFormat.ToString(),
                i.InterviewStatus.ToString(),
                i.LocationText,
                i.MeetingUrl,
                i.InterviewOrganizationMembers.Select(m => m.OrganizationMember.FullName).ToList(),
                i.Application.TermEnrollment.StudentProfile.FullName,
                i.RoundNumber,
                i.InterviewResult != null ? i.InterviewResult.ToString() : null,
                i.ScoreValue,
                i.RescheduleReason))
            .ToListAsync(ct);
    }

    private async Task<InterviewConflictsResultDto> DetectConflictsAsync(
        int studentProfileId, DateTime startsAt, DateTime endsAt, IReadOnlyList<int> memberIds, CancellationToken ct)
    {
        var activeStatuses = new[] { InterviewStatus.PROPOSED, InterviewStatus.CONFIRMED };

        var studentSlots = await _db.Interviews.AsNoTracking()
            .Where(i => activeStatuses.Contains(i.InterviewStatus) && i.Application.TermEnrollment.StudentProfileId == studentProfileId)
            .Select(i => new { i.InterviewId, i.StartsAt, i.EndsAt })
            .ToListAsync(ct);

        var studentConflicts = studentSlots
            .Where(s => Br05TwoWayInterviewConflictRule.IntervalsOverlap(startsAt, endsAt, s.StartsAt, s.EndsAt))
            .Select(s => new InterviewConflictSlotDto(s.InterviewId, s.StartsAt, s.EndsAt))
            .ToList();

        var interviewerSlots = await _db.InterviewOrganizationMembers.AsNoTracking()
            .Where(im => memberIds.Contains(im.OrganizationMemberId) && activeStatuses.Contains(im.Interview.InterviewStatus))
            .Select(im => new { im.InterviewId, im.OrganizationMemberId, im.Interview.StartsAt, im.Interview.EndsAt })
            .ToListAsync(ct);

        var interviewerConflicts = interviewerSlots
            .Where(s => Br05TwoWayInterviewConflictRule.IntervalsOverlap(startsAt, endsAt, s.StartsAt, s.EndsAt))
            .Select(s => new InterviewConflictSlotDto(s.InterviewId, s.StartsAt, s.EndsAt, s.OrganizationMemberId))
            .ToList();

        return new InterviewConflictsResultDto(
            studentConflicts.Count > 0 || interviewerConflicts.Count > 0,
            studentConflicts,
            interviewerConflicts);
    }

    private async Task<int> RequireRecruiterOrgIdAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
               .Where(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null)
               .Select(m => (int?)m.OrganizationId)
               .FirstOrDefaultAsync(ct)
           ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận nào.");
}
