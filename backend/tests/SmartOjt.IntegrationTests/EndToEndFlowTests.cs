using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.IntegrationTests;

public class EndToEndFlowTests : IClassFixture<SmartOjtWebFactory>
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly SmartOjtWebFactory _factory;

    public EndToEndFlowTests(SmartOjtWebFactory factory) => _factory = factory;

    [Fact]
    public async Task HealthEndpoint_ReturnsOkOrDegradedJson()
    {
        using var client = _factory.CreateClient();
        var res = await client.GetAsync("/health");
        Assert.True(res.StatusCode is HttpStatusCode.OK or HttpStatusCode.ServiceUnavailable);
    }

    [Fact]
    public async Task FeidFirstLogin_BlockedUntilPasswordChanged_ThenFullOjtLifecycleSucceeds()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        // 1. Seed minimal entities in InMemory DB
        int postingId;
        int cvId;
        int memberId;
        string recToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var major = new Major { MajorCode = "SE", MajorName = "Software Engineering", IsActive = true, CreatedAt = now, UpdatedAt = now };
            db.Majors.Add(major);

            var term = new OjtTerm
            {
                TermCode = "SP2027",
                TermName = "Spring 2027",
                StartsAt = now.AddDays(-5),
                EndsAt = now.AddDays(90),
                IsCurrent = true,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.OjtTerms.Add(term);
            await db.SaveChangesAsync();

            db.TermSettings.Add(new TermSetting
            {
                OjtTermId = term.OjtTermId,
                SettingCode = "MAX_CONCURRENT_APPLICATIONS",
                SettingValue = "1",
                ValueType = ConfigValueType.INT,
                CreatedAt = now,
                UpdatedAt = now
            });

            var stuAccount = new Account
            {
                Email = "se180001@fpt.edu.vn",
                DisplayName = "Nguyen Van An",
                LoginProvider = LoginProvider.FEID,
                FeidUsername = "SE180001",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("InitPass123"),
                IsPasswordChangeRequired = true,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var recAccount = new Account
            {
                Email = "hr@fsoft.vn",
                DisplayName = "HR Manager",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.RECRUITER,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.AddRange(stuAccount, recAccount);
            await db.SaveChangesAsync();

            var profile = new StudentProfile
            {
                AccountId = stuAccount.AccountId,
                MajorId = major.MajorId,
                StudentCode = "SE180001",
                FullName = "Nguyen Van An",
                CreatedAt = now,
                UpdatedAt = now
            };
            db.StudentProfiles.Add(profile);

            var org = new Organization
            {
                OrganizationName = "FPT Software HCM",
                IndustryField = "Software",
                AddressText = "Thu Duc",
                ApprovalStatus = OrganizationApprovalStatus.APPROVED,
                ApprovedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Organizations.Add(org);
            await db.SaveChangesAsync();

            var member = new OrganizationMember
            {
                OrganizationId = org.OrganizationId,
                AccountId = recAccount.AccountId,
                FullName = "HR Manager",
                Email = "hr@fsoft.vn",
                MemberRole = OrganizationMemberRole.OWNER,
                IsActive = true,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.OrganizationMembers.Add(member);

            var enrollment = new TermEnrollment
            {
                StudentProfileId = profile.StudentProfileId,
                OjtTermId = term.OjtTermId,
                EnrollmentStatus = EnrollmentStatus.ELIGIBLE,
                HasAttendedOrientation = true,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.TermEnrollments.Add(enrollment);

            var cv = new Cv
            {
                StudentProfileId = profile.StudentProfileId,
                OriginalFileName = "SE180001_NGUYEN VAN AN.pdf",
                StoragePath = "smartojt/cv/test.pdf",
                FileSizeByte = 1024,
                ContentType = "application/pdf",
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Cvs.Add(cv);

            var posting = new JobPosting
            {
                OrganizationId = org.OrganizationId,
                OjtTermId = term.OjtTermId,
                PostingTitle = ".NET Backend Intern",
                JobDescriptionText = "Build REST APIs with ASP.NET Core 8",
                RequirementText = "C#, SQL Server",
                WorkMode = WorkMode.ONSITE,
                WorkLocationText = "Thu Duc",
                WeeklyHourCount = 40,
                QuotaCount = 3,
                DeadlineAt = now.AddDays(30),
                PostingStatus = PostingStatus.PUBLISHED,
                PublishedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.JobPostings.Add(posting);
            await db.SaveChangesAsync();

            postingId = posting.JobPostingId;
            cvId = cv.CvId;
            memberId = member.OrganizationMemberId;
            recToken = jwt.GenerateAccessToken(recAccount.AccountId, "RECRUITER", org.OrganizationId, false, 30).AccessToken;
        }

        // 2. FEID login (first time -> IsPasswordChangeRequired = true)
        var loginRes = await client.PostAsJsonAsync("/api/v1/auth/feid/login", new FeidLoginRequest("SE180001", "InitPass123"));
        Assert.Equal(HttpStatusCode.OK, loginRes.StatusCode);
        var loginEnv = await loginRes.Content.ReadFromJsonAsync<ApiResponse<FeidLoginResultDto>>(JsonOpts);
        Assert.NotNull(loginEnv?.Data);
        Assert.True(loginEnv!.Data!.User.IsPasswordChangeRequired);

        // 3. MustChangePasswordMiddleware blocks student profile access with 403 ERR_AUTH_PASSWORD_CHANGE_REQUIRED
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", loginEnv.Data.AccessToken);
        var blockedRes = await client.GetAsync("/api/v1/students/me/profile");
        Assert.Equal(HttpStatusCode.Forbidden, blockedRes.StatusCode);

        // 4. Change password -> gets fresh token with pwd_change_req = false
        var chgRes = await client.PostAsJsonAsync("/api/v1/auth/change-password", new ChangePasswordRequest("InitPass123", "NewPass2026"));
        Assert.Equal(HttpStatusCode.OK, chgRes.StatusCode);
        var chgEnv = await chgRes.Content.ReadFromJsonAsync<ApiResponse<TokenPairDto>>(JsonOpts);
        var stuToken = chgEnv!.Data!.AccessToken;

        // 5. Student accesses profile & submits application (FN-APP-01)
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var profRes = await client.GetAsync("/api/v1/students/me/profile");
        Assert.Equal(HttpStatusCode.OK, profRes.StatusCode);

        var applyRes = await client.PostAsJsonAsync($"/api/v1/job-postings/{postingId}/applications", new SubmitApplicationRequest(cvId));
        Assert.Equal(HttpStatusCode.Created, applyRes.StatusCode);
        var applyEnv = await applyRes.Content.ReadFromJsonAsync<ApiResponse<SubmitApplicationResultDto>>(JsonOpts);
        var appId = applyEnv!.Data!.ApplicationId;
        Assert.Equal("SUBMITTED", applyEnv.Data.ApplicationStatus);
        Assert.Equal("ACTIVE", applyEnv.Data.EnrollmentStatus);

        // 6. Recruiter shortlists -> proposes interview -> student confirms -> recruiter marks PASSED -> sends Offer -> student accepts!
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);

        // Shortlist requires UNDER_REVIEW first (skipping straight to SHORTLISTED must fail 422)
        var skipRes = await client.PatchAsJsonAsync($"/api/v1/applications/{appId}/status", new ShortlistOrRejectApplicationRequest("SHORTLISTED", "Skip test"));
        Assert.Equal(HttpStatusCode.UnprocessableEntity, skipRes.StatusCode);

        // Emulate UNDER_REVIEW transition via DB or service (GetApplicationDetail calls Cloudinary; let's verify shortlist after setting UNDER_REVIEW)
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var app = await db.Applications.FindAsync(appId);
            app!.ApplicationStatus = ApplicationStatus.UNDER_REVIEW;
            await db.SaveChangesAsync();
        }

        var shortlistRes = await client.PatchAsJsonAsync($"/api/v1/applications/{appId}/status", new ShortlistOrRejectApplicationRequest("SHORTLISTED", "Good fit"));
        Assert.Equal(HttpStatusCode.OK, shortlistRes.StatusCode);

        var ivRes = await client.PostAsJsonAsync($"/api/v1/applications/{appId}/interviews",
            new ProposeInterviewSlotRequest(now.AddDays(2), now.AddDays(2).AddHours(1), "ONLINE", null, "https://meet.google.com/test", new[] { memberId }));
        Assert.Equal(HttpStatusCode.Created, ivRes.StatusCode);
        var ivEnv = await ivRes.Content.ReadFromJsonAsync<ApiResponse<ProposeInterviewResultDto>>(JsonOpts);
        var ivId = ivEnv!.Data!.InterviewId;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var confirmRes = await client.PostAsync($"/api/v1/interviews/{ivId}/confirm", null);
        Assert.Equal(HttpStatusCode.OK, confirmRes.StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var resultRes = await client.PostAsJsonAsync($"/api/v1/interviews/{ivId}/result",
            new RecordInterviewResultRequest("PASSED", 8.5m, "Strong technical skills"));
        Assert.Equal(HttpStatusCode.OK, resultRes.StatusCode);

        var offerRes = await client.PostAsJsonAsync($"/api/v1/applications/{appId}/offers",
            new SendOfferRequest(72, "Thuc tap 14 tuan tai FPT Software HCM"));
        Assert.Equal(HttpStatusCode.Created, offerRes.StatusCode);
        var offerEnv = await offerRes.Content.ReadFromJsonAsync<ApiResponse<SendOfferResultDto>>(JsonOpts);
        var offerId = offerEnv!.Data!.OfferId;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var acceptRes = await client.PostAsync($"/api/v1/offers/{offerId}/accept", null);
        Assert.Equal(HttpStatusCode.OK, acceptRes.StatusCode);
        var acceptEnv = await acceptRes.Content.ReadFromJsonAsync<ApiResponse<AcceptOfferResultDto>>(JsonOpts);
        Assert.Equal("ACCEPTED", acceptEnv!.Data!.OfferStatus);
        Assert.Equal("PLACED", acceptEnv.Data.EnrollmentStatus);
    }
}

public sealed class SmartOjtWebFactory : WebApplicationFactory<Program>
{
    private readonly string _dbName = $"SmartOjt_Test_{Guid.NewGuid():N}";

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment("Development");
        builder.ConfigureServices(services =>
        {
            var descriptor = services.SingleOrDefault(d => d.ServiceType == typeof(DbContextOptions<AppDbContext>));
            if (descriptor is not null) services.Remove(descriptor);

            services.AddDbContext<AppDbContext>(opts => opts.UseInMemoryDatabase(_dbName));
        });
    }
}
