using System.Text.Json;

namespace SmartOjt.BLL.Contracts;

public sealed record StartMockInterviewRequest(
    int? InterviewId,
    int? ApplicationId,
    string? CustomRole,
    string Locale = "vi",
    string Gender = "female",
    string DifficultyLevel = "basic"
);

public sealed record MockSkillMasteryDto(
    string SkillName,
    double MasteryLevel,
    string? LastFeedback
);

public sealed record MockAcousticMetricsDto(
    double DurationSeconds,
    int WordCount,
    double Wpm,
    int LongPauseCount,
    double PauseRatio,
    int FillerWordCount,
    double AcousticFluencyScore
);

public sealed record MockInterviewTurnDto(
    long TurnId,
    int TurnOrder,
    string Stage,
    string AiQuestionText,
    string? StudentTranscript,
    MockAcousticMetricsDto? AcousticMetrics,
    DateTime CreatedAt
);

public sealed record MockSubScoresDto(
    double Fluency,
    double Clarity,
    double TechnicalAccuracy,
    double CvConsistency
);

public sealed record MockAcousticSummaryDto(
    double AvgWpm,
    int TotalFillerWords,
    int TotalLongPauses,
    double AvgAcousticFluency
);

public sealed record MockTurnBreakdownDto(
    int TurnOrder,
    string Stage,
    string Question,
    string StudentAnswer,
    double Score,
    string Feedback,
    string SuggestedAnswer
);

public sealed record MockSkillUpdateDto(
    string SkillName,
    double NewMasteryLevel,
    string Feedback
);

public sealed record MockEvaluationReportDto(
    double OverallScore,
    MockSubScoresDto SubScores,
    MockAcousticSummaryDto AcousticSummary,
    string SummaryFeedback,
    List<MockTurnBreakdownDto> TurnBreakdowns,
    List<string> ImprovementPlan,
    List<MockSkillUpdateDto> SkillUpdates,
    string ModelVersion
);

public sealed record StartMockInterviewResultDto(
    long SessionId,
    string PostingTitle,
    string CurrentStage,
    string GreetingText,
    string? AudioBase64,
    string? AudioMimeType,
    bool TtsFallback,
    string CvSummary,
    string JdSummary,
    List<string> SkillGaps
);

public sealed record MockInterviewTurnResultDto(
    long SessionId,
    string CurrentStage,
    int TurnCount,
    string StudentTranscript,
    MockAcousticMetricsDto AcousticMetrics,
    string Decision,
    string AiText,
    string TargetSkill,
    string? AudioBase64,
    string? AudioMimeType,
    bool TtsFallback,
    bool IsEnded
);

public sealed record MockInterviewSessionSummaryDto(
    long SessionId,
    string PostingTitle,
    string CurrentStage,
    int TurnCount,
    string Status,
    string Locale,
    DateTime StartedAt,
    DateTime? EndedAt,
    double? OverallScore
);

public sealed record MockInterviewSessionDetailDto(
    long SessionId,
    string PostingTitle,
    string CurrentStage,
    int TurnCount,
    string Status,
    string Locale,
    DateTime StartedAt,
    DateTime? EndedAt,
    List<MockInterviewTurnDto> Turns,
    MockEvaluationReportDto? Evaluation
);

// ---- Internal AI-Service Payloads ----
internal sealed record AiStartMockInterviewPayload(
    string StudentName,
    string PostingTitle,
    string CvText,
    string JdText,
    string Locale,
    string Gender,
    string DifficultyLevel,
    List<MockSkillMasteryDto> PreviousWeaknesses
);

internal sealed record AiStartMockInterviewResponse(
    JsonElement State,
    string GreetingText,
    string? AudioBase64,
    string? AudioMimeType,
    bool TtsFallback
);

internal sealed record AiMockInterviewTurnResponse(
    JsonElement State,
    string StudentTranscript,
    MockAcousticMetricsDto AcousticMetrics,
    string Decision,
    string AiText,
    string TargetSkill,
    string? AudioBase64,
    string? AudioMimeType,
    bool TtsFallback,
    bool IsEnded
);

internal sealed record AiEvaluateTurnPayload(
    int TurnOrder,
    string Stage,
    string AiQuestion,
    string StudentTranscript,
    MockAcousticMetricsDto? AcousticMetrics
);

internal sealed record AiEvaluateMockInterviewPayload(
    JsonElement State,
    List<AiEvaluateTurnPayload> Turns
);
