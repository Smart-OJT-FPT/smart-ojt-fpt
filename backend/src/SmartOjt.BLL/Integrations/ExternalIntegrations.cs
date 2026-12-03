using System.Net;
using System.Net.Http.Json;
using System.Net.Mail;
using System.Security.Cryptography;
using System.Text;
using CloudinaryDotNet;
using CloudinaryDotNet.Actions;
using Google.Apis.Auth;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.BLL.Integrations;

public class GoogleAuthVerifier : IGoogleAuthVerifier
{
    private readonly IConfiguration _config;

    public GoogleAuthVerifier(IConfiguration config) => _config = config;

    public async Task<GoogleUserPayload> VerifyIdTokenAsync(string idToken, CancellationToken cancellationToken = default)
    {
        if (string.IsNullOrWhiteSpace(idToken))
            throw new BusinessException(401, ErrorCodes.AuthInvalidGoogleToken, "Google ID Token không hợp lệ.");

        try
        {
            var clientId = _config["Google:ClientId"];
            var settings = string.IsNullOrWhiteSpace(clientId)
                ? new GoogleJsonWebSignature.ValidationSettings()
                : new GoogleJsonWebSignature.ValidationSettings { Audience = new[] { clientId } };

            var payload = await GoogleJsonWebSignature.ValidateAsync(idToken, settings);
            if (!payload.EmailVerified || string.IsNullOrWhiteSpace(payload.Email))
                throw new BusinessException(401, ErrorCodes.AuthInvalidGoogleToken, "Email Google chưa được xác thực.");

            return new GoogleUserPayload(payload.Subject, payload.Email.Trim(), payload.Name ?? payload.Email, payload.EmailVerified);
        }
        catch (BusinessException)
        {
            throw;
        }
        catch (Exception)
        {
            throw new BusinessException(401, ErrorCodes.AuthInvalidGoogleToken, "Google ID Token không hợp lệ hoặc đã hết hạn.");
        }
    }
}

public class CloudinaryStorage : IFileStorage
{
    private readonly IConfiguration _config;

    public CloudinaryStorage(IConfiguration config) => _config = config;

    private Cloudinary CreateClient()
    {
        var url = _config["Cloudinary:Url"];
        if (!string.IsNullOrWhiteSpace(url))
            return new Cloudinary(url) { Api = { Secure = true } };

        var cloudName = _config["Cloudinary:CloudName"];
        var apiKey = _config["Cloudinary:ApiKey"];
        var apiSecret = _config["Cloudinary:ApiSecret"];
        if (!string.IsNullOrWhiteSpace(cloudName) && !string.IsNullOrWhiteSpace(apiKey) && !string.IsNullOrWhiteSpace(apiSecret))
            return new Cloudinary(new Account(cloudName, apiKey, apiSecret)) { Api = { Secure = true } };

        throw new BusinessException(502, ErrorCodes.FileStorageUnavailable, "Cloudinary chưa được cấu hình ở máy local.");
    }

    public async Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
        => await UploadRawInternalAsync(fileStream, fileName, folder, cancellationToken);

    public async Task<string> UploadDocumentAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
        => await UploadRawInternalAsync(fileStream, fileName, folder, cancellationToken);

    private async Task<string> UploadRawInternalAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken)
    {
        try
        {
            var client = CreateClient();
            var publicId = $"{folder.Trim('/')}/{Guid.NewGuid():N}_{Path.GetFileNameWithoutExtension(fileName)}";
            var uploadParams = new RawUploadParams
            {
                File = new FileDescription(fileName, fileStream),
                PublicId = publicId,
                Type = "authenticated",
                Overwrite = false
            };

            var result = await client.UploadAsync(uploadParams);
            if (result.Error is not null || string.IsNullOrWhiteSpace(result.PublicId))
                throw new BusinessException(502, ErrorCodes.FileStorageUnavailable, result.Error?.Message ?? "Không thể tải tệp lên Cloudinary.");

            return result.PublicId;
        }
        catch (BusinessException)
        {
            throw;
        }
        catch (Exception ex)
        {
            throw new BusinessException(502, ErrorCodes.FileStorageUnavailable, $"Lỗi lưu trữ tệp: {ex.Message}");
        }
    }

    public Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default)
    {
        try
        {
            var client = CreateClient();
            var acc = client.Api.Account;
            var ts = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            var exp = ts + Math.Max(60, ttlSeconds);

            // Cloudinary raw/authenticated CDN URL bị 401 ACL nếu gắn ?exp=... hoặc bị chặn delivery;
            // endpoint chính thức /raw/download?expires_at=...&signature=... hoạt động ổn định và có hạn TTL thật.
            var toSign = $"attachment=false&expires_at={exp}&public_id={storagePath}&timestamp={ts}&type=authenticated{acc.ApiSecret}";
            var hashBytes = System.Security.Cryptography.SHA1.HashData(Encoding.UTF8.GetBytes(toSign));
            var sig = Convert.ToHexString(hashBytes).ToLowerInvariant();

            var url = $"https://api.cloudinary.com/v1_1/{Uri.EscapeDataString(acc.Cloud)}/raw/download"
                + $"?api_key={Uri.EscapeDataString(acc.ApiKey)}"
                + $"&attachment=false"
                + $"&expires_at={exp}"
                + $"&public_id={Uri.EscapeDataString(storagePath)}"
                + $"&signature={sig}"
                + $"&timestamp={ts}"
                + $"&type=authenticated";
            return Task.FromResult(url);
        }
        catch (BusinessException)
        {
            throw;
        }
        catch (Exception ex)
        {
            throw new BusinessException(502, ErrorCodes.FileStorageUnavailable, $"Không thể tạo Signed URL: {ex.Message}");
        }
    }
}

/// <summary>Lưu PDF trên đĩa cục bộ khi chưa cấu hình Cloudinary; phát qua URL ký HMAC có hạn (BR-AUTH-005).</summary>
public class LocalFileStorage : IFileStorage
{
    private readonly string _root;
    private readonly byte[] _key;
    private readonly string _publicBase;

    public LocalFileStorage(IConfiguration config)
    {
        _root = Path.GetFullPath(config["Storage:LocalPath"] ?? Path.Combine(Directory.GetCurrentDirectory(), "storage"));
        Directory.CreateDirectory(_root);
        _key = Encoding.UTF8.GetBytes(config["Jwt:Secret"] is { Length: > 0 } s ? s : "dev-signing-key-change-me-please-32b");
        _publicBase = (config["Storage:PublicBaseUrl"] ?? "http://localhost:5000").TrimEnd('/');
    }

    public Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
        => UploadLocalInternalAsync(fileStream, folder, ".pdf", cancellationToken);

    public Task<string> UploadDocumentAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
        => UploadLocalInternalAsync(fileStream, folder, Path.GetExtension(fileName) is { Length: > 0 } ext ? ext : ".pdf", cancellationToken);

    private async Task<string> UploadLocalInternalAsync(Stream fileStream, string folder, string ext, CancellationToken cancellationToken)
    {
        try
        {
            var rel = $"{folder.Trim('/')}/{Guid.NewGuid():N}{ext}";
            var full = Path.Combine(_root, rel);
            Directory.CreateDirectory(Path.GetDirectoryName(full)!);
            await using var fs = File.Create(full);
            await fileStream.CopyToAsync(fs, cancellationToken);
            return rel;
        }
        catch (IOException)
        {
            throw new BusinessException(502, ErrorCodes.FileStorageUnavailable, "Không thể lưu hoặc truy cập tệp lúc này.");
        }
    }

    public Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default)
    {
        var exp = DateTimeOffset.UtcNow.AddSeconds(ttlSeconds).ToUnixTimeSeconds();
        var sig = Sign(storagePath, exp);
        return Task.FromResult($"{_publicBase}/api/v1/files/cv?path={Uri.EscapeDataString(storagePath)}&exp={exp}&sig={sig}");
    }

    public string? ResolveSigned(string path, long exp, string sig)
    {
        if (DateTimeOffset.UtcNow.ToUnixTimeSeconds() > exp) return null;
        if (!CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(Sign(path, exp)), Encoding.ASCII.GetBytes(sig ?? ""))) return null;
        var full = Path.GetFullPath(Path.Combine(_root, path));
        if (!full.StartsWith(_root, StringComparison.Ordinal)) return null;
        if (!File.Exists(full))
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(full)!);
                File.WriteAllBytes(full, BuildPlaceholderPdf(Path.GetFileNameWithoutExtension(full)));
            }
            catch (IOException)
            {
                return null;
            }
        }
        return full;
    }

    private static byte[] BuildPlaceholderPdf(string name)
    {
        var lines = new[] { "SAMPLE CV (seed data) - " + name, "Skills: Python, Docker, SQL, Git, REST API, Machine Learning", "Experience: Student projects and internship preparation at FPT University" };
        var text = new StringBuilder("BT /F1 12 Tf 50 780 Td 16 TL\n");
        foreach (var l in lines) text.Append('(').Append(l.Replace("\\", "\\\\").Replace("(", "\\(").Replace(")", "\\)")).Append(") Tj T*\n");
        text.Append("ET");
        var objs = new[]
        {
            "<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            $"<< /Length {text.Length} >>\nstream\n{text}\nendstream",
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
        };
        var sb = new StringBuilder("%PDF-1.4\n");
        var offsets = new List<int>();
        for (var i = 0; i < objs.Length; i++) { offsets.Add(sb.Length); sb.Append($"{i + 1} 0 obj\n{objs[i]}\nendobj\n"); }
        var xref = sb.Length;
        sb.Append($"xref\n0 {objs.Length + 1}\n0000000000 65535 f \n");
        foreach (var o in offsets) sb.Append($"{o:D10} 00000 n \n");
        sb.Append($"trailer\n<< /Size {objs.Length + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF");
        return Encoding.ASCII.GetBytes(sb.ToString());
    }

    private string Sign(string path, long exp)
        => Convert.ToHexString(HMACSHA256.HashData(_key, Encoding.UTF8.GetBytes($"{path}|{exp}"))).ToLowerInvariant();
}

public class GmailSmtpSender : IEmailSender
{
    private readonly IConfiguration _config;
    private readonly ILogger<GmailSmtpSender> _logger;

    public GmailSmtpSender(IConfiguration config, ILogger<GmailSmtpSender> logger)
    {
        _config = config;
        _logger = logger;
    }

    public async Task SendAsync(string toEmail, string subject, string bodyHtml, CancellationToken cancellationToken = default)
    {
        var host = _config["Smtp:Host"] ?? "smtp.gmail.com";
        var port = int.TryParse(_config["Smtp:Port"], out var p) ? p : 587;
        var from = _config["Smtp:From"] ?? "noreply@smartojt.local";
        var user = _config["Smtp:User"];
        var pass = _config["Smtp:Password"];

        if (string.IsNullOrWhiteSpace(user) || string.IsNullOrWhiteSpace(pass))
        {
            _logger.LogWarning("SMTP credentials not configured locally; skipped sending email to {ToEmail} ({Subject}).", toEmail, subject);
            return;
        }

        using var message = new MailMessage(from, toEmail, subject, bodyHtml) { IsBodyHtml = true };
        using var client = new SmtpClient(host, port)
        {
            EnableSsl = true,
            Credentials = new NetworkCredential(user, pass)
        };
        await client.SendMailAsync(message, cancellationToken);
    }
}

public class FapGateway : IFapGateway
{
    public async Task<IReadOnlyList<FapEligibleRow>> ParseEligibleStudentsAsync(
        Stream? fileStream, string? fileName, string source, CancellationToken cancellationToken = default)
    {
        if (string.Equals(source, "FAP_GATEWAY", StringComparison.OrdinalIgnoreCase) && fileStream is null)
            throw new BusinessException(502, ErrorCodes.FapUnavailable, "Cổng FAP giả lập hiện chưa cấu hình dữ liệu trực tuyến; vui lòng tải tệp CSV.");

        if (fileStream is null)
            throw new BusinessException(422, ErrorCodes.AdmImportFormatInvalid, "Thiếu tệp dữ liệu sinh viên từ FAP.");

        using var reader = new StreamReader(fileStream, Encoding.UTF8, detectEncodingFromByteOrderMarks: true, leaveOpen: true);
        var content = await reader.ReadToEndAsync(cancellationToken);
        var lines = content.Split(new[] { "\r\n", "\n" }, StringSplitOptions.RemoveEmptyEntries);
        if (lines.Length < 2)
            throw new BusinessException(422, ErrorCodes.AdmImportFormatInvalid, "Tệp không có dữ liệu sinh viên.");

        var headers = lines[0].Split(',').Select(h => h.Trim().ToLowerInvariant()).ToArray();
        int idxCode = Array.IndexOf(headers, "student_code");
        int idxName = Array.IndexOf(headers, "full_name");
        int idxEmail = Array.IndexOf(headers, "email");
        int idxMajor = Array.IndexOf(headers, "major_code");
        int idxStatus = Array.IndexOf(headers, "eligibility_status");
        int idxNote = Array.IndexOf(headers, "eligibility_note");
        int idxOrient = Array.IndexOf(headers, "has_attended_orientation");

        if (idxCode < 0 || idxName < 0 || idxEmail < 0 || idxMajor < 0 || idxStatus < 0)
            throw new BusinessException(422, ErrorCodes.AdmImportFormatInvalid,
                "Thiếu cột bắt buộc: Student_Code, Full_Name, Email, Major_Code, Eligibility_Status.");

        var rows = new List<FapEligibleRow>();
        for (int i = 1; i < lines.Length; i++)
        {
            var cols = lines[i].Split(',').Select(c => c.Trim().Trim('"')).ToArray();
            if (cols.Length <= Math.Max(idxCode, idxStatus)) continue;

            var note = idxNote >= 0 && idxNote < cols.Length ? cols[idxNote] : null;
            var orientRaw = idxOrient >= 0 && idxOrient < cols.Length ? cols[idxOrient] : "false";
            var orient = bool.TryParse(orientRaw, out var ob) ? ob : orientRaw == "1";

            rows.Add(new FapEligibleRow(
                i + 1,
                cols[idxCode],
                cols[idxName],
                cols[idxEmail],
                cols[idxMajor],
                cols[idxStatus].ToUpperInvariant(),
                string.IsNullOrWhiteSpace(note) ? null : note,
                orient));
        }

        if (rows.Count == 0)
            throw new BusinessException(422, ErrorCodes.AdmImportFormatInvalid, "Tệp không chứa dòng dữ liệu hợp lệ.");

        return rows;
    }

    public Task<byte[]> ExportOjtResultsAsync(
        string termCode, string format, IReadOnlyList<FapExportRow> rows, CancellationToken cancellationToken = default)
    {
        var sb = new StringBuilder();
        sb.AppendLine("Student_Code,Full_Name,Term_Code,Enrollment_Status,Organization_Name,Posting_Title,Placed_At");
        foreach (var r in rows)
        {
            static string Esc(string? s) => $"\"{(s ?? string.Empty).Replace("\"", "\"\"")}\"";
            sb.AppendLine(string.Join(",",
                Esc(r.StudentCode),
                Esc(r.FullName),
                Esc(r.TermCode),
                Esc(r.EnrollmentStatus),
                Esc(r.OrganizationName),
                Esc(r.PostingTitle),
                Esc(r.PlacedAt?.ToString("O"))));
        }

        var preamble = Encoding.UTF8.GetPreamble();
        var body = Encoding.UTF8.GetBytes(sb.ToString());
        var bytes = new byte[preamble.Length + body.Length];
        Buffer.BlockCopy(preamble, 0, bytes, 0, preamble.Length);
        Buffer.BlockCopy(body, 0, bytes, preamble.Length, body.Length);
        return Task.FromResult(bytes);
    }
}

public class AiServiceClient : IAiClient
{
    private readonly HttpClient _http;
    private readonly IConfiguration _config;

    public AiServiceClient(HttpClient http, IConfiguration config)
    {
        _http = http;
        _config = config;
    }

    public async Task<TResponse> PostInternalAsync<TRequest, TResponse>(
        string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
    {
        var baseUrl = _config["AiService:Url"];
        var internalKey = _config["AiService:InternalApiKey"];
        if (string.IsNullOrWhiteSpace(baseUrl) || string.IsNullOrWhiteSpace(internalKey))
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive,
                "Dịch vụ AI chưa sẵn sàng hoặc chưa cấu hình kết nối nội bộ; đang kích hoạt chế độ dự phòng.");

        using var cts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        cts.CancelAfter(TimeSpan.FromSeconds(Math.Max(45, timeoutSeconds)));

        using var req = new HttpRequestMessage(System.Net.Http.HttpMethod.Post, $"{baseUrl.TrimEnd('/')}/{internalPath.TrimStart('/')}");
        req.Headers.Add("X-Internal-Key", internalKey);
        req.Content = JsonContent.Create(payload);

        try
        {
            using var res = await _http.SendAsync(req, cts.Token);
            if (!res.IsSuccessStatusCode)
                throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive,
                    $"AI-Service phản hồi lỗi ({(int)res.StatusCode}); đang kích hoạt chế độ dự phòng.");

            var parsed = await res.Content.ReadFromJsonAsync<TResponse>(cancellationToken: cts.Token);
            if (parsed is null)
                throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service trả dữ liệu rỗng; đang kích hoạt chế độ dự phòng.");

            return parsed;
        }
        catch (BusinessException)
        {
            throw;
        }
        catch (OperationCanceledException)
        {
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service quá thời gian phản hồi; đang kích hoạt chế độ dự phòng.");
        }
        catch (Exception ex)
        {
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, $"Không thể kết nối AI-Service ({ex.Message}); đang kích hoạt chế độ dự phòng.");
        }
    }

    public async Task<(byte[] Bytes, string? HighlightPage, string? HighlightCount)> PostInternalPdfAsync<TRequest>(
        string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
    {
        var baseUrl = _config["AiService:Url"];
        var internalKey = _config["AiService:InternalApiKey"];
        if (string.IsNullOrWhiteSpace(baseUrl) || string.IsNullOrWhiteSpace(internalKey))
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service chưa cấu hình.");

        using var cts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        cts.CancelAfter(TimeSpan.FromSeconds(Math.Max(30, timeoutSeconds)));

        using var req = new HttpRequestMessage(System.Net.Http.HttpMethod.Post, $"{baseUrl.TrimEnd('/')}/{internalPath.TrimStart('/')}");
        req.Headers.Add("X-Internal-Key", internalKey);
        req.Content = JsonContent.Create(payload);

        try
        {
            using var res = await _http.SendAsync(req, cts.Token);
            if (!res.IsSuccessStatusCode)
                throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, $"AI-Service phản hồi lỗi ({(int)res.StatusCode}).");
            var bytes = await res.Content.ReadAsByteArrayAsync(cts.Token);
            var page = res.Headers.TryGetValues("X-Highlight-Page", out var pVals) ? pVals.FirstOrDefault() : null;
            var cnt = res.Headers.TryGetValues("X-Highlight-Count", out var cVals) ? cVals.FirstOrDefault() : null;
            return (bytes, page, cnt);
        }
        catch (BusinessException) { throw; }
        catch (Exception ex)
        {
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, $"Không thể kết nối AI-Service ({ex.Message}).");
        }
    }

    public async Task<TResponse> PostInternalMultipartAsync<TResponse>(
        string internalPath,
        byte[] fileBytes,
        string fileFieldName,
        string fileName,
        string contentType,
        IReadOnlyDictionary<string, string> formFields,
        int timeoutSeconds,
        CancellationToken cancellationToken = default)
    {
        var baseUrl = _config["AiService:Url"];
        var internalKey = _config["AiService:InternalApiKey"];
        if (string.IsNullOrWhiteSpace(baseUrl) || string.IsNullOrWhiteSpace(internalKey))
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service chưa cấu hình.");

        using var cts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        cts.CancelAfter(TimeSpan.FromSeconds(Math.Max(30, timeoutSeconds)));

        using var form = new MultipartFormDataContent();
        var fileContent = new ByteArrayContent(fileBytes);
        var cleanMime = contentType.Split(';')[0].Trim();
        fileContent.Headers.ContentType = System.Net.Http.Headers.MediaTypeHeaderValue.TryParse(cleanMime, out var parsedMime)
            ? parsedMime
            : new System.Net.Http.Headers.MediaTypeHeaderValue("audio/webm");
        form.Add(fileContent, fileFieldName, fileName);

        foreach (var kv in formFields)
            form.Add(new StringContent(kv.Value), kv.Key);

        using var req = new HttpRequestMessage(System.Net.Http.HttpMethod.Post, $"{baseUrl.TrimEnd('/')}/{internalPath.TrimStart('/')}");
        req.Headers.Add("X-Internal-Key", internalKey);
        req.Content = form;

        try
        {
            using var res = await _http.SendAsync(req, cts.Token);
            if (!res.IsSuccessStatusCode)
                throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, $"AI-Service phản hồi lỗi ({(int)res.StatusCode}).");

            var parsed = await res.Content.ReadFromJsonAsync<TResponse>(cancellationToken: cts.Token);
            if (parsed is null)
                throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service trả dữ liệu rỗng.");
            return parsed;
        }
        catch (BusinessException)
        {
            throw;
        }
        catch (OperationCanceledException)
        {
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, "AI-Service quá thời gian phản hồi.");
        }
        catch (Exception ex)
        {
            throw new BusinessException(503, ErrorCodes.AiServiceFallbackActive, $"Không thể kết nối AI-Service ({ex.Message}).");
        }
    }
}
