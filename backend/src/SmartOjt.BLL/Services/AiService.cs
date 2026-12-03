using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Xml.Linq;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Integrations;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class AiService : IAiService
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;
    private readonly IAiClient _aiClient;

    public AiService(
        AppDbContext db,
        IRedisCacheService cache,
        IDynamicConfigService config,
        IFileStorage fileStorage,
        IAiClient aiClient)
    {
        _db = db;
        _cache = cache;
        _config = config;
        _fileStorage = fileStorage;
        _aiClient = aiClient;
    }

    public async Task<CvCoachResultDto> AnalyzeCvCoachAsync(CurrentUserContext user, CvCoachRequest request, CancellationToken ct = default)
    {
        if (request.CvId <= 0 || request.PostingId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "cvId và postingId phải là số nguyên dương.");

        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var currentTerm = await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);
        var enrollment = currentTerm is null
            ? null
            : await _db.TermEnrollments.AsNoTracking()
                .FirstOrDefaultAsync(e => e.StudentProfileId == profile.StudentProfileId && e.OjtTermId == currentTerm.OjtTermId, ct);

        if (!Br10StudentEligibilityRule.CanApply(enrollment?.EnrollmentStatus))
            throw new BusinessException(403, ErrorCodes.StuNotEligibleOjt, "Sinh viên chưa đủ điều kiện OJT trong kỳ hiện tại.");

        var cv = await _db.Cvs.AsNoTracking()
            .Include(c => c.CvSkills)
            .FirstOrDefaultAsync(c => c.CvId == request.CvId && c.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy CV.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(cv.StudentProfileId, profile.StudentProfileId, "CV không thuộc sinh viên này.");

        var posting = await _db.JobPostings.AsNoTracking()
            .Include(p => p.JobPostingSkills).ThenInclude(js => js.Skill)
            .FirstOrDefaultAsync(p => p.JobPostingId == request.PostingId && p.DeletedAt == null && p.PostingStatus == PostingStatus.PUBLISHED, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng đang công bố.");

        const string promptVersion = "cv-coach-v1";
        var cacheKey = RedisKeys.AiCvCoach(cv.CvId, posting.JobPostingId, promptVersion);
        if (!request.Refresh)
        {
            var cached = await _cache.GetStringAsync(cacheKey, ct);
            if (!string.IsNullOrWhiteSpace(cached))
            {
                var dto = JsonSerializer.Deserialize<CvCoachResultDto>(cached, JsonOpts);
                if (dto is not null)
                    return dto with { FromCache = true };
            }
        }

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var signedTtl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        var cvSignedUrl = await _fileStorage.GetSignedReadUrlAsync(cv.StoragePath, signedTtl, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        InternalCvCoachResponse aiRes;
        try
        {
            aiRes = await _aiClient.PostInternalAsync<object, InternalCvCoachResponse>(
                "/internal/cv-coach",
                new
                {
                    cvSignedUrl,
                    posting = new
                    {
                        title = posting.PostingTitle,
                        description = posting.JobDescriptionText,
                        requirements = posting.RequirementText,
                        skills = posting.JobPostingSkills.Select(s => new { skillName = s.Skill.SkillName, isRequired = s.IsRequired }).ToList()
                    },
                    locale = "vi",
                    promptVersion
                },
                timeoutSec,
                ct);
        }
        catch (BusinessException ex) when (ex.ErrorCode == ErrorCodes.AiServiceFallbackActive)
        {
            var cvSkillIds = cv.CvSkills.Select(cs => cs.SkillId).ToHashSet();
            var sqlMissing = posting.JobPostingSkills
                .Where(js => js.IsRequired && !cvSkillIds.Contains(js.SkillId))
                .Select(js => new ErrorDetail("fallbackMissingSkill", js.Skill.SkillName))
                .ToList();
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, ex.Message, sqlMissing);
        }

        var now = DateTime.UtcNow;
        var validEvidences = (aiRes.Evidences ?? new())
            .Where(e => Br08AiAdvisoryAndPiiMaskingRule.IsValidEvidenceSpan(e.Page, e.StartOffset, e.EndOffset))
            .ToList();

        var analysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.CV_COACH,
            CvId = cv.CvId,
            ScoreValue = aiRes.Score,
            SummaryText = $"POSTING:{posting.JobPostingId}\n{aiRes.Summary}",
            ModelVersion = aiRes.ModelVersion ?? "gemini-2.0-flash",
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(analysis);
        await _db.SaveChangesAsync(ct);

        var itemOrder = 1;
        var evidenceDtos = new List<AiEvidenceItemDto>();
        for (int i = 0; i < validEvidences.Count; i++)
        {
            var ev = validEvidences[i];
            var order = itemOrder++;
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.EVIDENCE_HIGHLIGHT,
                ItemOrder = order,
                ContentText = ev.Quote,
                SourcePageNumber = ev.Page,
                SourceStartOffset = ev.StartOffset,
                SourceEndOffset = ev.EndOffset,
                CreatedAt = now
            });
            evidenceDtos.Add(new AiEvidenceItemDto(i + 1, ev.Quote, ev.Page, ev.StartOffset, ev.EndOffset));
        }

        var missingDtos = new List<AiSkillGapItemDto>();
        var missingList = aiRes.MissingSkills ?? new();
        for (int i = 0; i < missingList.Count; i++)
        {
            var skillName = missingList[i].SkillName;
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.MISSING_SKILL,
                ItemOrder = itemOrder++,
                ContentText = skillName,
                CreatedAt = now
            });
            missingDtos.Add(new AiSkillGapItemDto(skillName));
        }

        var tipDtos = new List<AiTextTipDto>();
        var tipList = aiRes.RewriteTips ?? new();
        for (int i = 0; i < tipList.Count; i++)
        {
            var tipText = tipList[i].Text;
            var tipOrder = tipList[i].ItemOrder > 0 ? tipList[i].ItemOrder : i + 1;
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.REWRITE_TIP,
                ItemOrder = itemOrder++,
                ContentText = tipText,
                CreatedAt = now
            });
            tipDtos.Add(new AiTextTipDto(tipOrder, tipText));
        }

        await _db.SaveChangesAsync(ct);

        var result = new CvCoachResultDto(
            analysis.AiAnalysisId,
            cv.CvId,
            posting.JobPostingId,
            analysis.ScoreValue,
            aiRes.Summary ?? string.Empty,
            evidenceDtos,
            missingDtos,
            tipDtos,
            analysis.ModelVersion ?? string.Empty,
            analysis.PromptVersion ?? promptVersion,
            analysis.ReviewStatus.ToString(),
            false);

        await _cache.SetStringAsync(cacheKey, JsonSerializer.Serialize(result, JsonOpts), TimeSpan.FromHours(6), ct);
        return result;
    }

    public async Task<EvidenceMatchingResultDto> MatchApplicationAsync(
        CurrentUserContext user, EvidenceMatchingRequest request, CancellationToken ct = default)
    {
        if (request.ApplicationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "applicationId không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var app = await _db.Applications.AsNoTracking()
            .Include(a => a.JobPosting).ThenInclude(p => p.JobPostingSkills).ThenInclude(js => js.Skill)
            .Include(a => a.Cv)
            .FirstOrDefaultAsync(a => a.ApplicationId == request.ApplicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn thuộc đơn vị khác.");

        const string promptVersion = "matching-v1";
        var cacheKey = RedisKeys.AiMatch(app.ApplicationId, promptVersion);
        if (!request.Refresh)
        {
            var cached = await _cache.GetStringAsync(cacheKey, ct);
            if (!string.IsNullOrWhiteSpace(cached))
            {
                var dto = JsonSerializer.Deserialize<EvidenceMatchingResultDto>(cached, JsonOpts);
                if (dto is not null)
                    return dto with { FromCache = true };
            }
        }

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var signedTtl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        var cvSignedUrl = await _fileStorage.GetSignedReadUrlAsync(app.Cv.StoragePath, signedTtl, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        var aiRes = await _aiClient.PostInternalAsync<object, InternalCvCoachResponse>(
            "/internal/matching",
            new
            {
                cvSignedUrl,
                posting = new
                {
                    title = app.JobPosting.PostingTitle,
                    description = app.JobPosting.JobDescriptionText,
                    requirements = app.JobPosting.RequirementText,
                    skills = app.JobPosting.JobPostingSkills.Select(s => new { skillName = s.Skill.SkillName, isRequired = s.IsRequired }).ToList()
                },
                locale = "vi",
                promptVersion
            },
            timeoutSec,
            ct);

        var now = DateTime.UtcNow;
        var validEvidences = (aiRes.Evidences ?? new())
            .Where(e => Br08AiAdvisoryAndPiiMaskingRule.IsValidEvidenceSpan(e.Page, e.StartOffset, e.EndOffset))
            .ToList();

        var analysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.EVIDENCE_MATCH,
            ApplicationId = app.ApplicationId,
            ScoreValue = aiRes.Score,
            SummaryText = aiRes.Summary ?? string.Empty,
            ModelVersion = aiRes.ModelVersion ?? "gemini-2.0-flash",
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(analysis);
        await _db.SaveChangesAsync(ct);

        var itemOrder = 1;
        var evidenceDtos = new List<AiEvidenceItemDto>();
        for (int i = 0; i < validEvidences.Count; i++)
        {
            var ev = validEvidences[i];
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.EVIDENCE_HIGHLIGHT,
                ItemOrder = itemOrder++,
                ContentText = ev.Quote,
                SourcePageNumber = ev.Page,
                SourceStartOffset = ev.StartOffset,
                SourceEndOffset = ev.EndOffset,
                CreatedAt = now
            });
            evidenceDtos.Add(new AiEvidenceItemDto(i + 1, ev.Quote, ev.Page, ev.StartOffset, ev.EndOffset));
        }

        var missingDtos = new List<AiSkillGapItemDto>();
        var missingList = aiRes.MissingSkills ?? new();
        for (int i = 0; i < missingList.Count; i++)
        {
            var skillName = missingList[i].SkillName;
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.MISSING_SKILL,
                ItemOrder = itemOrder++,
                ContentText = skillName,
                CreatedAt = now
            });
            missingDtos.Add(new AiSkillGapItemDto(skillName));
        }

        await _db.SaveChangesAsync(ct);

        var result = new EvidenceMatchingResultDto(
            analysis.AiAnalysisId,
            app.ApplicationId,
            analysis.ScoreValue,
            analysis.SummaryText ?? string.Empty,
            evidenceDtos,
            missingDtos,
            analysis.ModelVersion ?? string.Empty,
            analysis.PromptVersion ?? promptVersion,
            analysis.ReviewStatus.ToString(),
            false);

        await _cache.SetStringAsync(cacheKey, JsonSerializer.Serialize(result, JsonOpts), TimeSpan.FromHours(6), ct);
        return result;
    }

    public async Task<NlRescheduleResultDto> SuggestRescheduleSlotsAsync(
        CurrentUserContext user, NlRescheduleRequest request, CancellationToken ct = default)
    {
        if (request.InterviewId <= 0 || string.IsNullOrWhiteSpace(request.AvailabilityText) || request.AvailabilityText.Length > 500)
            throw new BusinessException(400, ErrorCodes.Validation, "interviewId và availabilityText (1..500 ký tự) là bắt buộc.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var iv = await _db.Interviews.AsNoTracking()
            .Include(i => i.Application).ThenInclude(a => a.TermEnrollment)
            .Include(i => i.InterviewOrganizationMembers)
            .FirstOrDefaultAsync(i => i.InterviewId == request.InterviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.TermEnrollment.StudentProfileId, profileId, "Ca phỏng vấn không thuộc sinh viên này.");

        var minHours = await _config.GetSystemIntAsync("RESCHEDULE_MIN_HOURS_BEFORE", 12, ct);
        var maxPerApp = await _config.GetSystemIntAsync("MAX_RESCHEDULE_PER_APPLICATION", 2, ct);
        var now = DateTime.UtcNow;

        if (iv.InterviewStatus is not (InterviewStatus.PROPOSED or InterviewStatus.CONFIRMED)
            || (iv.StartsAt - now).TotalHours < minHours)
        {
            throw new BusinessException(422, ErrorCodes.IntReschedulePolicyViolation, "Quá cận giờ hoặc trạng thái ca không cho phép đổi ca.");
        }

        var rescheduleCount = await _db.Interviews.CountAsync(
            i => i.ApplicationId == iv.ApplicationId
                 && (i.InterviewStatus == InterviewStatus.RESCHEDULE_REQUESTED || i.RescheduleReason != null), ct);
        if (rescheduleCount >= maxPerApp)
            throw new BusinessException(422, ErrorCodes.IntReschedulePolicyViolation, $"Đã vượt quá số lần đổi ca tối đa ({maxPerApp}).");

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var duration = iv.EndsAt - iv.StartsAt;
        var memberIds = iv.InterviewOrganizationMembers.Select(m => m.OrganizationMemberId).ToList();
        var candidateSlots = await BuildCandidateSlotsAsync(profileId, memberIds, iv.Application.TermEnrollment.OjtTermId, duration, ct);

        var topK = await _config.GetSystemIntAsync("NL_RESCHEDULE_TOP_K", 3, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
        const string promptVersion = "nl-reschedule-v1";

        InternalNlRescheduleResponse aiRes;
        try
        {
            aiRes = await _aiClient.PostInternalAsync<object, InternalNlRescheduleResponse>(
                "/internal/nl-reschedule",
                new
                {
                    availabilityText = request.AvailabilityText.Trim(),
                    candidateSlots = candidateSlots.Select(s => new { startsAt = s.StartsAt, endsAt = s.EndsAt }).ToList(),
                    timezone = "Asia/Ho_Chi_Minh",
                    promptVersion
                },
                timeoutSec,
                ct);
        }
        catch (BusinessException ex) when (ex.ErrorCode == ErrorCodes.AiServiceFallbackActive)
        {
            var fallbackSlots = candidateSlots.Take(topK)
                .Select(s => new ErrorDetail("fallbackSlot", $"{s.StartsAt:O}/{s.EndsAt:O}"))
                .ToList();
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, ex.Message, fallbackSlots);
        }

        // Lọc lại các slot AI đề xuất theo conflict 2 chiều & giữ tối đa topK (BR-AI-NLR-001)
        var verified = (aiRes.Suggestions ?? new())
            .Where(s => candidateSlots.Any(c => c.StartsAt == s.StartsAt && c.EndsAt == s.EndsAt))
            .Take(topK)
            .ToList();

        var analysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.RESCHEDULE_SUGGEST,
            ApplicationId = iv.ApplicationId,
            SummaryText = $"Gợi ý đổi ca cho Interview #{iv.InterviewId}",
            ModelVersion = aiRes.ModelVersion ?? "gemini-2.0-flash",
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(analysis);
        await _db.SaveChangesAsync(ct);

        var suggestions = new List<RescheduleSuggestionSlotDto>();
        for (int i = 0; i < verified.Count; i++)
        {
            var s = verified[i];
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.SUGGESTED_SLOT,
                ItemOrder = i + 1,
                ContentText = $"{s.StartsAt:O}/{s.EndsAt:O} | {s.Reason}",
                CreatedAt = now
            });
            suggestions.Add(new RescheduleSuggestionSlotDto(i + 1, s.StartsAt, s.EndsAt, s.Reason ?? string.Empty));
        }

        await _db.SaveChangesAsync(ct);

        return new NlRescheduleResultDto(
            analysis.AiAnalysisId,
            iv.InterviewId,
            suggestions,
            topK,
            analysis.ModelVersion ?? string.Empty,
            analysis.PromptVersion ?? promptVersion,
            analysis.ReviewStatus.ToString());
    }

    public async Task<ChatSessionDto> CreateChatSessionAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var currentTermCode = await _db.OjtTerms.AsNoTracking()
            .Where(t => t.IsCurrent)
            .Select(t => t.TermCode)
            .FirstOrDefaultAsync(ct);

        var session = new ChatSession
        {
            StudentProfileId = profile.StudentProfileId,
            ContextTermCode = currentTermCode,
            IsClosed = false,
            CreatedAt = DateTime.UtcNow
        };
        _db.ChatSessions.Add(session);
        await _db.SaveChangesAsync(ct);

        return new ChatSessionDto(session.ChatSessionId, session.ContextTermCode, session.IsClosed, session.CreatedAt);
    }

    public async Task<AskChatbotResultDto> AskChatbotAsync(
        CurrentUserContext user, int sessionId, AskChatbotRequest request, CancellationToken ct = default)
    {
        if (sessionId <= 0 || string.IsNullOrWhiteSpace(request.Message) || request.Message.Length > 1000)
            throw new BusinessException(400, ErrorCodes.Validation, "sessionId hoặc nội dung câu hỏi không hợp lệ.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var session = await _db.ChatSessions.FirstOrDefaultAsync(s => s.ChatSessionId == sessionId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy phiên chat.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(session.StudentProfileId, profileId, "Phiên chat thuộc sinh viên khác.");
        if (session.IsClosed)
            throw new BusinessException(409, ErrorCodes.Conflict, "Phiên chat đã đóng.");

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var now = DateTime.UtcNow;
        var questionMsg = new ChatMessage
        {
            ChatSessionId = session.ChatSessionId,
            SenderRole = ChatSenderRole.STUDENT,
            MessageText = request.Message.Trim(),
            IsEscalated = false,
            SentAt = now
        };
        _db.ChatMessages.Add(questionMsg);
        await _db.SaveChangesAsync(ct);

        var minSimilarity = await _config.GetSystemDecimalAsync("RAG_MIN_SIMILARITY_SCORE", 0.65m, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        var history = await _db.ChatMessages.AsNoTracking()
            .Where(m => m.ChatSessionId == session.ChatSessionId && m.ChatMessageId != questionMsg.ChatMessageId)
            .OrderByDescending(m => m.SentAt)
            .Take(6)
            .OrderBy(m => m.SentAt)
            .Select(m => new { role = m.SenderRole.ToString(), text = m.MessageText })
            .ToListAsync(ct);

        var structuredFacts = new Dictionary<string, object?>();
        if (!string.IsNullOrWhiteSpace(session.ContextTermCode))
        {
            var termEntity = await _db.OjtTerms.AsNoTracking()
                .FirstOrDefaultAsync(t => t.TermCode == session.ContextTermCode, ct);
            if (termEntity is not null)
            {
                var settings = await _db.TermSettings.AsNoTracking()
                    .Where(s => s.OjtTermId == termEntity.OjtTermId)
                    .Select(s => new { s.SettingCode, s.SettingValue })
                    .ToListAsync(ct);
                foreach (var s in settings)
                    structuredFacts[s.SettingCode] = s.SettingValue;

                var milestones = await _db.TermMilestones.AsNoTracking()
                    .Where(m => m.OjtTermId == termEntity.OjtTermId)
                    .Select(m => new { m.MilestoneType, m.StartsAt, m.EndsAt })
                    .ToListAsync(ct);
                if (milestones.Count > 0)
                {
                    structuredFacts["milestones"] = milestones
                        .Select(m => new { type = m.MilestoneType.ToString(), startsAt = m.StartsAt, endsAt = m.EndsAt })
                        .ToList();
                }
            }
        }

        var aiRes = await _aiClient.PostInternalAsync<object, InternalChatResponse>(
            "/internal/chat",
            new
            {
                question = questionMsg.MessageText,
                history,
                contextTermCode = session.ContextTermCode,
                structuredFacts,
                minSimilarity,
                promptVersion = "rag-chat-v1"
            },
            timeoutSec,
            ct);

        var rawCites = aiRes.Citations ?? new();
        var citedDocIds = rawCites.Select(c => c.KnowledgeDocumentId).Distinct().ToList();
        var validDocs = await _db.KnowledgeDocuments.AsNoTracking()
            .Where(d => citedDocIds.Contains(d.KnowledgeDocumentId)
                        && d.IsActive
                        && d.DeletedAt == null
                        && d.EffectiveFromAt <= now
                        && (d.EffectiveToAt == null || d.EffectiveToAt > now))
            .ToDictionaryAsync(d => d.KnowledgeDocumentId, ct);

        var verifiedCitations = rawCites
            .Where(c => validDocs.ContainsKey(c.KnowledgeDocumentId) && c.RelevanceScore >= minSimilarity)
            .ToList();

        var shouldEscalate = aiRes.IsRisky || aiRes.HasConflict || verifiedCitations.Count == 0;

        var botMsg = new ChatMessage
        {
            ChatSessionId = session.ChatSessionId,
            SenderRole = ChatSenderRole.BOT,
            MessageText = !string.IsNullOrWhiteSpace(aiRes.Answer)
                ? aiRes.Answer
                : "Câu hỏi của bạn cần Phòng QHDN xác nhận trực tiếp hoặc chưa tìm thấy tài liệu quy chế đủ độ tin cậy. Hệ thống đã chuyển câu hỏi tới Phòng QHDN.",
            IsEscalated = false,
            SentAt = DateTime.UtcNow
        };
        _db.ChatMessages.Add(botMsg);
        await _db.SaveChangesAsync(ct);

        var citationDtos = new List<ChatCitationDto>();
        for (int i = 0; i < verifiedCitations.Count; i++)
        {
            var c = verifiedCitations[i];
            var doc = validDocs[c.KnowledgeDocumentId];
            _db.ChatMessageKnowledgeDocuments.Add(new ChatMessageKnowledgeDocument
            {
                ChatMessageId = botMsg.ChatMessageId,
                KnowledgeDocumentId = doc.KnowledgeDocumentId,
                CitationOrder = i + 1,
                RelevanceScore = c.RelevanceScore,
                CreatedAt = DateTime.UtcNow
            });
            citationDtos.Add(new ChatCitationDto(i + 1, doc.KnowledgeDocumentId, doc.DocumentTitle, doc.SourceName, c.RelevanceScore));
        }

        if (shouldEscalate)
        {
            questionMsg.IsEscalated = true;
            questionMsg.HandlingStatus = ChatHandlingStatus.PENDING;
            questionMsg.EscalatedAt = DateTime.UtcNow;
        }

        session.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        return new AskChatbotResultDto(
            questionMsg.ChatMessageId,
            botMsg.ChatMessageId,
            botMsg.MessageText,
            citationDtos,
            questionMsg.IsEscalated,
            questionMsg.HandlingStatus?.ToString(),
            false);
    }

    public async Task<AskChatbotResultDto> EscalateDirectToQhdnAsync(
        CurrentUserContext user, int sessionId, AskChatbotRequest request, CancellationToken ct = default)
    {
        if (sessionId <= 0 || request is null || string.IsNullOrWhiteSpace(request.Message))
            throw new BusinessException(400, ErrorCodes.Validation, "Câu hỏi gửi Phòng QHDN không được để trống.");

        var trimmed = request.Message.Trim();
        if (trimmed.Length > 1000)
            throw new BusinessException(400, ErrorCodes.Validation, "Câu hỏi không được vượt quá 1000 ký tự.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var termCode = await _db.ChatSessions.AsNoTracking()
            .Where(s => s.ChatSessionId == sessionId && s.StudentProfileId == profileId)
            .Select(s => s.ContextTermCode)
            .FirstOrDefaultAsync(ct)
            ?? await _db.OjtTerms.AsNoTracking().Where(t => t.IsCurrent).Select(t => t.TermCode).FirstOrDefaultAsync(ct);

        var now = DateTime.UtcNow;
        // Tạo phiên riêng cho câu hỏi gửi trực tiếp P. QHDN để không xen vào luồng chat AI hiện tại
        var directSession = new ChatSession
        {
            StudentProfileId = profileId,
            ContextTermCode = termCode,
            IsClosed = false,
            CreatedAt = now,
            UpdatedAt = now
        };
        _db.ChatSessions.Add(directSession);
        await _db.SaveChangesAsync(ct);

        var questionMsg = new ChatMessage
        {
            ChatSessionId = directSession.ChatSessionId,
            SenderRole = ChatSenderRole.STUDENT,
            MessageText = trimmed,
            IsEscalated = true,
            HandlingStatus = ChatHandlingStatus.PENDING,
            EscalatedAt = now,
            SentAt = now
        };
        _db.ChatMessages.Add(questionMsg);
        await _db.SaveChangesAsync(ct);

        var adminIds = await _db.Accounts.AsNoTracking()
            .Where(a => a.AccountRole == AccountRole.ADMIN && a.AccountStatus == AccountStatus.ACTIVE && a.DeletedAt == null)
            .Select(a => a.AccountId)
            .ToListAsync(ct);
        foreach (var adminId in adminIds)
        {
            _db.Notifications.Add(new Notification
            {
                AccountId = adminId,
                NotificationChannel = NotificationChannel.IN_APP,
                NotificationType = "CHAT_ESCALATED",
                TitleText = "Sinh viên gửi câu hỏi trực tiếp tới P. QHDN",
                BodyText = trimmed.Length <= 200 ? trimmed : trimmed[..200],
                RelatedEntityType = "CHAT_MESSAGE",
                RelatedEntityId = questionMsg.ChatMessageId,
                DeduplicationKey = $"CHAT_ESCALATED:{questionMsg.ChatMessageId}:{adminId}",
                ScheduledAt = now,
                SentAt = now,
                DeliveryStatus = NotificationDeliveryStatus.SENT,
                RetryCount = 0,
                CreatedAt = now,
                UpdatedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);

        return new AskChatbotResultDto(
            questionMsg.ChatMessageId,
            questionMsg.ChatMessageId,
            trimmed,
            new List<ChatCitationDto>(),
            true,
            ChatHandlingStatus.PENDING.ToString(),
            false);
    }

    public async Task<PagedResult<ChatHistoryItemDto>> GetChatHistoryAsync(
        CurrentUserContext user, int sessionId, int page, int pageSize, CancellationToken ct = default)
    {
        if (sessionId <= 0 || page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số truy vấn lịch sử chat không hợp lệ.");

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var session = await _db.ChatSessions.AsNoTracking().FirstOrDefaultAsync(s => s.ChatSessionId == sessionId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy phiên chat.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(session.StudentProfileId, profileId, "Phiên chat thuộc sinh viên khác.");

        var query = _db.ChatMessages.AsNoTracking().Where(m => m.ChatSessionId == sessionId);
        var total = await query.CountAsync(ct);
        var items = await query
            .OrderBy(m => m.SentAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(m => new ChatHistoryItemDto(
                m.ChatMessageId,
                m.SenderRole.ToString(),
                m.MessageText,
                m.SentAt,
                m.Citations
                    .OrderBy(c => c.CitationOrder)
                    .Select(c => new ChatCitationDto(
                        c.CitationOrder,
                        c.KnowledgeDocumentId,
                        c.KnowledgeDocument.DocumentTitle,
                        c.KnowledgeDocument.SourceName,
                        c.RelevanceScore ?? 0m))
                    .ToList(),
                m.FeedbackRating != null ? m.FeedbackRating.ToString() : null,
                m.IsEscalated,
                m.HandlingStatus != null ? m.HandlingStatus.ToString() : null))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<ChatHistoryItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<RateChatbotResultDto> RateChatbotAnswerAsync(
        CurrentUserContext user, long messageId, RateChatbotAnswerRequest request, CancellationToken ct = default)
    {
        if (messageId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "messageId không hợp lệ.");

        ChatFeedbackRating? parsedRating = null;
        if (!string.IsNullOrWhiteSpace(request.Rating))
        {
            if (!Enum.TryParse<ChatFeedbackRating>(request.Rating, true, out var r))
                throw new BusinessException(400, ErrorCodes.Validation, "rating chỉ nhận HELPFUL, NOT_CORRECT hoặc null.");
            parsedRating = r;
        }

        var profileId = await _db.StudentProfiles.AsNoTracking()
            .Where(s => s.AccountId == user.AccountId && s.DeletedAt == null)
            .Select(s => (int?)s.StudentProfileId)
            .FirstOrDefaultAsync(ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var msg = await _db.ChatMessages
            .Include(m => m.ChatSession)
            .FirstOrDefaultAsync(m => m.ChatMessageId == messageId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin nhắn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(msg.ChatSession.StudentProfileId, profileId, "Tin nhắn thuộc sinh viên khác.");
        if (msg.SenderRole == ChatSenderRole.STUDENT)
            throw new BusinessException(400, ErrorCodes.Validation, "Chỉ đánh giá câu trả lời của BOT hoặc ADMIN.");

        msg.FeedbackRating = parsedRating;
        await _db.SaveChangesAsync(ct);

        return new RateChatbotResultDto(msg.ChatMessageId, msg.FeedbackRating?.ToString());
    }

    public async Task<InterviewQuestionsResultDto> GenerateInterviewQuestionsAsync(
        CurrentUserContext user, InterviewQuestionsRequest request, CancellationToken ct = default)
    {
        if (request.ApplicationId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "applicationId không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var app = await _db.Applications.AsNoTracking()
            .Include(a => a.JobPosting).ThenInclude(p => p.JobPostingSkills).ThenInclude(js => js.Skill)
            .Include(a => a.Cv)
            .FirstOrDefaultAsync(a => a.ApplicationId == request.ApplicationId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy đơn ứng tuyển.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(app.JobPosting.OrganizationId, orgId, "Đơn thuộc đơn vị khác.");

        const string promptVersion = "interview-questions-v1";
        var cacheKey = RedisKeys.AiInterviewQuestions(app.ApplicationId, promptVersion);
        if (!request.Refresh)
        {
            var cached = await _cache.GetStringAsync(cacheKey, ct);
            if (!string.IsNullOrWhiteSpace(cached))
            {
                var dto = JsonSerializer.Deserialize<InterviewQuestionsResultDto>(cached, JsonOpts);
                if (dto is not null)
                    return dto with { FromCache = true };
            }
        }

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var signedTtl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        var cvSignedUrl = await _fileStorage.GetSignedReadUrlAsync(app.Cv.StoragePath, signedTtl, ct);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        var aiRes = await _aiClient.PostInternalAsync<object, InternalInterviewQuestionsResponse>(
            "/internal/interview-questions",
            new
            {
                cvSignedUrl,
                posting = new
                {
                    title = app.JobPosting.PostingTitle,
                    description = app.JobPosting.JobDescriptionText,
                    requirements = app.JobPosting.RequirementText,
                    skills = app.JobPosting.JobPostingSkills.Select(s => s.Skill.SkillName).ToList()
                },
                locale = "vi",
                promptVersion
            },
            timeoutSec,
            ct);

        var now = DateTime.UtcNow;
        var analysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.INTERVIEW_GUIDE,
            ApplicationId = app.ApplicationId,
            SummaryText = "Bộ câu hỏi phỏng vấn xoáy điểm mờ trong CV",
            ModelVersion = aiRes.ModelVersion ?? "gemini-2.0-flash",
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(analysis);
        await _db.SaveChangesAsync(ct);

        var qDtos = new List<InterviewQuestionItemDto>();
        var list = aiRes.Questions ?? new();
        for (int i = 0; i < list.Count; i++)
        {
            var q = list[i];
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.QUESTION,
                ItemOrder = i + 1,
                ContentText = q.Question,
                SourcePageNumber = q.Page,
                SourceStartOffset = q.StartOffset,
                SourceEndOffset = q.EndOffset,
                CreatedAt = now
            });
            qDtos.Add(new InterviewQuestionItemDto(i + 1, q.Question, q.Page, q.StartOffset, q.EndOffset));
        }
        await _db.SaveChangesAsync(ct);

        var result = new InterviewQuestionsResultDto(
            analysis.AiAnalysisId,
            app.ApplicationId,
            qDtos,
            analysis.ModelVersion ?? string.Empty,
            promptVersion,
            analysis.ReviewStatus.ToString(),
            false);

        await _cache.SetStringAsync(cacheKey, JsonSerializer.Serialize(result, JsonOpts), TimeSpan.FromHours(6), ct);
        return result;
    }

    public async Task<RubricEmailDraftResultDto> DraftRubricAndEmailAsync(
        CurrentUserContext user, RubricEmailDraftRequest request, CancellationToken ct = default)
    {
        if (request.InterviewId <= 0 || request.ReplyIntent is not ("NEXT_STEP" or "NOT_SELECTED" or "REQUEST_MORE_INFO"))
            throw new BusinessException(400, ErrorCodes.Validation, "interviewId hoặc replyIntent không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var iv = await _db.Interviews.AsNoTracking()
            .Include(i => i.Application).ThenInclude(a => a.JobPosting)
            .FirstOrDefaultAsync(i => i.InterviewId == request.InterviewId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ca phỏng vấn.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(iv.Application.JobPosting.OrganizationId, orgId, "Ca phỏng vấn thuộc đơn vị khác.");

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
        const string promptVersion = "rubric-email-v1";

        var aiRes = await _aiClient.PostInternalAsync<object, InternalRubricEmailResponse>(
            "/internal/rubric-email",
            new
            {
                posting = new { title = iv.Application.JobPosting.PostingTitle, requirements = iv.Application.JobPosting.RequirementText },
                round = iv.RoundNumber,
                interviewFormat = iv.InterviewFormat.ToString(),
                replyIntent = request.ReplyIntent,
                locale = request.Locale,
                promptVersion
            },
            timeoutSec,
            ct);

        var now = DateTime.UtcNow;
        var modelVer = aiRes.ModelVersion ?? "gemini-2.0-flash";

        var rubricAnalysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.INTERVIEW_GUIDE,
            ApplicationId = iv.ApplicationId,
            SummaryText = "Nháp rubric chấm điểm phỏng vấn",
            ModelVersion = modelVer,
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(rubricAnalysis);

        var emailAnalysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.FEEDBACK_EMAIL,
            ApplicationId = iv.ApplicationId,
            SummaryText = $"{aiRes.EmailSubject}\n\n{aiRes.EmailBody}",
            ModelVersion = modelVer,
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(emailAnalysis);
        await _db.SaveChangesAsync(ct);

        var criteria = new List<RubricCriterionDto>();
        var list = aiRes.RubricCriteria ?? new();
        for (int i = 0; i < list.Count; i++)
        {
            var c = list[i];
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = rubricAnalysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.RUBRIC_CRITERION,
                ItemOrder = i + 1,
                ContentText = $"{c.Name} (Max {c.MaxScore}): {c.Description}",
                CreatedAt = now
            });
            criteria.Add(new RubricCriterionDto(i + 1, c.Name, c.MaxScore));
        }
        await _db.SaveChangesAsync(ct);

        return new RubricEmailDraftResultDto(
            rubricAnalysis.AiAnalysisId,
            emailAnalysis.AiAnalysisId,
            criteria,
            aiRes.EmailSubject ?? string.Empty,
            aiRes.EmailBody ?? string.Empty,
            nameof(AiReviewStatus.DRAFT),
            modelVer,
            promptVersion);
    }

    public async Task<JdReviewResultDto> ReviewJobDescriptionAsync(
        CurrentUserContext user, JdReviewRequest request, CancellationToken ct = default)
    {
        if (request.PostingId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "postingId không hợp lệ.");

        var orgId = await RequireRecruiterOrgIdAsync(user.AccountId, ct);

        var posting = await _db.JobPostings.AsNoTracking()
            .Include(p => p.JobPostingSkills).ThenInclude(js => js.Skill)
            .FirstOrDefaultAsync(p => p.JobPostingId == request.PostingId && p.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tin tuyển dụng.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(posting.OrganizationId, orgId, "Tin thuộc đơn vị khác.");

        const string promptVersion = "jd-review-v1";
        var ticks = posting.UpdatedAt.Ticks;
        var cacheKey = RedisKeys.AiJdReview(posting.JobPostingId, ticks, promptVersion);
        if (!request.Refresh)
        {
            var cached = await _cache.GetStringAsync(cacheKey, ct);
            if (!string.IsNullOrWhiteSpace(cached))
            {
                var dto = JsonSerializer.Deserialize<JdReviewResultDto>(cached, JsonOpts);
                if (dto is not null)
                    return dto with { FromCache = true };
            }
        }

        await EnforceDailyAiQuotaAsync(user.AccountId, ct);

        // Chỉ tổng hợp số liệu aggregate (không lộ PII sinh viên)
        var eligibleStatuses = new[] { EnrollmentStatus.ELIGIBLE, EnrollmentStatus.ACTIVE };
        var poolQuery = _db.TermEnrollments.AsNoTracking()
            .Where(e => e.OjtTermId == posting.OjtTermId && eligibleStatuses.Contains(e.EnrollmentStatus));

        var totalStudents = await poolQuery.CountAsync(ct);
        var gpaQualified = posting.MinimumGpa.HasValue
            ? await poolQuery.CountAsync(e => e.StudentProfile.GpaValue >= posting.MinimumGpa.Value, ct)
            : totalStudents;

        var skillStats = new List<JdPoolSkillStatDto>();
        foreach (var js in posting.JobPostingSkills)
        {
            var cnt = await poolQuery.CountAsync(
                e => e.StudentProfile.Cvs.Any(c => c.DeletedAt == null && c.CvSkills.Any(cs => cs.SkillId == js.SkillId)), ct);
            skillStats.Add(new JdPoolSkillStatDto(js.Skill.SkillName, cnt));
        }

        var poolStats = new JdPoolStatsDto(totalStudents, gpaQualified, skillStats);
        var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);

        InternalJdReviewResponse aiRes;
        try
        {
            aiRes = await _aiClient.PostInternalAsync<object, InternalJdReviewResponse>(
                "/internal/jd-review",
                new
                {
                    posting = new { title = posting.PostingTitle, requirements = posting.RequirementText, minimumGpa = posting.MinimumGpa },
                    poolStats,
                    locale = "vi",
                    promptVersion
                },
                timeoutSec,
                ct);
        }
        catch (BusinessException ex) when (ex.ErrorCode == ErrorCodes.AiServiceFallbackActive)
        {
            var details = skillStats.Select(s => new ErrorDetail("poolStat", $"{s.SkillName}: {s.StudentCount}/{totalStudents}")).ToList();
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, ex.Message, details);
        }

        var now = DateTime.UtcNow;
        var analysis = new AiAnalysis
        {
            AnalysisType = AiAnalysisType.JD_REVIEW,
            JobPostingId = posting.JobPostingId,
            ScoreValue = aiRes.Score,
            SummaryText = aiRes.Summary ?? string.Empty,
            ModelVersion = aiRes.ModelVersion ?? "gemini-2.0-flash",
            PromptVersion = promptVersion,
            RequestedByAccountId = user.AccountId,
            ReviewStatus = AiReviewStatus.DRAFT,
            CreatedAt = now
        };
        _db.AiAnalyses.Add(analysis);
        await _db.SaveChangesAsync(ct);

        var itemOrder = 1;
        var scarceDtos = (aiRes.ScarceSkills ?? new()).Select((s, idx) =>
        {
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.MISSING_SKILL,
                ItemOrder = itemOrder++,
                ContentText = s.SkillName,
                CreatedAt = now
            });
            return new AiSkillGapItemDto(s.SkillName);
        }).ToList();

        var tipDtos = (aiRes.RewriteTips ?? new()).Select((t, idx) =>
        {
            var tipOrder = t.ItemOrder > 0 ? t.ItemOrder : idx + 1;
            _db.AiAnalysisItems.Add(new AiAnalysisItem
            {
                AiAnalysisId = analysis.AiAnalysisId,
                ItemType = AiAnalysisItemType.REWRITE_TIP,
                ItemOrder = itemOrder++,
                ContentText = t.Text,
                CreatedAt = now
            });
            return new AiTextTipDto(tipOrder, t.Text);
        }).ToList();

        await _db.SaveChangesAsync(ct);

        var result = new JdReviewResultDto(
            analysis.AiAnalysisId,
            posting.JobPostingId,
            analysis.ScoreValue,
            analysis.SummaryText ?? string.Empty,
            poolStats,
            scarceDtos,
            tipDtos,
            analysis.ModelVersion ?? string.Empty,
            promptVersion,
            analysis.ReviewStatus.ToString(),
            false);

        await _cache.SetStringAsync(cacheKey, JsonSerializer.Serialize(result, JsonOpts), TimeSpan.FromHours(6), ct);
        return result;
    }

    private async Task EnforceDailyAiQuotaAsync(int accountId, CancellationToken ct)
    {
        var limit = await _config.GetSystemIntAsync("RATE_LIMIT_AI_PER_DAY", 20, ct);
        var key = RedisKeys.RateLimitAi(accountId, DateTime.UtcNow.ToString("yyyyMMdd"));
        var count = await _cache.IncrementAsync(key, TimeSpan.FromDays(1), ct);
        if (count > limit)
            throw new BusinessException(429, ErrorCodes.RateLimitAiQuotaExceeded, $"Bạn đã sử dụng hết hạn mức {limit} lượt AI trong ngày.");
    }

    private async Task<List<(DateTime StartsAt, DateTime EndsAt)>> BuildCandidateSlotsAsync(
        int studentProfileId, List<int> memberIds, int termId, TimeSpan duration, CancellationToken ct)
    {
        var milestone = await _db.TermMilestones.AsNoTracking()
            .FirstOrDefaultAsync(m => m.OjtTermId == termId && m.MilestoneType == MilestoneType.INTERVIEW_PERIOD, ct);

        var startDay = (milestone?.StartsAt ?? DateTime.UtcNow.AddDays(1)).Date;
        var endDay = (milestone?.EndsAt ?? DateTime.UtcNow.AddDays(14)).Date;
        if (startDay < DateTime.UtcNow.Date.AddDays(1)) startDay = DateTime.UtcNow.Date.AddDays(1);

        var activeStatuses = new[] { InterviewStatus.PROPOSED, InterviewStatus.CONFIRMED };
        var busyStudent = await _db.Interviews.AsNoTracking()
            .Where(i => activeStatuses.Contains(i.InterviewStatus) && i.Application.TermEnrollment.StudentProfileId == studentProfileId)
            .Select(i => new { i.StartsAt, i.EndsAt })
            .ToListAsync(ct);

        var busyPanel = await _db.InterviewOrganizationMembers.AsNoTracking()
            .Where(im => memberIds.Contains(im.OrganizationMemberId) && activeStatuses.Contains(im.Interview.InterviewStatus))
            .Select(im => new { im.Interview.StartsAt, im.Interview.EndsAt })
            .ToListAsync(ct);

        var candidates = new List<(DateTime, DateTime)>();
        for (var d = startDay; d <= endDay && candidates.Count < 20; d = d.AddDays(1))
        {
            if (d.DayOfWeek is DayOfWeek.Saturday or DayOfWeek.Sunday) continue;
            foreach (var hour in new[] { 9, 14 })
            {
                var s = DateTime.SpecifyKind(d.AddHours(hour), DateTimeKind.Utc);
                var e = s.Add(duration <= TimeSpan.Zero ? TimeSpan.FromMinutes(45) : duration);
                var conflict = busyStudent.Any(b => Br05TwoWayInterviewConflictRule.IntervalsOverlap(s, e, b.StartsAt, b.EndsAt))
                               || busyPanel.Any(b => Br05TwoWayInterviewConflictRule.IntervalsOverlap(s, e, b.StartsAt, b.EndsAt));
                if (!conflict)
                    candidates.Add((s, e));
            }
        }
        return candidates;
    }

    private async Task<int> RequireRecruiterOrgIdAsync(int accountId, CancellationToken ct)
        => await _db.OrganizationMembers.AsNoTracking()
               .Where(m => m.AccountId == accountId && m.IsActive && m.DeletedAt == null)
               .Select(m => (int?)m.OrganizationId)
               .FirstOrDefaultAsync(ct)
           ?? throw new BusinessException(403, ErrorCodes.Forbidden, "Tài khoản không thuộc đơn vị tiếp nhận nào.");

    private sealed record InternalEvidence(string Quote, int Page, int StartOffset, int EndOffset);
    private sealed record InternalMissingSkill(string SkillName);
    private sealed record InternalRewriteTip(int ItemOrder, string Text);
    private sealed record InternalCvCoachResponse(decimal? Score, string? Summary, List<InternalEvidence>? Evidences, List<InternalMissingSkill>? MissingSkills, List<InternalRewriteTip>? RewriteTips, string? ModelVersion);
    private sealed record InternalNlSlot(DateTime StartsAt, DateTime EndsAt, string? Reason);
    private sealed record InternalNlRescheduleResponse(List<InternalNlSlot>? Suggestions, string? ModelVersion);
    private sealed record InternalCitation(int KnowledgeDocumentId, decimal RelevanceScore);
    private sealed record InternalChatResponse(string? Answer, List<InternalCitation>? Citations, bool IsRisky, bool HasConflict);
    private sealed record InternalQuestion(string Question, int? Page, int? StartOffset, int? EndOffset);
    private sealed record InternalInterviewQuestionsResponse(List<InternalQuestion>? Questions, string? ModelVersion);
    private sealed record InternalRubricItem(string Name, string Description, int MaxScore);
    private sealed record InternalRubricEmailResponse(List<InternalRubricItem>? RubricCriteria, string? EmailSubject, string? EmailBody, string? ModelVersion);
    private sealed record InternalJdReviewResponse(decimal? Score, string? Summary, List<InternalMissingSkill>? ScarceSkills, List<InternalRewriteTip>? RewriteTips, string? ModelVersion);
    private sealed record InternalKnowledgeDetailResponse(int KnowledgeDocumentId, string? DocumentTitle, string? SourceName, string? ContentText, int ChunkCount);

    public async Task<object> GetKnowledgeDocumentAsync(int documentId, CancellationToken ct = default)
    {
        var doc = await _db.KnowledgeDocuments.AsNoTracking()
            .FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null && d.IsActive, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu.");

        var (fullPath, _, fileName, viewType) = ResolveSourceFile(doc);
        List<List<string>>? tableRows = null;
        var contentText = string.Empty;

        if (viewType == "excel" && fullPath is not null)
        {
            tableRows = ParseXlsxTable(fullPath);
        }
        else if (viewType == "text")
        {
            try
            {
                var timeout = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
                var detail = await _aiClient.PostInternalAsync<object, InternalKnowledgeDetailResponse>(
                    "/internal/knowledge/detail",
                    new { knowledgeDocumentId = documentId },
                    timeout,
                    ct);
                contentText = detail?.ContentText ?? string.Empty;
            }
            catch (BusinessException ex) when (ex.ErrorCode == ErrorCodes.AiServiceFallbackActive)
            {
                contentText = string.Empty;
            }
        }

        return new
        {
            documentId = doc.KnowledgeDocumentId,
            documentTitle = doc.DocumentTitle,
            sourceName = doc.SourceName,
            documentType = doc.DocumentType.ToString(),
            applicableTermCode = doc.ApplicableTermCode,
            viewType,
            fileName,
            hasFile = fullPath is not null,
            tableRows,
            contentText
        };
    }

    public async Task<(string FullPath, string ContentType, string FileName)> GetKnowledgeDocumentFileAsync(int documentId, CancellationToken ct = default)
    {
        var doc = await _db.KnowledgeDocuments.AsNoTracking()
            .FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null && d.IsActive, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu.");

        var (fullPath, contentType, fileName, _) = ResolveSourceFile(doc);
        if (fullPath is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tệp gốc của tài liệu.");
        return (fullPath, contentType, fileName);
    }

    public async Task<(byte[]? Bytes, string FullPath, string ContentType, string FileName, string? HighlightPage, string? HighlightCount)> GetKnowledgeDocumentHighlightedFileAsync(int documentId, string? queryText, CancellationToken ct = default)
    {
        var doc = await _db.KnowledgeDocuments.AsNoTracking()
            .FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null && d.IsActive, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu.");
        var (fullPath, contentType, fileName, _) = ResolveSourceFile(doc, queryText);
        if (fullPath is null)
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tệp gốc của tài liệu.");
        if (string.IsNullOrWhiteSpace(queryText) || !string.Equals(contentType, "application/pdf", StringComparison.OrdinalIgnoreCase))
            return (null, fullPath, contentType, fileName, null, null);

        try
        {
            var timeout = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
            var (bytes, page, cnt) = await _aiClient.PostInternalPdfAsync(
                "/internal/knowledge/highlight-pdf",
                new { filePath = fullPath, queryText },
                timeout,
                ct);
            return (bytes, fullPath, contentType, fileName, page, cnt);
        }
        catch (BusinessException ex) when (ex.ErrorCode == ErrorCodes.AiServiceFallbackActive)
        {
            return (null, fullPath, contentType, fileName, null, null);
        }
    }

    private static string? FindDriveRoot()
    {
        var dir = new DirectoryInfo(Directory.GetCurrentDirectory());
        for (var i = 0; i < 8 && dir is not null; i++, dir = dir.Parent)
        {
            var candidate = Path.Combine(dir.FullName, "plan", "0. Current Bussiness", "2. Drive");
            if (Directory.Exists(candidate)) return candidate;
        }
        return null;
    }

    private (string? FullPath, string ContentType, string FileName, string ViewType) ResolveSourceFile(KnowledgeDocument doc, string? queryText = null)
    {
        var drive = FindDriveRoot();
        var vp = doc.VectorPointId ?? "";
        var sp = doc.StoragePath ?? "";

        string? path = null;
        if (drive is not null)
        {
            var gmailDir = Path.Combine(Path.GetDirectoryName(drive)!, "1. Gmail");
            static string? FindGmailPdf(string dir, params string[] needles)
            {
                if (!Directory.Exists(dir)) return null;
                foreach (var f in Directory.GetFiles(dir, "*.pdf"))
                {
                    var name = Path.GetFileName(f).Normalize(System.Text.NormalizationForm.FormC);
                    if (needles.All(n => name.Contains(n, StringComparison.OrdinalIgnoreCase))) return f;
                }
                return null;
            }

            if (sp.StartsWith("drive/dn_ojt/", StringComparison.OrdinalIgnoreCase))
            {
                var name = sp["drive/dn_ojt/".Length..];
                var dnOjtDir = Path.Combine(drive, "OJT UPDATE", "DN TIẾP NHẬN OJT ( DS NÀY CÒN CẬP NHẬT LIÊN TỤC )");
                var candidate = Path.Combine(dnOjtDir, name);
                if (File.Exists(candidate))
                {
                    path = candidate;
                }
                else if (Directory.Exists(dnOjtDir))
                {
                    var numMatch = System.Text.RegularExpressions.Regex.Match(name, @"^(\d+)[._\s]");
                    if (numMatch.Success)
                    {
                        var prefix = numMatch.Groups[1].Value;
                        path = Directory.GetFiles(dnOjtDir, "*.pdf")
                            .FirstOrDefault(f =>
                            {
                                var fn = Path.GetFileName(f);
                                var fm = System.Text.RegularExpressions.Regex.Match(fn, @"^(\d+)[._\s]");
                                return fm.Success && fm.Groups[1].Value == prefix;
                            });
                    }
                }
            }
            else if (vp == "vec-kdoc-reg-01")
                path = Path.Combine(drive, "OJT UPDATE", "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT", "TÀI LIỆU HƯỚNG DẪN SV OJT.pdf");
            else if (vp.StartsWith("vec-kdoc-faq-", StringComparison.OrdinalIgnoreCase) || sp.EndsWith("faq_ojt.xlsx", StringComparison.OrdinalIgnoreCase))
                path = Path.Combine(drive, "OJT UPDATE", "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT", "FAQ_OJT.xlsx");
            else if (vp == "vec-kdoc-reg-03")
            {
                var pdfPath = Path.Combine(drive, "OJT UPDATE", "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT", "ĐÁNH GIÁ CUỐI KỲ SV OJT.pdf");
                path = File.Exists(pdfPath)
                    ? pdfPath
                    : Path.Combine(drive, "OJT UPDATE", "TÀI LIỆU VÀ FORM ĐÁNH GIÁ OJT", "ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx");
            }
            else if (vp == "vec-kdoc-ann-01")
                path = Path.Combine(drive, "OJT UPDATE", "Timeline OJT.jpg");
            else if (vp == "vec-kdoc-ann-02")
                path = FindGmailPdf(gmailDir, "ORIENTATION");
            else if (vp == "vec-kdoc-ann-03")
                path = FindGmailPdf(gmailDir, "SPRING 2027", "ĐĂNG KÝ DOANH NGHIỆP") ?? FindGmailPdf(gmailDir, "ĐĂNG KÝ DOANH NGHIỆP");
            else if (vp == "vec-kdoc-ann-gmail-all" || sp.Contains("EXTRACTED_GMAIL", StringComparison.OrdinalIgnoreCase))
            {
                var q = (queryText ?? "").Normalize(System.Text.NormalizationForm.FormC);
                if (q.Contains("orientation", StringComparison.OrdinalIgnoreCase) || q.Contains("định hướng", StringComparison.OrdinalIgnoreCase))
                    path = FindGmailPdf(gmailDir, "ORIENTATION");
                else if (q.Contains("philippines", StringComparison.OrdinalIgnoreCase))
                    path = FindGmailPdf(gmailDir, "Philippines");
                else if (q.Contains("pass môn", StringComparison.OrdinalIgnoreCase) || q.Contains("dự kiến đủ điều kiện", StringComparison.OrdinalIgnoreCase))
                    path = FindGmailPdf(gmailDir, "dự kiến đủ điều kiện");
                else if (q.Contains("90%", StringComparison.OrdinalIgnoreCase) || q.Contains("JPD133", StringComparison.OrdinalIgnoreCase) || q.Contains("điều kiện", StringComparison.OrdinalIgnoreCase))
                    path = FindGmailPdf(gmailDir, "Điều kiện chuyển giai đoạn");
                else if (q.Contains("đối tác chiến lược", StringComparison.OrdinalIgnoreCase) || q.Contains("04 đơn vị", StringComparison.OrdinalIgnoreCase))
                    path = FindGmailPdf(gmailDir, "04 ĐƠN VỊ");
                path ??= FindGmailPdf(gmailDir, "[OJT SPRING 2027] ĐĂNG KÝ DOANH NGHIỆP") ?? FindGmailPdf(gmailDir, "ĐĂNG KÝ DOANH NGHIỆP");
            }
            else if (vp == "vec-kdoc-reg-02")
            {
                var pdfPath = Path.Combine(drive, "OJT UPDATE", "FORM ĐƠN ĐỀ XUẤT DOANH NGHIỆP", "BIÊN BẢN THỎA THUẬN OJT- MOU.pdf");
                path = File.Exists(pdfPath)
                    ? pdfPath
                    : Path.Combine(drive, "OJT UPDATE", "FORM ĐƠN ĐỀ XUẤT DOANH NGHIỆP", "BIÊN BẢN THỎA THUẬN OJT- MOU.docx");
            }
        }

        if (path is null && !string.IsNullOrWhiteSpace(sp) && _fileStorage is LocalFileStorage lfs)
        {
            var signed = lfs.GetSignedReadUrlAsync(sp, 60).GetAwaiter().GetResult();
            var q = Uri.UnescapeDataString(signed.Split("path=")[1].Split('&')[0]);
            var exp = long.Parse(signed.Split("exp=")[1].Split('&')[0]);
            var sig = signed.Split("sig=")[1];
            var resolved = lfs.ResolveSigned(q, exp, sig);
            if (resolved is not null && File.Exists(resolved)) path = resolved;
        }

        if (path is null || !File.Exists(path))
            return (null, "text/plain", "", "text");

        var ext = Path.GetExtension(path).ToLowerInvariant();
        var fileName = Path.GetFileName(path);
        return ext switch
        {
            ".pdf" => (path, "application/pdf", fileName, "pdf"),
            ".xlsx" => (path, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", fileName, "excel"),
            ".jpg" or ".jpeg" => (path, "image/jpeg", fileName, "image"),
            ".png" => (path, "image/png", fileName, "image"),
            ".docx" => (path, "application/vnd.openxmlformats-officedocument.wordprocessingml.document", fileName, "text"),
            _ => (path, "application/octet-stream", fileName, "text")
        };
    }

    private static List<List<string>> ParseXlsxTable(string xlsxPath)
    {
        using var zip = ZipFile.OpenRead(xlsxPath);
        var shared = new List<string>();
        var sharedEntry = zip.GetEntry("xl/sharedStrings.xml");
        if (sharedEntry is not null)
        {
            using var ss = sharedEntry.Open();
            var sdoc = XDocument.Load(ss);
            foreach (var si in sdoc.Root?.Elements().Where(e => e.Name.LocalName == "si") ?? Enumerable.Empty<XElement>())
                shared.Add(string.Concat(si.Descendants().Where(t => t.Name.LocalName == "t").Select(t => t.Value)));
        }

        var sheetEntry = zip.GetEntry("xl/worksheets/sheet1.xml");
        if (sheetEntry is null) return new();
        using var ws = sheetEntry.Open();
        var wdoc = XDocument.Load(ws);

        var rows = new List<List<string>>();
        foreach (var rowEl in wdoc.Descendants().Where(e => e.Name.LocalName == "row"))
        {
            var cells = new SortedDictionary<int, string>();
            foreach (var c in rowEl.Elements().Where(e => e.Name.LocalName == "c"))
            {
                var rRef = c.Attribute("r")?.Value ?? "";
                var colIdx = 0;
                foreach (var ch in rRef.TakeWhile(char.IsLetter))
                    colIdx = colIdx * 26 + (char.ToUpperInvariant(ch) - 'A' + 1);
                if (colIdx <= 0) continue;

                var cType = c.Attribute("t")?.Value ?? "";
                string val = "";
                if (cType == "s")
                {
                    var v = c.Elements().FirstOrDefault(e => e.Name.LocalName == "v")?.Value;
                    if (int.TryParse(v, out var idx) && idx >= 0 && idx < shared.Count) val = shared[idx];
                }
                else if (cType == "inlineStr")
                {
                    val = string.Concat(c.Descendants().Where(t => t.Name.LocalName == "t").Select(t => t.Value));
                }
                else
                {
                    val = c.Elements().FirstOrDefault(e => e.Name.LocalName == "v")?.Value ?? "";
                }
                if (!string.IsNullOrWhiteSpace(val)) cells[colIdx] = val.Trim();
            }
            if (cells.Count == 0) continue;
            var maxCol = Math.Min(cells.Keys.Max(), 10);
            var rowList = new List<string>(maxCol);
            for (var i = 1; i <= maxCol; i++)
                rowList.Add(cells.TryGetValue(i, out var v) ? v : "");
            if (rowList.Any(x => !string.IsNullOrWhiteSpace(x)))
                rows.Add(rowList);
        }
        return rows;
    }
}
