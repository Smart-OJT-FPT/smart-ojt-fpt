using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Microsoft.Extensions.DependencyInjection;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.IntegrationTests;

/// <summary>
/// Bộ kiểm thử tích hợp toàn hệ thống (ngoại trừ AI Service) theo góc nhìn QA Senior:
/// bao phủ RBAC (401/403), Organization/Members, Postings (update/list/close), CV (soft-delete + invalid file),
/// Applications (list/timeline/withdraw), Interviews (conflict-checks/reschedule/cancel),
/// Offers (list/decline/withdraw/confirmed-students), Notifications (list/read),
/// và Admin (catalog update, term settings, system-config, enrollments, skill-gap).
/// </summary>
public class FullSystemNonAiTests : IClassFixture<MockedExternalWebFactory>
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly MockedExternalWebFactory _factory;

    public FullSystemNonAiTests(MockedExternalWebFactory factory) => _factory = factory;

    [Fact]
    public async Task SecurityAndRbac_Enforces401And403AcrossRoles()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        string stuToken;
        string recToken;
        string adminToken;
        string mustChangeToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var stu = new Account
            {
                Email = $"rbac.stu.{Guid.NewGuid():N}@fpt.edu.vn",
                DisplayName = "RBAC Student",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var rec = new Account
            {
                Email = $"rbac.rec.{Guid.NewGuid():N}@company.com",
                DisplayName = "RBAC Recruiter",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.RECRUITER,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var admin = new Account
            {
                Email = $"rbac.adm.{Guid.NewGuid():N}@fe.edu.vn",
                DisplayName = "RBAC Admin",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.ADMIN,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.AddRange(stu, rec, admin);
            await db.SaveChangesAsync();

            stuToken = jwt.GenerateAccessToken(stu.AccountId, "STUDENT", null, false, 30).AccessToken;
            recToken = jwt.GenerateAccessToken(rec.AccountId, "RECRUITER", null, false, 30).AccessToken;
            adminToken = jwt.GenerateAccessToken(admin.AccountId, "ADMIN", null, false, 30).AccessToken;
            mustChangeToken = jwt.GenerateAccessToken(stu.AccountId, "STUDENT", null, true, 30).AccessToken;
        }

        // 1. Unauthenticated -> 401
        Assert.Equal(HttpStatusCode.Unauthorized, (await client.GetAsync("/api/v1/auth/me")).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await client.GetAsync("/api/v1/students/me/profile")).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await client.GetAsync("/api/v1/organizations/me")).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await client.GetAsync("/api/v1/admin/users")).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await client.GetAsync("/api/v1/notifications")).StatusCode);

        // 2. Role isolation -> 403
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/organizations/me")).StatusCode);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/admin/users")).StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/students/me/profile")).StatusCode);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/admin/terms")).StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/students/me/applications")).StatusCode);

        // 3. MustChangePassword token blocked on normal endpoints -> 403
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", mustChangeToken);
        Assert.Equal(HttpStatusCode.Forbidden, (await client.GetAsync("/api/v1/students/me/profile")).StatusCode);
    }

    [Fact]
    public async Task Organization_Profile_Members_And_JobPostings_FullLifecycle()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        int termId;
        int majorId;
        int skillId;
        string recToken;
        string adminToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var major = new Major { MajorCode = $"SE{Random.Shared.Next(100, 999)}", MajorName = "Software Engineering", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var skill = new Skill { SkillName = $"C# .NET {Random.Shared.Next(100, 999)}", SkillCategory = "Backend", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var term = new OjtTerm { TermCode = $"T{Random.Shared.Next(100, 999)}", TermName = "FullSys Term", StartsAt = now.AddDays(-5), EndsAt = now.AddDays(90), IsCurrent = true, CreatedAt = now, UpdatedAt = now };
            db.Majors.Add(major);
            db.Skills.Add(skill);
            db.OjtTerms.Add(term);

            var rec = new Account
            {
                Email = $"org.rec.{Guid.NewGuid():N}@acme.vn",
                DisplayName = "Acme HR",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.RECRUITER,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var admin = new Account
            {
                Email = $"org.adm.{Guid.NewGuid():N}@fe.edu.vn",
                DisplayName = "Org Admin",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.ADMIN,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.AddRange(rec, admin);
            await db.SaveChangesAsync();

            var org = new Organization
            {
                OrganizationName = "Acme Tech VN",
                IndustryField = "Software",
                AddressText = "District 9, HCMC",
                ApprovalStatus = OrganizationApprovalStatus.APPROVED,
                ApprovedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Organizations.Add(org);
            await db.SaveChangesAsync();

            db.OrganizationMembers.Add(new OrganizationMember
            {
                OrganizationId = org.OrganizationId,
                AccountId = rec.AccountId,
                FullName = "Acme HR",
                Email = rec.Email,
                MemberRole = OrganizationMemberRole.OWNER,
                IsActive = true,
                CreatedAt = now,
                UpdatedAt = now
            });
            await db.SaveChangesAsync();

            termId = term.OjtTermId;
            majorId = major.MajorId;
            skillId = skill.SkillId;
            recToken = jwt.GenerateAccessToken(rec.AccountId, "RECRUITER", org.OrganizationId, false, 30).AccessToken;
            adminToken = jwt.GenerateAccessToken(admin.AccountId, "ADMIN", null, false, 30).AccessToken;
        }

        // 1. GET & PUT /organizations/me
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var getOrgRes = await client.GetAsync("/api/v1/organizations/me");
        Assert.Equal(HttpStatusCode.OK, getOrgRes.StatusCode);

        var putOrgRes = await client.PutAsJsonAsync("/api/v1/organizations/me",
            new UpdateOrganizationProfileRequest("Acme Tech VN Updated", "AI & Cloud", "Thu Duc City", "https://acme.vn", "Updated intro"));
        Assert.Equal(HttpStatusCode.OK, putOrgRes.StatusCode);
        var putOrgEnv = await putOrgRes.Content.ReadFromJsonAsync<ApiResponse<UpdateOrganizationResultDto>>(JsonOpts);
        Assert.Equal("Acme Tech VN Updated", putOrgEnv!.Data!.OrganizationName);

        // 2. GET, POST, PUT /organizations/me/members
        var addMemRes = await client.PostAsJsonAsync("/api/v1/organizations/me/members",
            new AddOrganizationMemberRequest("Tech Lead 01", $"lead.{Guid.NewGuid():N}@acme.vn", "Principal Engineer", "INTERVIEWER"));
        Assert.Equal(HttpStatusCode.Created, addMemRes.StatusCode);
        var memEnv = await addMemRes.Content.ReadFromJsonAsync<ApiResponse<OrganizationMemberDto>>(JsonOpts);
        int memberId = memEnv!.Data!.MemberId;

        var listMemRes = await client.GetAsync("/api/v1/organizations/me/members");
        Assert.Equal(HttpStatusCode.OK, listMemRes.StatusCode);

        var updMemRes = await client.PutAsJsonAsync($"/api/v1/organizations/me/members/{memberId}",
            new UpdateOrganizationMemberRequest("Tech Lead Updated", "VP Engineering", "INTERVIEWER", true));
        Assert.Equal(HttpStatusCode.OK, updMemRes.StatusCode);

        // 3. Create, Update, Publish, Approve, ListMine, Close JobPosting
        var draftRes = await client.PostAsJsonAsync("/api/v1/job-postings",
            new CreateJobPostingDraftRequest(
                termId, "Backend Intern",
                "Build scalable REST APIs and microservices using ASP.NET Core 8 and SQL Server.",
                "Solid C#, EF Core, and SQL Server fundamentals.",
                "Allowance 5M",
                "ONSITE", "District 9, Ho Chi Minh City", 40, 3, now.AddDays(30), true, 5000000m, 2.5m, "IELTS 6.0",
                "HR Acme", "hr@acme.vn", "0901234567",
                new[] { majorId }, new[] { new PostingSkillInput(skillId, true) }));
        Assert.Equal(HttpStatusCode.Created, draftRes.StatusCode);
        var draftEnv = await draftRes.Content.ReadFromJsonAsync<ApiResponse<PostingStatusResultDto>>(JsonOpts);
        int postingId = draftEnv!.Data!.PostingId;

        var updPostRes = await client.PutAsJsonAsync($"/api/v1/job-postings/{postingId}",
            new UpdateJobPostingRequest(
                "Backend .NET Intern",
                "Build scalable REST APIs and background jobs with ASP.NET Core 8.",
                "C#, SQL Server, and REST API knowledge.",
                "Allowance 6M",
                "HYBRID", "Thu Duc City, Ho Chi Minh", 40, 4, now.AddDays(40), true, 6000000m, 2.8m, "IELTS 6.5",
                "HR Acme", "hr@acme.vn", "0901234567",
                new[] { majorId }, new[] { new PostingSkillInput(skillId, true) }));
        Assert.Equal(HttpStatusCode.OK, updPostRes.StatusCode);

        var pubRes = await client.PostAsync($"/api/v1/job-postings/{postingId}/publish", null);
        Assert.Equal(HttpStatusCode.OK, pubRes.StatusCode);

        // Admin approves posting
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        var approveRes = await client.PatchAsJsonAsync($"/api/v1/admin/job-postings/{postingId}/status",
            new ApproveOrRejectPostingRequest("APPROVE", null));
        Assert.Equal(HttpStatusCode.OK, approveRes.StatusCode);

        // Recruiter lists own postings and closes posting
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var myPostsRes = await client.GetAsync("/api/v1/organizations/me/job-postings");
        Assert.Equal(HttpStatusCode.OK, myPostsRes.StatusCode);

        var closeRes = await client.PostAsync($"/api/v1/job-postings/{postingId}/close", null);
        Assert.Equal(HttpStatusCode.OK, closeRes.StatusCode);
    }

    [Fact]
    public async Task Student_CvDelete_ApplicationWithdraw_Timeline_And_Notifications()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        int postingId;
        string stuToken;
        string studentCode;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var major = new Major { MajorCode = $"SE{Random.Shared.Next(100, 999)}", MajorName = "SE", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var term = new OjtTerm { TermCode = $"TW{Random.Shared.Next(100, 999)}", TermName = "Withdraw Term", StartsAt = now.AddDays(-5), EndsAt = now.AddDays(90), IsCurrent = true, CreatedAt = now, UpdatedAt = now };
            db.Majors.Add(major);
            db.OjtTerms.Add(term);

            var stu = new Account
            {
                Email = $"stu.wd.{Guid.NewGuid():N}@fpt.edu.vn",
                DisplayName = "Student Withdraw",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.Add(stu);
            await db.SaveChangesAsync();

            studentCode = $"SE{Random.Shared.Next(100000, 999999)}";
            var profile = new StudentProfile
            {
                AccountId = stu.AccountId,
                MajorId = major.MajorId,
                StudentCode = studentCode,
                FullName = "Student Withdraw",
                CreatedAt = now,
                UpdatedAt = now
            };
            db.StudentProfiles.Add(profile);
            await db.SaveChangesAsync();

            db.TermEnrollments.Add(new TermEnrollment
            {
                OjtTermId = term.OjtTermId,
                StudentProfileId = profile.StudentProfileId,
                EnrollmentStatus = EnrollmentStatus.ELIGIBLE,
                HasAttendedOrientation = true,
                CreatedAt = now,
                UpdatedAt = now
            });

            var org = new Organization
            {
                OrganizationName = "Withdraw Corp",
                IndustryField = "Tech",
                AddressText = "HCM",
                ApprovalStatus = OrganizationApprovalStatus.APPROVED,
                ApprovedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Organizations.Add(org);
            await db.SaveChangesAsync();

            var posting = new JobPosting
            {
                OrganizationId = org.OrganizationId,
                OjtTermId = term.OjtTermId,
                PostingTitle = "QA Intern",
                JobDescriptionText = "Test APIs",
                RequirementText = "xUnit",
                WorkMode = WorkMode.ONSITE,
                WorkLocationText = "HCM",
                WeeklyHourCount = 40,
                QuotaCount = 5,
                DeadlineAt = now.AddDays(20),
                PostingStatus = PostingStatus.PUBLISHED,
                PublishedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.JobPostings.Add(posting);
            db.Notifications.Add(new Notification
            {
                AccountId = stu.AccountId,
                NotificationChannel = NotificationChannel.IN_APP,
                NotificationType = "WELCOME",
                TitleText = "Chào mừng OJT",
                BodyText = "Chúc bạn thực tập tốt",
                DeduplicationKey = $"WELCOME:{Guid.NewGuid():N}",
                ScheduledAt = now.AddMinutes(-1),
                DeliveryStatus = NotificationDeliveryStatus.SENT,
                SentAt = now,
                CreatedAt = now,
                UpdatedAt = now
            });
            await db.SaveChangesAsync();

            postingId = posting.JobPostingId;
            stuToken = jwt.GenerateAccessToken(stu.AccountId, "STUDENT", null, false, 30).AccessToken;
        }

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);

        // 1. Invalid CV file extension (.exe) -> 422 UnprocessableEntity
        using (var badForm = new MultipartFormDataContent())
        {
            var badBytes = new ByteArrayContent(Encoding.UTF8.GetBytes("MZ"));
            badBytes.Headers.ContentType = MediaTypeHeaderValue.Parse("application/octet-stream");
            badForm.Add(badBytes, "file", "malware.exe");
            var badRes = await client.PostAsync("/api/v1/students/me/cvs", badForm);
            Assert.Equal(HttpStatusCode.UnprocessableEntity, badRes.StatusCode);
        }

        // 2. Upload 2 valid PDFs (BR-STU-CV-002: MSSV_HO VA TEN.pdf) -> Delete 1st CV
        int cvToDeleteId;
        int cvToUseId;
        using (var form1 = new MultipartFormDataContent())
        {
            var pdf1 = new ByteArrayContent("%PDF-1.4 dummy 1"u8.ToArray());
            pdf1.Headers.ContentType = MediaTypeHeaderValue.Parse("application/pdf");
            form1.Add(pdf1, "file", $"{studentCode}_STUDENT WITHDRAW.pdf");
            var up1 = await client.PostAsync("/api/v1/students/me/cvs", form1);
            Assert.Equal(HttpStatusCode.Created, up1.StatusCode);
            cvToDeleteId = (await up1.Content.ReadFromJsonAsync<ApiResponse<CvDto>>(JsonOpts))!.Data!.CvId;
        }
        using (var form2 = new MultipartFormDataContent())
        {
            var pdf2 = new ByteArrayContent("%PDF-1.4 dummy 2"u8.ToArray());
            pdf2.Headers.ContentType = MediaTypeHeaderValue.Parse("application/pdf");
            form2.Add(pdf2, "file", $"{studentCode}_STUDENT WITHDRAW TWO.pdf");
            var up2 = await client.PostAsync("/api/v1/students/me/cvs", form2);
            Assert.Equal(HttpStatusCode.Created, up2.StatusCode);
            cvToUseId = (await up2.Content.ReadFromJsonAsync<ApiResponse<CvDto>>(JsonOpts))!.Data!.CvId;
        }

        var delCvRes = await client.DeleteAsync($"/api/v1/students/me/cvs/{cvToDeleteId}");
        Assert.Equal(HttpStatusCode.OK, delCvRes.StatusCode);

        // 3. Apply, Get My Applications, Get Timeline, Withdraw
        var applyRes = await client.PostAsJsonAsync($"/api/v1/job-postings/{postingId}/applications",
            new SubmitApplicationRequest(cvToUseId));
        Assert.Equal(HttpStatusCode.Created, applyRes.StatusCode);
        var applyEnv = await applyRes.Content.ReadFromJsonAsync<ApiResponse<SubmitApplicationResultDto>>(JsonOpts);
        int applicationId = applyEnv!.Data!.ApplicationId;

        var myAppsRes = await client.GetAsync("/api/v1/students/me/applications");
        Assert.Equal(HttpStatusCode.OK, myAppsRes.StatusCode);

        var timelineRes = await client.GetAsync($"/api/v1/applications/{applicationId}/timeline");
        Assert.Equal(HttpStatusCode.OK, timelineRes.StatusCode);

        var withdrawRes = await client.PostAsJsonAsync($"/api/v1/applications/{applicationId}/withdraw",
            new WithdrawApplicationRequest("Accepted another opportunity"));
        Assert.Equal(HttpStatusCode.OK, withdrawRes.StatusCode);

        // 4. Notifications list & mark read
        var notifRes = await client.GetAsync("/api/v1/notifications");
        Assert.Equal(HttpStatusCode.OK, notifRes.StatusCode);
        var notifEnv = await notifRes.Content.ReadFromJsonAsync<ApiResponse<NotificationListDto>>(JsonOpts);
        Assert.NotEmpty(notifEnv!.Data!.Items);

        long notifId = notifEnv.Data.Items[0].NotificationId;
        var readRes = await client.PatchAsync($"/api/v1/notifications/{notifId}/read", null);
        Assert.Equal(HttpStatusCode.OK, readRes.StatusCode);
    }

    [Fact]
    public async Task Interview_ConflictRescheduleCancel_And_Offer_DeclineWithdrawConfirmed()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        int app1Id;
        int app2Id;
        int memberId;
        int termId;
        string stuToken;
        string recToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var major = new Major { MajorCode = $"IA{Random.Shared.Next(100, 999)}", MajorName = "IA", IsActive = true, CreatedAt = now, UpdatedAt = now };
            var term = new OjtTerm { TermCode = $"IO{Random.Shared.Next(100, 999)}", TermName = "Interview Offer Term", StartsAt = now.AddDays(-5), EndsAt = now.AddDays(90), IsCurrent = true, CreatedAt = now, UpdatedAt = now };
            db.Majors.Add(major);
            db.OjtTerms.Add(term);

            var stu = new Account
            {
                Email = $"io.stu.{Guid.NewGuid():N}@fpt.edu.vn",
                DisplayName = "IO Student",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var rec = new Account
            {
                Email = $"io.rec.{Guid.NewGuid():N}@corp.vn",
                DisplayName = "IO Recruiter",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.RECRUITER,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.AddRange(stu, rec);
            await db.SaveChangesAsync();

            var profile = new StudentProfile
            {
                AccountId = stu.AccountId,
                MajorId = major.MajorId,
                StudentCode = $"SE{Random.Shared.Next(100000, 999999)}",
                FullName = "IO Student",
                CreatedAt = now,
                UpdatedAt = now
            };
            db.StudentProfiles.Add(profile);
            await db.SaveChangesAsync();

            var enrollment = new TermEnrollment
            {
                OjtTermId = term.OjtTermId,
                StudentProfileId = profile.StudentProfileId,
                EnrollmentStatus = EnrollmentStatus.ACTIVE,
                HasAttendedOrientation = true,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.TermEnrollments.Add(enrollment);

            var cv = new Cv
            {
                StudentProfileId = profile.StudentProfileId,
                OriginalFileName = "io_cv.pdf",
                StoragePath = "mock/io_cv.pdf",
                ContentType = "application/pdf",
                FileSizeByte = 1024,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Cvs.Add(cv);

            var org = new Organization
            {
                OrganizationName = "IO Corp",
                IndustryField = "Tech",
                AddressText = "HCM",
                ApprovalStatus = OrganizationApprovalStatus.APPROVED,
                ApprovedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Organizations.Add(org);
            await db.SaveChangesAsync();

            var mem = new OrganizationMember
            {
                OrganizationId = org.OrganizationId,
                AccountId = rec.AccountId,
                FullName = "Interviewer A",
                Email = rec.Email,
                MemberRole = OrganizationMemberRole.OWNER,
                IsActive = true,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.OrganizationMembers.Add(mem);

            var p1 = new JobPosting
            {
                OrganizationId = org.OrganizationId,
                OjtTermId = term.OjtTermId,
                PostingTitle = "DevOps Intern",
                JobDescriptionText = "Docker/K8s",
                RequirementText = "Linux",
                WorkMode = WorkMode.ONSITE,
                WorkLocationText = "HCM",
                WeeklyHourCount = 40,
                QuotaCount = 3,
                DeadlineAt = now.AddDays(20),
                PostingStatus = PostingStatus.PUBLISHED,
                PublishedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            var p2 = new JobPosting
            {
                OrganizationId = org.OrganizationId,
                OjtTermId = term.OjtTermId,
                PostingTitle = "Cloud Intern",
                JobDescriptionText = "AWS/GCP",
                RequirementText = "Cloud",
                WorkMode = WorkMode.ONSITE,
                WorkLocationText = "HCM",
                WeeklyHourCount = 40,
                QuotaCount = 3,
                DeadlineAt = now.AddDays(20),
                PostingStatus = PostingStatus.PUBLISHED,
                PublishedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.JobPostings.AddRange(p1, p2);
            await db.SaveChangesAsync();

            var a1 = new Application
            {
                JobPostingId = p1.JobPostingId,
                TermEnrollmentId = enrollment.TermEnrollmentId,
                CvId = cv.CvId,
                ApplicationStatus = ApplicationStatus.SHORTLISTED,
                SubmittedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            var a2 = new Application
            {
                JobPostingId = p2.JobPostingId,
                TermEnrollmentId = enrollment.TermEnrollmentId,
                CvId = cv.CvId,
                ApplicationStatus = ApplicationStatus.SHORTLISTED,
                SubmittedAt = now,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Applications.AddRange(a1, a2);
            await db.SaveChangesAsync();

            app1Id = a1.ApplicationId;
            app2Id = a2.ApplicationId;
            memberId = mem.OrganizationMemberId;
            termId = term.OjtTermId;
            stuToken = jwt.GenerateAccessToken(stu.AccountId, "STUDENT", null, false, 30).AccessToken;
            recToken = jwt.GenerateAccessToken(rec.AccountId, "RECRUITER", org.OrganizationId, false, 30).AccessToken;
        }

        var slotStart = now.AddDays(3).Date.AddHours(9);
        var slotEnd = slotStart.AddHours(1);

        // 1. Conflict check (none) -> Propose interview -> Conflict check (has conflict)
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var noConfRes = await client.PostAsJsonAsync("/api/v1/interviews/conflict-checks",
            new CheckInterviewConflictsRequest(app1Id, slotStart, slotEnd, new[] { memberId }));
        Assert.Equal(HttpStatusCode.OK, noConfRes.StatusCode);
        var noConfEnv = await noConfRes.Content.ReadFromJsonAsync<ApiResponse<InterviewConflictsResultDto>>(JsonOpts);
        Assert.False(noConfEnv!.Data!.HasConflict);

        var propRes = await client.PostAsJsonAsync($"/api/v1/applications/{app1Id}/interviews",
            new ProposeInterviewSlotRequest(slotStart, slotEnd, "ONLINE", null, "https://meet.google.com/abc", new[] { memberId }));
        Assert.Equal(HttpStatusCode.Created, propRes.StatusCode);
        int interviewId = (await propRes.Content.ReadFromJsonAsync<ApiResponse<ProposeInterviewResultDto>>(JsonOpts))!.Data!.InterviewId;

        var hasConfRes = await client.PostAsJsonAsync("/api/v1/interviews/conflict-checks",
            new CheckInterviewConflictsRequest(app2Id, slotStart.AddMinutes(15), slotEnd, new[] { memberId }));
        Assert.Equal(HttpStatusCode.OK, hasConfRes.StatusCode);
        var hasConfEnv = await hasConfRes.Content.ReadFromJsonAsync<ApiResponse<InterviewConflictsResultDto>>(JsonOpts);
        Assert.True(hasConfEnv!.Data!.HasConflict);

        // 2. Student requests reschedule -> Recruiter cancels
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var reschedRes = await client.PostAsJsonAsync($"/api/v1/interviews/{interviewId}/reschedule-requests",
            new RequestInterviewRescheduleRequest("Conflict with final exam"));
        Assert.Equal(HttpStatusCode.OK, reschedRes.StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var cancelRes = await client.PostAsJsonAsync($"/api/v1/interviews/{interviewId}/cancel",
            new CancelInterviewRequest("Cancelled to reschedule"));
        Assert.Equal(HttpStatusCode.OK, cancelRes.StatusCode);

        // Negative test: cannot send offer when application is not INTERVIEWED_PASSED -> 422
        var prematureOfferRes = await client.PostAsJsonAsync($"/api/v1/applications/{app1Id}/offers",
            new SendOfferRequest(48, "Premature offer before passing interview"));
        Assert.Equal(HttpStatusCode.UnprocessableEntity, prematureOfferRes.StatusCode);

        // Complete interview round 2 on app1 & app2 -> PASSED so offers can be sent
        var prop1b = await client.PostAsJsonAsync($"/api/v1/applications/{app1Id}/interviews",
            new ProposeInterviewSlotRequest(slotStart.AddDays(1), slotEnd.AddDays(1), "ONLINE", null, "https://meet.google.com/r2a", new[] { memberId }));
        Assert.Equal(HttpStatusCode.Created, prop1b.StatusCode);
        int iv1bId = (await prop1b.Content.ReadFromJsonAsync<ApiResponse<ProposeInterviewResultDto>>(JsonOpts))!.Data!.InterviewId;

        var prop2 = await client.PostAsJsonAsync($"/api/v1/applications/{app2Id}/interviews",
            new ProposeInterviewSlotRequest(slotStart.AddDays(2), slotEnd.AddDays(2), "ONLINE", null, "https://meet.google.com/r2b", new[] { memberId }));
        Assert.Equal(HttpStatusCode.Created, prop2.StatusCode);
        int iv2Id = (await prop2.Content.ReadFromJsonAsync<ApiResponse<ProposeInterviewResultDto>>(JsonOpts))!.Data!.InterviewId;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        Assert.Equal(HttpStatusCode.OK, (await client.PostAsync($"/api/v1/interviews/{iv1bId}/confirm", null)).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await client.PostAsync($"/api/v1/interviews/{iv2Id}/confirm", null)).StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        Assert.Equal(HttpStatusCode.OK, (await client.PostAsJsonAsync($"/api/v1/interviews/{iv1bId}/result",
            new RecordInterviewResultRequest("PASSED", 8.5m, "Good DevOps skills"))).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await client.PostAsJsonAsync($"/api/v1/interviews/{iv2Id}/result",
            new RecordInterviewResultRequest("PASSED", 9.0m, "Strong Cloud skills"))).StatusCode);

        // 3. Offer Decline & Withdraw & Accept -> Confirmed Students
        var offer1Res = await client.PostAsJsonAsync($"/api/v1/applications/{app1Id}/offers",
            new SendOfferRequest(48, "Offer 1 conditions"));
        Assert.Equal(HttpStatusCode.Created, offer1Res.StatusCode);
        int offer1Id = (await offer1Res.Content.ReadFromJsonAsync<ApiResponse<SendOfferResultDto>>(JsonOpts))!.Data!.OfferId;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var myOffersRes = await client.GetAsync("/api/v1/students/me/offers");
        Assert.Equal(HttpStatusCode.OK, myOffersRes.StatusCode);

        var decRes = await client.PostAsJsonAsync($"/api/v1/offers/{offer1Id}/decline",
            new DeclineOfferRequest("Prefer another role"));
        Assert.Equal(HttpStatusCode.OK, decRes.StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var offer2Res = await client.PostAsJsonAsync($"/api/v1/applications/{app2Id}/offers",
            new SendOfferRequest(48, "Offer 2 initial"));
        Assert.Equal(HttpStatusCode.Created, offer2Res.StatusCode);
        int offer2Id = (await offer2Res.Content.ReadFromJsonAsync<ApiResponse<SendOfferResultDto>>(JsonOpts))!.Data!.OfferId;

        var wdOfferRes = await client.PostAsJsonAsync($"/api/v1/offers/{offer2Id}/withdraw",
            new WithdrawOfferRequest("Updating offer terms"));
        Assert.Equal(HttpStatusCode.OK, wdOfferRes.StatusCode);

        var offer3Res = await client.PostAsJsonAsync($"/api/v1/applications/{app2Id}/offers",
            new SendOfferRequest(72, "Offer 2 revised"));
        Assert.Equal(HttpStatusCode.Created, offer3Res.StatusCode);
        int offer3Id = (await offer3Res.Content.ReadFromJsonAsync<ApiResponse<SendOfferResultDto>>(JsonOpts))!.Data!.OfferId;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", stuToken);
        var accRes = await client.PostAsync($"/api/v1/offers/{offer3Id}/accept", null);
        Assert.Equal(HttpStatusCode.OK, accRes.StatusCode);

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", recToken);
        var confirmedRes = await client.GetAsync($"/api/v1/organizations/me/confirmed-students?termId={termId}");
        Assert.Equal(HttpStatusCode.OK, confirmedRes.StatusCode);
    }

    [Fact]
    public async Task Admin_Catalogs_Terms_Settings_SystemConfig_Enrollments_And_SkillGap()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        string adminToken;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var admin = new Account
            {
                Email = $"adm.cfg.{Guid.NewGuid():N}@fe.edu.vn",
                DisplayName = "Config Admin",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.ADMIN,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.Add(admin);
            if (!db.SystemConfigs.Any(c => c.ConfigCode == "MAX_CV_SIZE_MB"))
            {
                db.SystemConfigs.Add(new SystemConfig
                {
                    ConfigCode = "MAX_CV_SIZE_MB",
                    ConfigValue = "5",
                    ValueType = ConfigValueType.INT,
                    DescriptionText = "Max CV size",
                    CreatedAt = now,
                    UpdatedAt = now
                });
            }
            await db.SaveChangesAsync();
            adminToken = jwt.GenerateAccessToken(admin.AccountId, "ADMIN", null, false, 30).AccessToken;
        }

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);

        // 1. Catalog Create + Update
        var catCreateRes = await client.PostAsJsonAsync("/api/v1/admin/catalogs/skills",
            new CreateCatalogItemRequest($"K8S_{Random.Shared.Next(100, 999)}", "Kubernetes", "DevOps", true));
        Assert.Equal(HttpStatusCode.Created, catCreateRes.StatusCode);
        int itemId = (await catCreateRes.Content.ReadFromJsonAsync<ApiResponse<CatalogItemResultDto>>(JsonOpts))!.Data!.ItemId;

        var catUpdateRes = await client.PutAsJsonAsync($"/api/v1/admin/catalogs/skills/{itemId}",
            new UpdateCatalogItemRequest(null, "Kubernetes & Helm", "Cloud", true));
        Assert.Equal(HttpStatusCode.OK, catUpdateRes.StatusCode);

        // 2. Term Create + Update + Term Settings
        var termCreateRes = await client.PostAsJsonAsync("/api/v1/admin/terms",
            new CreateOjtTermRequest($"FA{Random.Shared.Next(100, 999)}", "Fall Test Term", now, now.AddDays(90), false,
                new[] { new TermMilestoneDto("REGISTRATION_OPEN", now, now.AddDays(30), "Mở đăng ký") }, null));
        Assert.Equal(HttpStatusCode.Created, termCreateRes.StatusCode);
        int termId = (await termCreateRes.Content.ReadFromJsonAsync<ApiResponse<CreateOjtTermResultDto>>(JsonOpts))!.Data!.TermId;

        var termUpdRes = await client.PutAsJsonAsync($"/api/v1/admin/terms/{termId}",
            new UpdateOjtTermRequest("Fall Test Term Updated", now, now.AddDays(95), false,
                new[] { new TermMilestoneDto("REGISTRATION_OPEN", now, now.AddDays(35), "Mở đăng ký") }));
        Assert.Equal(HttpStatusCode.OK, termUpdRes.StatusCode);

        var settingsRes = await client.PutAsJsonAsync($"/api/v1/admin/terms/{termId}/settings",
            new UpdateTermSettingsRequest(new[] { new TermSettingInput("MAX_CONCURRENT_APPLICATIONS", "3", "Max 3 apps") }));
        Assert.Equal(HttpStatusCode.OK, settingsRes.StatusCode);

        // 3. System Config GET & PUT
        var getCfgRes = await client.GetAsync("/api/v1/admin/system-config");
        Assert.Equal(HttpStatusCode.OK, getCfgRes.StatusCode);

        var putCfgRes = await client.PutAsJsonAsync("/api/v1/admin/system-config/MAX_CV_SIZE_MB",
            new UpdateSystemConfigRequest("10", "Maximum CV size in MB"));
        Assert.Equal(HttpStatusCode.OK, putCfgRes.StatusCode);

        // 4. Enrollments & Skill-Gap & Overview Statistics
        var enrRes = await client.GetAsync($"/api/v1/admin/terms/{termId}/enrollments");
        Assert.Equal(HttpStatusCode.OK, enrRes.StatusCode);

        var ovRes = await client.GetAsync($"/api/v1/admin/statistics/overview?termId={termId}");
        Assert.Equal(HttpStatusCode.OK, ovRes.StatusCode);

        var sgRes = await client.GetAsync($"/api/v1/admin/statistics/skill-gap?termId={termId}");
        Assert.Equal(HttpStatusCode.OK, sgRes.StatusCode);
    }
}
