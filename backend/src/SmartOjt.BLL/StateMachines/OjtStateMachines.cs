using SmartOjt.DAL.Enums;

namespace SmartOjt.BLL.StateMachines;

/// <summary>
/// Máy trạng thái chuẩn hóa theo docs/01. Business Rules.docx Phụ lục B (appendix_data_01.py APPX_B)
/// và docs/06. Logical Data Model Specification.docx.
/// </summary>
public static class ApplicationStateMachine
{
    private static readonly IReadOnlyDictionary<ApplicationStatus, ApplicationStatus[]> AllowedTransitions =
        new Dictionary<ApplicationStatus, ApplicationStatus[]>
        {
            [ApplicationStatus.SUBMITTED] = new[]
            {
                ApplicationStatus.UNDER_REVIEW,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            },
            [ApplicationStatus.UNDER_REVIEW] = new[]
            {
                ApplicationStatus.SHORTLISTED,
                ApplicationStatus.REJECTED,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            },
            [ApplicationStatus.SHORTLISTED] = new[]
            {
                ApplicationStatus.INTERVIEW_SCHEDULED,
                ApplicationStatus.REJECTED,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            },
            [ApplicationStatus.INTERVIEW_SCHEDULED] = new[]
            {
                ApplicationStatus.INTERVIEWED_PASSED,
                ApplicationStatus.INTERVIEWED_FAILED,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            },
            [ApplicationStatus.INTERVIEWED_PASSED] = new[]
            {
                ApplicationStatus.OFFERED,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            },
            [ApplicationStatus.OFFERED] = new[]
            {
                ApplicationStatus.ACCEPTED,
                ApplicationStatus.DECLINED,
                ApplicationStatus.EXPIRED,
                ApplicationStatus.WITHDRAWN,
                ApplicationStatus.CANCELLED,
                ApplicationStatus.VOIDED
            }
        };

    public static bool CanTransition(ApplicationStatus from, ApplicationStatus to)
        => AllowedTransitions.TryGetValue(from, out var nexts) && nexts.Contains(to);
}

public static class InterviewStateMachine
{
    public static bool CanTransition(InterviewStatus from, InterviewStatus to) => (from, to) switch
    {
        (InterviewStatus.PROPOSED, InterviewStatus.CONFIRMED) => true,
        (InterviewStatus.PROPOSED, InterviewStatus.RESCHEDULE_REQUESTED) => true,
        (InterviewStatus.PROPOSED, InterviewStatus.CANCELLED) => true,
        (InterviewStatus.RESCHEDULE_REQUESTED, InterviewStatus.CANCELLED) => true,
        (InterviewStatus.CONFIRMED, InterviewStatus.COMPLETED) => true,
        (InterviewStatus.CONFIRMED, InterviewStatus.CANCELLED) => true,
        _ => false
    };
}

public static class OfferStateMachine
{
    public static bool CanTransition(OfferStatus from, OfferStatus to) => (from, to) switch
    {
        (OfferStatus.OFFERED, OfferStatus.ACCEPTED) => true,
        (OfferStatus.OFFERED, OfferStatus.DECLINED) => true,
        (OfferStatus.OFFERED, OfferStatus.EXPIRED) => true,
        (OfferStatus.OFFERED, OfferStatus.WITHDRAWN) => true,
        _ => false
    };
}

public static class JobPostingStateMachine
{
    public static bool CanTransition(PostingStatus from, PostingStatus to, bool requiresAdminApproval) => (from, to) switch
    {
        (PostingStatus.DRAFT, PostingStatus.PENDING_APPROVAL) => requiresAdminApproval,
        (PostingStatus.DRAFT, PostingStatus.PUBLISHED) => !requiresAdminApproval,
        (PostingStatus.PENDING_APPROVAL, PostingStatus.PUBLISHED) => true,
        (PostingStatus.PENDING_APPROVAL, PostingStatus.DRAFT) => true,
        (PostingStatus.PUBLISHED, PostingStatus.CLOSED) => true,
        _ => false
    };
}
