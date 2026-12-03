using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;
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

public class EmailAndDispatchTests : IClassFixture<MockedExternalWebFactory>
{
    private static readonly JsonSerializerOptions JsonOpts = new(JsonSerializerDefaults.Web);
    private readonly MockedExternalWebFactory _factory;

    public EmailAndDispatchTests(MockedExternalWebFactory factory) => _factory = factory;

    [Fact]
    public async Task AdminResetFeidPassword_SendsEmailAndMarksNotificationSent_WithoutExposingPassword()
    {
        using var client = _factory.CreateClient();
        var now = DateTime.UtcNow;

        int targetAccountId;
        string adminToken;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var jwt = scope.ServiceProvider.GetRequiredService<IJwtTokenService>();

            var admin = new Account
            {
                Email = "admin.smtp@fe.edu.vn",
                DisplayName = "Admin SMTP",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.ADMIN,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            var stu = new Account
            {
                Email = "se180088@fpt.edu.vn",
                DisplayName = "Student 88",
                LoginProvider = LoginProvider.FEID,
                FeidUsername = "SE180088",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("OldPass123"),
                IsPasswordChangeRequired = false,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.AddRange(admin, stu);
            await db.SaveChangesAsync();

            targetAccountId = stu.AccountId;
            adminToken = jwt.GenerateAccessToken(admin.AccountId, "ADMIN", null, false, 30).AccessToken;
        }

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", adminToken);
        var res = await client.PostAsync($"/api/v1/admin/users/{targetAccountId}/reset-feid-password", null);
        Assert.Equal(HttpStatusCode.OK, res.StatusCode);

        var body = await res.Content.ReadAsStringAsync();
        Assert.DoesNotContain("PasswordHash", body, StringComparison.OrdinalIgnoreCase);

        var env = JsonSerializer.Deserialize<ApiResponse<ResetFeidPasswordResultDto>>(body, JsonOpts);
        Assert.True(env!.Data!.IsPasswordChangeRequired);
        Assert.Equal("se180088@fpt.edu.vn", env.Data.SentToEmail);

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var notif = await db.Notifications.FirstOrDefaultAsync(n => n.AccountId == targetAccountId && n.NotificationType == "FEID_PASSWORD_RESET");
            Assert.NotNull(notif);
            Assert.Equal(NotificationDeliveryStatus.SENT, notif!.DeliveryStatus);
        }
    }

    [Fact]
    public async Task NotificationDispatchJob_DispatchesPendingEmailAndMarksSent()
    {
        var now = DateTime.UtcNow;
        int accountId;
        long notifId;

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var acc = new Account
            {
                Email = "dispatch.test@fpt.edu.vn",
                DisplayName = "Dispatch User",
                LoginProvider = LoginProvider.GOOGLE,
                AccountRole = AccountRole.STUDENT,
                AccountStatus = AccountStatus.ACTIVE,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Accounts.Add(acc);
            await db.SaveChangesAsync();
            accountId = acc.AccountId;

            var n = new Notification
            {
                AccountId = accountId,
                NotificationChannel = NotificationChannel.EMAIL,
                NotificationType = "INTERVIEW_REMINDER",
                TitleText = "Nhắc lịch phỏng vấn",
                BodyText = "<p>Bạn có lịch phỏng vấn lúc 09:00</p>",
                DeduplicationKey = $"TEST_DISPATCH:{Guid.NewGuid():N}",
                ScheduledAt = now.AddMinutes(-1),
                DeliveryStatus = NotificationDeliveryStatus.PENDING,
                CreatedAt = now,
                UpdatedAt = now
            };
            db.Notifications.Add(n);
            await db.SaveChangesAsync();
            notifId = n.NotificationId;

            var svc = scope.ServiceProvider.GetRequiredService<INotificationService>();
            var sentCount = await svc.DispatchPendingNotificationsAsync();
            Assert.True(sentCount >= 1);
        }

        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var updated = await db.Notifications.FindAsync(notifId);
            Assert.Equal(NotificationDeliveryStatus.SENT, updated!.DeliveryStatus);
            Assert.NotNull(updated.SentAt);
        }
    }
}
