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

public sealed class ApplicationService : IApplicationService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;

    public ApplicationService(AppDbContext db, IDynamicConfigService config, IFileStorage fileStorage)
    {
        _db = db;
        _config = config;
        _fileStorage = fileStorage;
    }

    public async Task<SubmitApplicationResultDto> SubmitApplicationAsync(
        CurrentUserContext user, int postingId, SubmitApplicationRequest request, CancellationToken ct = default)
    {
        if (postingId <= 0 || request.CvId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "postingId và cvId phải là số nguyên dương.");

        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var posting = await _db.JobPostings
            .Include(p => p.Organization)
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        var cv = await _db.Cvs.AsNoTracking()
            .FirstOrDefaultAsync(c => c.CvId == request.CvId && c.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy CV.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(cv.StudentProfileId, profile.StudentProfileId, "CV không thuộc sinh viên đang đăng nhập.");

        var enrollment = await _db.TermEnrollments
            .FirstOrDefaultAsync(e => e.StudentProfileId == profile.StudentProfileId && e.OjtTermId == posting.OjtTermId, ct);

        Br10StudentEligibilityRule.EnsureCanApply(enrollment?.EnrollmentStatus);

        var hasApprovedProposal = await _db.EnterpriseProposals.AsNoTracking().AnyAsync(
            p => p.TermEnrollmentId == enrollment!.TermEnrollmentId
                 && (p.ProposalStatus == EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY
                     || p.ProposalStatus == EnterpriseProposalStatus.COMPLETED), ct);
        if (hasApprovedProposal)
            throw new BusinessException(409, ErrorCodes.AppAlreadyPlaced,
                "Bạn đã được duyệt Đề xuất doanh nghiệp OJT ngoài danh sách nên không thể nộp đơn qua danh sách chung.");

        var now = DateTime.UtcNow;

        // Kiểm tra cửa sổ mở/đóng đăng ký nếu kỳ có cấu hình TermMilestone REGISTRATION_OPEN / REGISTRATION_CLOSE
        var regOpen = await _db.TermMilestones.AsNoTracking()
            .FirstOrDefaultAsync(m => m.OjtTermId == posting.OjtTermId && m.MilestoneType == MilestoneType.REGISTRATION_OPEN, ct);
        var regClose = await _db.TermMilestones.AsNoTracking()
            .FirstOrDefaultAsync(m => m.OjtTermId == posting.OjtTermId && m.MilestoneType == MilestoneType.REGISTRATION_CLOSE, ct);

        if (regOpen is not null && now < regOpen.StartsAt)
            throw new BusinessException(422, ErrorCodes.PosRegistrationWindowClosed, "Cổng đăng ký OJT chưa mở.");
        if (regClose is not null && now > (regClose.EndsAt ?? regClose.StartsAt))
            throw new BusinessException(422, ErrorCodes.PosRegistrationWindowClosed, "Đã quá thời hạn đóng cổng đăng ký OJT.");

        var heldOffers = await _db.Offers.CountAsync(
            o => o.Application.JobPostingId == postingId
                 && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);
        var remainingQuota = Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(posting.QuotaCount, heldOffers);
        Br03PostingDeadlineAndQuotaRule.EnsureEligibleForSubmission(
            posting.Organization.ApprovalStatus,
            posting.PostingStatus,
            posting.DeadlineAt,
            remainingQuota,
            now);

        var duplicate = await _db.Applications.AnyAsync(
            a => a.TermEnrollmentId == enrollment!.TermEnrollmentId && a.JobPostingId == postingId, ct);
        if (duplicate)
            throw new BusinessException(409, ErrorCodes.AppDuplicatePosting, "Bạn đã nộp đơn vào vị trí này trong kỳ hiện tại.");

        var maxConcurrent = await _config.GetTermIntAsync(posting.OjtTermId, "MAX_CONCURRENT_APPLICATIONS", 3, ct);
        var activeCount = await _db.Applications.CountAsync(
            a => a.TermEnrollmentId == enrollment!.TermEnrollmentId
                 && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus), ct);
        Br02MaxConcurrentApplicationsRule.EnsureWithinLimit(activeCount, maxConcurrent);

        var app = new Application
        {
            TermEnrollmentId = enrollment!.TermEnrollmentId,
            JobPostingId = postingId,
            CvId = cv.CvId,
            ApplicationStatus = ApplicationStatus.SUBMITTED,
            SubmittedAt = now,
            CreatedAt = now
        };
        _db.Applications.Add(app);
        await _db.SaveChangesAsync(ct);

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = app.ApplicationId,
            FromStatus = null,
            ToStatus = ApplicationStatus.SUBMITTED,
            ChangedByAccountId = user.AccountId,
            ChangeReason = "Sinh viên nộp đơn",
            ChangedAt = now
        });

        if (enrollment.EnrollmentStatus == EnrollmentStatus.ELIGIBLE)
        {
            enrollment.EnrollmentStatus = EnrollmentStatus.ACTIVE;
            enrollment.UpdatedAt = now;
        }

        await _db.SaveChangesAsync(ct);

        return new SubmitApplicationResultDto(
            app.ApplicationId,
            app.JobPostingId,
            app.CvId,
            app.ApplicationStatus.ToString(),
            app.SubmittedAt,
            enrollment.EnrollmentStatus.ToString());
    }

    public async Task<PagedResult<StudentApplicationItemDto>> ListMyApplicationsAsync(
        CurrentUserContext user, int page, int pageSize, string? status, int? termId, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        ApplicationStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<ApplicationStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var query = _db.Applications.AsNoTracking()
            .Where(a => a.TermEnrollment.StudentProfileId == profileId);

        if (termId.HasValue && termId.Value > 0)
        {
            query = query.Where(a => a.TermEnrollment.OjtTermId == termId.Value);
        }
        else
        {
            var currentTermId = await _db.OjtTerms.AsNoTracking()
                .Where(t => t.IsCurrent)
                .Select(t => (int?)t.OjtTermId)
                .FirstOrDefaultAsync(ct);
            if (currentTermId.HasValue)
                query = query.Where(a => a.TermEnrollment.OjtTermId == currentTermId.Value);
        }

        if (parsedStatus.HasValue)
            query = query.Where(a => a.ApplicationStatus == parsedStatus.Value);

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderByDescending(a => a.SubmittedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(a => new StudentApplicationItemDto(
                a.ApplicationId,
                a.JobPostingId,
                a.JobPosting.PostingTitle,
                a.JobPosting.Organization.OrganizationName,
                a.ApplicationStatus.ToString(),
                a.SubmittedAt,
                a.UpdatedAt,
                _db.AiAnalyses.Where(z => z.ApplicationId == a.ApplicationId && z.AnalysisType == AiAnalysisType.EVIDENCE_MATCH).OrderByDescending(z => z.AiAnalysisId).Select(z => (decimal?)z.ScoreValue).FirstOrDefault(),
                a.CvId,
                a.Cv.OriginalFileName,
                a.JobPosting.Organization.WebsiteUrl))
            .ToListAsync(ct);

        var missingScoreCvIds = items
            .Where(i => i.MatchingScore == null && i.CvId.HasValue)
            .Select(i => i.CvId!.Value)
            .Distinct()
            .ToList();
        if (missingScoreCvIds.Count > 0)
        {
            var coachAnalyses = await _db.AiAnalyses.AsNoTracking()
                .Where(z => z.AnalysisType == AiAnalysisType.CV_COACH && z.CvId.HasValue && missingScoreCvIds.Contains(z.CvId.Value) && z.ScoreValue.HasValue)
                .OrderByDescending(z => z.AiAnalysisId)
                .Select(z => new { z.CvId, z.SummaryText, z.ScoreValue })
                .ToListAsync(ct);

            items = items.Select(i =>
            {
                if (i.MatchingScore != null || !i.CvId.HasValue) return i;
                var prefix = $"POSTING:{i.PostingId}\n";
                var coach = coachAnalyses.FirstOrDefault(c => c.CvId == i.CvId && c.SummaryText != null && c.SummaryText.StartsWith(prefix));
                return coach is not null ? i with { MatchingScore = coach.ScoreValue } : i;
            }).ToList();
        }

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<StudentApplicationItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<ApplicationTimelineDto> GetApplicationTimelineAsync(CurrentUserContext user, int applicationId, CancellationToken ct = default)
    {
        if (applicationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "applicationId không hợp lệ.");

        var app = await _db.Applications.AsNoTracking()
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        await EnsureCanViewApplicationAsync(user, app, ct);

        var events = await _db.ApplicationStatusHistories.AsNoTracking()
            .Where(h => h.ApplicationId == applicationId)
            .OrderBy(h => h.ChangedAt)
            .Select(h => new TimelineEventDto(
                h.FromStatus != null ? h.FromStatus.ToString() : null,
                h.ToStatus.ToString(),
                h.ChangedAt,
                h.ChangedByAccountId == null ? "SYSTEM" : "USER",
                h.ChangeReason))
            .ToListAsync(ct);

        var interviews = await _db.Interviews.AsNoTracking()
            .Where(i => i.ApplicationId == applicationId)
            .OrderBy(i => i.RoundNumber).ThenBy(i => i.StartsAt)
            .Select(i => new TimelineInterviewDto(
                i.InterviewId,
                i.RoundNumber,
                i.InterviewStatus.ToString(),
                i.StartsAt,
                i.EndsAt,
                i.InterviewResult != null ? i.InterviewResult.ToString() : null))
            .ToListAsync(ct);

        var latestOffer = await _db.Offers.AsNoTracking()
            .Where(o => o.ApplicationId == applicationId)
            .OrderByDescending(o => o.SentAt)
            .Select(o => new TimelineOfferDto(o.OfferId, o.OfferStatus.ToString(), o.SentAt, o.ExpiresAt))
            .FirstOrDefaultAsync(ct);

        return new ApplicationTimelineDto(
            app.ApplicationId,
            app.ApplicationStatus.ToString(),
            events,
            interviews,
            latestOffer,
            app.JobPosting.PostingTitle,
            app.JobPosting.Organization.OrganizationName,
            app.JobPosting.Organization.WebsiteUrl);
    }

    public async Task<WithdrawApplicationResultDto> WithdrawApplicationAsync(
        CurrentUserContext user, int applicationId, WithdrawApplicationRequest? request, CancellationToken ct = default)
    {
        if (applicationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "applicationId không hợp lệ.");
        if (request?.Reason?.Length > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "reason tối đa 500 ký tự.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var app = await _db.Applications
            .Include(a => a.TermEnrollment)
            .Include(a => a.JobPosting)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.TermEnrollment.StudentProfileId, profileId, "Đơn ứng tuyển không thuộc sinh viên này.");

        if (!ApplicationStateMachine.CanTransition(app.ApplicationStatus, ApplicationStatus.WITHDRAWN))
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Không thể rút đơn ở trạng thái hiện tại.");

        var now = DateTime.UtcNow;
        var prevStatus = app.ApplicationStatus;
        app.ApplicationStatus = ApplicationStatus.WITHDRAWN;
        app.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = app.ApplicationId,
            FromStatus = prevStatus,
            ToStatus = ApplicationStatus.WITHDRAWN,
            ChangedByAccountId = user.AccountId,
            ChangeReason = string.IsNullOrWhiteSpace(request?.Reason) ? "Sinh viên rút đơn" : request.Reason.Trim(),
            ChangedAt = now
        });

        var pendingOffers = await _db.Offers
            .Where(o => o.ApplicationId == app.ApplicationId && o.OfferStatus == OfferStatus.OFFERED)
            .ToListAsync(ct);
        foreach (var offer in pendingOffers)
        {
            offer.OfferStatus = OfferStatus.WITHDRAWN;
            offer.RespondedAt = now;
            offer.UpdatedAt = now;
        }

        var openInterviews = await _db.Interviews
            .Where(i => i.ApplicationId == app.ApplicationId
                        && (i.InterviewStatus == InterviewStatus.PROPOSED
                            || i.InterviewStatus == InterviewStatus.CONFIRMED
                            || i.InterviewStatus == InterviewStatus.RESCHEDULE_REQUESTED))
            .ToListAsync(ct);
        foreach (var iv in openInterviews)
        {
            iv.InterviewStatus = InterviewStatus.CANCELLED;
            iv.UpdatedAt = now;
        }

        await _db.SaveChangesAsync(ct);

        var remainingActive = await _db.Applications.CountAsync(
            a => a.TermEnrollmentId == app.TermEnrollmentId
                 && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus), ct);

        if (remainingActive == 0 && app.TermEnrollment.EnrollmentStatus == EnrollmentStatus.ACTIVE)
        {
            app.TermEnrollment.EnrollmentStatus = EnrollmentStatus.ELIGIBLE;
            app.TermEnrollment.UpdatedAt = now;
        }

        var recruiterAccountIds = await _db.OrganizationMembers.AsNoTracking()
            .Where(m => m.OrganizationId == app.JobPosting.OrganizationId && m.IsActive && m.DeletedAt == null && m.AccountId != null)
            .Select(m => m.AccountId!.Value)
            .Distinct()
            .ToListAsync(ct);

        foreach (var recAccId in recruiterAccountIds)
        {
            var dedup = $"STATUS_CHANGED:{app.ApplicationId}:WITHDRAWN:{recAccId}";
            if (!await _db.Notifications.AnyAsync(n => n.DeduplicationKey == dedup, ct))
            {
                _db.Notifications.Add(new Notification
                {
                    AccountId = recAccId,
                    NotificationChannel = NotificationChannel.IN_APP,
                    NotificationType = "STATUS_CHANGED",
                    RelatedEntityType = "APPLICATION",
                    RelatedEntityId = app.ApplicationId,
                    TitleText = "Ứng viên đã rút đơn",
                    BodyText = $"Đơn #{app.ApplicationId} cho vị trí {app.JobPosting.PostingTitle} đã được ứng viên rút.",
                    DeduplicationKey = dedup,
                    ScheduledAt = now,
                    DeliveryStatus = NotificationDeliveryStatus.PENDING,
                    CreatedAt = now
                });
            }
        }

        await _db.SaveChangesAsync(ct);

        return new WithdrawApplicationResultDto(app.ApplicationId, app.ApplicationStatus.ToString(), app.TermEnrollment.EnrollmentStatus.ToString());
    }

    public async Task<PagedResult<PostingApplicantItemDto>> ListPostingApplicationsAsync(
        CurrentUserContext user, int postingId, int page, int pageSize, string? status, CancellationToken ct = default, string? sort = null)
    {
        if (postingId <= 0 || page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số truy vấn không hợp lệ.");

        ApplicationStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<ApplicationStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);
        var posting = await _db.JobPostings.AsNoTracking()
            .FirstOrDefaultAsync(p => p.JobPostingId == postingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(posting.OrganizationId, orgId, "Tin tuyển dụng thuộc đơn vị khác.");

        var query = _db.Applications.AsNoTracking().Where(a => a.JobPostingId == postingId);
        if (parsedStatus.HasValue) query = query.Where(a => a.ApplicationStatus == parsedStatus.Value);

        var total = await query.CountAsync(ct);
        if (!string.IsNullOrEmpty(sort) && sort != "score_desc" && sort != "submitted_desc")
            throw new BusinessException(400, ErrorCodes.Validation, "Cách sắp xếp không hợp lệ.");

        var ranked = query.Select(a => new
        {
            Application = a,
            AnalysisId = _db.AiAnalyses.Where(z => z.ApplicationId == a.ApplicationId && z.AnalysisType == AiAnalysisType.EVIDENCE_MATCH).OrderByDescending(z => z.AiAnalysisId).Select(z => (long?)z.AiAnalysisId).FirstOrDefault(),
            Score = _db.AiAnalyses.Where(z => z.ApplicationId == a.ApplicationId && z.AnalysisType == AiAnalysisType.EVIDENCE_MATCH).OrderByDescending(z => z.AiAnalysisId).Select(z => (decimal?)z.ScoreValue).FirstOrDefault()
        });
        var ordered = sort == "score_desc"
            ? ranked.OrderByDescending(a => a.Score.HasValue).ThenByDescending(a => a.Score).ThenByDescending(a => a.Application.SubmittedAt).ThenByDescending(a => a.Application.ApplicationId)
            : ranked.OrderByDescending(a => a.Application.SubmittedAt).ThenByDescending(a => a.Application.ApplicationId);
        var rows = await ordered
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(a => new { a.AnalysisId, a.Score, a.Application.ApplicationId, a.Application.TermEnrollment.StudentProfileId,
                a.Application.TermEnrollment.StudentProfile.FullName, a.Application.TermEnrollment.StudentProfile.StudentCode,
                a.Application.TermEnrollment.StudentProfile.GpaValue, a.Application.ApplicationStatus, a.Application.SubmittedAt, a.Application.CvId })
            .ToListAsync(ct);

        var analysisIds = rows.Where(r => r.AnalysisId.HasValue).Select(r => r.AnalysisId!.Value).ToArray();
        var skillItems = await _db.AiAnalysisItems.AsNoTracking()
            .Where(i => analysisIds.Contains(i.AiAnalysisId) && i.ItemType == AiAnalysisItemType.MISSING_SKILL)
            .OrderBy(i => i.ItemOrder).Select(i => new { i.AiAnalysisId, i.ContentText }).ToListAsync(ct);
        var items = rows.Select(r => new PostingApplicantItemDto(r.ApplicationId, r.StudentProfileId, r.FullName,
            r.StudentCode, r.GpaValue, r.ApplicationStatus.ToString(), r.SubmittedAt, r.CvId, r.Score,
            r.AnalysisId.HasValue ? skillItems.Where(i => i.AiAnalysisId == r.AnalysisId.Value).Select(i => i.ContentText).ToList() : null)).ToList();

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<PostingApplicantItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<ApplicationDetailDto> GetApplicationDetailAsync(CurrentUserContext user, int applicationId, CancellationToken ct = default)
    {
        if (applicationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "applicationId không hợp lệ.");

        var app = await _db.Applications
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
            .Include(a => a.Cv).ThenInclude(c => c.CvSkills).ThenInclude(cs => cs.Skill)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        await EnsureCanViewApplicationAsync(user, app, ct);

        var isRecruiter = string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase);
        if (isRecruiter && app.ApplicationStatus == ApplicationStatus.SUBMITTED)
        {
            var now = DateTime.UtcNow;
            app.ApplicationStatus = ApplicationStatus.UNDER_REVIEW;
            app.UpdatedAt = now;
            _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
            {
                ApplicationId = app.ApplicationId,
                FromStatus = ApplicationStatus.SUBMITTED,
                ToStatus = ApplicationStatus.UNDER_REVIEW,
                ChangedByAccountId = user.AccountId,
                ChangeReason = "Nhà tuyển dụng mở xem hồ sơ",
                ChangedAt = now
            });
            await _db.SaveChangesAsync(ct);
        }

        var ttl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        string signedUrl;
        try
        {
            signedUrl = await _fileStorage.GetSignedReadUrlAsync(app.Cv.StoragePath, ttl, ct);
        }
        catch (BusinessException)
        {
            throw;
        }

        var aiAnalyses = isRecruiter
            ? await _db.AiAnalyses.AsNoTracking()
                .Where(ai => ai.ApplicationId == app.ApplicationId)
                .OrderByDescending(ai => ai.CreatedAt)
                .Select(ai => new ApplicationDetailAiDto(
                    ai.AiAnalysisId,
                    ai.AnalysisType.ToString(),
                    ai.ReviewStatus.ToString(),
                    ai.ScoreValue,
                    ai.SummaryText))
                .ToListAsync(ct)
            : new List<ApplicationDetailAiDto>();

        ApplicationDetailMatchingDto? latestMatching = null;
        if (isRecruiter)
        {
            var analysis = await _db.AiAnalyses.AsNoTracking()
                .Where(ai => ai.ApplicationId == app.ApplicationId && ai.AnalysisType == AiAnalysisType.EVIDENCE_MATCH)
                .OrderByDescending(ai => ai.AiAnalysisId)
                .FirstOrDefaultAsync(ct);
            if (analysis is not null)
            {
                var matchingItems = await _db.AiAnalysisItems.AsNoTracking()
                    .Where(item => item.AiAnalysisId == analysis.AiAnalysisId)
                    .OrderBy(item => item.ItemOrder).ToListAsync(ct);
                var evidences = matchingItems
                    .Where(item => item.ItemType == AiAnalysisItemType.EVIDENCE_HIGHLIGHT
                        && item.SourcePageNumber.HasValue && item.SourceStartOffset.HasValue && item.SourceEndOffset.HasValue)
                    .Select(item => new AiEvidenceItemDto(item.ItemOrder, item.ContentText, item.SourcePageNumber!.Value,
                        item.SourceStartOffset!.Value, item.SourceEndOffset!.Value)).ToList();
                var missingSkills = matchingItems.Where(item => item.ItemType == AiAnalysisItemType.MISSING_SKILL)
                    .Select(item => new AiSkillGapItemDto(item.ContentText)).ToList();
                latestMatching = new ApplicationDetailMatchingDto(analysis.AiAnalysisId, analysis.ScoreValue, analysis.SummaryText, evidences, missingSkills);
            }
        }

        var history = await _db.ApplicationStatusHistories.AsNoTracking()
            .Where(h => h.ApplicationId == app.ApplicationId)
            .OrderBy(h => h.ChangedAt)
            .Select(h => new ApplicationDetailHistoryDto(
                h.FromStatus != null ? h.FromStatus.ToString() : null,
                h.ToStatus.ToString(),
                h.ChangedAt))
            .ToListAsync(ct);

        var sp = app.TermEnrollment.StudentProfile;
        return new ApplicationDetailDto(
            app.ApplicationId,
            app.ApplicationStatus.ToString(),
            app.SubmittedAt,
            new ApplicationDetailPostingDto(
                app.JobPostingId,
                app.JobPosting.PostingTitle,
                app.JobPosting.Organization.OrganizationName,
                app.JobPosting.Organization.WebsiteUrl),
            new ApplicationDetailStudentDto(sp.StudentProfileId, sp.FullName, sp.StudentCode, sp.GpaValue, sp.SummaryText, sp.LanguageProficiencyText),
            new ApplicationDetailCvDto(app.CvId, app.Cv.OriginalFileName, signedUrl, ttl),
            app.Cv.CvSkills.Select(cs => cs.Skill.SkillName).ToList(),
            aiAnalyses,
            history,
            latestMatching);
    }

    public async Task<ApplicationStatusChangedDto> ShortlistOrRejectApplicationAsync(
        CurrentUserContext user, int applicationId, ShortlistOrRejectApplicationRequest request, CancellationToken ct = default)
    {
        if (applicationId <= 0 || !Enum.TryParse<ApplicationStatus>(request.Status, true, out var targetStatus)
            || targetStatus is not (ApplicationStatus.SHORTLISTED or ApplicationStatus.REJECTED)
            || request.Reason?.Length > 500)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "status chỉ nhận SHORTLISTED hoặc REJECTED.");
        }

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var app = await _db.Applications
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .Include(a => a.JobPosting)
            .FirstOrDefaultAsync(a => a.ApplicationId == applicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn ứng tuyển thuộc đơn vị khác.");

        if (app.ApplicationStatus != ApplicationStatus.UNDER_REVIEW || !ApplicationStateMachine.CanTransition(app.ApplicationStatus, targetStatus))
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Chỉ có thể shortlist/từ chối đơn đang ở trạng thái UNDER_REVIEW.");

        var now = DateTime.UtcNow;
        var prevStatus = app.ApplicationStatus;
        app.ApplicationStatus = targetStatus;
        app.UpdatedAt = now;

        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
        {
            ApplicationId = app.ApplicationId,
            FromStatus = prevStatus,
            ToStatus = targetStatus,
            ChangedByAccountId = user.AccountId,
            ChangeReason = request.Reason?.Trim(),
            ChangedAt = now
        });

        await _db.SaveChangesAsync(ct);

        if (targetStatus == ApplicationStatus.REJECTED)
        {
            var remainingActive = await _db.Applications.CountAsync(
                a => a.TermEnrollmentId == app.TermEnrollmentId
                     && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus), ct);

            var rejectionThreshold = await _config.GetTermIntAsync(
                app.TermEnrollment.OjtTermId, "AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT", 2, ct);
            var rejectionCount = await _db.Applications.CountAsync(
                a => a.TermEnrollmentId == app.TermEnrollmentId
                     && (a.ApplicationStatus == ApplicationStatus.REJECTED || a.ApplicationStatus == ApplicationStatus.INTERVIEWED_FAILED), ct);

            if (rejectionCount >= rejectionThreshold && app.TermEnrollment.EnrollmentStatus != EnrollmentStatus.PLACED)
            {
                app.TermEnrollment.EnrollmentStatus = EnrollmentStatus.AWAITING_ASSIGNMENT;
                app.TermEnrollment.UpdatedAt = now;
            }
            else if (remainingActive == 0 && app.TermEnrollment.EnrollmentStatus == EnrollmentStatus.ACTIVE)
            {
                app.TermEnrollment.EnrollmentStatus = EnrollmentStatus.ELIGIBLE;
                app.TermEnrollment.UpdatedAt = now;
            }
        }

        var stuAccountId = app.TermEnrollment.StudentProfile.AccountId;
        var dedup = $"STATUS_CHANGED:{app.ApplicationId}:{targetStatus}";
        if (!await _db.Notifications.AnyAsync(n => n.DeduplicationKey == dedup, ct))
        {
            _db.Notifications.Add(new Notification
            {
                AccountId = stuAccountId,
                NotificationChannel = NotificationChannel.IN_APP,
                NotificationType = "STATUS_CHANGED",
                RelatedEntityType = "APPLICATION",
                RelatedEntityId = app.ApplicationId,
                TitleText = targetStatus == ApplicationStatus.SHORTLISTED ? "Hồ sơ đã được chọn (Shortlisted)" : "Hồ sơ chưa phù hợp",
                BodyText = $"Đơn ứng tuyển vị trí {app.JobPosting.PostingTitle} đã chuyển sang trạng thái {targetStatus}.",
                DeduplicationKey = dedup,
                ScheduledAt = now,
                DeliveryStatus = NotificationDeliveryStatus.PENDING,
                CreatedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);

        return new ApplicationStatusChangedDto(app.ApplicationId, prevStatus.ToString(), targetStatus.ToString(), now);
    }

    private async Task<int> RequireRecruiterOrgIdAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
               .Where(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null)
               .Select(m => (int?)m.OrganizationId)
               .FirstOrDefaultAsync(ct)
           ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận nào.");

    private async Task EnsureCanViewApplicationAsync(CurrentUserContext user, Application app, CancellationToken ct)
    {
        if (string.Equals(user.Role, "STUDENT", StringComparison.OrdinalIgnoreCase))
        {
            var profileId = await _db.StudentProfiles.AsNoTracking()
                .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
                .Select(s => (int?)s.StudentProfileId)
                .FirstOrDefaultAsync(ct);
            if (!profileId.HasValue || app.TermEnrollment.StudentProfileId != profileId.Value)
                throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Đơn ứng tuyển thuộc sinh viên khác.");
        }
        else if (string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase))
        {
            var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);
            if (app.JobPosting.OrganizationId != orgId)
                throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Đơn ứng tuyển thuộc đơn vị khác.");
        }
    }
}
