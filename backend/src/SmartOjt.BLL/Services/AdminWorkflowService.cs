using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class AdminWorkflowService : IAdminWorkflowService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;
    private readonly IAiClient _aiClient;

    public AdminWorkflowService(AppDbContext db, IDynamicConfigService config, IFileStorage fileStorage, IAiClient aiClient)
    {
        _db = db;
        _config = config;
        _fileStorage = fileStorage;
        _aiClient = aiClient;
    }

    public async Task<AdminStudentDetailDto> GetStudentDetailAsync(int studentProfileId, CancellationToken ct = default)
    {
        var sp = await _db.StudentProfiles.AsNoTracking()
            .Include(x => x.Account)
            .Include(x => x.Major)
            .FirstOrDefaultAsync(x => x.StudentProfileId == studentProfileId && x.DeletedAt == null, ct);

        if (sp is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var currentTermId = await _db.OjtTerms.AsNoTracking()
            .Where(t => t.IsCurrent)
            .Select(t => t.OjtTermId)
            .FirstOrDefaultAsync(ct);

        var enr = await _db.TermEnrollments.AsNoTracking()
            .Where(e => e.StudentProfileId == studentProfileId && (currentTermId == 0 || e.OjtTermId == currentTermId))
            .OrderByDescending(e => e.OjtTermId)
            .FirstOrDefaultAsync(ct);

        var cv = await _db.Cvs.AsNoTracking()
            .Where(c => c.StudentProfileId == studentProfileId && c.DeletedAt == null)
            .OrderByDescending(c => c.UpdatedAt)
            .FirstOrDefaultAsync(ct);

        List<string> skills = [];
        string? signedUrl = null;
        if (cv is not null)
        {
            skills = await _db.CvSkills.AsNoTracking()
                .Where(cs => cs.CvId == cv.CvId)
                .Select(cs => cs.Skill.SkillName)
                .ToListAsync(ct);

            if (!string.IsNullOrWhiteSpace(cv.StoragePath))
            {
                var ttl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
                try { signedUrl = await _fileStorage.GetSignedReadUrlAsync(cv.StoragePath, ttl, ct); }
                catch { signedUrl = null; }
            }
        }

        return new AdminStudentDetailDto(
            sp.StudentProfileId,
            enr?.TermEnrollmentId ?? 0,
            sp.StudentCode,
            sp.FullName,
            sp.Account.Email,
            sp.Major.MajorCode,
            sp.GpaValue,
            sp.PhoneNumber,
            skills,
            cv?.OriginalFileName,
            signedUrl,
            enr?.EnrollmentStatus.ToString() ?? "ELIGIBLE",
            enr?.EligibilityNote,
            enr?.TuitionPaid ?? true,
            enr?.CreditPercent ?? 95m,
            enr?.HasAttendedOrientation ?? true);
    }

    public async Task<AdminUpdateEnrollmentStatusResultDto> UpdateEnrollmentStatusAsync(
        CurrentUserContext admin, int termEnrollmentId, AdminUpdateEnrollmentStatusRequest request, CancellationToken ct = default)
    {
        var decision = request.Decision?.Trim().ToUpperInvariant();
        if (decision is not ("APPROVE" or "REJECT"))
            throw new BusinessException(400, ErrorCodes.Validation, "decision phải là APPROVE hoặc REJECT.");

        if (decision == "REJECT" && (string.IsNullOrWhiteSpace(request.Reason) || request.Reason.Trim().Length < 5))
            throw new BusinessException(400, ErrorCodes.Validation, "Lý do từ chối tối thiểu 5 ký tự.");

        var enr = await _db.TermEnrollments
            .Include(e => e.StudentProfile)
            .FirstOrDefaultAsync(e => e.TermEnrollmentId == termEnrollmentId, ct);

        if (enr is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ tham gia kỳ OJT.");

        if (enr.EnrollmentStatus == EnrollmentStatus.PLACED)
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition, "Sinh viên đã chốt vị trí OJT, không thể đổi trạng thái.");

        var now = DateTime.UtcNow;
        enr.EnrollmentStatus = decision == "APPROVE" ? EnrollmentStatus.ELIGIBLE : EnrollmentStatus.INELIGIBLE;
        enr.EligibilityNote = decision == "APPROVE"
            ? (string.IsNullOrWhiteSpace(request.Reason) ? "Đã được P. QHDN phê duyệt tham gia OJT." : request.Reason.Trim())
            : request.Reason!.Trim();
        enr.EligibilitySyncedAt = now;
        enr.UpdatedAt = now;

        _db.Notifications.Add(new Notification
        {
            AccountId = enr.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = decision == "APPROVE" ? "ENROLLMENT_APPROVED" : "ENROLLMENT_REJECTED",
            RelatedEntityType = "TERM_ENROLLMENT",
            RelatedEntityId = enr.TermEnrollmentId,
            TitleText = decision == "APPROVE" ? "Hồ sơ OJT đã được duyệt" : "Hồ sơ OJT chưa được duyệt",
            BodyText = enr.EligibilityNote ?? string.Empty,
            DeduplicationKey = $"ENR_DECISION_{enr.TermEnrollmentId}_{now.Ticks}",
            ScheduledAt = now,
            SentAt = now,
            DeliveryStatus = NotificationDeliveryStatus.SENT,
            CreatedAt = now,
            UpdatedAt = now
        });

        await _db.SaveChangesAsync(ct);
        return new AdminUpdateEnrollmentStatusResultDto(enr.TermEnrollmentId, enr.EnrollmentStatus.ToString(), enr.EligibilityNote);
    }

    public async Task<IReadOnlyList<AdminAiRecommendationDto>> GetAiStudentRecommendationsAsync(
        CurrentUserContext admin, int? termId, CancellationToken ct = default)
    {
        var term = termId.HasValue
            ? await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.OjtTermId == termId.Value, ct)
            : await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);

        if (term is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var apps = await _db.Applications
            .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile).ThenInclude(s => s.Major)
            .Include(a => a.Cv).ThenInclude(c => c.CvSkills).ThenInclude(cs => cs.Skill)
            .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
            .Include(a => a.JobPosting).ThenInclude(p => p.JobPostingMajors)
            .Include(a => a.JobPosting).ThenInclude(p => p.JobPostingSkills).ThenInclude(ps => ps.Skill)
            .Where(a => a.TermEnrollment.OjtTermId == term.OjtTermId
                        && (a.ApplicationStatus == ApplicationStatus.SUBMITTED
                            || a.ApplicationStatus == ApplicationStatus.UNDER_REVIEW
                            || a.ApplicationStatus == ApplicationStatus.SHORTLISTED))
            .OrderByDescending(a => a.SubmittedAt)
            .Take(20)
            .ToListAsync(ct);

        var appIds = apps.Select(a => (int?)a.ApplicationId).ToList();
        var existingAnalyses = await _db.AiAnalyses
            .Where(x => appIds.Contains(x.ApplicationId) && x.AnalysisType == AiAnalysisType.EVIDENCE_MATCH)
            .ToListAsync(ct);

        var results = new List<AdminAiRecommendationDto>();
        var now = DateTime.UtcNow;

        foreach (var app in apps)
        {
            var sp = app.TermEnrollment.StudentProfile;
            var cvSkillIds = app.Cv.CvSkills.Select(s => s.SkillId).ToHashSet();
            var reqSkillIds = app.JobPosting.JobPostingSkills.Select(s => s.SkillId).ToList();
            var matchedCount = reqSkillIds.Count(id => cvSkillIds.Contains(id));
            var skillsScore = reqSkillIds.Count > 0 ? (int)Math.Round(matchedCount * 100.0 / reqSkillIds.Count) : 75;
            var majorMatch = app.JobPosting.JobPostingMajors.Any(m => m.MajorId == sp.MajorId);
            var gpa = sp.GpaValue ?? 3.00m;
            var gpaScore = (int)Math.Min(100, Math.Round((double)gpa / 4.0 * 100));
            var wishPriority = 1;
            var totalScore = (int)Math.Round(skillsScore * 0.5 + (majorMatch ? 25 : 10) + gpaScore * 0.25);
            totalScore = Math.Clamp(totalScore, 40, 99);

            var reasonVi = $"Khớp {matchedCount}/{Math.Max(1, reqSkillIds.Count)} kỹ năng yêu cầu, {(majorMatch ? "đúng" : "khác")} ngành {sp.Major.MajorCode}, GPA {gpa:0.00}.";
            var reasonEn = $"Matches {matchedCount}/{Math.Max(1, reqSkillIds.Count)} required skills, {(majorMatch ? "matching" : "cross")} major {sp.Major.MajorCode}, GPA {gpa:0.00}.";

            var analysis = existingAnalyses.FirstOrDefault(x => x.ApplicationId == app.ApplicationId);
            if (analysis is null)
            {
                analysis = new AiAnalysis
                {
                    ApplicationId = app.ApplicationId,
                    AnalysisType = AiAnalysisType.EVIDENCE_MATCH,
                    ScoreValue = totalScore,
                    SummaryText = reasonVi,
                    ModelVersion = "SmartOJT-RuleMatcher-v1",
                    PromptVersion = "admin-screening-v1",
                    RequestedByAccountId = admin.AccountId,
                    ReviewStatus = AiReviewStatus.DRAFT,
                    CreatedAt = now,
                    UpdatedAt = now
                };
                _db.AiAnalyses.Add(analysis);
                await _db.SaveChangesAsync(ct);
            }

            results.Add(new AdminAiRecommendationDto(
                analysis.AiAnalysisId,
                sp.StudentProfileId,
                sp.StudentCode,
                sp.FullName,
                sp.Major.MajorCode,
                gpa,
                wishPriority,
                app.JobPostingId,
                app.JobPosting.PostingTitle,
                app.JobPosting.Organization.OrganizationName,
                (int)Math.Round(analysis.ScoreValue ?? totalScore),
                new AdminAiCriteriaBreakdownDto(skillsScore, majorMatch, gpaScore, wishPriority),
                reasonVi,
                reasonEn,
                analysis.ReviewStatus == AiReviewStatus.DRAFT ? "PENDING" : analysis.ReviewStatus.ToString()));
        }

        return results;
    }

    public async Task<AdminAiRecommendationDto> DecideAiRecommendationAsync(
        CurrentUserContext admin, long analysisId, AdminAiDecisionRequest request, CancellationToken ct = default)
    {
        var decision = request.Decision?.Trim().ToUpperInvariant();
        if (decision is not ("APPROVED" or "REJECTED"))
            throw new BusinessException(400, ErrorCodes.Validation, "decision phải là APPROVED hoặc REJECTED.");

        var analysis = await _db.AiAnalyses
            .FirstOrDefaultAsync(x => x.AiAnalysisId == analysisId, ct);
        if (analysis is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kết quả phân tích AI.");

        var now = DateTime.UtcNow;
        analysis.ReviewStatus = decision == "APPROVED" ? AiReviewStatus.APPROVED : AiReviewStatus.REJECTED;
        analysis.ReviewedAt = now;
        analysis.UpdatedAt = now;

        if (analysis.ApplicationId.HasValue)
        {
            var app = await _db.Applications
                .Include(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
                .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
                .FirstOrDefaultAsync(a => a.ApplicationId == analysis.ApplicationId.Value, ct);

            if (app is not null)
            {
                if (decision == "APPROVED" && app.ApplicationStatus == ApplicationStatus.SUBMITTED)
                {
                    app.ApplicationStatus = ApplicationStatus.SHORTLISTED;
                    app.UpdatedAt = now;
                    _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
                    {
                        ApplicationId = app.ApplicationId,
                        FromStatus = ApplicationStatus.SUBMITTED,
                        ToStatus = ApplicationStatus.SHORTLISTED,
                        ChangedByAccountId = admin.AccountId,
                        ChangeReason = "P. QHDN xác nhận gợi ý AI sơ bộ",
                        ChangedAt = now
                    });
                }

                _db.Notifications.Add(new Notification
                {
                    AccountId = app.TermEnrollment.StudentProfile.AccountId,
                    NotificationChannel = NotificationChannel.IN_APP,
                    NotificationType = "AI_SCREENING_DECISION",
                    RelatedEntityType = "APPLICATION",
                    RelatedEntityId = app.ApplicationId,
                    TitleText = decision == "APPROVED"
                        ? $"Hồ sơ ứng tuyển {app.JobPosting.Organization.OrganizationName} đã được P. QHDN thông qua sơ bộ"
                        : $"Hồ sơ ứng tuyển {app.JobPosting.Organization.OrganizationName} không đạt sàng lọc sơ bộ",
                    BodyText = analysis.SummaryText,
                    DeduplicationKey = $"AI_DEC_{analysis.AiAnalysisId}_{now.Ticks}",
                    ScheduledAt = now,
                    SentAt = now,
                    DeliveryStatus = NotificationDeliveryStatus.SENT,
                    CreatedAt = now,
                    UpdatedAt = now
                });
            }
        }

        await _db.SaveChangesAsync(ct);

        var list = await GetAiStudentRecommendationsAsync(admin, null, ct);
        return list.FirstOrDefault(x => x.AnalysisId == analysisId)
            ?? new AdminAiRecommendationDto(analysisId, 0, "", "", "", 0, 1, 0, "", "", (int)(analysis.ScoreValue ?? 0), new AdminAiCriteriaBreakdownDto(0, true, 0, 1), analysis.SummaryText, analysis.SummaryText, decision);
    }

    public async Task<IReadOnlyList<AdminStudentWishSummaryDto>> ListStudentWishSummariesAsync(int termId, CancellationToken ct = default)
    {
        var enrollments = await _db.TermEnrollments.AsNoTracking()
            .Include(e => e.StudentProfile).ThenInclude(s => s.Major)
            .Where(e => e.OjtTermId == termId && e.EnrollmentStatus != EnrollmentStatus.INELIGIBLE)
            .OrderBy(e => e.StudentProfile.StudentCode)
            .Take(50)
            .ToListAsync(ct);

        var enrIds = enrollments.Select(e => e.TermEnrollmentId).ToList();
        var apps = await _db.Applications.AsNoTracking()
            .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
            .Include(a => a.Interviews)
            .Where(a => enrIds.Contains(a.TermEnrollmentId))
            .ToListAsync(ct);

        var rows = new List<AdminStudentWishSummaryDto>();
        foreach (var e in enrollments)
        {
            var eApps = apps.Where(a => a.TermEnrollmentId == e.TermEnrollmentId).ToList();
            var totalWishes = eApps.Count;
            var rejectedCount = eApps.Count(a => a.ApplicationStatus == ApplicationStatus.REJECTED || a.ApplicationStatus == ApplicationStatus.INTERVIEWED_FAILED);
            var fptApp = eApps.FirstOrDefault(a => a.JobPosting.Organization.OrganizationName.Contains("FPT", StringComparison.OrdinalIgnoreCase) && a.ApplicationStatus == ApplicationStatus.INTERVIEW_SCHEDULED);
            var status = fptApp is not null
                ? "ASSIGNED_FPT_SOFTWARE"
                : (rejectedCount >= 3 ? "ELIGIBLE_FOR_FPT_SOFTWARE" : "IN_PROGRESS");

            rows.Add(new AdminStudentWishSummaryDto(
                e.StudentProfileId,
                e.StudentProfile.StudentCode,
                e.StudentProfile.FullName,
                e.StudentProfile.Major.MajorCode,
                totalWishes,
                rejectedCount,
                status,
                fptApp?.Interviews.OrderByDescending(i => i.StartsAt).FirstOrDefault()?.StartsAt));
        }

        return rows;
    }

    public async Task<AdminAssignFptSoftwareResultDto> AssignFptSoftwareFallbackAsync(
        CurrentUserContext admin, int termId, AdminAssignFptSoftwareRequest request, CancellationToken ct = default)
    {
        if (request.StudentProfileIds is null || request.StudentProfileIds.Count == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "Danh sách sinh viên không được rỗng.");

        var fptPosting = await _db.JobPostings
            .Include(p => p.Organization)
            .Where(p => p.OjtTermId == termId && p.DeletedAt == null && p.Organization.OrganizationName.Contains("FPT"))
            .OrderByDescending(p => p.PostingStatus == PostingStatus.PUBLISHED)
            .FirstOrDefaultAsync(ct);

        if (fptPosting is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng của FPT Software trong kỳ hiện tại.");

        var now = DateTime.UtcNow;
        var meetUrl = string.IsNullOrWhiteSpace(request.MeetingUrl) ? "https://meet.google.com/ojt-fpt-software" : request.MeetingUrl.Trim();
        int assigned = 0;

        foreach (var spId in request.StudentProfileIds.Distinct())
        {
            var enr = await _db.TermEnrollments
                .Include(e => e.StudentProfile)
                .FirstOrDefaultAsync(e => e.OjtTermId == termId && e.StudentProfileId == spId, ct);
            if (enr is null) continue;

            var cv = await _db.Cvs.FirstOrDefaultAsync(c => c.StudentProfileId == spId && c.DeletedAt == null, ct);
            if (cv is null) continue;

            var existingApp = await _db.Applications.FirstOrDefaultAsync(a => a.TermEnrollmentId == enr.TermEnrollmentId && a.JobPostingId == fptPosting.JobPostingId, ct);
            if (existingApp is null)
            {
                existingApp = new Application
                {
                    TermEnrollmentId = enr.TermEnrollmentId,
                    JobPostingId = fptPosting.JobPostingId,
                    CvId = cv.CvId,
                    ApplicationStatus = ApplicationStatus.INTERVIEW_SCHEDULED,
                    SubmittedAt = now,
                    CreatedAt = now,
                    UpdatedAt = now
                };
                _db.Applications.Add(existingApp);
                await _db.SaveChangesAsync(ct);

                _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
                {
                    ApplicationId = existingApp.ApplicationId,
                    FromStatus = null,
                    ToStatus = ApplicationStatus.INTERVIEW_SCHEDULED,
                    ChangedByAccountId = admin.AccountId,
                    ChangeReason = "Trượt 3 nguyện vọng — tự động phân bổ vào FPT Software kèm lịch phỏng vấn",
                    ChangedAt = now
                });
            }

            _db.Interviews.Add(new Interview
            {
                ApplicationId = existingApp.ApplicationId,
                RoundNumber = 1,
                StartsAt = request.InterviewStartsAt,
                EndsAt = request.InterviewStartsAt.AddHours(1),
                InterviewFormat = InterviewFormat.ONLINE,
                MeetingUrl = meetUrl,
                InterviewStatus = InterviewStatus.PROPOSED,
                CreatedAt = now,
                UpdatedAt = now
            });

            if (enr.EnrollmentStatus != EnrollmentStatus.PLACED)
            {
                enr.EnrollmentStatus = EnrollmentStatus.ACTIVE;
                enr.UpdatedAt = now;
            }

            _db.Notifications.Add(new Notification
            {
                AccountId = enr.StudentProfile.AccountId,
                NotificationChannel = NotificationChannel.IN_APP,
                NotificationType = "FPT_SOFTWARE_FALLBACK_ASSIGNED",
                RelatedEntityType = "APPLICATION",
                RelatedEntityId = existingApp.ApplicationId,
                TitleText = "Bạn đã được phân bổ phỏng vấn tại FPT Software",
                BodyText = $"Do chưa đạt 3 nguyện vọng trước đó, P. QHDN đã sắp xếp phỏng vấn tại {fptPosting.Organization.OrganizationName} lúc {request.InterviewStartsAt:dd/MM/yyyy HH:mm}. Link: {meetUrl}",
                DeduplicationKey = $"FPT_SW_{existingApp.ApplicationId}_{now.Ticks}",
                ScheduledAt = now,
                SentAt = now,
                DeliveryStatus = NotificationDeliveryStatus.SENT,
                CreatedAt = now,
                UpdatedAt = now
            });

            assigned++;
        }

        await _db.SaveChangesAsync(ct);
        return new AdminAssignFptSoftwareResultDto(assigned, fptPosting.Organization.OrganizationName, request.InterviewStartsAt);
    }

    public async Task<IReadOnlyList<AdminInterviewItemDto>> ListAdminInterviewsAsync(CancellationToken ct = default)
    {
        return await _db.Interviews.AsNoTracking()
            .Include(i => i.Application).ThenInclude(a => a.TermEnrollment).ThenInclude(e => e.StudentProfile)
            .Include(i => i.Application).ThenInclude(a => a.JobPosting).ThenInclude(p => p.Organization)
            .OrderByDescending(i => i.StartsAt)
            .Take(50)
            .Select(i => new AdminInterviewItemDto(
                i.InterviewId,
                i.ApplicationId,
                i.Application.TermEnrollment.StudentProfile.StudentCode,
                i.Application.TermEnrollment.StudentProfile.FullName,
                i.Application.JobPosting.Organization.OrganizationName,
                i.Application.JobPosting.PostingTitle,
                i.StartsAt,
                i.EndsAt,
                i.MeetingUrl,
                true,
                i.InterviewStatus.ToString()))
            .ToListAsync(ct);
    }

    public async Task<AdminFapConflictCheckResultDto> CheckFapConflictAsync(
        AdminFapConflictCheckRequest request, CancellationToken ct = default)
    {
        var sp = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.StudentCode == request.StudentCode.Trim(), ct);
        if (sp is null)
            throw new BusinessException(404, ErrorCodes.NotFound, $"Không tìm thấy sinh viên {request.StudentCode}.");

        var fapConflicts = await _db.StudentFapSchedules.AsNoTracking()
            .Where(f => f.StudentProfileId == sp.StudentProfileId && f.StartsAt < request.EndsAt && f.EndsAt > request.StartsAt)
            .Select(f => new FapConflictItemDto(f.CourseCode, f.SlotLabel, f.StartsAt, f.EndsAt))
            .ToListAsync(ct);

        var interviewConflicts = await _db.Interviews.AsNoTracking()
            .Where(i => i.Application.TermEnrollment.StudentProfileId == sp.StudentProfileId
                        && (i.InterviewStatus == InterviewStatus.PROPOSED || i.InterviewStatus == InterviewStatus.CONFIRMED)
                        && i.StartsAt < request.EndsAt && i.EndsAt > request.StartsAt)
            .Select(i => new FapConflictItemDto("INTERVIEW", i.Application.JobPosting.Organization.OrganizationName, i.StartsAt, i.EndsAt))
            .ToListAsync(ct);

        var allConflicts = fapConflicts.Concat(interviewConflicts).ToList();
        var suggested = new List<FapSuggestedSlotDto>();

        if (allConflicts.Count > 0)
        {
            var day = request.StartsAt.Date;
            var candidateHours = new[] { 13, 14, 15, 16 };
            foreach (var h in candidateHours)
            {
                var cStart = day.AddHours(h);
                var cEnd = cStart.AddHours(1);
                var hasFap = await _db.StudentFapSchedules.AsNoTracking()
                    .AnyAsync(f => f.StudentProfileId == sp.StudentProfileId && f.StartsAt < cEnd && f.EndsAt > cStart, ct);
                var hasInt = await _db.Interviews.AsNoTracking()
                    .AnyAsync(i => i.Application.TermEnrollment.StudentProfileId == sp.StudentProfileId
                                   && (i.InterviewStatus == InterviewStatus.PROPOSED || i.InterviewStatus == InterviewStatus.CONFIRMED)
                                   && i.StartsAt < cEnd && i.EndsAt > cStart, ct);
                if (!hasFap && !hasInt)
                {
                    suggested.Add(new FapSuggestedSlotDto(cStart, cEnd, $"{cStart:HH:mm} – {cEnd:HH:mm}"));
                    if (suggested.Count >= 3) break;
                }
            }
        }

        return new AdminFapConflictCheckResultDto(allConflicts.Count > 0, allConflicts, suggested);
    }

    public async Task<AdminInterviewItemDto> CreateAdminInterviewAsync(
        CurrentUserContext admin, AdminCreateInterviewRequest request, CancellationToken ct = default)
    {
        var check = await CheckFapConflictAsync(new AdminFapConflictCheckRequest(request.StudentCode, request.StartsAt, request.EndsAt), ct);
        if (check.HasConflict)
            throw new BusinessException(409, ErrorCodes.IntScheduleConflict, "Khung giờ bị trùng lịch học FAP hoặc lịch phỏng vấn hiện có của sinh viên.");

        var sp = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.StudentCode == request.StudentCode.Trim(), ct);
        if (sp is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy sinh viên.");

        var app = await _db.Applications
            .Include(a => a.JobPosting).ThenInclude(p => p.Organization)
            .Include(a => a.TermEnrollment)
            .Where(a => a.TermEnrollment.StudentProfileId == sp.StudentProfileId
                        && (!request.OrganizationId.HasValue || a.JobPosting.OrganizationId == request.OrganizationId.Value))
            .OrderByDescending(a => a.SubmittedAt)
            .FirstOrDefaultAsync(ct);

        if (app is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Sinh viên chưa có đơn ứng tuyển phù hợp để tạo lịch phỏng vấn.");

        var now = DateTime.UtcNow;
        var round = await _db.Interviews.CountAsync(i => i.ApplicationId == app.ApplicationId, ct) + 1;
        var interview = new Interview
        {
            ApplicationId = app.ApplicationId,
            RoundNumber = round,
            StartsAt = request.StartsAt,
            EndsAt = request.EndsAt,
            InterviewFormat = InterviewFormat.ONLINE,
            MeetingUrl = request.MeetingUrl.Trim(),
            InterviewStatus = InterviewStatus.PROPOSED,
            CreatedAt = now,
            UpdatedAt = now
        };
        _db.Interviews.Add(interview);

        _db.Notifications.Add(new Notification
        {
            AccountId = sp.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = "INTERVIEW_PROPOSED",
            RelatedEntityType = "INTERVIEW",
            RelatedEntityId = app.ApplicationId,
            TitleText = $"Lịch phỏng vấn mới với {app.JobPosting.Organization.OrganizationName}",
            BodyText = $"Thời gian: {request.StartsAt:dd/MM/yyyy HH:mm}. Link Google Meet: {request.MeetingUrl.Trim()}",
            DeduplicationKey = $"ADM_INT_{app.ApplicationId}_{now.Ticks}",
            ScheduledAt = now,
            SentAt = now,
            DeliveryStatus = NotificationDeliveryStatus.SENT,
            CreatedAt = now,
            UpdatedAt = now
        });

        await _db.SaveChangesAsync(ct);
        return new AdminInterviewItemDto(
            interview.InterviewId,
            app.ApplicationId,
            sp.StudentCode,
            sp.FullName,
            app.JobPosting.Organization.OrganizationName,
            app.JobPosting.PostingTitle,
            interview.StartsAt,
            interview.EndsAt,
            interview.MeetingUrl,
            true,
            interview.InterviewStatus.ToString());
    }

    private sealed record InternalProposalReviewRes(int MajorFitScore, string MajorFitSummary, string Verdict, string Summary);

    public async Task<AdminProposalAiReviewDto> ReviewProposalWithAiAsync(int proposalId, CancellationToken ct = default)
    {
        var p = await _db.EnterpriseProposals.AsNoTracking()
            .Include(x => x.TermEnrollment).ThenInclude(e => e.StudentProfile).ThenInclude(s => s.Major)
            .Include(x => x.Documents)
            .FirstOrDefaultAsync(x => x.EnterpriseProposalId == proposalId, ct);

        if (p is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đề xuất doanh nghiệp.");

        var majorName = p.TermEnrollment.StudentProfile.Major.MajorName;
        var majorCode = p.TermEnrollment.StudentProfile.Major.MajorCode;
        var docCount = p.Documents.Count;

        var checks = new List<ProposalPolicyCheckDto>
        {
            new("Thời lượng thực tập (≥ 40 giờ/tuần)", p.WeeklyHours >= 40, $"{p.WeeklyHours} giờ/tuần"),
            new("Xác nhận thời gian OJT (12–14 tuần)", p.TimeConditionConfirmed, p.TimeConditionConfirmed ? "Đã xác nhận" : "Chưa xác nhận"),
            new("Cam kết MOU / Nộp bản cứng", p.MouAgreementConfirmed || p.DeferMou, p.DeferMou ? "Xin nợ MOU (cần bổ sung sau)" : (p.MouAgreementConfirmed ? "Đã xác nhận MOU" : "Chưa xác nhận")),
            new("Tiêu chí doanh nghiệp (Dự án thực tế / VNR500 / MNC)", p.ConditionType is ProposalConditionType.ACTIVE_PROJECT or ProposalConditionType.VNR500_OR_MNC, p.ConditionType.ToString()),
            new("Hồ sơ minh chứng đính kèm", docCount > 0, docCount > 0 ? $"Có {docCount} tài liệu" : "Chưa đính kèm tài liệu minh chứng"),
        };

        // Kiểm tra khớp chuyên ngành cơ bản (làm fallback hoặc đối chiếu cùng AI)
        var text = $"{p.PositionTitle} {p.JobDescription} {p.IndustryField}".ToLowerInvariant();
        var isTechRole = text.Contains("backend") || text.Contains("frontend") || text.Contains("software") || text.Contains("embedded") || text.Contains("cloud") || text.Contains("lập trình") || text.Contains("ai ") || text.Contains("data");
        var isBusinessMajor = majorCode.StartsWith("IB", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("MKT", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("FIN", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("BA", StringComparison.OrdinalIgnoreCase);
        var isTechMajor = majorCode.StartsWith("SE", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("AI", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("IA", StringComparison.OrdinalIgnoreCase) || majorCode.StartsWith("IS", StringComparison.OrdinalIgnoreCase);

        bool majorFit = !(isBusinessMajor && isTechRole) && !(isTechMajor && !isTechRole && (text.Contains("kế toán") || text.Contains("xuất nhập khẩu") || text.Contains("marketing")));
        checks.Add(new("Phù hợp chuyên ngành đào tạo", majorFit, $"{majorCode} ({majorName}) ↔ {p.PositionTitle}"));

        bool usedAi = false;
        int majorFitScore = majorFit ? 88 : 35;
        string majorFitSummary = majorFit
            ? $"Vị trí {p.PositionTitle} phù hợp với chuyên ngành {majorName} ({majorCode})."
            : $"Cảnh báo lệch ngành: Sinh viên ngành {majorName} ({majorCode}) đề xuất vị trí kỹ thuật ({p.PositionTitle}).";

        var passedPolicyCount = checks.Count(c => c.Passed);
        string verdict = (!majorFit || passedPolicyCount <= 3)
            ? "NOT_RECOMMENDED"
            : (docCount == 0 || p.DeferMou ? "NEED_REVIEW" : "RECOMMEND_APPROVE");
        string summary = verdict == "RECOMMEND_APPROVE"
            ? "Hồ sơ đáp ứng đầy đủ quy chế OJT và phù hợp chuyên ngành. Khuyến nghị P. QHDN phê duyệt."
            : (!majorFit
                ? "Cảnh báo lệch chuyên ngành rõ rệt giữa ngành học của sinh viên và mô tả công việc. P. QHDN cần xem xét kỹ hoặc yêu cầu giải trình/từ chối."
                : "Hồ sơ đạt điều kiện cơ bản nhưng cần bổ sung tài liệu minh chứng/MOU trước khi hoàn tất.");

        try
        {
            var timeout = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
            var aiRes = await _aiClient.PostInternalAsync<object, InternalProposalReviewRes>(
                "/internal/proposal-review",
                new
                {
                    studentMajor = $"{majorCode} - {majorName}",
                    companyName = p.CompanyName,
                    positionTitle = p.PositionTitle,
                    jobDescription = p.JobDescription,
                    industryField = p.IndustryField,
                    weeklyHours = p.WeeklyHours,
                    conditionType = p.ConditionType.ToString(),
                    timeConditionConfirmed = p.TimeConditionConfirmed,
                    mouAgreementConfirmed = p.MouAgreementConfirmed,
                    deferMou = p.DeferMou,
                    documentCount = docCount
                },
                timeout,
                ct);

            usedAi = true;
            majorFitScore = aiRes.MajorFitScore;
            if (!string.IsNullOrWhiteSpace(aiRes.MajorFitSummary)) majorFitSummary = aiRes.MajorFitSummary;
            if (!string.IsNullOrWhiteSpace(aiRes.Verdict)) verdict = aiRes.Verdict;
            if (!string.IsNullOrWhiteSpace(aiRes.Summary)) summary = aiRes.Summary;
        }
        catch
        {
            // BR-AI-FLB-001: Fallback an toàn về bộ kiểm tra quy chế + khớp ngành xác định
        }

        var policyScore = (int)Math.Round(passedPolicyCount * 100.0 / checks.Count);
        var finalScore = (int)Math.Clamp(Math.Round(majorFitScore * 0.55 + policyScore * 0.45), 10, 99);

        return new AdminProposalAiReviewDto(p.EnterpriseProposalId, finalScore, verdict, majorFitSummary, summary, usedAi, checks);
    }
}
