using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class MockInterviewTurnConfiguration : IEntityTypeConfiguration<MockInterviewTurn>
{
    public void Configure(EntityTypeBuilder<MockInterviewTurn> builder)
    {
        builder.ToTable("MockInterviewTurn");
        builder.HasKey(e => e.TurnId);
        builder.Property(e => e.TurnId).HasColumnName("Turn_ID").IsRequired();
        builder.Property(e => e.SessionId).HasColumnName("Session_ID").IsRequired();
        builder.Property(e => e.TurnOrder).HasColumnName("Turn_Order").IsRequired();
        builder.Property(e => e.Stage).HasColumnName("Stage").HasMaxLength(40).IsRequired();
        builder.Property(e => e.AiQuestionText).HasColumnName("Ai_Question_Text").IsRequired();
        builder.Property(e => e.StudentTranscript).HasColumnName("Student_Transcript");
        builder.Property(e => e.DurationSeconds).HasColumnName("Duration_Seconds");
        builder.Property(e => e.WordCount).HasColumnName("Word_Count");
        builder.Property(e => e.Wpm).HasColumnName("Wpm");
        builder.Property(e => e.LongPauseCount).HasColumnName("Long_Pause_Count");
        builder.Property(e => e.PauseRatio).HasColumnName("Pause_Ratio");
        builder.Property(e => e.FillerWordCount).HasColumnName("Filler_Word_Count");
        builder.Property(e => e.AcousticFluencyScore).HasColumnName("Acoustic_Fluency_Score");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();

        builder.HasOne(e => e.Session)
            .WithMany(s => s.Turns)
            .HasForeignKey(e => e.SessionId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}
