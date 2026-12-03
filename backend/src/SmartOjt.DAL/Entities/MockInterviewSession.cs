namespace SmartOjt.DAL.Entities;

public class MockInterviewSession
{
    public long SessionId { get; set; }
    public int StudentProfileId { get; set; }
    public int? InterviewId { get; set; }
    public int? ApplicationId { get; set; }
    public string PostingTitle { get; set; } = string.Empty;
    public string StateJson { get; set; } = "{}";
    public string CurrentStage { get; set; } = "GREETING_WARMUP";
    public int TurnCount { get; set; } = 1;
    public string Status { get; set; } = "IN_PROGRESS";
    public string Locale { get; set; } = "vi";
    public DateTime StartedAt { get; set; }
    public DateTime? EndedAt { get; set; }

    public StudentProfile? StudentProfile { get; set; }
    public ICollection<MockInterviewTurn> Turns { get; set; } = new List<MockInterviewTurn>();
    public MockInterviewEvaluation? Evaluation { get; set; }
}
