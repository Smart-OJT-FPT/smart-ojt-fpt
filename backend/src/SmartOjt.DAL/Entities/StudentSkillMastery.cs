namespace SmartOjt.DAL.Entities;

public class StudentSkillMastery
{
    public long MasteryId { get; set; }
    public int StudentProfileId { get; set; }
    public string SkillName { get; set; } = string.Empty;
    public double MasteryLevel { get; set; }
    public int PracticeCount { get; set; } = 1;
    public string? LastFeedback { get; set; }
    public DateTime UpdatedAt { get; set; }

    public StudentProfile? StudentProfile { get; set; }
}
