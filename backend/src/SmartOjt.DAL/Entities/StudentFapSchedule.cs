namespace SmartOjt.DAL.Entities;

/// <summary>
/// Lịch học FAP của sinh viên phục vụ kiểm tra trùng lịch khi đặt lịch phỏng vấn (Feature 12).
/// </summary>
public class StudentFapSchedule
{
    public int FapScheduleId { get; set; }
    public int StudentProfileId { get; set; }
    public string CourseCode { get; set; } = string.Empty;
    public string SlotLabel { get; set; } = string.Empty;
    public DateTime StartsAt { get; set; }
    public DateTime EndsAt { get; set; }
    public DateTime CreatedAt { get; set; }

    public StudentProfile StudentProfile { get; set; } = null!;
}
