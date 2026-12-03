using SmartOjt.BLL.StateMachines;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.UnitTests;

public class StateMachineSmokeTests
{
    [Theory]
    [InlineData(ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW, true)]
    [InlineData(ApplicationStatus.OFFERED, ApplicationStatus.ACCEPTED, true)]
    [InlineData(ApplicationStatus.SUBMITTED, ApplicationStatus.ACCEPTED, false)]
    [InlineData(ApplicationStatus.REJECTED, ApplicationStatus.OFFERED, false)]
    public void ApplicationStateMachine_ShouldEnforceValidTransitions(
        ApplicationStatus from, ApplicationStatus to, bool expected)
    {
        Assert.Equal(expected, ApplicationStateMachine.CanTransition(from, to));
    }
}
