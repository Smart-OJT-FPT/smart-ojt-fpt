namespace SmartOjt.BLL.Rules;

/// <summary>
/// Giao diện nền cho nhóm Business Rules BR-01..BR-10 (plan/1 §4, plan/6 §4).
/// Mỗi rule tách thành class riêng để unit test độc lập.
/// </summary>
public interface IBusinessRule
{
    string RuleCode { get; }
}

public sealed class Br01SinglePlacementRule : IBusinessRule { public string RuleCode => "BR-01"; }
public sealed class Br02MaxConcurrentApplicationsRule : IBusinessRule { public string RuleCode => "BR-02"; }
public sealed class Br03PostingDeadlineAndQuotaRule : IBusinessRule { public string RuleCode => "BR-03"; }
public sealed class Br04OfferTtlAndQuotaRestoreRule : IBusinessRule { public string RuleCode => "BR-04"; }
public sealed class Br05TwoWayInterviewConflictRule : IBusinessRule { public string RuleCode => "BR-05"; }
public sealed class Br06CrossTenantIsolationRule : IBusinessRule { public string RuleCode => "BR-06"; }
public sealed class Br07OrgAndPostingApprovalRule : IBusinessRule { public string RuleCode => "BR-07"; }
public sealed class Br08AiAdvisoryAndPiiMaskingRule : IBusinessRule { public string RuleCode => "BR-08"; }
public sealed class Br09DynamicConfigNoHardcodeRule : IBusinessRule { public string RuleCode => "BR-09"; }
public sealed class Br10StudentEligibilityRule : IBusinessRule { public string RuleCode => "BR-10"; }
