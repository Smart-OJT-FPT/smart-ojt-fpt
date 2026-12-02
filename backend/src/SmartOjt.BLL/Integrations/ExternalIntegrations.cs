using SmartOjt.BLL.Interfaces;

namespace SmartOjt.BLL.Integrations;

/// <summary>
/// Các lớp tích hợp dịch vụ ngoài (plan/6 §4, docs/05 §1.1):
/// Google OAuth 2.0, Cloudinary, Gmail SMTP, FAP (giả lập), AI-Service (HTTP + X-Internal-Key).
/// </summary>
public class GoogleAuthVerifier : IGoogleAuthVerifier
{
    public Task<(string SubjectId, string Email, string DisplayName)> VerifyIdTokenAsync(
        string idToken, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("Google OAuth ID token verification is not yet implemented.");
}

public class CloudinaryStorage : IFileStorage
{
    public Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("Cloudinary PDF upload is not yet implemented.");

    public Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("Cloudinary signed URL generation is not yet implemented.");
}

public class GmailSmtpSender : IEmailSender
{
    public Task SendAsync(string toEmail, string subject, string bodyHtml, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("Gmail SMTP sender is not yet implemented.");
}

public class FapGateway : IFapGateway
{
    public Task<IReadOnlyList<object>> ParseEligibleStudentsAsync(Stream fileStream, string fileName, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("FAP simulated import parser is not yet implemented.");

    public Task<byte[]> ExportOjtResultsAsync(int termId, CancellationToken cancellationToken = default)
        => throw new NotImplementedException("FAP simulated result exporter is not yet implemented.");
}

public class AiServiceClient : IAiClient
{
    public Task<TResponse> PostInternalAsync<TRequest, TResponse>(
        string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
        => throw new NotImplementedException($"AI-Service internal call ({internalPath}) is not yet implemented.");
}
