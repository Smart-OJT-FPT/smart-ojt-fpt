using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Services;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Entities;
using SmartOjt.DAL.Enums;
using Xunit;

namespace SmartOjt.UnitTests;

public sealed class MockInterviewServiceTests
{
    private sealed class StubAiClient : IAiClient
    {
        public Task<TResponse> PostInternalAsync<TRequest, TResponse>(
            string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
        {
            object result = internalPath switch
            {
                "/internal/mock-interview/start" => new
                {
                    state = new
                    {
                        locale = "vi",
                        studentName = "Tam",
                        postingTitle = "Backend Intern",
                        currentStage = "GREETING_WARMUP",
                        turnCount = 1,
                        stageTurnCount = 1,
                        followupCount = 0,
                        maxTurns = 8,
                        maxFollowupsPerTopic = 1,
                        cvSummary = "Node.js & C#",
                        jdSummary = "REST API & SQL",
                        skillGaps = new[] { "Redis" },
                        previousWeaknesses = Array.Empty<object>(),
                        coveredTopics = Array.Empty<string>()
                    },
                    greetingText = "Chào Tâm, em giới thiệu về bản thân nhé.",
                    audioBase64 = "ZmFrZQ==",
                    audioMimeType = "audio/mpeg",
                    ttsFallback = false
                },
                "/internal/mock-interview/evaluate" => new
                {
                    overallScore = 8.4,
                    subScores = new { fluency = 8.5, clarity = 8.5, technicalAccuracy = 8.0, cvConsistency = 8.8 },
                    acousticSummary = new { avgWpm = 140.0, totalFillerWords = 1, totalLongPauses = 0, avgAcousticFluency = 8.8 },
                    summaryFeedback = "Trả lời rành mạch.",
                    turnBreakdowns = new[]
                    {
                        new { turnOrder = 1, stage = "GREETING_WARMUP", question = "Chào Tâm...", studentAnswer = "Em là Tâm.", score = 8.5, feedback = "Tốt", suggestedAnswer = "Nêu thêm dự án." }
                    },
                    improvementPlan = new[] { "Ôn thêm Redis" },
                    skillUpdates = new[] { new { skillName = "REST API", newMasteryLevel = 8.2, feedback = "Vững" } },
                    modelVersion = "gemini-test"
                },
                _ => new { }
            };

            var json = JsonSerializer.Serialize(result);
            return Task.FromResult(JsonSerializer.Deserialize<TResponse>(json, new JsonSerializerOptions(JsonSerializerDefaults.Web))!);
        }

        public Task<(byte[] Bytes, string? HighlightPage, string? HighlightCount)> PostInternalPdfAsync<TRequest>(
            string internalPath, TRequest payload, int timeoutSeconds, CancellationToken cancellationToken = default)
            => Task.FromResult((Array.Empty<byte>(), (string?)null, (string?)null));

        public Task<TResponse> PostInternalMultipartAsync<TResponse>(
            string internalPath, byte[] fileBytes, string fileFieldName, string fileName, string contentType,
            IReadOnlyDictionary<string, string> formFields, int timeoutSeconds, CancellationToken cancellationToken = default)
        {
            var result = new
            {
                state = new
                {
                    locale = "vi",
                    studentName = "Tam",
                    postingTitle = "Backend Intern",
                    currentStage = "CV_DEEP_DIVE",
                    turnCount = 2,
                    stageTurnCount = 1,
                    followupCount = 0,
                    maxTurns = 8,
                    maxFollowupsPerTopic = 1,
                    cvSummary = "Node.js & C#",
                    jdSummary = "REST API & SQL",
                    skillGaps = new[] { "Redis" },
                    previousWeaknesses = Array.Empty<object>(),
                    coveredTopics = new[] { "Intro" }
                },
                studentTranscript = "Em là Tâm, sinh viên FPT.",
                acousticMetrics = new
                {
                    durationSeconds = 4.0,
                    wordCount = 6,
                    wpm = 140.0,
                    longPauseCount = 0,
                    pauseRatio = 0.0,
                    fillerWordCount = 0,
                    acousticFluencyScore = 9.0
                },
                decision = "NEXT_QUESTION",
                aiText = "Em kể về dự án REST API nhé.",
                targetSkill = "REST API",
                audioBase64 = "ZmFrZQ==",
                audioMimeType = "audio/mpeg",
                ttsFallback = false,
                isEnded = false
            };

            var json = JsonSerializer.Serialize(result);
            return Task.FromResult(JsonSerializer.Deserialize<TResponse>(json, new JsonSerializerOptions(JsonSerializerDefaults.Web))!);
        }
    }

    private static AppDbContext CreateDb()
    {
        var opts = new DbContextOptionsBuilder<AppDbContext>()
            .UseInMemoryDatabase(Guid.NewGuid().ToString())
            .Options;
        return new AppDbContext(opts);
    }

    [Fact]
    public async Task Start_Turn_Complete_Persists_Session_And_SkillMastery()
    {
        await using var db = CreateDb();
        db.Majors.Add(new Major { MajorId = 1, MajorCode = "SE", MajorName = "Software Engineering" });
        db.Accounts.Add(new Account { AccountId = 10, Email = "tam@fpt.edu.vn" });
        db.StudentProfiles.Add(new StudentProfile
        {
            StudentProfileId = 100,
            AccountId = 10,
            MajorId = 1,
            StudentCode = "SE180001",
            FullName = "Nguyễn Văn Minh Tâm"
        });
        await db.SaveChangesAsync();

        var svc = new MockInterviewService(db, new StubAiClient());
        var user = new CurrentUserContext(10, "STUDENT", null, null);

        var started = await svc.StartSessionAsync(user, new StartMockInterviewRequest(null, null, "Backend Intern", "vi"));
        Assert.True(started.SessionId > 0);
        Assert.Equal("GREETING_WARMUP", started.CurrentStage);

        var turn = await svc.SubmitTurnAsync(user, started.SessionId, new byte[] { 1, 2, 3, 4 }, "ans.webm", "audio/webm");
        Assert.Equal("CV_DEEP_DIVE", turn.CurrentStage);
        Assert.Equal(2, turn.TurnCount);

        var report = await svc.CompleteSessionAsync(user, started.SessionId);
        Assert.Equal(8.4, report.OverallScore);

        var mastery = await db.StudentSkillMasteries.FirstOrDefaultAsync(m => m.StudentProfileId == 100 && m.SkillName == "REST API");
        Assert.NotNull(mastery);
        Assert.Equal(8.2, mastery!.MasteryLevel);

        // Idempotent second call
        var report2 = await svc.CompleteSessionAsync(user, started.SessionId);
        Assert.Equal(8.4, report2.OverallScore);
    }

    [Fact]
    public async Task SubmitTurn_Rejects_Empty_Audio()
    {
        await using var db = CreateDb();
        var svc = new MockInterviewService(db, new StubAiClient());
        var user = new CurrentUserContext(10, "STUDENT", null, null);

        var ex = await Assert.ThrowsAsync<BusinessException>(() =>
            svc.SubmitTurnAsync(user, 1, Array.Empty<byte>(), "empty.webm", "audio/webm"));
        Assert.Equal(ErrorCodes.Validation, ex.ErrorCode);
    }
}
