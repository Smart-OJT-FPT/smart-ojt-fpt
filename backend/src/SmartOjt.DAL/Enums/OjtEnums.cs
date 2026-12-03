// Nguồn: docs/06. Logical Data Model Specification.docx (Phần 3 CHECK constraints) & appendix_data_01.py (APPX_B)
namespace SmartOjt.DAL.Enums;

public enum AccountRole { STUDENT, RECRUITER, ADMIN }
public enum AccountStatus { ACTIVE, LOCKED, PENDING }
public enum LoginProvider { GOOGLE, FEID }
public enum OrganizationApprovalStatus { PENDING, APPROVED, REJECTED, SUSPENDED }
public enum OrganizationMemberRole { OWNER, RECRUITER, INTERVIEWER }
public enum MilestoneType { ORIENTATION, REGISTRATION_OPEN, REGISTRATION_CLOSE, INTERVIEW_PERIOD, OFFER_DEADLINE, OJT_START, OJT_END }
public enum ConfigValueType { INT, DECIMAL, TEXT, BOOL }
public enum EnrollmentStatus { ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE }
public enum PostingStatus { DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED }
public enum WorkMode { ONSITE, HYBRID, ONLINE }

public enum ApplicationStatus
{
    SUBMITTED,
    UNDER_REVIEW,
    SHORTLISTED,
    REJECTED,
    INTERVIEW_SCHEDULED,
    INTERVIEWED_PASSED,
    INTERVIEWED_FAILED,
    OFFERED,
    ACCEPTED,
    DECLINED,
    EXPIRED,
    CANCELLED,
    VOIDED,
    WITHDRAWN
}

public enum InterviewFormat { ONSITE, ONLINE }
public enum InterviewStatus { PROPOSED, CONFIRMED, RESCHEDULE_REQUESTED, CANCELLED, COMPLETED }
public enum InterviewResult { PASSED, FAILED }
public enum OfferStatus { OFFERED, ACCEPTED, DECLINED, EXPIRED, WITHDRAWN }

public enum AiAnalysisType
{
    CV_COACH,
    EVIDENCE_MATCH,
    JD_REVIEW,
    GITHUB_VERIFY,
    INTERVIEW_GUIDE,
    RESCHEDULE_SUGGEST,
    FEEDBACK_EMAIL
}

public enum AiAnalysisItemType
{
    EVIDENCE_HIGHLIGHT,
    MISSING_SKILL,
    QUESTION,
    RUBRIC_CRITERION,
    SUGGESTED_SLOT,
    REWRITE_TIP
}

public enum AiReviewStatus { DRAFT, APPROVED, REJECTED }
public enum KnowledgeDocumentType { REGULATION, FAQ, ANNOUNCEMENT, ORGANIZATION }
public enum ConfidenceLevel { HIGH, MEDIUM, LOW }
public enum ChatSenderRole { STUDENT, BOT, ADMIN }
public enum ChatFeedbackRating { HELPFUL, NOT_CORRECT }
public enum ChatHandlingStatus { PENDING, ANSWERED, CLOSED }
public enum NotificationChannel { IN_APP, EMAIL, PUSH }
public enum NotificationDeliveryStatus { PENDING, SENT, FAILED }
public enum CvExtractionMethod { AI_EXTRACTED, MANUAL }
public enum PanelRole { LEAD, MEMBER }

public enum ProposalConditionType { ACTIVE_PROJECT, VNR500_OR_MNC }
public enum EnterpriseProposalStatus
{
    DRAFT,
    SUBMITTED,
    NEED_SUPPLEMENT,
    APPROVED_PENDING_HARDCOPY,
    COMPLETED,
    REJECTED,
    WITHDRAWN
}
public enum ProposalDocumentType { PROPOSAL_FORM, MOU, EVIDENCE }
