namespace SmartOjt.DAL.Entities;

public class MockInterviewEvaluation
{
    public long EvaluationId { get; set; }
    public long SessionId { get; set; }
    public double OverallScore { get; set; }
    public double FluencyScore { get; set; }
    public double ClarityScore { get; set; }
    public double TechnicalScore { get; set; }
    public double CvConsistencyScore { get; set; }
    public string AcousticSummaryJson { get; set; } = "{}";
    public string SummaryFeedback { get; set; } = string.Empty;
    public string TurnBreakdownsJson { get; set; } = "[]";
    public string ImprovementPlanJson { get; set; } = "[]";
    public string ModelVersion { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; }

    public MockInterviewSession? Session { get; set; }
}
