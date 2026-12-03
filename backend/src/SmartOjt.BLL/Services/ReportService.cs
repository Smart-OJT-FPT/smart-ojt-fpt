using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class ReportService : IReportService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IRedisCacheService _cache;
    private readonly IAiClient _aiClient;
    private readonly IFapGateway _fapGateway;

    public ReportService(
        AppDbContext db,
        IDynamicConfigService config,
        IRedisCacheService cache,
        IAiClient aiClient,
        IFapGateway fapGateway)
    {
        _db = db;
        _config = config;
        _cache = cache;
        _aiClient = aiClient;
        _fapGateway = fapGateway;
    }

    public async Task<DashboardStatisticsDto> GetDashboardOverviewAsync(int? termId, CancellationToken ct = default)
    {
        if (termId is <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "termId không hợp lệ.");

        var term = termId.HasValue
            ? await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.OjtTermId == termId.Value, ct)
            : await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);

        if (term is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var enrollments = await _db.TermEnrollments.AsNoTracking()
            .Where(e => e.OjtTermId == term.OjtTermId)
            .GroupBy(e => e.EnrollmentStatus)
            .Select(g => new { Status = g.Key, Count = g.Count() })
            .ToListAsync(ct);

        int GetEnr(EnrollmentStatus s) => enrollments.FirstOrDefault(x => x.Status == s)?.Count ?? 0;
        var enrTotal = enrollments.Sum(x => x.Count);
        var placed = GetEnr(EnrollmentStatus.PLACED);
        var ineligible = GetEnr(EnrollmentStatus.INELIGIBLE);
        var denom = enrTotal - ineligible;
        var rate = denom > 0 ? Math.Round(placed * 100m / denom, 2) : 0m;

        var postings = await _db.JobPostings.AsNoTracking()
            .Where(p => p.OjtTermId == term.OjtTermId && p.DeletedAt == null && p.PostingStatus == PostingStatus.PUBLISHED)
            .ToListAsync(ct);

        var totalQuota = postings.Sum(p => p.QuotaCount);
        var heldOffers = await _db.Offers.AsNoTracking()
            .CountAsync(o => o.Application.JobPosting.OjtTermId == term.OjtTermId
                             && (o.OfferStatus == OfferStatus.OFFERED || o.OfferStatus == OfferStatus.ACCEPTED), ct);

        var apps = await _db.Applications.AsNoTracking()
            .Where(a => a.JobPosting.OjtTermId == term.OjtTermId)
            .GroupBy(a => a.ApplicationStatus)
            .Select(g => new { Status = g.Key, Count = g.Count() })
            .ToListAsync(ct);

        int GetApp(ApplicationStatus s) => apps.FirstOrDefault(x => x.Status == s)?.Count ?? 0;

        return new DashboardStatisticsDto(
            term.OjtTermId,
            term.TermCode,
            new DashboardEnrollmentStatsDto(
                enrTotal,
                GetEnr(EnrollmentStatus.ELIGIBLE),
                GetEnr(EnrollmentStatus.ACTIVE),
                placed,
                GetEnr(EnrollmentStatus.AWAITING_ASSIGNMENT),
                ineligible,
                rate),
            new DashboardPostingStatsDto(postings.Count, totalQuota, heldOffers, Math.Max(0, totalQuota - heldOffers)),
            new DashboardApplicationStatsDto(
                apps.Sum(x => x.Count),
                GetApp(ApplicationStatus.SUBMITTED),
                GetApp(ApplicationStatus.UNDER_REVIEW),
                GetApp(ApplicationStatus.SHORTLISTED),
                GetApp(ApplicationStatus.INTERVIEW_SCHEDULED),
                GetApp(ApplicationStatus.OFFERED),
                GetApp(ApplicationStatus.ACCEPTED)));
    }

    public async Task<SkillGapAnalyticsDto> GetSkillGapAnalyticsAsync(
        int? termId, int? majorId, bool includeAiSummary, CancellationToken ct = default)
    {
        if (termId is <= 0 || majorId is <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "termId hoặc majorId không hợp lệ.");

        var term = termId.HasValue
            ? await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.OjtTermId == termId.Value, ct)
            : await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);

        if (term is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var minSampleSize = await _config.GetSystemIntAsync("SKILL_GAP_MIN_SAMPLE_SIZE", 5, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        var demandQuery = _db.JobPostingSkills.AsNoTracking()
            .Where(js => js.JobPosting.OjtTermId == term.OjtTermId
                         && js.JobPosting.DeletedAt == null
                         && js.JobPosting.PostingStatus == PostingStatus.PUBLISHED);
        if (majorId.HasValue)
            demandQuery = demandQuery.Where(js => js.JobPosting.JobPostingMajors.Any(jm => jm.MajorId == majorId.Value));

        var demandBySkill = await demandQuery
            .GroupBy(js => new { js.SkillId, js.Skill.SkillName, js.Skill.SkillCategory })
            .Select(g => new { g.Key.SkillId, g.Key.SkillName, g.Key.SkillCategory, Count = g.Select(x => x.JobPostingId).Distinct().Count() })
            .ToListAsync(ct);

        var eligibleStatuses = new[] { EnrollmentStatus.ELIGIBLE, EnrollmentStatus.ACTIVE, EnrollmentStatus.PLACED };
        var supplyQuery = _db.CvSkills.AsNoTracking()
            .Where(cs => cs.Cv.DeletedAt == null
                         && cs.Cv.StudentProfile.TermEnrollments.Any(e => e.OjtTermId == term.OjtTermId && eligibleStatuses.Contains(e.EnrollmentStatus)));
        if (majorId.HasValue)
            supplyQuery = supplyQuery.Where(cs => cs.Cv.StudentProfile.MajorId == majorId.Value);

        var supplyBySkill = await supplyQuery
            .GroupBy(cs => cs.SkillId)
            .Select(g => new { SkillId = g.Key, Count = g.Select(x => x.Cv.StudentProfileId).Distinct().Count() })
            .ToDictionaryAsync(x => x.SkillId, x => x.Count, ct);

        var skillRows = demandBySkill
            .Select(d =>
            {
                var supply = supplyBySkill.GetValueOrDefault(d.SkillId, 0);
                return new SkillGapItemDto(d.SkillId, d.SkillName, d.SkillCategory, d.Count, supply, d.Count - supply);
            })
            .Where(x => x.DemandPostingsCount + x.SupplyStudentsCount >= minSampleSize)
            .OrderByDescending(x => x.GapCount)
            .ToList();

        string? aiSummary = null;
        bool fallbackActive = false;

        if (includeAiSummary && skillRows.Count > 0)
        {
            var cacheKey = RedisKeys.AiSkillGap(term.OjtTermId, majorId);
            var cached = await _cache.GetStringAsync(cacheKey, ct);
            if (!string.IsNullOrWhiteSpace(cached))
            {
                aiSummary = cached;
            }
            else
            {
                try
                {
                    var aiRes = await _aiClient.PostInternalAsync<object, InternalSkillGapResponse>(
                        "/internal/skill-gap",
                        new { termCode = term.TermCode, skills = skillRows },
                        timeoutSec,
                        ct);
                    aiSummary = aiRes.Summary;
                    if (!string.IsNullOrWhiteSpace(aiSummary))
                        await _cache.SetStringAsync(cacheKey, aiSummary, TimeSpan.FromHours(4), ct);
                }
                catch (BusinessException)
                {
                    fallbackActive = true;
                    aiSummary = null;
                }
            }
        }

        return new SkillGapAnalyticsDto(term.OjtTermId, minSampleSize, skillRows, aiSummary, fallbackActive);
    }

    public async Task<ExportOjtResultsResultDto> ExportOjtResultsToFapAsync(
        int termId, ExportOjtResultsRequest request, CancellationToken ct = default)
    {
        if (termId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "termId không hợp lệ.");

        var mode = (request.Mode ?? "DOWNLOAD_FILE").Trim().ToUpperInvariant();
        var format = (request.Format ?? "XLSX").Trim().ToUpperInvariant();
        if (mode is not ("DOWNLOAD_FILE" or "PUSH_FAP") || format is not ("XLSX" or "CSV"))
            throw new BusinessException(400, ErrorCodes.Validation, "mode hoặc format không hợp lệ.");

        var term = await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.OjtTermId == termId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var targetStatuses = request.IncludeAwaitingAssignment
            ? new[] { EnrollmentStatus.PLACED, EnrollmentStatus.AWAITING_ASSIGNMENT }
            : new[] { EnrollmentStatus.PLACED };

        var rows = await _db.TermEnrollments.AsNoTracking()
            .Where(e => e.OjtTermId == termId && targetStatuses.Contains(e.EnrollmentStatus))
            .OrderBy(e => e.StudentProfile.StudentCode)
            .Select(e => new FapExportRow(
                e.StudentProfile.StudentCode,
                e.StudentProfile.FullName,
                term.TermCode,
                e.EnrollmentStatus.ToString(),
                e.PlacedApplication != null ? e.PlacedApplication.JobPosting.Organization.OrganizationName : null,
                e.PlacedApplication != null ? e.PlacedApplication.JobPosting.PostingTitle : null,
                e.PlacedAt))
            .ToListAsync(ct);

        _ = await _fapGateway.ExportOjtResultsAsync(term.TermCode, format, rows, ct);

        if (mode == "PUSH_FAP")
            throw new BusinessException(502, ErrorCodes.FapUnavailable, "Cổng FAP trực tuyến đang chạy ở chế độ giả lập xuất file; vui lòng dùng mode DOWNLOAD_FILE.");

        var placedCount = rows.Count(r => r.EnrollmentStatus == nameof(EnrollmentStatus.PLACED));
        var awaitingCount = rows.Count(r => r.EnrollmentStatus == nameof(EnrollmentStatus.AWAITING_ASSIGNMENT));
        var fileExt = format == "CSV" ? "csv" : "xlsx";

        return new ExportOjtResultsResultDto(
            term.OjtTermId,
            term.TermCode,
            mode,
            format,
            rows.Count,
            placedCount,
            awaitingCount,
            $"FAP_OJT_Results_{term.TermCode}.{fileExt}");
    }

    private sealed record InternalSkillGapResponse(string? Summary);
}
