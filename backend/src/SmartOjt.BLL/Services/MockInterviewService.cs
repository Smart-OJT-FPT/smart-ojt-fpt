using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;

namespace SmartOjt.BLL.Services;

public sealed class MockInterviewService : IMockInterviewService
{
    private const int MaxAudioSizeBytes = 10 * 1024 * 1024;
    private static readonly JsonSerializerOptions JsonOpts = new() { PropertyNameCaseInsensitive = true };

    private readonly AppDbContext _db;
    private readonly IAiClient _ai;

    public MockInterviewService(AppDbContext db, IAiClient ai)
    {
        _db = db;
        _ai = ai;
    }

    public async Task<List<MockInterviewSessionSummaryDto>> GetMySessionsAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var profileId = await ResolveStudentProfileIdAsync(user.AccountId, ct);
        return await _db.MockInterviewSessions
            .AsNoTracking()
            .Where(s => s.StudentProfileId == profileId)
            .OrderByDescending(s => s.StartedAt)
            .Take(30)
            .Select(s => new MockInterviewSessionSummaryDto(
                s.SessionId,
                s.PostingTitle,
                s.CurrentStage,
                s.TurnCount,
                s.Status,
                s.Locale,
                s.StartedAt,
                s.EndedAt,
                s.Evaluation != null ? s.Evaluation.OverallScore : null))
            .ToListAsync(ct);
    }

    public async Task<MockInterviewSessionDetailDto> GetSessionDetailAsync(CurrentUserContext user, long sessionId, CancellationToken ct = default)
    {
        var profileId = await ResolveStudentProfileIdAsync(user.AccountId, ct);
        var session = await _db.MockInterviewSessions
            .AsNoTracking()
            .Include(s => s.Turns.OrderBy(t => t.TurnOrder))
            .Include(s => s.Evaluation)
            .FirstOrDefaultAsync(s => s.SessionId == sessionId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy phiên luyện phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(session.StudentProfileId, profileId, "Phiên luyện phỏng vấn thuộc sinh viên khác.");

        var turns = session.Turns.Select(t => new MockInterviewTurnDto(
            t.TurnId,
            t.TurnOrder,
            t.Stage,
            t.AiQuestionText,
            t.StudentTranscript,
            t.Wpm.HasValue
                ? new MockAcousticMetricsDto(
                    t.DurationSeconds ?? 0,
                    t.WordCount ?? 0,
                    t.Wpm ?? 0,
                    t.LongPauseCount ?? 0,
                    t.PauseRatio ?? 0,
                    t.FillerWordCount ?? 0,
                    t.AcousticFluencyScore ?? 0)
                : null,
            t.CreatedAt)).ToList();

        MockEvaluationReportDto? evalDto = null;
        if (session.Evaluation is { } ev)
        {
            var acoustic = JsonSerializer.Deserialize<MockAcousticSummaryDto>(ev.AcousticSummaryJson, JsonOpts)
                ?? new MockAcousticSummaryDto(0, 0, 0, 0);
            var breakdowns = JsonSerializer.Deserialize<List<MockTurnBreakdownDto>>(ev.TurnBreakdownsJson, JsonOpts) ?? [];
            var plan = JsonSerializer.Deserialize<List<string>>(ev.ImprovementPlanJson, JsonOpts) ?? [];

            evalDto = new MockEvaluationReportDto(
                ev.OverallScore,
                new MockSubScoresDto(ev.FluencyScore, ev.ClarityScore, ev.TechnicalScore, ev.CvConsistencyScore),
                acoustic,
                ev.SummaryFeedback,
                breakdowns,
                plan,
                [],
                ev.ModelVersion);
        }

        return new MockInterviewSessionDetailDto(
            session.SessionId,
            session.PostingTitle,
            session.CurrentStage,
            session.TurnCount,
            session.Status,
            session.Locale,
            session.StartedAt,
            session.EndedAt,
            turns,
            evalDto);
    }

    public async Task<StartMockInterviewResultDto> StartSessionAsync(
        CurrentUserContext user, StartMockInterviewRequest request, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles
            .AsNoTracking()
            .Include(p => p.Account)
            .Include(p => p.Major)
            .FirstOrDefaultAsync(p => p.AccountId == user.AccountId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        int? resolvedApplicationId = request.ApplicationId;
        int? resolvedInterviewId = request.InterviewId;
        Application? app = null;

        if (resolvedInterviewId.HasValue)
        {
            var iv = await _db.Interviews
                .AsNoTracking()
                .Include(i => i.Application)
                    .ThenInclude(a => a.TermEnrollment)
                .FirstOrDefaultAsync(i => i.InterviewId == resolvedInterviewId.Value, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy lịch phỏng vấn.");
            Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.TermEnrollment.StudentProfileId, profile.StudentProfileId, "Lịch phỏng vấn thuộc sinh viên khác.");
            resolvedApplicationId = iv.ApplicationId;
        }

        if (resolvedApplicationId.HasValue)
        {
            app = await _db.Applications
                .AsNoTracking()
                .Include(a => a.TermEnrollment)
                .Include(a => a.JobPosting)
                    .ThenInclude(jp => jp.Organization)
                .Include(a => a.Cv)
                .FirstOrDefaultAsync(a => a.ApplicationId == resolvedApplicationId.Value, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");
            Br06CrossTenantIsolationRule.EnsureSameOwner(app.TermEnrollment.StudentProfileId, profile.StudentProfileId, "Đơn ứng tuyển thuộc sinh viên khác.");
        }

        var postingTitle = app?.JobPosting?.PostingTitle
            ?? (!string.IsNullOrWhiteSpace(request.CustomRole) ? request.CustomRole.Trim() : "Software Engineering Intern");
        var companyName = app?.JobPosting?.Organization?.OrganizationName;

        var jdText = app?.JobPosting is { } jp
            ? $"Công ty tuyển dụng: {companyName ?? "Doanh nghiệp đối tác"}\nVị trí: {jp.PostingTitle}\nMô tả công việc: {jp.JobDescriptionText}\nYêu cầu: {jp.RequirementText}"
            : $"Vị trí mục tiêu: {postingTitle}. Thực tập sinh công nghệ thông tin phát triển phần mềm.";

        var cvId = app?.CvId ?? await _db.Cvs
            .AsNoTracking()
            .Where(c => c.StudentProfileId == profile.StudentProfileId && c.DeletedAt == null)
            .OrderByDescending(c => c.CreatedAt)
            .Select(c => (int?)c.CvId)
            .FirstOrDefaultAsync(ct);

        var cvSkills = cvId.HasValue
            ? await _db.CvSkills
                .AsNoTracking()
                .Where(cs => cs.CvId == cvId.Value)
                .Join(_db.Skills, cs => cs.SkillId, s => s.SkillId, (cs, s) => s.SkillName)
                .ToListAsync(ct)
            : [];

        var cvText = $"Sinh viên: {profile.FullName} (MSSV: {profile.StudentCode}, Ngành: {profile.Major?.MajorName ?? "CNTT"}, GPA: {profile.GpaValue?.ToString("0.00") ?? "N/A"}). "
            + $"Kỹ năng trong CV: {(cvSkills.Count > 0 ? string.Join(", ", cvSkills) : "Lập trình cơ bản, làm việc nhóm")}. "
            + $"Ngoại ngữ: {profile.LanguageProficiencyText ?? "Cơ bản"}. "
            + $"Giới thiệu: {profile.SummaryText ?? "Chưa cập nhật"}.";

        var previousWeaknesses = await _db.StudentSkillMasteries
            .AsNoTracking()
            .Where(m => m.StudentProfileId == profile.StudentProfileId && m.MasteryLevel < 6.5)
            .OrderBy(m => m.MasteryLevel)
            .Take(5)
            .Select(m => new MockSkillMasteryDto(m.SkillName, m.MasteryLevel, m.LastFeedback))
            .ToListAsync(ct);

        var locale = string.Equals(request.Locale, "en", StringComparison.OrdinalIgnoreCase) ? "en" : "vi";
        var gender = string.Equals(request.Gender, "male", StringComparison.OrdinalIgnoreCase) ? "male" : "female";
        var difficultyLevel = request.DifficultyLevel?.ToLowerInvariant() switch
        {
            "standard" => "standard",
            "deep" => "deep",
            _ => "basic",
        };
        var aiPayload = new AiStartMockInterviewPayload(
            profile.FullName,
            postingTitle,
            cvText,
            jdText,
            locale,
            gender,
            difficultyLevel,
            previousWeaknesses);

        var aiResp = await _ai.PostInternalAsync<AiStartMockInterviewPayload, AiStartMockInterviewResponse>(
            "/internal/mock-interview/start", aiPayload, 45, ct);

        var stateJson = aiResp.State.GetRawText();
        var cvSummary = aiResp.State.TryGetProperty("cvSummary", out var cvSumEl) ? cvSumEl.GetString() ?? "" : "";
        var jdSummary = aiResp.State.TryGetProperty("jdSummary", out var jdSumEl) ? jdSumEl.GetString() ?? "" : "";
        var skillGaps = aiResp.State.TryGetProperty("skillGaps", out var gapsEl) && gapsEl.ValueKind == JsonValueKind.Array
            ? gapsEl.EnumerateArray().Select(x => x.GetString() ?? "").Where(s => !string.IsNullOrEmpty(s)).ToList()
            : [];

        var now = DateTime.UtcNow;
        var session = new MockInterviewSession
        {
            StudentProfileId = profile.StudentProfileId,
            InterviewId = resolvedInterviewId,
            ApplicationId = resolvedApplicationId,
            PostingTitle = postingTitle,
            StateJson = stateJson,
            CurrentStage = "GREETING_WARMUP",
            TurnCount = 1,
            Status = "IN_PROGRESS",
            Locale = locale,
            StartedAt = now,
        };
        _db.MockInterviewSessions.Add(session);
        await _db.SaveChangesAsync(ct);

        _db.MockInterviewTurns.Add(new MockInterviewTurn
        {
            SessionId = session.SessionId,
            TurnOrder = 1,
            Stage = "GREETING_WARMUP",
            AiQuestionText = aiResp.GreetingText,
            CreatedAt = now,
        });
        await _db.SaveChangesAsync(ct);

        return new StartMockInterviewResultDto(
            session.SessionId,
            session.PostingTitle,
            session.CurrentStage,
            aiResp.GreetingText,
            aiResp.AudioBase64,
            aiResp.AudioMimeType,
            aiResp.TtsFallback,
            cvSummary,
            jdSummary,
            skillGaps);
    }

    public async Task<MockInterviewTurnResultDto> SubmitTurnAsync(
        CurrentUserContext user,
        long sessionId,
        byte[] audioBytes,
        string fileName,
        string contentType,
        CancellationToken ct = default)
    {
        if (audioBytes.Length == 0 || audioBytes.Length > MaxAudioSizeBytes)
            throw new BusinessException(400, ErrorCodes.Validation, "File âm thanh không hợp lệ hoặc vượt quá 10 MB.");

        var profileId = await ResolveStudentProfileIdAsync(user.AccountId, ct);
        var session = await _db.MockInterviewSessions
            .Include(s => s.Turns.OrderBy(t => t.TurnOrder))
            .FirstOrDefaultAsync(s => s.SessionId == sessionId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy phiên luyện phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(session.StudentProfileId, profileId, "Phiên luyện phỏng vấn thuộc sinh viên khác.");
        if (session.Status != "IN_PROGRESS")
            throw new BusinessException(409, ErrorCodes.Conflict, "Phiên luyện phỏng vấn đã kết thúc.");

        var currentTurn = session.Turns.OrderByDescending(t => t.TurnOrder).FirstOrDefault()
            ?? throw new BusinessException(409, ErrorCodes.Conflict, "Không tìm thấy lượt hỏi hiện tại.");

        var completedTurns = session.Turns
            .Where(t => !string.IsNullOrEmpty(t.StudentTranscript))
            .OrderByDescending(t => t.TurnOrder)
            .Take(4)
            .OrderBy(t => t.TurnOrder)
            .Select(t => new
            {
                turnOrder = t.TurnOrder,
                stage = t.Stage,
                aiQuestion = t.AiQuestionText,
                studentTranscript = t.StudentTranscript ?? "",
            })
            .ToList();

        var formFields = new Dictionary<string, string>
        {
            ["stateJson"] = session.StateJson,
            ["historyJson"] = JsonSerializer.Serialize(completedTurns),
        };

        var aiResp = await _ai.PostInternalMultipartAsync<AiMockInterviewTurnResponse>(
            "/internal/mock-interview/turn",
            audioBytes,
            "audio",
            string.IsNullOrWhiteSpace(fileName) ? "audio.webm" : fileName,
            string.IsNullOrWhiteSpace(contentType) ? "audio/webm" : contentType,
            formFields,
            45,
            ct);

        currentTurn.StudentTranscript = aiResp.StudentTranscript;
        currentTurn.DurationSeconds = aiResp.AcousticMetrics.DurationSeconds;
        currentTurn.WordCount = aiResp.AcousticMetrics.WordCount;
        currentTurn.Wpm = aiResp.AcousticMetrics.Wpm;
        currentTurn.LongPauseCount = aiResp.AcousticMetrics.LongPauseCount;
        currentTurn.PauseRatio = aiResp.AcousticMetrics.PauseRatio;
        currentTurn.FillerWordCount = aiResp.AcousticMetrics.FillerWordCount;
        currentTurn.AcousticFluencyScore = aiResp.AcousticMetrics.AcousticFluencyScore;

        var nextStage = aiResp.State.TryGetProperty("currentStage", out var stEl)
            ? stEl.GetString() ?? session.CurrentStage
            : session.CurrentStage;

        session.StateJson = aiResp.State.GetRawText();
        session.CurrentStage = nextStage;

        if (!aiResp.IsEnded)
        {
            session.TurnCount += 1;
            _db.MockInterviewTurns.Add(new MockInterviewTurn
            {
                SessionId = session.SessionId,
                TurnOrder = currentTurn.TurnOrder + 1,
                Stage = nextStage,
                AiQuestionText = aiResp.AiText,
                CreatedAt = DateTime.UtcNow,
            });
        }

        await _db.SaveChangesAsync(ct);

        return new MockInterviewTurnResultDto(
            session.SessionId,
            session.CurrentStage,
            session.TurnCount,
            aiResp.StudentTranscript,
            aiResp.AcousticMetrics,
            aiResp.Decision,
            aiResp.AiText,
            aiResp.TargetSkill,
            aiResp.AudioBase64,
            aiResp.AudioMimeType,
            aiResp.TtsFallback,
            aiResp.IsEnded);
    }

    public async Task<MockEvaluationReportDto> CompleteSessionAsync(CurrentUserContext user, long sessionId, CancellationToken ct = default)
    {
        var profileId = await ResolveStudentProfileIdAsync(user.AccountId, ct);
        var session = await _db.MockInterviewSessions
            .Include(s => s.Turns.OrderBy(t => t.TurnOrder))
            .Include(s => s.Evaluation)
            .FirstOrDefaultAsync(s => s.SessionId == sessionId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy phiên luyện phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(session.StudentProfileId, profileId, "Phiên luyện phỏng vấn thuộc sinh viên khác.");

        if (session.Status == "COMPLETED" && session.Evaluation is { } existing)
        {
            var acoustic = JsonSerializer.Deserialize<MockAcousticSummaryDto>(existing.AcousticSummaryJson, JsonOpts)
                ?? new MockAcousticSummaryDto(0, 0, 0, 0);
            var breakdowns = JsonSerializer.Deserialize<List<MockTurnBreakdownDto>>(existing.TurnBreakdownsJson, JsonOpts) ?? [];
            var plan = JsonSerializer.Deserialize<List<string>>(existing.ImprovementPlanJson, JsonOpts) ?? [];
            return new MockEvaluationReportDto(
                existing.OverallScore,
                new MockSubScoresDto(existing.FluencyScore, existing.ClarityScore, existing.TechnicalScore, existing.CvConsistencyScore),
                acoustic,
                existing.SummaryFeedback,
                breakdowns,
                plan,
                [],
                existing.ModelVersion);
        }

        var answeredTurns = session.Turns.Where(t => !string.IsNullOrWhiteSpace(t.StudentTranscript)).ToList();
        if (answeredTurns.Count == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "Cần ít nhất 1 câu trả lời để chấm điểm.");

        var stateEl = JsonDocument.Parse(session.StateJson).RootElement;
        var evalPayload = new AiEvaluateMockInterviewPayload(
            stateEl,
            answeredTurns.Select(t => new AiEvaluateTurnPayload(
                t.TurnOrder,
                t.Stage,
                t.AiQuestionText,
                t.StudentTranscript ?? "",
                t.Wpm.HasValue
                    ? new MockAcousticMetricsDto(
                        t.DurationSeconds ?? 0,
                        t.WordCount ?? 0,
                        t.Wpm ?? 0,
                        t.LongPauseCount ?? 0,
                        t.PauseRatio ?? 0,
                        t.FillerWordCount ?? 0,
                        t.AcousticFluencyScore ?? 0)
                    : null)).ToList());

        var report = await _ai.PostInternalAsync<AiEvaluateMockInterviewPayload, MockEvaluationReportDto>(
            "/internal/mock-interview/evaluate", evalPayload, 45, ct);

        var now = DateTime.UtcNow;
        var evalEntity = new MockInterviewEvaluation
        {
            SessionId = session.SessionId,
            OverallScore = report.OverallScore,
            FluencyScore = report.SubScores.Fluency,
            ClarityScore = report.SubScores.Clarity,
            TechnicalScore = report.SubScores.TechnicalAccuracy,
            CvConsistencyScore = report.SubScores.CvConsistency,
            AcousticSummaryJson = JsonSerializer.Serialize(report.AcousticSummary),
            SummaryFeedback = report.SummaryFeedback,
            TurnBreakdownsJson = JsonSerializer.Serialize(report.TurnBreakdowns),
            ImprovementPlanJson = JsonSerializer.Serialize(report.ImprovementPlan),
            ModelVersion = report.ModelVersion,
            CreatedAt = now,
        };
        _db.MockInterviewEvaluations.Add(evalEntity);

        session.Status = "COMPLETED";
        session.EndedAt = now;

        // Upsert Persistent Skill Graph (LearnHarness Pattern)
        foreach (var skillUpd in report.SkillUpdates)
        {
            var skillName = skillUpd.SkillName.Trim();
            if (string.IsNullOrEmpty(skillName)) continue;

            var existingSkill = await _db.StudentSkillMasteries
                .FirstOrDefaultAsync(m => m.StudentProfileId == profileId && m.SkillName == skillName, ct);
            if (existingSkill is null)
            {
                _db.StudentSkillMasteries.Add(new StudentSkillMastery
                {
                    StudentProfileId = profileId,
                    SkillName = skillName,
                    MasteryLevel = skillUpd.NewMasteryLevel,
                    PracticeCount = 1,
                    LastFeedback = skillUpd.Feedback.Length > 500 ? skillUpd.Feedback[..500] : skillUpd.Feedback,
                    UpdatedAt = now,
                });
            }
            else
            {
                existingSkill.MasteryLevel = skillUpd.NewMasteryLevel;
                existingSkill.PracticeCount += 1;
                existingSkill.LastFeedback = skillUpd.Feedback.Length > 500 ? skillUpd.Feedback[..500] : skillUpd.Feedback;
                existingSkill.UpdatedAt = now;
            }
        }

        await _db.SaveChangesAsync(ct);
        return report;
    }

    private async Task<int> ResolveStudentProfileIdAsync(int accountId, CancellationToken ct)
    {
        return await _db.StudentProfiles
            .AsNoTracking()
            .Where(s => s.AccountId == accountId)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");
    }
}
