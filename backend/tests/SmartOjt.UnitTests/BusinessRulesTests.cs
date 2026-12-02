using SmartOjt.BLL.Common;
using SmartOjt.BLL.Rules;
using SmartOjt.BLL.Services;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.UnitTests;

public class BusinessRulesTests
{
    [Fact]
    public void Br01_EnsureNotPlaced_Throws409WhenPlaced()
    {
        var ex = Assert.Throws<BusinessException>(() => Br01SinglePlacementRule.EnsureNotPlaced(EnrollmentStatus.PLACED));
        Assert.Equal(409, ex.HttpStatus);
        Assert.Equal(ErrorCodes.AppAlreadyPlaced, ex.ErrorCode);
    }

    [Fact]
    public void Br02_EnsureWithinLimit_Throws409WhenReached()
    {
        var ex = Assert.Throws<BusinessException>(() => Br02MaxConcurrentApplicationsRule.EnsureWithinLimit(1, 1));
        Assert.Equal(409, ex.HttpStatus);
        Assert.Equal(ErrorCodes.AppMaxConcurrentReached, ex.ErrorCode);
    }

    [Fact]
    public void Br03_RemainingQuota_SubtractsHeldOffersAndFloorsAtZero()
    {
        Assert.Equal(3, Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(5, 2));
        Assert.Equal(0, Br03PostingDeadlineAndQuotaRule.CalculateRemainingQuota(2, 4));
    }

    [Fact]
    public void Br04_OfferTtl_Throws422WhenBelowMinimum()
    {
        Assert.Equal(72, Br04OfferTtlAndQuotaRestoreRule.ResolveAndValidateTtlHours(null, 24, 72));
        var ex = Assert.Throws<BusinessException>(() => Br04OfferTtlAndQuotaRestoreRule.ResolveAndValidateTtlHours(12, 24, 72));
        Assert.Equal(422, ex.HttpStatus);
        Assert.Equal(ErrorCodes.OfrTtlTooShort, ex.ErrorCode);
    }

    [Fact]
    public void Br05_HalfOpenIntervals_TouchDoesNotOverlap_OverlapReturnsTrue()
    {
        var t1 = new DateTime(2026, 12, 10, 9, 0, 0, DateTimeKind.Utc);
        var t2 = new DateTime(2026, 12, 10, 10, 0, 0, DateTimeKind.Utc);
        var t3 = new DateTime(2026, 12, 10, 11, 0, 0, DateTimeKind.Utc);

        Assert.False(Br05TwoWayInterviewConflictRule.IntervalsOverlap(t1, t2, t2, t3));
        Assert.True(Br05TwoWayInterviewConflictRule.IntervalsOverlap(t1, t2.AddMinutes(1), t2, t3));
    }

    [Fact]
    public void Br06_CrossTenantIsolation_Throws403OnMismatch()
    {
        Br06CrossTenantIsolationRule.EnsureSameOwner(10, 10);
        var ex = Assert.Throws<BusinessException>(() => Br06CrossTenantIsolationRule.EnsureSameOwner(10, 99));
        Assert.Equal(403, ex.HttpStatus);
        Assert.Equal(ErrorCodes.AuthCrossTenantAccess, ex.ErrorCode);
    }

    [Fact]
    public void Br07_PublishTarget_RespectsApprovalFlag()
    {
        Assert.Equal(PostingStatus.PENDING_APPROVAL, Br07OrgAndPostingApprovalRule.ResolvePublishTarget(true));
        Assert.Equal(PostingStatus.PUBLISHED, Br07OrgAndPostingApprovalRule.ResolvePublishTarget(false));
    }

    [Fact]
    public void Br08_EvidenceSpan_ValidatesPageAndOffsets()
    {
        Assert.True(Br08AiAdvisoryAndPiiMaskingRule.IsValidEvidenceSpan(1, 0, 25));
        Assert.False(Br08AiAdvisoryAndPiiMaskingRule.IsValidEvidenceSpan(0, 0, 25));
        Assert.False(Br08AiAdvisoryAndPiiMaskingRule.IsValidEvidenceSpan(1, 30, 30));
    }

    [Fact]
    public void Br09_ValidateTypedValue_Throws422OnTypeMismatch()
    {
        Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(ConfigValueType.INT, "42");
        Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(ConfigValueType.BOOL, "true");
        var ex = Assert.Throws<BusinessException>(() => Br09DynamicConfigNoHardcodeRule.ValidateTypedValue(ConfigValueType.INT, "abc"));
        Assert.Equal(422, ex.HttpStatus);
        Assert.Equal(ErrorCodes.CfgInvalidValueType, ex.ErrorCode);
    }

    [Fact]
    public void Br10_Eligibility_AllowsOnlyEligibleOrActive()
    {
        Assert.True(Br10StudentEligibilityRule.CanApply(EnrollmentStatus.ELIGIBLE));
        Assert.True(Br10StudentEligibilityRule.CanApply(EnrollmentStatus.ACTIVE));
        Assert.False(Br10StudentEligibilityRule.CanApply(EnrollmentStatus.INELIGIBLE));
        Assert.False(Br10StudentEligibilityRule.CanApply(EnrollmentStatus.PLACED));
    }

    [Fact]
    public void AuthPasswordPolicy_EnforcesMinLengthLettersAndDigits()
    {
        Assert.True(AuthService.IsStrongPassword("Abc12345", 8));
        Assert.False(AuthService.IsStrongPassword("abcdefgh", 8));
        Assert.False(AuthService.IsStrongPassword("12345678", 8));
        Assert.False(AuthService.IsStrongPassword("Abc12", 8));

        var randomPwd = AuthService.GenerateRandomPassword(10);
        Assert.True(AuthService.IsStrongPassword(randomPwd, 10));
    }
}
