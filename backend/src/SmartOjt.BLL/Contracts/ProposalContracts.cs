namespace SmartOjt.BLL.Contracts;

public sealed record ProposalDocumentDto(
    int ProposalDocumentId,
    string DocumentType,
    string OriginalFileName,
    string ContentType,
    long FileSizeByte,
    DateTime UploadedAt);

public sealed record ProposalDocumentSignedUrlDto(
    int ProposalDocumentId,
    string SignedUrl,
    int ExpiresInSeconds);

public sealed record EnterpriseProposalSummaryDto(
    int EnterpriseProposalId,
    int TermEnrollmentId,
    string TermCode,
    string TermName,
    string StudentCode,
    string StudentFullName,
    string? MajorName,
    string CompanyName,
    string PositionTitle,
    string ConditionType,
    bool DeferMou,
    string ProposalStatus,
    DateTime? SubmittedAt,
    DateTime? SlaDeadlineAt,
    DateTime? ReviewedAt,
    DateTime? HardcopyReceivedAt,
    int DocumentCount,
    DateTime UpdatedAt);

public sealed record EnterpriseProposalDto(
    int EnterpriseProposalId,
    int TermEnrollmentId,
    int TermId,
    string TermCode,
    string TermName,
    string StudentCode,
    string StudentFullName,
    string? MajorName,
    string? StudentPhone,
    string StudentEmail,
    string ConditionType,
    bool TimeConditionConfirmed,
    bool MouAgreementConfirmed,
    bool DeferMou,
    bool StudentCommitmentConfirmed,
    string CompanyName,
    string PositionTitle,
    string JobDescription,
    int WeeklyHours,
    string? SalaryText,
    string CompanyAddress,
    string? CompanyWebsite,
    string? CompanyNationality,
    string? CompanySize,
    string IndustryField,
    string ContactName,
    string? ContactTitle,
    string ContactPhone,
    string ContactEmail,
    string ProposalStatus,
    string? ReviewNote,
    DateTime? SubmittedAt,
    DateTime? SlaDeadlineAt,
    DateTime? ReviewedAt,
    DateTime? HardcopyReceivedAt,
    DateTime CreatedAt,
    DateTime UpdatedAt,
    IReadOnlyList<ProposalDocumentDto> Documents);

public sealed record SaveEnterpriseProposalRequest(
    string ConditionType,
    bool TimeConditionConfirmed,
    bool MouAgreementConfirmed,
    bool DeferMou,
    bool StudentCommitmentConfirmed,
    string CompanyName,
    string PositionTitle,
    string JobDescription,
    int WeeklyHours,
    string? SalaryText,
    string CompanyAddress,
    string? CompanyWebsite,
    string? CompanyNationality,
    string? CompanySize,
    string IndustryField,
    string ContactName,
    string? ContactTitle,
    string ContactPhone,
    string ContactEmail);

public sealed record AdminProposalDecisionRequest(
    string Decision,
    string? ReviewNote);
