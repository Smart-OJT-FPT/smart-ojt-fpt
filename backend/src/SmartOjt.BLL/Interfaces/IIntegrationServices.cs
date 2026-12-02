namespace SmartOjt.BLL.Interfaces;

// Nguồn: plan/6. Sourcecode Structure/README.md §4 (BLL/Interfaces) & catalog_fn.py

public interface IGoogleAuthVerifier
{
    Task<(string SubjectId, string Email, string DisplayName)> VerifyIdTokenAsync(string idToken, CancellationToken cancellationToken = default);
}

public interface IFileStorage
{
    Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default);
    Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default);
}

public interface IEmailSender
{
    Task SendAsync(string toEmail, string subject, string bodyHtml, CancellationToken cancellationToken = default);
}

public interface IFapGateway
{
    Task<IReadOnlyList<object>> ParseEligibleStudentsAsync(Stream fileStream, string fileName, CancellationToken cancellationToken = default);
    Task<byte[]> ExportOjtResultsAsync(int termId, CancellationToken cancellationToken = default);
}

public interface IAiClient
{
    Task<TResponse> PostInternalAsync<TRequest, TResponse>(string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default);
}
