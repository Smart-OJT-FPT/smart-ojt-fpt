using System.Globalization;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Services;

public sealed class TermService : ITermService
{
    private static readonly (string Code, string DefaultVal, ConfigValueType Type, string Desc)[] DefaultTermSettings =
    {
        ("MAX_CONCURRENT_APPLICATIONS", "3", ConfigValueType.INT, "Số đơn ứng tuyển hoạt động tối đa đồng thời"),
        ("OFFER_MIN_TTL_HOURS", "24", ConfigValueType.INT, "Thời hạn phản hồi Offer tối thiểu (giờ)"),
        ("OFFER_DEFAULT_TTL_HOURS", "72", ConfigValueType.INT, "Thời hạn phản hồi Offer mặc định (giờ)"),
        ("REMINDER_FIRST_HOURS", "24", ConfigValueType.INT, "Mốc nhắc lần 1 trước lịch phỏng vấn / hạn Offer (giờ)"),
        ("REMINDER_SECOND_HOURS", "1", ConfigValueType.INT, "Mốc nhắc lần 2 (giờ)"),
        ("MIN_CREDIT_PERCENTAGE", "90", ConfigValueType.DECIMAL, "Tỷ lệ tín chỉ tích lũy tối thiểu (%)"),
        ("COMBO_JS_REQUIRED_COURSE", "JPD133", ConfigValueType.TEXT, "Học phần bắt buộc cho Combo JS"),
        ("COMBO_JSV_DEFAULT_ORG_CODE", "FSOFT_HCM", ConfigValueType.TEXT, "Mã đơn vị mặc định cho Combo JSV"),
        ("STANDARD_OJT_WEEKS", "14", ConfigValueType.INT, "Số tuần OJT chuẩn"),
        ("STANDARD_OJT_HOURS", "560", ConfigValueType.INT, "Số giờ OJT chuẩn"),
        ("MIN_OJT_WEEKS", "12", ConfigValueType.INT, "Số tuần OJT tối thiểu"),
        ("NO_RESPONSE_ESCALATION_DAYS", "7", ConfigValueType.INT, "Số ngày nhắc đơn vị sau phỏng vấn chưa phản hồi"),
        ("OJT_PASS_MIN_AVG_SCORE", "5", ConfigValueType.DECIMAL, "Điểm trung bình tối thiểu đạt OJT"),
        ("OJT_PASS_MIN_CRITERION_SCORE", "4", ConfigValueType.DECIMAL, "Điểm thành phần tối thiểu đạt OJT"),
        ("AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT", "2", ConfigValueType.INT, "Ngưỡng số lần bị từ chối để chuyển AWAITING_ASSIGNMENT")
    };

    private readonly AppDbContext _db;
    private readonly IRedisCacheService _cache;
    private readonly IDynamicConfigService _config;
    private readonly IFapGateway _fapGateway;
    private readonly IEmailSender _emailSender;

    public TermService(
        AppDbContext db,
        IRedisCacheService cache,
        IDynamicConfigService config,
        IFapGateway fapGateway,
        IEmailSender emailSender)
    {
        _db = db;
        _cache = cache;
        _config = config;
        _fapGateway = fapGateway;
        _emailSender = emailSender;
    }

    public async Task<CatalogListDto> ListCatalogItemsAsync(
        CurrentUserContext user, string catalogType, bool includeInactive, string? category, string? keyword, CancellationToken ct = default)
    {
        var ctLower = catalogType.Trim().ToLowerInvariant();
        if (ctLower is not ("majors" or "skills" or "organizations"))
            throw new BusinessException(400, ErrorCodes.Validation, "catalogType chỉ nhận majors, skills hoặc organizations.");

        if (!string.Equals(user.Role, "ADMIN", StringComparison.OrdinalIgnoreCase))
            includeInactive = false;

        if (ctLower == "majors")
        {
            var q = _db.Majors.AsNoTracking().AsQueryable();
            if (!includeInactive) q = q.Where(m => m.IsActive);
            if (!string.IsNullOrWhiteSpace(keyword))
            {
                var kw = keyword.Trim().ToLower();
                q = q.Where(m => m.MajorCode.ToLower().Contains(kw) || m.MajorName.ToLower().Contains(kw));
            }
            var items = await q.OrderBy(m => m.MajorName)
                .Select(m => new CatalogItemDto(m.MajorId, m.MajorCode, m.MajorName, null, m.IsActive))
                .ToListAsync(ct);
            return new CatalogListDto("majors", items);
        }
        else if (ctLower == "organizations")
        {
            var q = _db.Organizations.AsNoTracking().Where(o => o.DeletedAt == null);
            if (!includeInactive) q = q.Where(o => o.ApprovalStatus == OrganizationApprovalStatus.APPROVED);
            if (!string.IsNullOrWhiteSpace(category))
                q = q.Where(o => o.IndustryField != null && o.IndustryField.ToLower() == category.Trim().ToLower());
            if (!string.IsNullOrWhiteSpace(keyword))
            {
                var kw = keyword.Trim().ToLower();
                q = q.Where(o => o.OrganizationName.ToLower().Contains(kw));
            }
            var items = await q.OrderBy(o => o.OrganizationName)
                .Select(o => new CatalogItemDto(o.OrganizationId, null, o.OrganizationName, o.IndustryField, o.ApprovalStatus == OrganizationApprovalStatus.APPROVED))
                .ToListAsync(ct);
            return new CatalogListDto("organizations", items);
        }
        else
        {
            var q = _db.Skills.AsNoTracking().AsQueryable();
            if (!includeInactive) q = q.Where(s => s.IsActive);
            if (!string.IsNullOrWhiteSpace(category))
                q = q.Where(s => s.SkillCategory != null && s.SkillCategory.ToLower() == category.Trim().ToLower());
            if (!string.IsNullOrWhiteSpace(keyword))
            {
                var kw = keyword.Trim().ToLower();
                q = q.Where(s => s.SkillName.ToLower().Contains(kw));
            }
            var items = await q.OrderBy(s => s.SkillName)
                .Select(s => new CatalogItemDto(s.SkillId, null, s.SkillName, s.SkillCategory, s.IsActive))
                .ToListAsync(ct);
            return new CatalogListDto("skills", items);
        }
    }

    public async Task<CatalogItemResultDto> CreateCatalogItemAsync(string catalogType, CreateCatalogItemRequest request, CancellationToken ct = default)
    {
        var ctLower = catalogType.Trim().ToLowerInvariant();
        if (ctLower is not ("majors" or "skills") || string.IsNullOrWhiteSpace(request.Name))
            throw new BusinessException(400, ErrorCodes.Validation, "catalogType hoặc name không hợp lệ.");

        var now = DateTime.UtcNow;
        var isActive = request.IsActive ?? true;

        if (ctLower == "majors")
        {
            if (string.IsNullOrWhiteSpace(request.Code) || request.Code.Trim().Length is < 2 or > 20 || request.Name.Trim().Length is < 2 or > 150)
                throw new BusinessException(400, ErrorCodes.Validation, "Mã ngành (2..20) và tên ngành (2..150) không hợp lệ.");

            var code = request.Code.Trim().ToUpperInvariant();
            var name = request.Name.Trim();
            if (await _db.Majors.AnyAsync(m => m.MajorCode.ToUpper() == code || m.MajorName.ToLower() == name.ToLower(), ct))
                throw new BusinessException(409, ErrorCodes.AdmCatalogDuplicate, "Mã ngành hoặc tên ngành đã tồn tại.");

            var entity = new Major { MajorCode = code, MajorName = name, IsActive = isActive, CreatedAt = now };
            _db.Majors.Add(entity);
            await _db.SaveChangesAsync(ct);
            return new CatalogItemResultDto("majors", entity.MajorId, entity.MajorCode, entity.MajorName, null, entity.IsActive);
        }
        else
        {
            var name = request.Name.Trim();
            if (name.Length > 100)
                throw new BusinessException(400, ErrorCodes.Validation, "Tên kỹ năng tối đa 100 ký tự.");

            if (await _db.Skills.AnyAsync(s => s.SkillName.ToLower() == name.ToLower(), ct))
                throw new BusinessException(409, ErrorCodes.AdmCatalogDuplicate, "Tên kỹ năng đã tồn tại.");

            var entity = new Skill { SkillName = name, SkillCategory = request.Category?.Trim(), IsActive = isActive, CreatedAt = now };
            _db.Skills.Add(entity);
            await _db.SaveChangesAsync(ct);
            return new CatalogItemResultDto("skills", entity.SkillId, null, entity.SkillName, entity.SkillCategory, entity.IsActive);
        }
    }

    public async Task<CatalogItemResultDto> UpdateCatalogItemAsync(
        string catalogType, int itemId, UpdateCatalogItemRequest request, CancellationToken ct = default)
    {
        var ctLower = catalogType.Trim().ToLowerInvariant();
        if (ctLower is not ("majors" or "skills") || itemId <= 0 || string.IsNullOrWhiteSpace(request.Name))
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu cập nhật danh mục không hợp lệ.");

        var now = DateTime.UtcNow;
        if (ctLower == "majors")
        {
            var entity = await _db.Majors.FirstOrDefaultAsync(m => m.MajorId == itemId, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy ngành học.");

            var code = (request.Code ?? entity.MajorCode).Trim().ToUpperInvariant();
            var name = request.Name.Trim();
            if (await _db.Majors.AnyAsync(m => m.MajorId != itemId && (m.MajorCode.ToUpper() == code || m.MajorName.ToLower() == name.ToLower()), ct))
                throw new BusinessException(409, ErrorCodes.AdmCatalogDuplicate, "Mã hoặc tên ngành trùng với mục khác.");

            entity.MajorCode = code;
            entity.MajorName = name;
            entity.IsActive = request.IsActive;
            entity.UpdatedAt = now;
            await _db.SaveChangesAsync(ct);
            return new CatalogItemResultDto("majors", entity.MajorId, entity.MajorCode, entity.MajorName, null, entity.IsActive);
        }
        else
        {
            var entity = await _db.Skills.FirstOrDefaultAsync(s => s.SkillId == itemId, ct)
                ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỹ năng.");

            var name = request.Name.Trim();
            if (await _db.Skills.AnyAsync(s => s.SkillId != itemId && s.SkillName.ToLower() == name.ToLower(), ct))
                throw new BusinessException(409, ErrorCodes.AdmCatalogDuplicate, "Tên kỹ năng trùng với mục khác.");

            entity.SkillName = name;
            entity.SkillCategory = request.Category?.Trim();
            entity.IsActive = request.IsActive;
            entity.UpdatedAt = now;
            await _db.SaveChangesAsync(ct);
            return new CatalogItemResultDto("skills", entity.SkillId, null, entity.SkillName, entity.SkillCategory, entity.IsActive);
        }
    }

    public async Task<PagedResult<OjtTermDetailDto>> ListOjtTermsAsync(int page, int pageSize, bool? isCurrent, CancellationToken ct = default)
    {
        if (page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số phân trang không hợp lệ.");

        var query = _db.OjtTerms.AsNoTracking().AsQueryable();
        if (isCurrent.HasValue) query = query.Where(t => t.IsCurrent == isCurrent.Value);

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderByDescending(t => t.IsCurrent).ThenByDescending(t => t.StartsAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(t => new OjtTermDetailDto(
                t.OjtTermId,
                t.TermCode,
                t.TermName,
                t.StartsAt,
                t.EndsAt,
                t.IsCurrent,
                t.TermMilestones.OrderBy(m => m.StartsAt).Select(m => new TermMilestoneDto(m.MilestoneType.ToString(), m.StartsAt, m.EndsAt, m.DescriptionText)).ToList(),
                t.TermSettings.OrderBy(s => s.SettingCode).Select(s => new TermSettingDto(s.SettingCode, s.SettingValue, s.ValueType.ToString(), s.DescriptionText)).ToList()))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<OjtTermDetailDto>(items, page, pageSize, total, totalPages);
    }

    public async Task<CreateOjtTermResultDto> CreateOjtTermAsync(CreateOjtTermRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(request.TermCode) || request.TermCode.Length is < 2 or > 20
            || string.IsNullOrWhiteSpace(request.TermName) || request.TermName.Length is < 2 or > 100
            || request.EndsAt <= request.StartsAt)
        {
            throw new BusinessException(400, ErrorCodes.Validation, "Thông tin kỳ OJT không hợp lệ (EndsAt phải sau StartsAt).");
        }

        var parsedMilestones = ParseAndValidateMilestones(request.Milestones);

        var code = request.TermCode.Trim().ToUpperInvariant();
        if (await _db.OjtTerms.AnyAsync(t => t.TermCode.ToUpper() == code, ct))
            throw new BusinessException(409, ErrorCodes.Conflict, "Term_Code đã tồn tại.");

        if (request.IsCurrent && await _db.OjtTerms.AnyAsync(t => t.IsCurrent, ct))
            throw new BusinessException(409, ErrorCodes.AdmTermCurrentConflict, "Đã có một kỳ OJT khác đang đánh dấu là kỳ hiện tại.");

        var now = DateTime.UtcNow;
        var term = new OjtTerm
        {
            TermCode = code,
            TermName = request.TermName.Trim(),
            StartsAt = request.StartsAt,
            EndsAt = request.EndsAt,
            IsCurrent = request.IsCurrent,
            CreatedAt = now
        };
        _db.OjtTerms.Add(term);
        await _db.SaveChangesAsync(ct);

        foreach (var (mType, mDto) in parsedMilestones)
        {
            _db.TermMilestones.Add(new TermMilestone
            {
                OjtTermId = term.OjtTermId,
                MilestoneType = mType,
                StartsAt = mDto.StartsAt,
                EndsAt = mDto.EndsAt,
                DescriptionText = mDto.DescriptionText,
                CreatedAt = now
            });
        }

        var overrides = (request.Settings ?? Array.Empty<TermSettingDto>())
            .ToDictionary(s => s.SettingCode.Trim().ToUpperInvariant(), s => s.SettingValue);

        foreach (var def in DefaultTermSettings)
        {
            var val = overrides.TryGetValue(def.Code, out var ov) ? ov : def.DefaultVal;
            Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(def.Type, val);
            _db.TermSettings.Add(new TermSetting
            {
                OjtTermId = term.OjtTermId,
                SettingCode = def.Code,
                SettingValue = val,
                ValueType = def.Type,
                DescriptionText = def.Desc,
                CreatedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);
        return new CreateOjtTermResultDto(term.OjtTermId, term.TermCode, term.TermName, term.IsCurrent);
    }

    public async Task<UpdateOjtTermResultDto> UpdateOjtTermAsync(int termId, UpdateOjtTermRequest request, CancellationToken ct = default)
    {
        if (termId <= 0 || string.IsNullOrWhiteSpace(request.TermName) || request.EndsAt <= request.StartsAt)
            throw new BusinessException(400, ErrorCodes.Validation, "Dữ liệu cập nhật kỳ OJT không hợp lệ.");

        var parsedMilestones = ParseAndValidateMilestones(request.Milestones);

        var term = await _db.OjtTerms.Include(t => t.TermMilestones).FirstOrDefaultAsync(t => t.OjtTermId == termId, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        if (request.IsCurrent && await _db.OjtTerms.AnyAsync(t => t.IsCurrent && t.OjtTermId != termId, ct))
            throw new BusinessException(409, ErrorCodes.AdmTermCurrentConflict, "Đã có kỳ OJT khác là kỳ hiện tại.");

        var now = DateTime.UtcNow;
        term.TermName = request.TermName.Trim();
        term.StartsAt = request.StartsAt;
        term.EndsAt = request.EndsAt;
        term.IsCurrent = request.IsCurrent;
        term.UpdatedAt = now;

        _db.TermMilestones.RemoveRange(term.TermMilestones);
        foreach (var (mType, mDto) in parsedMilestones)
        {
            _db.TermMilestones.Add(new TermMilestone
            {
                OjtTermId = term.OjtTermId,
                MilestoneType = mType,
                StartsAt = mDto.StartsAt,
                EndsAt = mDto.EndsAt,
                DescriptionText = mDto.DescriptionText,
                CreatedAt = now
            });
        }

        await _db.SaveChangesAsync(ct);
        await _cache.RemoveByPrefixAsync(RedisKeys.AiChatPrefix, ct);

        return new UpdateOjtTermResultDto(term.OjtTermId, term.TermCode, term.IsCurrent, parsedMilestones.Count);
    }

    public async Task<UpdateTermSettingsResultDto> UpdateTermSettingsAsync(int termId, UpdateTermSettingsRequest request, CancellationToken ct = default)
    {
        if (termId <= 0 || request.Settings.Count == 0)
            throw new BusinessException(400, ErrorCodes.Validation, "termId và settings không hợp lệ.");

        if (!await _db.OjtTerms.AnyAsync(t => t.OjtTermId == termId, ct))
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var schemaMap = DefaultTermSettings.ToDictionary(x => x.Code, x => x);
        var existing = await _db.TermSettings.Where(s => s.OjtTermId == termId).ToListAsync(ct);
        var updatedList = new List<TermSettingDto>();
        var now = DateTime.UtcNow;

        foreach (var entry in request.Settings)
        {
            var code = entry.SettingCode.Trim().ToUpperInvariant();
            if (!schemaMap.TryGetValue(code, out var schema))
                throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, $"Mã tham số '{code}' không tồn tại.");

            Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(schema.Type, entry.SettingValue);
            ValidateTermSettingRange(code, entry.SettingValue);

            var row = existing.FirstOrDefault(x => x.SettingCode == code);
            if (row is null)
            {
                row = new TermSetting
                {
                    OjtTermId = termId,
                    SettingCode = code,
                    SettingValue = entry.SettingValue.Trim(),
                    ValueType = schema.Type,
                    DescriptionText = entry.DescriptionText ?? schema.Desc,
                    CreatedAt = now
                };
                _db.TermSettings.Add(row);
            }
            else
            {
                row.SettingValue = entry.SettingValue.Trim();
                if (entry.DescriptionText is not null) row.DescriptionText = entry.DescriptionText.Trim();
                row.UpdatedAt = now;
            }
            updatedList.Add(new TermSettingDto(row.SettingCode, row.SettingValue, row.ValueType.ToString(), row.DescriptionText));
        }

        await _db.SaveChangesAsync(ct);
        return new UpdateTermSettingsResultDto(termId, updatedList);
    }

    public async Task<SystemConfigListDto> GetSystemConfigsAsync(string? keyword, CancellationToken ct = default)
    {
        var query = _db.SystemConfigs.AsNoTracking().Include(c => c.UpdatedByAccount).AsQueryable();
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(c => c.ConfigCode.ToLower().Contains(kw)
                                     || (c.DescriptionText != null && c.DescriptionText.ToLower().Contains(kw)));
        }

        var items = await query.OrderBy(c => c.ConfigCode)
            .Select(c => new SystemConfigItemDto(
                c.ConfigCode,
                c.ConfigValue,
                c.ValueType.ToString(),
                c.DescriptionText,
                c.UpdatedByAccount != null ? c.UpdatedByAccount.DisplayName : null,
                c.UpdatedAt))
            .ToListAsync(ct);

        return new SystemConfigListDto(items);
    }

    public async Task<UpdateSystemConfigResultDto> UpdateSystemConfigAsync(
        CurrentUserContext admin, string configCode, UpdateSystemConfigRequest request, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(configCode) || configCode.Length > 60 || string.IsNullOrWhiteSpace(request.ConfigValue))
            throw new BusinessException(400, ErrorCodes.Validation, "configCode và configValue là bắt buộc.");

        var code = configCode.Trim().ToUpperInvariant();
        var entity = await _db.SystemConfigs.FirstOrDefaultAsync(c => c.ConfigCode == code, ct)
            ?? throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy tham số cấu hình hệ thống.");

        Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(entity.ValueType, request.ConfigValue);
        ValidateSystemConfigRange(code, request.ConfigValue);

        entity.ConfigValue = request.ConfigValue.Trim();
        if (request.DescriptionText is not null) entity.DescriptionText = request.DescriptionText.Trim();
        entity.UpdatedByAccountId = admin.AccountId;
        entity.UpdatedAt = DateTime.UtcNow;

        await _db.SaveChangesAsync(ct);
        await _cache.RemoveAsync(RedisKeys.SystemConfig(code), ct);

        return new UpdateSystemConfigResultDto(entity.ConfigCode, entity.ConfigValue, entity.ValueType.ToString(), entity.UpdatedByAccountId, entity.UpdatedAt);
    }

    public async Task<ImportEligibleStudentsResultDto> ImportEligibleStudentsAsync(
        int termId, Stream? fileStream, string? fileName, string source, bool issueFeidAccounts, CancellationToken ct = default)
    {
        if (termId <= 0)
            throw new BusinessException(400, ErrorCodes.Validation, "termId không hợp lệ.");

        if (!await _db.OjtTerms.AnyAsync(t => t.OjtTermId == termId, ct))
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        var rows = await _fapGateway.ParseEligibleStudentsAsync(fileStream, fileName, source, ct);
        var minLen = await _config.GetSystemIntAsync("FEID_PASSWORD_MIN_LENGTH", 8, ct);
        var majors = await _db.Majors.AsNoTracking().ToDictionaryAsync(m => m.MajorCode.ToUpper(), m => m.MajorId, ct);

        int imported = 0, issuedFeid = 0, ineligible = 0;
        var skipped = new List<SkippedImportItemDto>();
        var emailsToNotify = new List<(string Email, string FullName, string Username, string TempPass)>();
        var now = DateTime.UtcNow;

        foreach (var row in rows)
        {
            if (string.IsNullOrWhiteSpace(row.StudentCode) || string.IsNullOrWhiteSpace(row.Email) || !row.Email.Contains('@'))
            {
                skipped.Add(new SkippedImportItemDto(row.RowNumber, row.StudentCode, "Thiếu MSSV hoặc email không hợp lệ."));
                continue;
            }

            if (!majors.TryGetValue(row.MajorCode.Trim().ToUpperInvariant(), out var majorId))
            {
                skipped.Add(new SkippedImportItemDto(row.RowNumber, row.StudentCode, $"Mã ngành '{row.MajorCode}' không tồn tại."));
                continue;
            }

            var codeUpper = row.StudentCode.Trim().ToUpperInvariant();
            var emailLower = row.Email.Trim().ToLowerInvariant();

            var existingAccount = await _db.Accounts.FirstOrDefaultAsync(a => a.Email.ToLower() == emailLower && a.DeletedAt == null, ct);
            if (existingAccount is not null && existingAccount.AccountRole != AccountRole.STUDENT)
            {
                skipped.Add(new SkippedImportItemDto(row.RowNumber, codeUpper, "Email đã gắn với tài khoản vai trò khác."));
                continue;
            }

            var existingProfile = await _db.StudentProfiles.FirstOrDefaultAsync(p => p.StudentCode.ToUpper() == codeUpper && p.DeletedAt == null, ct);
            if (existingProfile is not null && existingAccount is not null && existingProfile.AccountId != existingAccount.AccountId)
            {
                skipped.Add(new SkippedImportItemDto(row.RowNumber, codeUpper, "MSSV đã gắn với tài khoản khác."));
                continue;
            }

            var isEligible = row.EligibilityStatus == "ELIGIBLE";

            if (existingAccount is null && isEligible && issueFeidAccounts)
            {
                var tempPass = AuthService.GenerateRandomPassword(minLen);
                existingAccount = new Account
                {
                    Email = row.Email.Trim(),
                    DisplayName = row.FullName.Trim(),
                    LoginProvider = LoginProvider.FEID,
                    FeidUsername = codeUpper,
                    PasswordHash = BCrypt.Net.BCrypt.HashPassword(tempPass),
                    IsPasswordChangeRequired = true,
                    AccountRole = AccountRole.STUDENT,
                    AccountStatus = AccountStatus.ACTIVE,
                    CreatedAt = now
                };
                _db.Accounts.Add(existingAccount);
                await _db.SaveChangesAsync(ct);

                emailsToNotify.Add((existingAccount.Email, existingAccount.DisplayName, codeUpper, tempPass));
                issuedFeid++;
            }
            else if (existingAccount is null)
            {
                skipped.Add(new SkippedImportItemDto(row.RowNumber, codeUpper, "Sinh viên chưa có tài khoản và không đủ điều kiện cấp FEID."));
                continue;
            }

            if (existingProfile is null)
            {
                existingProfile = new StudentProfile
                {
                    AccountId = existingAccount.AccountId,
                    MajorId = majorId,
                    StudentCode = codeUpper,
                    FullName = row.FullName.Trim(),
                    CreatedAt = now
                };
                _db.StudentProfiles.Add(existingProfile);
                await _db.SaveChangesAsync(ct);
            }
            else
            {
                existingProfile.MajorId = majorId;
                existingProfile.FullName = row.FullName.Trim();
                existingProfile.UpdatedAt = now;
            }

            var enrollment = await _db.TermEnrollments
                .FirstOrDefaultAsync(e => e.StudentProfileId == existingProfile.StudentProfileId && e.OjtTermId == termId, ct);

            if (enrollment is null)
            {
                enrollment = new TermEnrollment
                {
                    StudentProfileId = existingProfile.StudentProfileId,
                    OjtTermId = termId,
                    EnrollmentStatus = isEligible ? EnrollmentStatus.ELIGIBLE : EnrollmentStatus.INELIGIBLE,
                    HasAttendedOrientation = row.HasAttendedOrientation,
                    EligibilityNote = isEligible ? null : (row.EligibilityNote ?? "Không đủ điều kiện từ FAP"),
                    EligibilitySyncedAt = now,
                    CreatedAt = now
                };
                _db.TermEnrollments.Add(enrollment);
            }
            else
            {
                enrollment.HasAttendedOrientation = row.HasAttendedOrientation;
                enrollment.EligibilitySyncedAt = now;
                enrollment.UpdatedAt = now;

                if (isEligible)
                {
                    if (enrollment.EnrollmentStatus == EnrollmentStatus.INELIGIBLE)
                        enrollment.EnrollmentStatus = EnrollmentStatus.ELIGIBLE;
                    enrollment.EligibilityNote = null;
                }
                else
                {
                    enrollment.EnrollmentStatus = EnrollmentStatus.INELIGIBLE;
                    enrollment.EligibilityNote = row.EligibilityNote ?? "Không đủ điều kiện từ FAP";

                    var activeApps = await _db.Applications
                        .Where(a => a.TermEnrollmentId == enrollment.TermEnrollmentId
                                    && Br02MaxConcurrentApplicationsRule.ActiveStatuses.Contains(a.ApplicationStatus))
                        .ToListAsync(ct);
                    foreach (var app in activeApps)
                    {
                        var prev = app.ApplicationStatus;
                        app.ApplicationStatus = ApplicationStatus.CANCELLED;
                        app.UpdatedAt = now;
                        _db.ApplicationStatusHistories.Add(new ApplicationStatusHistory
                        {
                            ApplicationId = app.ApplicationId,
                            FromStatus = prev,
                            ToStatus = ApplicationStatus.CANCELLED,
                            ChangedByAccountId = null,
                            ChangeReason = "Đồng bộ FAP chuyển sang INELIGIBLE",
                            ChangedAt = now
                        });
                    }
                }
            }

            if (!isEligible) ineligible++;
            imported++;
        }

        await _db.SaveChangesAsync(ct);

        foreach (var item in emailsToNotify)
        {
            await _emailSender.SendAsync(
                item.Email,
                "SmartOJT - Cấp tài khoản FEID tham gia OJT",
                $"<p>Chào {item.FullName},</p><p>Tài khoản FEID của bạn là <b>{item.Username}</b>, mật khẩu khởi tạo: <code>{item.TempPass}</code></p>",
                ct);
        }

        return new ImportEligibleStudentsResultDto(termId, imported, issuedFeid, ineligible, skipped.Count, skipped);
    }

    public async Task<PagedResult<TermEnrollmentItemDto>> ListTermEnrollmentsAsync(
        int termId, int page, int pageSize, string? status, int? majorId, string? keyword, CancellationToken ct = default)
    {
        if (termId <= 0 || page < 1 || pageSize is < 1 or > 100)
            throw new BusinessException(400, ErrorCodes.Validation, "Tham số truy vấn không hợp lệ.");

        if (!await _db.OjtTerms.AnyAsync(t => t.OjtTermId == termId, ct))
            throw new BusinessException(404, ErrorCodes.NotFound, "Không tìm thấy kỳ OJT.");

        EnrollmentStatus? parsedStatus = null;
        if (!string.IsNullOrWhiteSpace(status))
        {
            if (!Enum.TryParse<EnrollmentStatus>(status, true, out var s))
                throw new BusinessException(400, ErrorCodes.Validation, "status không hợp lệ.");
            parsedStatus = s;
        }

        var query = _db.TermEnrollments.AsNoTracking().Where(e => e.OjtTermId == termId);
        if (parsedStatus.HasValue) query = query.Where(e => e.EnrollmentStatus == parsedStatus.Value);
        if (majorId.HasValue && majorId.Value > 0) query = query.Where(e => e.StudentProfile.MajorId == majorId.Value);
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var kw = keyword.Trim().ToLower();
            query = query.Where(e =>
                e.StudentProfile.StudentCode.ToLower().Contains(kw)
                || e.StudentProfile.FullName.ToLower().Contains(kw)
                || e.StudentProfile.Account.Email.ToLower().Contains(kw));
        }

        var total = await query.CountAsync(ct);
        var items = await query
            .OrderBy(e => e.StudentProfile.StudentCode)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .Select(e => new TermEnrollmentItemDto(
                e.TermEnrollmentId,
                e.StudentProfileId,
                e.StudentProfile.StudentCode,
                e.StudentProfile.FullName,
                e.StudentProfile.Account.Email,
                e.StudentProfile.Major.MajorCode,
                e.EnrollmentStatus.ToString(),
                e.HasAttendedOrientation,
                e.EligibilityNote,
                e.EligibilitySyncedAt,
                e.PlacedApplication != null ? e.PlacedApplication.JobPosting.Organization.OrganizationName : null,
                e.PlacedAt,
                e.TuitionPaid,
                e.CreditPercent))
            .ToListAsync(ct);

        var totalPages = (int)Math.Ceiling(total / (double)pageSize);
        return new PagedResult<TermEnrollmentItemDto>(items, page, pageSize, total, totalPages);
    }

    private static List<(MilestoneType Type, TermMilestoneDto Dto)> ParseAndValidateMilestones(IReadOnlyList<TermMilestoneDto> milestones)
    {
        var seen = new HashSet<MilestoneType>();
        var list = new List<(MilestoneType, TermMilestoneDto)>();
        foreach (var m in milestones)
        {
            if (!Enum.TryParse<MilestoneType>(m.MilestoneType, true, out var mType) || !seen.Add(mType))
                throw new BusinessException(400, ErrorCodes.Validation, $"Mốc thời gian '{m.MilestoneType}' không hợp lệ hoặc bị trùng.");
            if (m.EndsAt.HasValue && m.EndsAt.Value < m.StartsAt)
                throw new BusinessException(400, ErrorCodes.Validation, $"Mốc {mType} có EndsAt < StartsAt.");
            list.Add((mType, m));
        }
        return list;
    }

    private static void ValidateTermSettingRange(string code, string raw)
    {
        if (code == "MAX_CONCURRENT_APPLICATIONS" && int.Parse(raw, CultureInfo.InvariantCulture) < 1)
            throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, "MAX_CONCURRENT_APPLICATIONS phải >= 1.");
        if (code == "MIN_CREDIT_PERCENTAGE")
        {
            var d = decimal.Parse(raw, CultureInfo.InvariantCulture);
            if (d is < 0 or > 100)
                throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, "MIN_CREDIT_PERCENTAGE phải từ 0 đến 100.");
        }
    }

    private static void ValidateSystemConfigRange(string code, string raw)
    {
        if (code is "MIN_ACTIVE_ADMIN_ACCOUNTS" or "LOGIN_MAX_FAILED_ATTEMPTS" or "LOGIN_LOCKOUT_MINUTES" or "AI_CALL_TIMEOUT_SECONDS"
            && int.Parse(raw, CultureInfo.InvariantCulture) < 1)
            throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, $"{code} phải >= 1.");

        if (code == "RAG_MIN_SIMILARITY_SCORE")
        {
            var d = decimal.Parse(raw, CultureInfo.InvariantCulture);
            if (d is < 0 or > 1)
                throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, "RAG_MIN_SIMILARITY_SCORE phải từ 0 đến 1.");
        }
    }
}
