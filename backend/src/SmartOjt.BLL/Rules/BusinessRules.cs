using System.Globalization;
using SmartOjt.BLL.Common;
using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.Rules;

/// <summary>
/// Giao diện nền cho nhóm Business Rules BR-01..BR-10 (plan/1 §4, plan/6 §4).
/// </summary>
public interface IBusinessRule
{
    string RuleCode { get; }
}

public sealed class Br01SinglePlacementRule : IBusinessRule
{
    public string RuleCode => "BR-01";

    public static void EnsureNotPlaced(EnrollmentStatus status)
    {
        if (status == EnrollmentStatus.PLACED)
            throw new BusinessException(409, ErrorCodes.AppAlreadyPlaced, "Sinh viên đã chốt vị trí OJT trong kỳ này.");
    }
}

public sealed class Br02MaxConcurrentApplicationsRule : IBusinessRule
{
    public string RuleCode => "BR-02";

    public static readonly ApplicationStatus[] ActiveStatuses =
    {
        ApplicationStatus.SUBMITTED,
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.INTERVIEW_SCHEDULED,
        ApplicationStatus.INTERVIEWED_PASSED,
        ApplicationStatus.OFFERED
    };

    public static bool IsActiveStatus(ApplicationStatus status) => ActiveStatuses.Contains(status);

    public static void EnsureWithinLimit(int currentActiveCount, int maxConcurrentApplications)
    {
        if (currentActiveCount >= maxConcurrentApplications)
            throw new BusinessException(409, ErrorCodes.AppMaxConcurrentReached,
                $"Đã đạt giới hạn tối đa {maxConcurrentApplications} đơn ứng tuyển đang hoạt động trong kỳ.");
    }
}

public sealed class Br03PostingDeadlineAndQuotaRule : IBusinessRule
{
    public string RuleCode => "BR-03";

    public static int CalculateRemainingQuota(int quotaCount, int heldOffersCount)
        => Math.Max(0, quotaCount - heldOffersCount);

    public static void EnsureEligibleForSubmission(
        OrganizationApprovalStatus orgApprovalStatus,
        PostingStatus postingStatus,
        DateTime deadlineAtUtc,
        int remainingQuota,
        DateTime nowUtc)
    {
        if (orgApprovalStatus != OrganizationApprovalStatus.APPROVED)
            throw new BusinessException(403, ErrorCodes.OrgNotApproved, "Đơn vị tiếp nhận chưa được phê duyệt.");

        if (postingStatus != PostingStatus.PUBLISHED || deadlineAtUtc < nowUtc || remainingQuota <= 0)
            throw new BusinessException(422, ErrorCodes.PosExpiredOrNoQuota,
                "Tin tuyển dụng không ở trạng thái công bố, đã quá hạn nộp hoặc hết chỉ tiêu.");
    }
}

public sealed class Br04OfferTtlAndQuotaRestoreRule : IBusinessRule
{
    public string RuleCode => "BR-04";

    public static int ResolveAndValidateTtlHours(int? requestedHours, int minTtlHours, int defaultTtlHours)
    {
        var ttl = requestedHours ?? defaultTtlHours;
        if (ttl < minTtlHours)
            throw new BusinessException(422, ErrorCodes.OfrTtlTooShort,
                $"Thời hạn phản hồi Offer tối thiểu là {minTtlHours} giờ.");
        return ttl;
    }

    public static void EnsureRespondable(OfferStatus status, DateTime expiresAtUtc, DateTime nowUtc)
    {
        if (status != OfferStatus.OFFERED)
            throw new BusinessException(422, ErrorCodes.StateInvalidTransition, "Lời mời không ở trạng thái chờ phản hồi (OFFERED).");
        if (expiresAtUtc < nowUtc)
            throw new BusinessException(410, ErrorCodes.OfrExpiredOrInactive, "Lời mời đã quá hạn phản hồi.");
    }
}

public sealed class Br05TwoWayInterviewConflictRule : IBusinessRule
{
    public string RuleCode => "BR-05";

    /// <summary>Kiểm tra giao thoa hai khoảng nửa mở [aStart, aEnd) và [bStart, bEnd).</summary>
    public static bool IntervalsOverlap(DateTime aStart, DateTime aEnd, DateTime bStart, DateTime bEnd)
        => aStart < bEnd && bStart < aEnd;
}

public sealed class Br06CrossTenantIsolationRule : IBusinessRule
{
    public string RuleCode => "BR-06";

    public static void EnsureSameOwner(int ownerId, int callerId, string message = "Bạn không có quyền truy cập tài nguyên này.")
    {
        if (ownerId != callerId)
            throw new BusinessException(403, ErrorCodes.AuthCrossTenantAccess, message);
    }
}

public sealed class Br07OrgAndPostingApprovalRule : IBusinessRule
{
    public string RuleCode => "BR-07";

    public static PostingStatus ResolvePublishTarget(bool requiresAdminApproval)
        => requiresAdminApproval ? PostingStatus.PENDING_APPROVAL : PostingStatus.PUBLISHED;
}

public sealed class Br08AiAdvisoryAndPiiMaskingRule : IBusinessRule
{
    public string RuleCode => "BR-08";

    public static bool IsValidEvidenceSpan(int? page, int? startOffset, int? endOffset)
        => page is >= 1 && startOffset is >= 0 && endOffset is not null && endOffset > startOffset;
}

public sealed class Br09DynamicConfigNoHardcodeRule : IBusinessRule
{
    public string RuleCode => "BR-09";

    public static void ValidateTypedValue(ConfigValueType valueType, string rawValue)
    {
        if (string.IsNullOrWhiteSpace(rawValue))
            throw new BusinessException(422, ErrorCodes.CfgInvalidValueType, "Giá trị cấu hình không được rỗng.");

        var valid = valueType switch
        {
            ConfigValueType.INT => int.TryParse(rawValue, NumberStyles.Integer, CultureInfo.InvariantCulture, out _),
            ConfigValueType.DECIMAL => decimal.TryParse(rawValue, NumberStyles.Any, CultureInfo.InvariantCulture, out _),
            ConfigValueType.BOOL => bool.TryParse(rawValue, out _),
            ConfigValueType.TEXT => true,
            _ => false
        };

        if (!valid)
            throw new BusinessException(422, ErrorCodes.CfgInvalidValueType,
                $"Giá trị '{rawValue}' không khớp kiểu dữ liệu {valueType}.");
    }
}

public sealed class Br10StudentEligibilityRule : IBusinessRule
{
    public string RuleCode => "BR-10";

    public static bool CanApply(EnrollmentStatus? status)
        => status is EnrollmentStatus.ELIGIBLE or EnrollmentStatus.ACTIVE;

    public static void EnsureCanApply(EnrollmentStatus? status)
    {
        if (status == EnrollmentStatus.PLACED)
            throw new BusinessException(409, ErrorCodes.AppAlreadyPlaced, "Sinh viên đã chốt vị trí OJT trong kỳ.");
        if (!CanApply(status))
            throw new BusinessException(403, ErrorCodes.StuNotEligibleOjt, "Sinh viên chưa đủ điều kiện tham gia OJT trong kỳ hiện tại.");
    }
}
