using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.IntegrationTests;

public class ModuleEndpointsIntegrationTests : IClassFixture<MockedExternalWebFactory>
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly MockedExternalWebFactory _factory;

    public ModuleEndpointsIntegrationTests(MockedExternalWebFactory factory) => _factory = factory;

    [Fact]
    public async Task Auth_GoogleLogin_Refresh_Logout_Me_WorkEndToEnd()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            if (!await db.Accounts.AnyAsync(a => a.Email == "google.stu@fpt.edu.vn"))
            {
                db.Accounts.Add(new Account
                {
                    Email = "google.stu@fpt.edu.vn",
                    DisplayName = "Google Student",
                    LoginProvider = LoginProvider.GOOGLE,
                    AccountRole = AccountRole.STUDENT,
                    AccountStatus = AccountStatus.ACTIVE,
                    CreatedAt = now,
                    UpdatedAt = now
                });
                await db.SaveChangesAsync();
            }
        }

        // 1. Existing student Google login
        var gRes = await client.PostAsJsonAsync("/api/v1/auth/google", new GoogleLoginRequest("token:google.stu@fpt.edu.vn"));
        Assert.Equal(HttpStatusCode.OK, gRes.StatusCode);
        var gEnv = await gRes.Content.ReadFromJsonAsync<ApiResponse<GoogleLoginResultDto>>(JsonOpts);
        Assert.False(gEnv!.Data!.RegistrationRequired);
        Assert.NotNull(gEnv.Data.AccessToken);

        // 2. Unknown email Google login -> registrationRequired = true
        var unkRes = await client.PostAsJsonAsync("/api/v1/auth/google", new GoogleLoginRequest("token:new.hr@company.com"));
        Assert.Equal(HttpStatusCode.OK, unkRes.StatusCode);
        var unkEnv = await unkRes.Content.ReadFromJsonAsync<ApiResponse<GoogleLoginResultDto>>(JsonOpts);
        Assert.True(unkEnv!.Data!.RegistrationRequired);

        // 3. Refresh rotation (old token becomes invalid after 1 use)
        var oldRefresh = gEnv.Data.RefreshToken!;
        var refRes = await client.PostAsJsonAsync("/api/v1/auth/refresh", new RefreshTokenRequest(oldRefresh));
        Assert.Equal(HttpStatusCode.OK, refRes.StatusCode);
        var refEnv = await refRes.Content.ReadFromJsonAsync<ApiResponse<TokenPairDto>>(JsonOpts);

        var reuseRes = await client.PostAsJsonAsync("/api/v1/auth/refresh", new RefreshTokenRequest(oldRefresh));
        Assert.Equal(HttpStatusCode.Unauthorized, reuseRes.StatusCode);

        // 4. Logout & /auth/me
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", refEnv!.Data!.AccessToken);
        var meRes = await client.GetAsync("/api/v1/auth/me");
        Assert.Equal(HttpStatusCode.OK, meRes.StatusCode);

        var outRes = await client.PostAsJsonAsync("/api/v1/auth/logout", new LogOutRequest(refEnv.Data.RefreshToken, true));
        Assert.Equal(HttpStatusCode.OK, outRes.StatusCode);
    }

    [Fact]
    public async Task Org_Posting_Profile_Ai_Admin_Catalog_FapImportExport_WorkEndToEnd()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        int adminId;
        int majorId;
        int skillId;
        int termId;
        int stuAccountId;
        string adminToken;
        string stuToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var admin = new Account
            {
                Email = "admin.test@fe.edu.vn",
                DisplayName = "QHDN Admin",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.ADMIN,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var stu = new Account
            {
                Email = "se180009@fpt.edu.vn",
                DisplayName = "Student Nine",
                LoginProvider = LoginProvider.FEID,
                FeidUsername = "SE180009",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("Pass1234"),
                IsPasswordChangeRequired = false,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var major = new Major { MajorCode = "AI", MajorName = "Artificial Intelligence", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var skill = new Skill { SkillName = "C#", SkillCategory = "LANGUAGE", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var term = new OjtTerm
            {
                TermCode = "FA2027",
                TermName = "Fall 2027",
                StartsAt = now.AddDays(-1),
                EndsAt = now.AddDays(120),
                IsCurrent = true,
                CreatedAt = now,
                UpdatedAt = now
            };

            db.Accounts.AddRange(admin, stu);
            db.Majors.Add(major);
            db.Skills.Add(skill);
            db.OjtTerms.Add(term);
            await db.SaveChangesAsync();

            var sp = new StudentProfile
            {
                AccountId = stu.AccountId,
                MajorId = major.MajorId,
                StudentCode = "SE180009",
                FullName = "Student Nine",
                CreatedAt = now,
                UpdatedAt = now
            };
            db.StudentProfiles.Add(sp);
            await db.SaveChangesAsync();

            db.TermEnrollments.Add(new TermEnrollment
            {
                StudentProfileId = sp.StudentProfileId,
                OjtTermId = term.OjtTermId,
                EnrollmentStatus = EnrollmentStatus.ELIGIBLE,
                HasAttendedOrientation = true,
                CreatedAt = now,
                UpdatedAt = now
            });
            await db.SaveChangesAsync();

            adminId = admin.AccountId;
            majorId = major.MajorId;
            skillId = skill.SkillId;
            termId = term.OjtTermId;
            stuAccountId = stu.AccountId;
            adminToken = jwt.GenerateAccessToken(adminId, "ADMIN", null, false, 30).AccessToken;
            stuToken = jwt.GenerateAccessToken(stuAccountId, "STUDENT", null, false, 30).AccessToken;
        }

        // 1. Register Organization -> Admin approves (FN-ORG-01, FN-ADM-01, FN-ADM-02)
        var regOrgRes = await client.PostAsJsonAsync("/api/v1/organizations/registrations",
            new RegisterOrganizationRequest("token:owner@techcorp.vn", "TechCorp VN", "Software", "123 Le Loi, Q1", "https://techcorp.vn", "Intro", "Le Owner", "CTO"));
        Assert.Equal(HttpStatusCode.Created, regOrgRes.StatusCode);
        var regOrgEnv = await regOrgRes.Content.ReadFromJsonAsync<ApiResponse<RegisterOrganizationResultDto>>(JsonOpts);
        var orgId = regOrgEnv!.Data!.OrganizationId;
        Assert.Equal("PENDING", regOrgEnv.Data.ApprovalStatus);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        var approveOrgRes = await client.PatchAsJsonAsync($"/api/v1/admin/organizations/{orgId}/status",
            new UpdateOrganizationStatusRequest("APPROVED", null));
        Assert.Equal(HttpStatusCode.OK, approveOrgRes.StatusCode);

        // Login as approved org owner via Google
        var ownerLogin = await client.PostAsJsonAsync("/api/v1/auth/google", new GoogleLoginRequest("token:owner@techcorp.vn"));
        var ownerToken = (await ownerLogin.Content.ReadFromJsonAsync<ApiResponse<GoogleLoginResultDto>>(JsonOpts))!.Data!.AccessToken!;

        // 2. Recruiter creates draft posting, updates, publishes -> Admin approves (FN-POST-03/04/05, FN-ADM-04)
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", ownerToken);
        var draftRes = await client.PostAsJsonAsync("/api/v1/job-postings", new CreateJobPostingDraftRequest(
            termId, "Backend Developer Intern", "Develop .NET Core APIs and SQL Server databases for enterprise OJT.",
            "C#, ASP.NET Core, SQL Server", "Allowance", "ONSITE", "District 1, HCMC", 40, 2,
            now.AddDays(30), true, 4000000m, 2.5m, "TOEIC 600", "Le Owner", "owner@techcorp.vn", null,
            new[] { majorId }, new[] { new PostingSkillInput(skillId, true) }));
        Assert.Equal(HttpStatusCode.Created, draftRes.StatusCode);
        var postingId = (await draftRes.Content.ReadFromJsonAsync<ApiResponse<PostingStatusResultDto>>(JsonOpts))!.Data!.PostingId;

        var pubRes = await client.PostAsync($"/api/v1/job-postings/{postingId}/publish", null);
        Assert.Equal(HttpStatusCode.OK, pubRes.StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        var appPostRes = await client.PatchAsJsonAsync($"/api/v1/admin/job-postings/{postingId}/status",
            new ApproveOrRejectPostingRequest("APPROVE", null));
        Assert.Equal(HttpStatusCode.OK, appPostRes.StatusCode);

        // 3. Student uploads valid PDF CV + checks CV Coach (with Redis cache!) (FN-PROF-03/06, FN-AI-01)
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        using var form = new MultipartFormDataContent();
        var pdfBytes = Encoding.ASCII.GetBytes("%PDF-1.4\n%Mock PDF content");
        var fileContent = new ByteArrayContent(pdfBytes);
        fileContent.Headers.ContentType = new MediaTypeHeaderValue("application/pdf");
        form.Add(fileContent, "file", "SE180009_STUDENT NINE.pdf");

        var cvRes = await client.PostAsync("/api/v1/students/me/cvs", form);
        Assert.Equal(HttpStatusCode.Created, cvRes.StatusCode);
        var cvEnv = await cvRes.Content.ReadFromJsonAsync<ApiResponse<CvDto>>(JsonOpts);
        var cvId = cvEnv!.Data!.CvId;
        Assert.Equal("INDEXED", cvEnv.Data.IndexStatus);

        var signedRes = await client.GetAsync($"/api/v1/cvs/{cvId}/signed-url");
        Assert.Equal(HttpStatusCode.OK, signedRes.StatusCode);

        // CV Coach first call -> fromCache = false; second call -> fromCache = true
        var coach1 = await client.PostAsJsonAsync("/api/v1/ai/cv-coach", new CvCoachRequest(cvId, postingId));
        Assert.Equal(HttpStatusCode.OK, coach1.StatusCode);
        var coach1Env = await coach1.Content.ReadFromJsonAsync<ApiResponse<CvCoachResultDto>>(JsonOpts);
        Assert.False(coach1Env!.Data!.FromCache);

        var coach2 = await client.PostAsJsonAsync("/api/v1/ai/cv-coach", new CvCoachRequest(cvId, postingId));
        var coach2Env = await coach2.Content.ReadFromJsonAsync<ApiResponse<CvCoachResultDto>>(JsonOpts);
        Assert.True(coach2Env!.Data!.FromCache);

        // 4. Chatbot session + ask + rate feedback (FN-AI-04..07)
        var sessRes = await client.PostAsync("/api/v1/chat/sessions", null);
        Assert.Equal(HttpStatusCode.Created, sessRes.StatusCode);
        var sessionId = (await sessRes.Content.ReadFromJsonAsync<ApiResponse<ChatSessionDto>>(JsonOpts))!.Data!.SessionId;

        var askRes = await client.PostAsJsonAsync($"/api/v1/chat/sessions/{sessionId}/messages", new AskChatbotRequest("Dieu kien tin chi OJT?"));
        Assert.Equal(HttpStatusCode.Created, askRes.StatusCode);
        var askEnv = await askRes.Content.ReadFromJsonAsync<ApiResponse<AskChatbotResultDto>>(JsonOpts);
        Assert.True(askEnv!.Data!.IsEscalated); // No matching active KnowledgeDocument -> escalated to QHDN

        var rateRes = await client.PutAsJsonAsync($"/api/v1/chat/messages/{askEnv.Data.AnswerMessageId}/feedback", new RateChatbotAnswerRequest("HELPFUL"));
        Assert.Equal(HttpStatusCode.OK, rateRes.StatusCode);

        // 5. Admin: Catalog duplicate check, FAP CSV import (FN-ADM-17), Dashboard Overview (FN-ADM-19), Escalation Answer (FN-ADM-25), FAP Export (FN-ADM-26)
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        var catRes = await client.PostAsJsonAsync("/api/v1/admin/catalogs/skills", new CreateCatalogItemRequest(null, "Docker", "TOOL", true));
        Assert.Equal(HttpStatusCode.Created, catRes.StatusCode);
        var dupCat = await client.PostAsJsonAsync("/api/v1/admin/catalogs/skills", new CreateCatalogItemRequest(null, "Docker", "TOOL", true));
        Assert.Equal(HttpStatusCode.Conflict, dupCat.StatusCode);

        using var csvForm = new MultipartFormDataContent();
        var csv = "Student_Code,Full_Name,Email,Major_Code,Eligibility_Status,Eligibility_Note,Has_Attended_Orientation\n" +
                  "SE180077,Tran Thi Bay,se180077@fpt.edu.vn,AI,ELIGIBLE,,true\n";
        csvForm.Add(new ByteArrayContent(Encoding.UTF8.GetBytes(csv)), "file", "eligible.csv");
        csvForm.Add(new StringContent("FILE"), "source");
        csvForm.Add(new StringContent("true"), "issueFeidAccounts");

        var impRes = await client.PostAsync($"/api/v1/admin/terms/{termId}/eligible-students/import", csvForm);
        Assert.Equal(HttpStatusCode.OK, impRes.StatusCode);
        var impEnv = await impRes.Content.ReadFromJsonAsync<ApiResponse<ImportEligibleStudentsResultDto>>(JsonOpts);
        Assert.Equal(1, impEnv!.Data!.ImportedCount);
        Assert.Equal(1, impEnv.Data.IssuedFeidCount);

        var statsRes = await client.GetAsync($"/api/v1/admin/statistics/overview?termId={termId}");
        Assert.Equal(HttpStatusCode.OK, statsRes.StatusCode);

        var escAnsRes = await client.PostAsJsonAsync($"/api/v1/admin/chat-escalations/{askEnv.Data.QuestionMessageId}/answer",
            new AnswerEscalatedQuestionRequest("Sinh vien can dat toi thieu 90% tin chi.", "ANSWERED", true, "FAQ Tin chi OJT"));
        Assert.Equal(HttpStatusCode.Created, escAnsRes.StatusCode);

        var expRes = await client.PostAsJsonAsync($"/api/v1/admin/terms/{termId}/fap-exports",
            new ExportOjtResultsRequest("DOWNLOAD_FILE", "CSV", true));
        Assert.Equal(HttpStatusCode.OK, expRes.StatusCode);
    }
}

public sealed class MockedExternalWebFactory : WebApplicationFactory<Program>
{
    private readonly string _dbName = $"SmartOjt_ModTest_{Guid.NewGuid():N}";

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment("Development");
        builder.ConfigureServices(services =>
        {
            var dbDesc = services.SingleOrDefault(d => d.ServiceType == typeof(DbContextOptions<AppDbContext>));
            if (dbDesc is not null) services.Remove(dbDesc);
            services.AddDbContext<AppDbContext>(opts => opts.UseInMemoryDatabase(_dbName));

            ReplaceService<IGoogleAuthVerifier, FakeGoogleAuthVerifier>(services);
            ReplaceService<IFileStorage, FakeFileStorage>(services);
            ReplaceService<IEmailSender, FakeEmailSender>(services);
            ReplaceService<IAiClient, FakeAiClient>(services);
        });
    }

    private static void ReplaceService<TInterface, TImpl>(IServiceCollection services)
        where TInterface : class where TImpl : class, TInterface
    {
        var existing = services.Where(d => d.ServiceType == typeof(TInterface)).ToList();
        foreach (var d in existing) services.Remove(d);
        services.AddScoped<TInterface, TImpl>();
    }

    private sealed class FakeGoogleAuthVerifier : IGoogleAuthVerifier
    {
        public Task<GoogleUserPayload> VerifyIdTokenAsync(string idToken, CancellationToken cancellationToken = default)
        {
            var email = idToken.StartsWith("token:", StringComparison.Ordinal) ? idToken[6..] : "unknown@fpt.edu.vn";
            return Task.FromResult(new GoogleUserPayload($"sub:{email}", email, email.Split('@')[0], true));
        }
    }

    private sealed class FakeFileStorage : IFileStorage
    {
        public Task<string> UploadPdfAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
            => Task.FromResult($"{folder}/{Guid.NewGuid():N}_{fileName}");

        public Task<string> UploadDocumentAsync(Stream fileStream, string fileName, string folder, CancellationToken cancellationToken = default)
            => Task.FromResult($"{folder}/{Guid.NewGuid():N}_{fileName}");

        public Task<string> GetSignedReadUrlAsync(string storagePath, int ttlSeconds, CancellationToken cancellationToken = default)
            => Task.FromResult($"https://fake-cloudinary.local/{storagePath}?ttl={ttlSeconds}");
    }

    private sealed class FakeEmailSender : IEmailSender
    {
        public Task SendAsync(string toEmail, string subject, string bodyHtml, CancellationToken cancellationToken = default)
            => Task.CompletedTask;
    }

    private sealed class FakeAiClient : IAiClient
    {
        public Task<TResponse> PostInternalAsync<TRequest, TResponse>(
            string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
        {
            object obj = internalPath switch
            {
                "/internal/cv-index" => new { vectorPointId = "vec-1", skills = new[] { "C#" } },
                "/internal/cv-coach" => new
                {
                    score = 80m,
                    summary = "Phu hop tot voi .NET.",
                    evidences = new[] { new { quote = "Xay dung ASP.NET Core API", page = 1, startOffset = 10, endOffset = 35 } },
                    missingSkills = new[] { new { skillName = "Docker" } },
                    rewriteTips = new[] { new { itemOrder = 1, text = "Bo sung chi so hieu nang." } },
                    modelVersion = "gemini-2.0-flash"
                },
                "/internal/chat" => new { answer = "Can kiem tra them quy che.", citations = Array.Empty<object>(), isRisky = false, hasConflict = false },
                _ => new { }
            };

            var json = JsonSerializer.Serialize(obj);
            var parsed = JsonSerializer.Deserialize<TResponse>(json, new JsonSerializerOptions(JsonSerializerDefaults.Web))!;
            return Task.FromResult(parsed);
        }

        public Task<(byte[] Bytes, string? HighlightPage, string? HighlightCount)> PostInternalPdfAsync<TRequest>(
            string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
            => Task.FromResult((Array.Empty<byte>(), (string?)null, (string?)null));

        public Task<TResponse> PostInternalMultipartAsync<TResponse>(
            string internalPath,
            byte[] fileBytes,
            string fileFieldName,
            string fileName,
            string contentType,
            IReadOnlyDictionary<string, string> formFields,
            int timeoutSeconds,
            CancellationToken cancellationToken = default)
        {
            var json = JsonSerializer.Serialize(new { });
            var parsed = JsonSerializer.Deserialize<TResponse>(json, new JsonSerializerOptions(JsonSerializerDefaults.Web))!;
            return Task.FromResult(parsed);
        }
    }
}
