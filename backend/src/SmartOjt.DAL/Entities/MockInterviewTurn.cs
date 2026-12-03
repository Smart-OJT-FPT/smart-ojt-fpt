namespace SmartOjt.DAL.Entities;

public class MockInterviewTurn
{
    public long TurnId { get; set; }
    public long SessionId { get; set; }
    public int TurnOrder { get; set; }
    public string Stage { get; set; } = string.Empty;
    public string AiQuestionText { get; set; } = string.Empty;
    public string? StudentTranscript { get; set; }
    public double? DurationSeconds { get; set; }
    public int? WordCount { get; set; }
    public double? Wpm { get; set; }
    public int? LongPauseCount { get; set; }
    public double? PauseRatio { get; set; }
    public int? FillerWordCount { get; set; }
    public double? AcousticFluencyScore { get; set; }
    public DateTime CreatedAt { get; set; }

    public MockInterviewSession? Session { get; set; }
}
