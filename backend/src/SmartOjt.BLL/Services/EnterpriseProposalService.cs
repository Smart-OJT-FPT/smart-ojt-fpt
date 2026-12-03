using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class EnterpriseProposalService : IEnterpriseProposalService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;

    private static readonly EnterpriseProposalStatus[] ActiveProposalStatuses =
    [
        EnterpriseProposalStatus.SUBMITTED,
        EnterpriseProposalStatus.NEED_SUPPLEMENT,
        EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY,
        EnterpriseProposalStatus.COMPLETED
    ];

    private static readonly string[] AllowedExtensions = [".pdf", ".jpg", ".jpeg", ".png"];

    public EnterpriseProposalService(AppDbContext db, IDynamicConfigService config, IFileStorage fileStorage)
    {
        _db = db;
        _config = config;
        _fileStorage = fileStorage;
    }

    public async Task<IReadOnlyList<EnterpriseProposalSummaryDto>> ListMyProposalsAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        return await _db.EnterpriseProposals.AsNoTracking()
            .Where(p => p.TermEnrollment.StudentProfileId == profile.StudentProfileId)
            .OrderByDescending(p => p.UpdatedAt)
            .Select(p => new EnterpriseProposalSummaryDto(
                p.EnterpriseProposalId,
                p.TermEnrollmentId,
                p.TermEnrollment.OjtTerm.TermCode,
                p.TermEnrollment.OjtTerm.TermName,
                p.TermEnrollment.StudentProfile.StudentCode,
                p.TermEnrollment.StudentProfile.FullName,
                p.TermEnrollment.StudentProfile.Major != null ? p.TermEnrollment.StudentProfile.Major.MajorName : null,
                p.CompanyName,
                p.PositionTitle,
                p.ConditionType.ToString(),
                p.DeferMou,
                p.ProposalStatus.ToString(),
                p.SubmittedAt,
                p.SlaDeadlineAt,
                p.ReviewedAt,
                p.HardcopyReceivedAt,
                p.Documents.Count,
                p.UpdatedAt))
            .ToListAsync(ct);
    }

    public async Task<EnterpriseProposalDto> GetProposalByIdAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId phải là số nguyên dương.");

        var proposal = await LoadProposalGraphAsync(proposalId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đề xuất doanh nghiệp.");

        if (!string.Equals(user.Role, "ADMIN", StringComparison.OrdinalIgnoreCase))
        {
            var profile = await _db.StudentProfiles.AsNoTracking()
                .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

            Br06CrossTenantIsolationRule.EnsureSameOwner(
                proposal.TermEnrollment.StudentProfileId,
                profile.StudentProfileId,
                "Bạn không có quyền xem hồ sơ đề xuất của sinh viên khác.");
        }

        return MapToDto(proposal);
    }

    public async Task<EnterpriseProposalDto> CreateDraftAsync(
        CurrentUserContext user, SaveEnterpriseProposalRequest request, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var currentTerm = await _db.OjtTerms.AsNoTracking()
            .FirstOrDefaultAsync(t => t.IsCurrent, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Chưa cấu hình kỳ OJT hiện tại.");

        var enrollment = await _db.TermEnrollments.AsNoTracking()
            .FirstOrDefaultAsync(e => e.StudentProfileId == profile.StudentProfileId && e.OjtTermId == currentTerm.OjtTermId, ct);

        Br10StudentEligibilityRule.EnsureCanApply(enrollment?.EnrollmentStatus);

        var hasActive = await _db.EnterpriseProposals.AsNoTracking().AnyAsync(
            p => p.TermEnrollmentId == enrollment!.TermEnrollmentId
                 && (ActiveProposalStatuses.Contains(p.ProposalStatus) || p.ProposalStatus == EnterpriseProposalStatus.DRAFT),
            ct);
        if (hasActive)
            throw new BusinessException(409, ErrorCodes.Conflict,
                "Bạn đã có hồ sơ đề xuất doanh nghiệp đang xử lý hoặc bản nháp trong kỳ hiện tại.");

        var condType = ParseConditionType(request.ConditionType);
        ValidateSaveRequest(request);

        var now = DateTime.UtcNow;
        var proposal = new EnterpriseProposal
        {
            TermEnrollmentId = enrollment!.TermEnrollmentId,
            ConditionType = condType,
            TimeConditionConfirmed = request.TimeConditionConfirmed,
            MouAgreementConfirmed = request.MouAgreementConfirmed,
            DeferMou = request.DeferMou,
            StudentCommitmentConfirmed = request.StudentCommitmentConfirmed,
            CompanyName = request.CompanyName.Trim(),
            PositionTitle = request.PositionTitle.Trim(),
            JobDescription = request.JobDescription.Trim(),
            WeeklyHours = request.WeeklyHours,
            SalaryText = TrimOrNull(request.SalaryText),
            CompanyAddress = request.CompanyAddress.Trim(),
            CompanyWebsite = TrimOrNull(request.CompanyWebsite),
            CompanyNationality = TrimOrNull(request.CompanyNationality),
            CompanySize = TrimOrNull(request.CompanySize),
            IndustryField = request.IndustryField.Trim(),
            ContactName = request.ContactName.Trim(),
            ContactTitle = TrimOrNull(request.ContactTitle),
            ContactPhone = request.ContactPhone.Trim(),
            ContactEmail = request.ContactEmail.Trim(),
            ProposalStatus = EnterpriseProposalStatus.DRAFT,
            CreatedAt = now,
            UpdatedAt = now
        };

        _db.EnterpriseProposals.Add(proposal);
        await _db.SaveChangesAsync(ct);

        var loaded = await LoadProposalGraphAsync(proposal.EnterpriseProposalId, ct);
        return MapToDto(loaded!);
    }

    public async Task<EnterpriseProposalDto> UpdateProposalAsync(
        CurrentUserContext user, int proposalId, SaveEnterpriseProposalRequest request, CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId không hợp lệ.");

        var proposal = await LoadOwnedProposalAsync(user, proposalId, ct);
        if (proposal.ProposalStatus != EnterpriseProposalStatus.DRAFT
            && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT)
        {
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition,
                "Chỉ được chỉnh sửa hồ sơ ở trạng thái Nháp hoặc Yêu cầu bổ sung.");
        }

        var condType = ParseConditionType(request.ConditionType);
        ValidateSaveRequest(request);

        proposal.ConditionType = condType;
        proposal.TimeConditionConfirmed = request.TimeConditionConfirmed;
        proposal.MouAgreementConfirmed = request.MouAgreementConfirmed;
        proposal.DeferMou = request.DeferMou;
        proposal.StudentCommitmentConfirmed = request.StudentCommitmentConfirmed;
        proposal.CompanyName = request.CompanyName.Trim();
        proposal.PositionTitle = request.PositionTitle.Trim();
        proposal.JobDescription = request.JobDescription.Trim();
        proposal.WeeklyHours = request.WeeklyHours;
        proposal.SalaryText = TrimOrNull(request.SalaryText);
        proposal.CompanyAddress = request.CompanyAddress.Trim();
        proposal.CompanyWebsite = TrimOrNull(request.CompanyWebsite);
        proposal.CompanyNationality = TrimOrNull(request.CompanyNationality);
        proposal.CompanySize = TrimOrNull(request.CompanySize);
        proposal.IndustryField = request.IndustryField.Trim();
        proposal.ContactName = request.ContactName.Trim();
        proposal.ContactTitle = TrimOrNull(request.ContactTitle);
        proposal.ContactPhone = request.ContactPhone.Trim();
        proposal.ContactEmail = request.ContactEmail.Trim();
        proposal.UpdatedAt = DateTime.UtcNow;

        await _db.SaveChangesAsync(ct);
        return MapToDto(proposal);
    }

    public async Task<ProposalDocumentDto> UploadDocumentAsync(
        CurrentUserContext user,
        int proposalId,
        string documentType,
        Stream fileStream,
        string fileName,
        string contentType,
        long fileSize,
        CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId không hợp lệ.");

        var proposal = await LoadOwnedProposalAsync(user, proposalId, ct);
        if (proposal.ProposalStatus != EnterpriseProposalStatus.DRAFT
            && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT
            && proposal.ProposalStatus != EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY)
        {
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition,
                "Không thể tải thêm tài liệu ở trạng thái hiện tại.");
        }

        if (!Enum.TryParse<ProposalDocumentType>(documentType?.Trim().ToUpperInvariant(), out var docType))
            throw new BusinessException(400, ErrorCodes.Validation, "documentType phải là PROPOSAL_FORM, MOU hoặc EVIDENCE.");

        var maxMb = await _config.GetSystemIntAsync("MAX_CV_FILE_SIZE_MB", 10, ct);
        var ext = Path.GetExtension(fileName)?.ToLowerInvariant() ?? string.Empty;
        if (fileSize <= 0 || fileSize > maxMb * 1024L * 1024L || !AllowedExtensions.Contains(ext))
            throw new BusinessException(422, ErrorCodes.Validation,
                $"Tệp đính kèm phải có định dạng PDF/JPG/PNG và dung lượng <= {maxMb} MB.");

        var safeName = Path.GetFileName(fileName);
        var storagePath = await _fileStorage.UploadDocumentAsync(fileStream, safeName, $"proposals/{proposalId}", ct);

        var doc = new EnterpriseProposalDocument
        {
            EnterpriseProposalId = proposalId,
            DocumentType = docType,
            OriginalFileName = safeName,
            StorageUrl = storagePath,
            StoragePublicId = storagePath,
            ContentType = string.IsNullOrWhiteSpace(contentType) ? InferContentType(ext) : contentType,
            FileSizeByte = fileSize,
            UploadedAt = DateTime.UtcNow
        };

        _db.EnterpriseProposalDocuments.Add(doc);
        proposal.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        return new ProposalDocumentDto(
            doc.ProposalDocumentId,
            doc.DocumentType.ToString(),
            doc.OriginalFileName,
            doc.ContentType,
            doc.FileSizeByte,
            doc.UploadedAt);
    }

    public async Task DeleteDocumentAsync(CurrentUserContext user, int proposalId, int documentId, CancellationToken ct = default)
    {
        if (proposalId <= 0 || documentId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId và documentId không hợp lệ.");

        var proposal = await LoadOwnedProposalAsync(user, proposalId, ct);
        if (proposal.ProposalStatus != EnterpriseProposalStatus.DRAFT
            && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT)
        {
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition,
                "Chỉ được xóa tài liệu khi hồ sơ ở trạng thái Nháp hoặc Yêu cầu bổ sung.");
        }

        var doc = proposal.Documents.FirstOrDefault(d => d.ProposalDocumentId == documentId)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu đính kèm.");

        _db.EnterpriseProposalDocuments.Remove(doc);
        proposal.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);
    }

    public async Task<ProposalDocumentSignedUrlDto> GetDocumentSignedUrlAsync(
        CurrentUserContext user, int proposalId, int documentId, CancellationToken ct = default)
    {
        if (proposalId <= 0 || documentId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId và documentId không hợp lệ.");

        var proposal = await LoadProposalGraphAsync(proposalId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đề xuất.");

        if (!string.Equals(user.Role, "ADMIN", StringComparison.OrdinalIgnoreCase))
        {
            var profile = await _db.StudentProfiles.AsNoTracking()
                .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

            Br06CrossTenantIsolationRule.EnsureSameOwner(
                proposal.TermEnrollment.StudentProfileId,
                profile.StudentProfileId,
                "Bạn không có quyền truy cập tài liệu của sinh viên khác.");
        }

        var doc = proposal.Documents.FirstOrDefault(d => d.ProposalDocumentId == documentId)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tài liệu đính kèm.");

        var ttl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        var url = doc.StorageUrl.StartsWith("/", StringComparison.Ordinal)
            ? doc.StorageUrl
            : await _fileStorage.GetSignedReadUrlAsync(doc.StorageUrl, ttl, ct);
        return new ProposalDocumentSignedUrlDto(doc.ProposalDocumentId, url, ttl);
    }

    public async Task<EnterpriseProposalDto> SubmitProposalAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId không hợp lệ.");

        var proposal = await LoadOwnedProposalAsync(user, proposalId, ct);
        if (proposal.ProposalStatus != EnterpriseProposalStatus.DRAFT
            && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT)
        {
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition,
                "Chỉ có thể nộp hồ sơ từ trạng thái Nháp hoặc Yêu cầu bổ sung.");
        }

        Br10StudentEligibilityRule.EnsureCanApply(proposal.TermEnrollment.EnrollmentStatus);

        if (!proposal.TimeConditionConfirmed || !proposal.MouAgreementConfirmed || !proposal.StudentCommitmentConfirmed)
            throw new BusinessException(422, ErrorCodes.Validation,
                "Vui lòng xác nhận đủ 3 điều kiện đề xuất (Mục 5.1) và cam kết tuân thủ quy định OJT trước khi nộp.");

        var hasProposalForm = proposal.Documents.Any(d => d.DocumentType == ProposalDocumentType.PROPOSAL_FORM);
        var hasEvidence = proposal.Documents.Any(d => d.DocumentType == ProposalDocumentType.EVIDENCE);
        var hasMou = proposal.Documents.Any(d => d.DocumentType == ProposalDocumentType.MOU);

        if (!hasProposalForm)
            throw new BusinessException(422, ErrorCodes.Validation, "Thiếu bản scan Đơn đề xuất doanh nghiệp OJT.");
        if (!hasEvidence)
            throw new BusinessException(422, ErrorCodes.Validation, "Thiếu tài liệu minh chứng điều kiện Mục 5.1.");
        if (!hasMou && !proposal.DeferMou)
            throw new BusinessException(422, ErrorCodes.Validation,
                "Vui lòng tải lên bản scan Biên bản thỏa thuận (MOU) hoặc chọn bổ sung MOU sau khi được phê duyệt.");

        var now = DateTime.UtcNow;
        proposal.ProposalStatus = EnterpriseProposalStatus.SUBMITTED;
        proposal.SubmittedAt ??= now;
        proposal.SlaDeadlineAt = AddBusinessDays(now, 7);
        proposal.UpdatedAt = now;

        await _db.SaveChangesAsync(ct);
        return MapToDto(proposal);
    }

    public async Task<EnterpriseProposalDto> WithdrawProposalAsync(CurrentUserContext user, int proposalId, CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId không hợp lệ.");

        var proposal = await LoadOwnedProposalAsync(user, proposalId, ct);
        if (proposal.ProposalStatus != EnterpriseProposalStatus.DRAFT
            && proposal.ProposalStatus != EnterpriseProposalStatus.SUBMITTED
            && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT)
        {
            throw new BusinessException(409, ErrorCodes.StateInvalidTransition,
                "Không thể rút hồ sơ sau khi đã được phê duyệt hoặc hoàn tất.");
        }

        proposal.ProposalStatus = EnterpriseProposalStatus.WITHDRAWN;
        proposal.UpdatedAt = DateTime.UtcNow;

        await _db.SaveChangesAsync(ct);
        return MapToDto(proposal);
    }

    public async Task<PagedResult<EnterpriseProposalSummaryDto>> AdminListProposalsAsync(
        int page, int pageSize, string? status, string? keyword, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        var query = _db.EnterpriseProposals.AsNoTracking().AsQueryable();

        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<EnterpriseProposalStatus>(status.Trim().ToUpperInvariant(), out var parsedStatus))
                throw new BusinessException(400, ErrorCodes.Validation, "Trạng thái proposal không hợp lệ.");
            query = query.Where(p => p.ProposalStatus == parsedStatus);
        }

        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim();
            query = query.Where(p =>
                p.CompanyName.Contains(kw) ||
                p.PositionTitle.Contains(kw) ||
                p.TermEnrollment.StudentProfile.StudentCode.Contains(kw) ||
                p.TermEnrollment.StudentProfile.FullName.Contains(kw));
        }

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderBy(p => p.SlaDeadlineAt ?? DateTime.MaxValue)
            .ThenByDescending(p => p.UpdatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(p => new EnterpriseProposalSummaryDto(
                p.EnterpriseProposalId,
                p.TermEnrollmentId,
                p.TermEnrollment.OjtTerm.TermCode,
                p.TermEnrollment.OjtTerm.TermName,
                p.TermEnrollment.StudentProfile.StudentCode,
                p.TermEnrollment.StudentProfile.FullName,
                p.TermEnrollment.StudentProfile.Major != null ? p.TermEnrollment.StudentProfile.Major.MajorName : null,
                p.CompanyName,
                p.PositionTitle,
                p.ConditionType.ToString(),
                p.DeferMou,
                p.ProposalStatus.ToString(),
                p.SubmittedAt,
                p.SlaDeadlineAt,
                p.ReviewedAt,
                p.HardcopyReceivedAt,
                p.Documents.Count,
                p.UpdatedAt))
            .ToListAsync(ct);

        return new PagedResult<EnterpriseProposalSummaryDto>(
            items, page, pageSize, total, (int)Math.Ceiling(total / (double)pageSize));
    }

    public async Task<EnterpriseProposalDto> AdminDecideProposalAsync(
        CurrentUserContext user, int proposalId, AdminProposalDecisionRequest request, CancellationToken ct = default)
    {
        if (proposalId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "proposalId không hợp lệ.");

        var proposal = await LoadProposalGraphAsync(proposalId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đề xuất.");

        var decision = request.Decision?.Trim().ToUpperInvariant() ?? string.Empty;
        var note = TrimOrNull(request.ReviewNote);
        var now = DateTime.UtcNow;

        string notifTitle;
        string notifBody;
        string notifType;

        switch (decision)
        {
            case "APPROVE":
                if (proposal.ProposalStatus != EnterpriseProposalStatus.SUBMITTED
                    && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT)
                    throw new BusinessException(409, ErrorCodes.StateInvalidTransition, "Chỉ có thể duyệt hồ sơ đang Chờ thẩm định hoặc Cần bổ sung.");

                proposal.ProposalStatus = EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY;
                proposal.ReviewedByAccountId = user.AccountId;
                proposal.ReviewedAt = now;
                proposal.ReviewNote = note;
                notifType = "PROPOSAL_APPROVED";
                notifTitle = $"Đề xuất DN {proposal.CompanyName} đã được chấp thuận";
                notifBody = "Phòng QHDN đã phê duyệt hồ sơ đề xuất doanh nghiệp OJT. Vui lòng nộp bản cứng (01 Đơn đề xuất + 02 MOU) về Phòng 801 theo hướng dẫn.";
                break;

            case "NEED_SUPPLEMENT":
                if (proposal.ProposalStatus != EnterpriseProposalStatus.SUBMITTED
                    && proposal.ProposalStatus != EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY)
                    throw new BusinessException(409, ErrorCodes.StateInvalidTransition, "Không thể yêu cầu bổ sung ở trạng thái hiện tại.");
                if (string.IsNullOrWhiteSpace(note) || note.Length < 5)
                    throw new BusinessException(400, ErrorCodes.Validation, "Vui lòng nhập nội dung cần bổ sung (tối thiểu 5 ký tự).");

                proposal.ProposalStatus = EnterpriseProposalStatus.NEED_SUPPLEMENT;
                proposal.ReviewedByAccountId = user.AccountId;
                proposal.ReviewedAt = now;
                proposal.ReviewNote = note;
                notifType = "PROPOSAL_NEED_SUPPLEMENT";
                notifTitle = $"Hồ sơ đề xuất {proposal.CompanyName} cần bổ sung";
                notifBody = $"Yêu cầu từ P. QHDN: {note}";
                break;

            case "CONFIRM_HARDCOPY":
                if (proposal.ProposalStatus != EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY)
                    throw new BusinessException(409, ErrorCodes.StateInvalidTransition, "Chỉ xác nhận bản cứng khi hồ sơ đang ở trạng thái Đã duyệt - Chờ bản cứng.");

                var enrollment = proposal.TermEnrollment;
                if (enrollment.EnrollmentStatus == EnrollmentStatus.PLACED)
                    throw new BusinessException(409, ErrorCodes.AppAlreadyPlaced, "Sinh viên đã chốt một vị trí OJT khác trong kỳ.");

                proposal.ProposalStatus = EnterpriseProposalStatus.COMPLETED;
                proposal.HardcopyReceivedAt = now;
                proposal.ReviewedByAccountId = user.AccountId;
                if (note is not null) proposal.ReviewNote = note;

                enrollment.EnrollmentStatus = EnrollmentStatus.PLACED;
                enrollment.PlacedProposalId = proposal.EnterpriseProposalId;
                enrollment.PlacedAt = now;
                enrollment.UpdatedAt = now;

                // Vô hiệu các đơn ứng tuyển & Offer đang mở theo BR-01
                var otherApps = await _db.Applications
                    .Where(a => a.TermEnrollmentId == enrollment.TermEnrollmentId
                                && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus))
                    .ToListAsync(ct);
                foreach (var app in otherApps)
                {
                    var prev = app.ApplicationStatus;
                    app.ApplicationStatus = ApplicationStatus.VOIDED;
                    app.UpdatedAt = now;
                    _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
                    {
                        ApplicationId = app.ApplicationId,
                        FromStatus = prev,
                        ToStatus = ApplicationStatus.VOIDED,
                        ChangedByAccountId = user.AccountId,
                        ChangeReason = "Sinh viên đã hoàn tất đề xuất doanh nghiệp OJT ngoài danh sách.",
                        ChangedAt = now
                    });
                }

                var openOffers = await _db.Offers
                    .Where(o => o.Application.TermEnrollmentId == enrollment.TermEnrollmentId && o.OfferStatus == OfferStatus.OFFERED)
                    .ToListAsync(ct);
                foreach (var offer in openOffers)
                {
                    offer.OfferStatus = OfferStatus.WITHDRAWN;
                    offer.RespondedAt = now;
                    offer.UpdatedAt = now;
                }

                notifType = "PROPOSAL_COMPLETED";
                notifTitle = $"Đã nhận bản cứng đề xuất {proposal.CompanyName}";
                notifBody = "Phòng QHDN đã tiếp nhận bản cứng và ghi nhận vị trí OJT chính thức của bạn trong kỳ.";
                break;

            case "REJECT":
                if (proposal.ProposalStatus != EnterpriseProposalStatus.SUBMITTED
                    && proposal.ProposalStatus != EnterpriseProposalStatus.NEED_SUPPLEMENT
                    && proposal.ProposalStatus != EnterpriseProposalStatus.APPROVED_PENDING_HARDCOPY)
                    throw new BusinessException(409, ErrorCodes.StateInvalidTransition, "Không thể từ chối ở trạng thái hiện tại.");
                if (string.IsNullOrWhiteSpace(note) || note.Length < 5)
                    throw new BusinessException(400, ErrorCodes.Validation, "Vui lòng nhập lý do từ chối (tối thiểu 5 ký tự).");

                proposal.ProposalStatus = EnterpriseProposalStatus.REJECTED;
                proposal.ReviewedByAccountId = user.AccountId;
                proposal.ReviewedAt = now;
                proposal.ReviewNote = note;
                notifType = "PROPOSAL_REJECTED";
                notifTitle = $"Đề xuất DN {proposal.CompanyName} chưa được chấp thuận";
                notifBody = $"Lý do: {note}";
                break;

            default:
                throw new BusinessException(400, ErrorCodes.Validation,
                    "decision phải là APPROVE, NEED_SUPPLEMENT, CONFIRM_HARDCOPY hoặc REJECT.");
        }

        proposal.UpdatedAt = now;

        _db.Notifications.Add(new Notification
        {
            AccountId = proposal.TermEnrollment.StudentProfile.AccountId,
            NotificationChannel = NotificationChannel.IN_APP,
            NotificationType = notifType,
            TitleText = notifTitle,
            BodyText = notifBody,
            RelatedEntityType = "PROPOSAL",
            RelatedEntityId = proposal.EnterpriseProposalId,
            DeduplicationKey = $"PROPOSAL_{decision}_{proposal.EnterpriseProposalId}_{now.Ticks}",
            DeliveryStatus = NotificationDeliveryStatus.SENT,
            SentAt = now,
            CreatedAt = now
        });

        await _db.SaveChangesAsync(ct);
        return MapToDto(proposal);
    }

    private async Task<EnterpriseProposal?> LoadProposalGraphAsync(int proposalId, CancellationToken ct)
        => await _db.EnterpriseProposals
            .Include(p => p.Documents)
            .Include(p => p.TermEnrollment)
                .ThenInclude(e => e.OjtTerm)
            .Include(p => p.TermEnrollment)
                .ThenInclude(e => e.StudentProfile)
                    .ThenInclude(s => s.Major)
            .Include(p => p.TermEnrollment)
                .ThenInclude(e => e.StudentProfile)
                    .ThenInclude(s => s.Account)
            .FirstOrDefaultAsync(p => p.EnterpriseProposalId == proposalId, ct);

    private async Task<EnterpriseProposal> LoadOwnedProposalAsync(CurrentUserContext user, int proposalId, CancellationToken ct)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var proposal = await LoadProposalGraphAsync(proposalId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ đề xuất.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(
            proposal.TermEnrollment.StudentProfileId,
            profile.StudentProfileId,
            "Bạn không có quyền thao tác trên hồ sơ đề xuất của sinh viên khác.");

        return proposal;
    }

    private static ProposalConditionType ParseConditionType(string? raw)
    {
        if (!Enum.TryParse<ProposalConditionType>(raw?.Trim().ToUpperInvariant(), out var condType))
            throw new BusinessException(400, ErrorCodes.Validation, "conditionType phải là ACTIVE_PROJECT hoặc VNR500_OR_MNC.");
        return condType;
    }

    private static void ValidateSaveRequest(SaveEnterpriseProposalRequest r)
    {
        if (string.IsNullOrWhiteSpace(r.CompanyName) || r.CompanyName.Trim().Length > 200)
            throw new BusinessException(400, ErrorCodes.Validation, "Tên công ty không hợp lệ (1–200 ký tự).");
        if (string.IsNullOrWhiteSpace(r.PositionTitle) || r.PositionTitle.Trim().Length > 200)
            throw new BusinessException(400, ErrorCodes.Validation, "Vị trí tuyển dụng không hợp lệ (1–200 ký tự).");
        if (string.IsNullOrWhiteSpace(r.JobDescription) || r.JobDescription.Trim().Length > 2000)
            throw new BusinessException(400, ErrorCodes.Validation, "Nội dung công việc không hợp lệ (1–2000 ký tự).");
        if (r.WeeklyHours is < 1 or > 80)
            throw new BusinessException(400, ErrorCodes.Validation, "Số giờ làm việc mỗi tuần phải từ 1 đến 80 giờ.");
        if (string.IsNullOrWhiteSpace(r.CompanyAddress) || r.CompanyAddress.Trim().Length > 300)
            throw new BusinessException(400, ErrorCodes.Validation, "Địa chỉ doanh nghiệp không hợp lệ.");
        if (string.IsNullOrWhiteSpace(r.IndustryField) || r.IndustryField.Trim().Length > 150)
            throw new BusinessException(400, ErrorCodes.Validation, "Lĩnh vực hoạt động không hợp lệ.");
        if (string.IsNullOrWhiteSpace(r.ContactName) || r.ContactName.Trim().Length > 150)
            throw new BusinessException(400, ErrorCodes.Validation, "Tên người liên hệ không hợp lệ.");
        if (string.IsNullOrWhiteSpace(r.ContactPhone) || !Regex.IsMatch(r.ContactPhone.Trim(), @"^[0-9+\s.-]{8,20}$"))
            throw new BusinessException(400, ErrorCodes.Validation, "Số điện thoại người liên hệ không hợp lệ.");
        if (string.IsNullOrWhiteSpace(r.ContactEmail) || !Regex.IsMatch(r.ContactEmail.Trim(), @"^[^@\s]+@[^@\s]+\.[^@\s]+$"))
            throw new BusinessException(400, ErrorCodes.Validation, "Email người liên hệ không hợp lệ.");
    }

    private static DateTime AddBusinessDays(DateTime startUtc, int businessDays)
    {
        var current = startUtc;
        var added = 0;
        while (added < businessDays)
        {
            current = current.AddDays(1);
            if (current.DayOfWeek is not DayOfWeek.Saturday and not DayOfWeek.Sunday)
                added++;
        }
        return current;
    }

    private static string? TrimOrNull(string? s) => string.IsNullOrWhiteSpace(s) ? null : s.Trim();

    private static string InferContentType(string ext) => ext switch
    {
        ".png" => "image/png",
        ".jpg" or ".jpeg" => "image/jpeg",
        _ => "application/pdf"
    };

    private static EnterpriseProposalDto MapToDto(EnterpriseProposal p) => new(
        p.EnterpriseProposalId,
        p.TermEnrollmentId,
        p.TermEnrollment.OjtTermId,
        p.TermEnrollment.OjtTerm.TermCode,
        p.TermEnrollment.OjtTerm.TermName,
        p.TermEnrollment.StudentProfile.StudentCode,
        p.TermEnrollment.StudentProfile.FullName,
        p.TermEnrollment.StudentProfile.Major?.MajorName,
        p.TermEnrollment.StudentProfile.PhoneNumber,
        p.TermEnrollment.StudentProfile.Account.Email,
        p.ConditionType.ToString(),
        p.TimeConditionConfirmed,
        p.MouAgreementConfirmed,
        p.DeferMou,
        p.StudentCommitmentConfirmed,
        p.CompanyName,
        p.PositionTitle,
        p.JobDescription,
        p.WeeklyHours,
        p.SalaryText,
        p.CompanyAddress,
        p.CompanyWebsite,
        p.CompanyNationality,
        p.CompanySize,
        p.IndustryField,
        p.ContactName,
        p.ContactTitle,
        p.ContactPhone,
        p.ContactEmail,
        p.ProposalStatus.ToString(),
        p.ReviewNote,
        p.SubmittedAt,
        p.SlaDeadlineAt,
        p.ReviewedAt,
        p.HardcopyReceivedAt,
        p.CreatedAt,
        p.UpdatedAt,
        p.Documents
            .OrderByDescending(d => d.UploadedAt)
            .Select(d => new ProposalDocumentDto(
                d.ProposalDocumentId,
                d.DocumentType.ToString(),
                d.OriginalFileName,
                d.ContentType,
                d.FileSizeByte,
                d.UploadedAt))
            .ToList());
}
