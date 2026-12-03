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

public sealed class ProfileService : IProfileService
{
    private readonly AppDbContext _db;
    private readonly IDynamicConfigService _config;
    private readonly IFileStorage _fileStorage;
    private readonly IAiClient _aiClient;

    public ProfileService(
        AppDbContext db,
        IDynamicConfigService config,
        IFileStorage fileStorage,
        IAiClient aiClient)
    {
        _db = db;
        _config = config;
        _fileStorage = fileStorage;
        _aiClient = aiClient;
    }

    public async Task<StudentProfileDto> GetMyProfileAsync(CurrentUserContext user, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .Include(s => s.Account)
            .Include(s => s.Major)
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var currentTerm = await _db.OjtTerms.AsNoTracking().FirstOrDefaultAsync(t => t.IsCurrent, ct);
        EnrollmentSummaryDto? enrollmentDto = null;
        if (currentTerm is not null)
        {
            var enrollment = await _db.TermEnrollments.AsNoTracking()
                .FirstOrDefaultAsync(e => e.StudentProfileId == profile.StudentProfileId && e.OjtTermId == currentTerm.OjtTermId, ct);
            if (enrollment is not null)
            {
                enrollmentDto = new EnrollmentSummaryDto(
                    currentTerm.OjtTermId,
                    currentTerm.TermName,
                    enrollment.EnrollmentStatus.ToString(),
                    enrollment.HasAttendedOrientation,
                    enrollment.EligibilityNote,
                    enrollment.EligibilitySyncedAt,
                    Br10StudentEligibilityRule.CanApply(enrollment.EnrollmentStatus));
            }
        }

        return new StudentProfileDto(
            profile.StudentProfileId,
            profile.StudentCode,
            profile.FullName,
            profile.Account.Email,
            new MajorSummaryDto(profile.Major.MajorId, profile.Major.MajorCode, profile.Major.MajorName),
            profile.GpaValue,
            profile.LanguageProficiencyText,
            profile.PhoneNumber,
            profile.SummaryText,
            enrollmentDto);
    }

    public async Task<StudentProfileDto> UpdateMyProfileAsync(CurrentUserContext user, UpdateStudentProfileRequest request, CancellationToken ct = default)
    {
        if (request.MajorId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "majorId không hợp lệ.");
        if (request.GpaValue is < 0 or > 4)
            throw new BusinessException(400, ErrorCodes.Validation, "gpaValue phải nằm trong khoảng 0.0 đến 4.0.");
        if (request.LanguageProficiencyText?.Length > 200 || request.SummaryText?.Length > 1000)
            throw new BusinessException(400, ErrorCodes.Validation, "Vượt quá độ dài cho phép.");
        if (!string.IsNullOrWhiteSpace(request.PhoneNumber) &&
            (request.PhoneNumber.Length > 20 || !Regex.IsMatch(request.PhoneNumber, @"^[0-9+\s]+$")))
            throw new BusinessException(400, ErrorCodes.Validation, "phoneNumber không hợp lệ.");

        var profile = await _db.StudentProfiles
            .Include(s => s.Account)
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var major = await _db.Majors.AsNoTracking()
            .FirstOrDefaultAsync(m => m.MajorId == request.MajorId && m.IsActive, ct)
            ?? throw new BusinessException(400, ErrorCodes.Validation, "Ngành học không tồn tại hoặc đã ngừng sử dụng.");

        profile.MajorId = major.MajorId;
        profile.GpaValue = request.GpaValue;
        profile.LanguageProficiencyText = request.LanguageProficiencyText?.Trim();
        profile.PhoneNumber = request.PhoneNumber?.Trim();
        profile.SummaryText = request.SummaryText?.Trim();
        profile.UpdatedAt = DateTime.UtcNow;

        await _db.SaveChangesAsync(ct);

        return await GetMyProfileAsync(user, ct);
    }

    public async Task<CvDto> UploadCvAsync(
        CurrentUserContext user, Stream fileStream, string fileName, string contentType, long fileSize, CancellationToken ct = default)
    {
        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var maxMb = await _config.GetSystemIntAsync("MAX_CV_FILE_SIZE_MB", 10, ct);
        var allowedMime = await _config.GetSystemStringAsync("ALLOWED_CV_MIME_TYPES", "application/pdf", ct);

        if (fileSize <= 0 || fileSize > maxMb * 1024L * 1024L ||
            !string.Equals(contentType, allowedMime, StringComparison.OrdinalIgnoreCase))
            throw new BusinessException(422, ErrorCodes.CvInvalidFileOrName,
                $"Tệp CV phải là PDF có dung lượng > 0 và <= {maxMb} MB.");

        // Kiểm tra magic bytes %PDF
        using var buffer = new MemoryStream();
        await fileStream.CopyToAsync(buffer, ct);
        var bytes = buffer.ToArray();
        if (bytes.Length < 4 || bytes[0] != 0x25 || bytes[1] != 0x50 || bytes[2] != 0x44 || bytes[3] != 0x46)
            throw new BusinessException(422, ErrorCodes.CvInvalidFileOrName, "Nội dung tệp không phải PDF hợp lệ (%PDF).");

        // Chỉ yêu cầu tên tệp kết thúc bằng .pdf (khớp prototype/frontend)
        var baseName = Path.GetFileNameWithoutExtension(fileName).Trim();
        var ext = Path.GetExtension(fileName);
        if (string.IsNullOrWhiteSpace(baseName) || !string.Equals(ext, ".pdf", StringComparison.OrdinalIgnoreCase))
        {
            throw new BusinessException(422, ErrorCodes.CvInvalidFileOrName,
                "CV phải là tệp PDF hợp lệ (.pdf).");
        }

        buffer.Position = 0;
        var storagePath = await _fileStorage.UploadPdfAsync(buffer, fileName, $"smartojt/cv/{profile.StudentProfileId}", ct);

        var now = DateTime.UtcNow;
        var cv = new Cv
        {
            StudentProfileId = profile.StudentProfileId,
            OriginalFileName = Path.GetFileName(fileName),
            StoragePath = storagePath,
            FileSizeByte = bytes.Length,
            ContentType = "application/pdf",
            VectorPointId = null,
            CreatedAt = now
        };
        _db.Cvs.Add(cv);
        await _db.SaveChangesAsync(ct);

        var extractedSkills = new List<CvSkillDto>();
        try
        {
            var timeoutSec = await _config.GetSystemIntAsync("AI_CALL_TIMEOUT_SECONDS", 15, ct);
            var signedTtl = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
            var cvSignedUrl = await _fileStorage.GetSignedReadUrlAsync(cv.StoragePath, signedTtl, ct);
            var catalogSkills = await _db.Skills.AsNoTracking()
                .Where(s => s.IsActive)
                .OrderBy(s => s.SkillName)
                .Select(s => s.SkillName)
                .Take(150)
                .ToListAsync(ct);
            var aiResult = await _aiClient.PostInternalAsync<object, InternalCvIndexResponse>(
                "/internal/cv-index",
                new { cvId = cv.CvId, cvSignedUrl, catalogSkills },
                timeoutSec,
                ct);

            if (!string.IsNullOrWhiteSpace(aiResult.VectorPointId))
            {
                cv.VectorPointId = aiResult.VectorPointId;
                cv.UpdatedAt = DateTime.UtcNow;
            }

            if (aiResult.Skills is { Count: > 0 })
            {
                var namesLower = aiResult.Skills.Select(s => s.Trim().ToLower()).Distinct().ToList();
                var matchedSkills = await _db.Skills.AsNoTracking()
                    .Where(s => s.IsActive && namesLower.Contains(s.SkillName.ToLower()))
                    .ToListAsync(ct);

                foreach (var skill in matchedSkills)
                {
                    _db.CvSkills.Add(new CvSkill
                    {
                        CvId = cv.CvId,
                        SkillId = skill.SkillId,
                        ExtractionMethod = CvExtractionMethod.AI_EXTRACTED,
                        CreatedAt = DateTime.UtcNow
                    });
                    extractedSkills.Add(new CvSkillDto(skill.SkillId, skill.SkillName, nameof(CvExtractionMethod.AI_EXTRACTED)));
                }
            }
            await _db.SaveChangesAsync(ct);
        }
        catch (BusinessException)
        {
            // Fallback BR-AI-FLB-001: giữ CV đã lưu với VectorPointId = null (indexStatus = PENDING)
        }

        return new CvDto(
            cv.CvId,
            cv.OriginalFileName,
            cv.FileSizeByte,
            cv.ContentType,
            cv.VectorPointId is not null ? "INDEXED" : "PENDING",
            extractedSkills,
            cv.CreatedAt);
    }

    public async Task<PagedResult<CvDto>> ListMyCvsAsync(CurrentUserContext user, int page, int pageSize, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 50)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var query = _db.Cvs.AsNoTracking()
            .Where(c => c.StudentProfileId == profile.StudentProfileId && c.DeletedAt == null);

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderByDescending(c => c.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(c => new CvDto(
                c.CvId,
                c.OriginalFileName,
                c.FileSizeByte,
                c.ContentType,
                c.VectorPointId != null ? "INDEXED" : "PENDING",
                c.CvSkills.Select(cs => new CvSkillDto(cs.SkillId, cs.Skill.SkillName, cs.ExtractionMethod.ToString())).ToList(),
                c.CreatedAt))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<CvDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<DeleteCvResultDto> DeleteCvAsync(CurrentUserContext user, int cvId, CancellationToken ct = default)
    {
        if (cvId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "cvId không hợp lệ.");

        var profile = await _db.StudentProfiles.AsNoTracking()
            .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

        var cv = await _db.Cvs.FirstOrDefaultAsync(c => c.CvId == cvId && c.DeletedAt == null, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy CV.");

        Br06CrossTenantIsolationRule.EnsureSameOwner(cv.StudentProfileId, profile.StudentProfileId, "Bạn không có quyền xóa CV của sinh viên khác.");

        cv.DeletedAt = DateTime.UtcNow;
        cv.UpdatedAt = DateTime.UtcNow;
        await _db.SaveChangesAsync(ct);

        var referencedCount = await _db.Applications.CountAsync(a => a.CvId == cvId, ct);
        return new DeleteCvResultDto(cv.CvId, referencedCount);
    }

    public async Task<CvSignedUrlDto> GetCvSignedUrlAsync(CurrentUserContext user, int cvId, CancellationToken ct = default)
    {
        if (cvId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "cvId không hợp lệ.");

        var cv = await _db.Cvs.AsNoTracking().FirstOrDefaultAsync(c => c.CvId == cvId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy CV.");

        if (string.Equals(user.Role, "STUDENT", StringComparison.OrdinalIgnoreCase))
        {
            var profile = await _db.StudentProfiles.AsNoTracking()
                .FirstOrDefaultAsync(s => s.AccountId == user.AccountId && s.DeletedAt == null, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy hồ sơ sinh viên.");

            if (cv.DeletedAt != null || cv.StudentProfileId != profile.StudentProfileId)
                throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Bạn không có quyền xem CV này.");
        }
        else if (string.Equals(user.Role, "RECRUITER", StringComparison.OrdinalIgnoreCase))
        {
            var orgId = await _db.OrganizationMembers.AsNoTracking()
                .Where(m => m.AccountId == user.AccountId && m.IsActive && m.DeletedAt == null)
                .Select(m => (int?)m.OrganizationId)
                .FirstOrDefaultAsync(ct);

            var hasAccess = orgId.HasValue && await _db.Applications.AsNoTracking()
                .AnyAsync(a => a.CvId == cvId && a.JobPosting.OrganizationId == orgId.Value, ct);

            if (!hasAccess)
                throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, "Đơn vị không có quyền xem CV này.");
        }
        else
        {
            throw new BusinessException(403, ErrorCodes.Forbidden, "Vai trò không được phép truy cập CV.");
        }

        var ttlSeconds = await _config.GetSystemIntAsync("SIGNED_URL_TTL_SECONDS", 300, ct);
        var url = await _fileStorage.GetSignedReadUrlAsync(cv.StoragePath, ttlSeconds, ct);
        return new CvSignedUrlDto(cv.CvId, url, ttlSeconds, DateTime.UtcNow.AddSeconds(ttlSeconds));
    }

    private sealed record InternalCvIndexResponse(string? VectorPointId, List<string>? Skills);
}
