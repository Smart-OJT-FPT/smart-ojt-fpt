namespace SmartOjt.BLL.Interfaces;

public sealed record GoogleUserPayload(string SubjectId, string Email, string DisplayName, bool EmailVerified);

public sealed record FapEligibleRow(
    int RowNumber,
    string StudentCode,
    string FullName,
    string Email,
    string MajorCode,
    string EligibilityStatus,
    string? EligibilityNote,
    bool HasAttendedOrientation);

public sealed record FapExportRow(
    string StudentCode,
    string FullName,
    string TermCode,
    string EnrollmentStatus,
    string? OrganizationName,
    string? PostingTitle,
    DateTime? PlacedAt);

public interface IGoogleAuthVerifier
{
    Task<GoogleUserPayload> VerifyIdTokenAsync(string idToken, CancellationToken cancellationToken = default);
}

public interface IFileStorage
{
    Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default);
    Task<string> UploadDocumentAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default);
    Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default);
}

public interface IEmailSender
{
    Task SendAsync(string toEmail, string subject, string bodyHtml, CancellationToken cancellationToken = default);
}

public interface IFapGateway
{
    Task<IReadOnlyList<FapEligibleRow>> ParseEligibleStudentsAsync(Stream? fileStream, string? fileName, string source, CancellationToken cancellationToken = default);
    Task<byte[]> ExportOjtResultsAsync(string termCode, string format, IReadOnlyList<FapExportRow> rows, CancellationToken cancellationToken = default);
}

public interface IAiClient
{
    Task<TResponse> PostInternalAsync<TRequest, TResponse>(string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default);
    Task<(byte[] Bytes, string? HighlightPage, string? HighlightCount)> PostInternalPdfAsync<TRequest>(string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default);
    Task<TResponse> PostInternalMultipartAsync<TResponse>(string internalPath, byte[] fileBytes, string fileFieldName, string fileName, string contentType, IReadOnlyDictionary<string, string> formFields, int timeoutSeconds, CancellationToken cancellationToken = default);
}
