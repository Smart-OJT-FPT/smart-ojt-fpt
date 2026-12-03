using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class KnowledgeService : IKnowledgeService
{
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;
    private readonly IAiClient _aiClient;

    public KnowledgeService(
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

    public async Task<PagedResult<KnowledgeDocumentItemDto>> ListKnowledgeDocumentsAsync(
        int page, int pageSize, string? documentType, bool? isActive, string? applicableTermCode, string? keyword, CancellationToken ct = default, bool? isMandatory = null)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        KnowledgeDocumentType? parsedType = null;
        if (!string.IsNullOrWhiteSpace(documentType))
        {
            if (!Enum.TryParse<KnowledgeDocumentType>(documentType, true, out var dt))
                throw new BusinessException(400, ErrorCodes.Validation, "documentType không hợp lệ.");
            parsedType = dt;
        }

        var query = _db.KnowledgeDocuments.AsNoTracking().Where(d => d.DeletedAt == null);
        if (parsedType.HasValue) query = query.Where(d => d.DocumentType == parsedType.Value);
        if (isActive.HasValue) query = query.Where(d => d.IsActive == isActive.Value);
        if (isMandatory.HasValue) query = query.Where(d => d.IsMandatory == isMandatory.Value);
        if (!string.IsNullOrWhiteSpace(applicableTermCode))
            query = query.Where(d => d.ApplicableTermCode == applicableTermCode.Trim());
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(d => d.DocumentTitle.ToLower().Contains(kw) || d.SourceName.ToLower().Contains(kw));
        }

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderByDescending(d => d.EffectiveFromAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(d => new KnowledgeDocumentItemDto(
                d.KnowledgeDocumentId,
                d.DocumentTitle,
                d.SourceName,
                d.DocumentType.ToString(),
                d.ApplicableTermCode,
                d.EffectiveFromAt,
                d.EffectiveToAt,
                d.ConfidenceLevel.ToString(),
                d.VectorPointId != null,
                d.IsActive,
                d.IsMandatory))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<KnowledgeDocumentItemDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<UploadKnowledgeDocumentResultDto> UploadKnowledgeDocumentAsync(
        Stream fileStream,
        string fileName,
        long fileSize,
        string documentTitle,
        string sourceName,
        string documentType,
        string? applicableTermCode,
        DateTime effectiveFromAt,
        DateTime? effectiveToAt,
        string? confidenceLevel,
        bool isMandatory = false,
        CancellationToken ct = default)
    {
        if (fileSize <= 0 || fileSize > 20L * 1024L * 1024L
            || string.IsNullOrWhiteSpace(documentTitle) || documentTitle.Length is < 2 or > 300
            || string.IsNullOrWhiteSpace(sourceName) || sourceName.Length is < 2 or > 200
            || !Enum.TryParse<KnowledgeDocumentType>(documentType, true, out var parsedType)
            || (effectiveToAt.HasValue && effectiveToAt.Value <= effectiveFromAt))
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Tệp hoặc metadata tài liệu tri thức không hợp lệ.");
        }

        var parsedConfidence = ConfidenceLevel.MEDIUM;
        if (!string.IsNullOrWhiteSpace(confidenceLevel) && !Enum.TryParse(confidenceLevel, true, out parsedConfidence))
            throw new BusinessException(400, ErrorCodes.Validation, "confidenceLevel không hợp lệ.");

        if (!string.IsNullOrWhiteSpace(applicableTermCode)
            && !await _db.OjtTerms.AnyAsync(t => t.TermCode == applicableTermCode.Trim(), ct))
        {
            throw new BusinessException(400, ErrorCodes.Validation, "applicableTermCode không khớp kỳ OJT nào.");
        }

        var storagePath = await _fileStorage.UploadDocumentAsync(fileStream, fileName, "smartojt/knowledge", ct);
        var now = DateTime.UtcNow;

        var doc = new KnowledgeDocument
        {
            DocumentTitle = documentTitle.Trim(),
            SourceName = sourceName.Trim(),
            DocumentType = parsedType,
            ApplicableTermCode = applicableTermCode?.Trim(),
            EffectiveFromAt = effectiveFromAt,
            EffectiveToAt = effectiveToAt,
            ConfidenceLevel = parsedConfidence,
            StoragePath = storagePath,
            VectorPointId = null,
            IsActive = true,
            IsMandatory = isMandatory,
            CreatedAt = now
        };
        _db.KnowledgeDocuments.Add(doc);
        await _db.SaveChangesAsync(ct);

        try
        {
            var signedTtl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
            var fileSignedUrl = await _fileStorage.GetSignedReadUrlAsync(doc.StoragePath, signedTtl, ct);
            var aiRes = await _aiClient.PostInternalAsync<object, InternalIngestResponse>(
                "/internal/knowledge/ingest",
                new
                {
                    knowledgeDocumentId = doc.KnowledgeDocumentId,
                    fileSignedUrl,
                    documentTitle = doc.DocumentTitle,
                    sourceName = doc.SourceName,
                    isActive = doc.IsActive,
                    effectiveFromAt = doc.EffectiveFromAt.ToString("O"),
                    effectiveToAt = doc.EffectiveToAt?.ToString("O")
                },
                30,
                ct);

            doc.VectorPointId = aiRes.VectorPointId ?? $"kb-doc-{doc.KnowledgeDocumentId}";
            doc.UpdatedAt = DateTime.UtcNow;
            await _db.SaveChangesAsync(ct);
        }
        catch (BusinessException)
        {
            doc.IsActive = false;
            doc.UpdatedAt = DateTime.UtcNow;
            await _db.SaveChangesAsync(ct);
            throw new BusinessException(503, ErrorCodes.AiUnavailable, "Không thể lập chỉ mục tài liệu vào Qdrant; tài liệu đã tạm đặt IsActive=false.");
        }

        await _cache.RemoveByPrefixAsync(RedisKeys.AiChatPrefix, ct);
        return new UploadKnowledgeDocumentResultDto(doc.KnowledgeDocumentId, doc.DocumentTitle, doc.VectorPointId, doc.IsActive, doc.IsMandatory);
    }

    public async Task<DeactivateKnowledgeDocumentResultDto> DeactivateKnowledgeDocumentAsync(int documentId, CancellationToken ct = default)
    {
        if (documentId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "documentId không hợp lệ.");

        var doc = await _db.KnowledgeDocuments.FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu tri thức.");

        doc.IsActive = false;
        doc.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        bool vectorRemoved = false;
        try
        {
            var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
            await _aiClient.PostInternalAsync<object, object>(
                "/internal/knowledge/remove",
                new { knowledgeDocumentId = doc.KnowledgeDocumentId, vectorPointId = doc.VectorPointId },
                timeoutSec,
                ct);
            vectorRemoved = true;
        }
        catch (BusinessException)
        {
            // Fallback: IsActive = false đã chặn trích dẫn trong SQL
        }

        await _cache.RemoveByPrefixAsync(RedisKeys.AiChatPrefix, ct);
        return new DeactivateKnowledgeDocumentResultDto(doc.KnowledgeDocumentId, doc.IsActive, vectorRemoved);
    }

    public async Task<DeactivateKnowledgeDocumentResultDto> ReactivateKnowledgeDocumentAsync(int documentId, CancellationToken ct = default)
    {
        if (documentId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "documentId không hợp lệ.");

        var doc = await _db.KnowledgeDocuments.FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu tri thức.");

        doc.IsActive = true;
        doc.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        await _cache.RemoveByPrefixAsync(RedisKeys.AiChatPrefix, ct);
        return new DeactivateKnowledgeDocumentResultDto(doc.KnowledgeDocumentId, doc.IsActive, false);
    }

    public async Task<KnowledgeDocumentPreviewDto> GetKnowledgeDocumentPreviewAsync(int documentId, CancellationToken ct = default)
    {
        if (documentId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "documentId không hợp lệ.");

        var doc = await _db.KnowledgeDocuments.AsNoTracking()
            .FirstOrDefaultAsync(d => d.KnowledgeDocumentId == documentId && d.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu tri thức.");

        string? signedUrl = null;
        if (!string.IsNullOrWhiteSpace(doc.StoragePath))
        {
            if (doc.StoragePath.StartsWith("/", StringComparison.Ordinal) || doc.StoragePath.StartsWith("http", StringComparison.OrdinalIgnoreCase))
            {
                signedUrl = doc.StoragePath;
            }
            else
            {
                var ttl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
                try { signedUrl = await _fileStorage.GetSignedReadUrlAsync(doc.StoragePath, ttl, ct); }
                catch { signedUrl = null; }
            }
        }

        var isPdf = (doc.StoragePath ?? string.Empty).EndsWith(".pdf", StringComparison.OrdinalIgnoreCase);
        return new KnowledgeDocumentPreviewDto(
            doc.KnowledgeDocumentId,
            doc.DocumentTitle,
            doc.SourceName,
            doc.DocumentType.ToString(),
            doc.StoragePath,
            signedUrl,
            isPdf);
    }

    public async Task<PagedResult<EscalatedQuestionItemDto>> ListEscalatedQuestionsAsync(
        int page, int pageSize, string? handlingStatus, string? termCode, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        ChatHandlingStatus? parsedStatus = ChatHandlingStatus.PENDING;
        if (!string.IsNullOrWhiteSpace(handlingStatus))
        {
            if (!Enum.TryParse<ChatHandlingStatus>(handlingStatus, true, out var hs))
                throw new BusinessException(400, ErrorCodes.Validation, "handlingStatus không hợp lệ.");
            parsedStatus = hs;
        }

        var query = _db.ChatMessages.AsNoTracking().Where(m => m.IsEscalated && m.SenderRole == ChatSenderRole.STUDENT);
        if (parsedStatus.HasValue) query = query.Where(m => m.HandlingStatus == parsedStatus.Value);
        if (!string.IsNullOrWhiteSpace(termCode))
            query = query.Where(m => m.ChatSession.ContextTermCode == termCode.Trim());

        var total = await query.CountAsync(ct);
        var ordered = query
            .OrderByDescending(m => m.EscalatedAt ?? m.SentAt)
            .ThenByDescending(m => m.ChatMessageId);

        var items = await ordered
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(m => new
            {
                m.ChatMessageId,
                m.ChatSessionId,
                m.ChatSession.StudentProfile.StudentCode,
                StudentName = m.ChatSession.StudentProfile.FullName,
                m.ChatSession.ContextTermCode,
                m.MessageText,
                HandlingStatus = m.HandlingStatus != null ? m.HandlingStatus.ToString() : null,
                m.EscalatedAt,
                m.SentAt,
                Answer = _db.ChatMessages
                    .Where(a => a.ChatSessionId == m.ChatSessionId && a.SenderRole == ChatSenderRole.ADMIN && a.SentAt >= m.SentAt)
                    .OrderByDescending(a => a.SentAt)
                    .Select(a => new { a.MessageText, a.SentAt })
                    .FirstOrDefault()
            })
            .ToListAsync(ct);

        var dtos = items.Select(m => new EscalatedQuestionItemDto(
            m.ChatMessageId,
            m.ChatSessionId,
            m.StudentCode,
            m.StudentName,
            m.ContextTermCode,
            m.MessageText,
            m.HandlingStatus,
            m.EscalatedAt,
            m.Answer?.MessageText,
            m.Answer?.SentAt)).ToList();

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<EscalatedQuestionItemDto>(dtos, page, pageSize, total, totalPages);
    }

    public async Task<AnswerEscalatedQuestionResultDto> AnswerEscalatedQuestionAsync(
        int messageId, AnswerEscalatedQuestionRequest request, CancellationToken ct = default)
    {
        if (messageId <= 0 || string.IsNullOrWhiteSpace(request.AnswerText) || request.AnswerText.Length > 4000)
            throw new BusinessException(400, ErrorCodes.Validation, "messageId hoặc answerText không hợp lệ.");

        var statusRaw = (request.HandlingStatus ?? "ANSWERED").Trim().ToUpperInvariant();
        if (!Enum.TryParse<ChatHandlingStatus>(statusRaw, true, out var targetHandling)
            || targetHandling == ChatHandlingStatus.PENDING)
            throw new BusinessException(400, ErrorCodes.Validation, "handlingStatus chỉ nhận ANSWERED hoặc CLOSED.");

        if (request.SaveAsKnowledge && (string.IsNullOrWhiteSpace(request.KnowledgeTitle) || request.KnowledgeTitle.Length is < 2 or > 300))
            throw new BusinessException(400, ErrorCodes.Validation, "Khi saveAsKnowledge=true bắt buộc nhập knowledgeTitle (2..300 ký tự).");

        var msg = await _db.ChatMessages
            .Include(m => m.ChatSession).ThenInclude(s => s.StudentProfile)
            .FirstOrDefaultAsync(m => m.ChatMessageId == messageId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy câu hỏi.");

        if (!msg.IsEscalated || msg.HandlingStatus == ChatHandlingStatus.CLOSED)
            throw new BusinessException(409, ErrorCodes.Conflict, "Tin nhắn không phải câu hỏi chuyển tiếp hoặc đã CLOSED.");

        var now = DateTime.UtcNow;
        var adminAnswer = new ChatMessage
        {
            ChatSessionId = msg.ChatSessionId,
            SenderRole = ChatSenderRole.ADMIN,
            MessageText = request.AnswerText.Trim(),
            IsEscalated = false,
            SentAt = now
        };
        _db.ChatMessages.Add(adminAnswer);

        msg.HandlingStatus = targetHandling;
        msg.ChatSession.UpdatedAt = now;

        _db.Notifications.Add(new Notification
        {
            AccountId = msg.ChatSession.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = "CHAT_ESCALATION_ANSWERED",
            RelatedEntityType = "CHAT_SESSION",
            RelatedEntityId = msg.ChatSessionId,
            TitleText = "Phòng QHDN đã trả lời câu hỏi của bạn",
            BodyText = request.AnswerText.Trim().Length > 200 ? request.AnswerText.Trim()[..200] + "..." : request.AnswerText.Trim(),
            DeduplicationKey = $"CHAT_ANS:{msg.ChatMessageId}:{now.Ticks}",
            ScheduledAt = now,
            DeliveryStatus = NotificationDeliveryStatus.PENDING,
            CreatedAt = now,
            UpdatedAt = now
        });

        KnowledgeDocument? createdDoc = null;
        if (request.SaveAsKnowledge)
        {
            createdDoc = new KnowledgeDocument
            {
                DocumentTitle = request.KnowledgeTitle!.Trim(),
                SourceName = "Phòng QHDN",
                DocumentType = KnowledgeDocumentType.FAQ,
                ApplicableTermCode = msg.ChatSession.ContextTermCode,
                EffectiveFromAt = now,
                ConfidenceLevel = ConfidenceLevel.HIGH,
                IsActive = false,
                CreatedAt = now
            };
            _db.KnowledgeDocuments.Add(createdDoc);
        }

        await _db.SaveChangesAsync(ct);

        return new AnswerEscalatedQuestionResultDto(
            adminAnswer.ChatMessageId,
            msg.ChatMessageId,
            targetHandling.ToString(),
            createdDoc?.KnowledgeDocumentId);
    }

    private sealed record InternalIngestResponse(string? VectorPointId);
}
