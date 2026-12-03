using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class MockInterviewSessionConfiguration : IEntityTypeConfiguration<MockInterviewSession>
{
    public void Configure(EntityTypeBuilder<MockInterviewSession> builder)
    {
        builder.ToTable("MockInterviewSession");
        builder.HasKey(e => e.SessionId);
        builder.Property(e => e.SessionId).HasColumnName("Session_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.InterviewId).HasColumnName("Interview_ID");
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID");
        builder.Property(e => e.PostingTitle).HasColumnName("Posting_Title").HasMaxLength(200).IsRequired();
        builder.Property(e => e.StateJson).HasColumnName("State_Json").IsRequired();
        builder.Property(e => e.CurrentStage).HasColumnName("Current_Stage").HasMaxLength(40).IsRequired();
        builder.Property(e => e.TurnCount).HasColumnName("Turn_Count").IsRequired();
        builder.Property(e => e.Status).HasColumnName("Status").HasMaxLength(30).IsRequired();
        builder.Property(e => e.Locale).HasColumnName("Locale").HasMaxLength(10).IsRequired();
        builder.Property(e => e.StartedAt).HasColumnName("Started_At").IsRequired();
        builder.Property(e => e.EndedAt).HasColumnName("Ended_At");

        builder.HasOne(e => e.StudentProfile)
            .WithMany()
            .HasForeignKey(e => e.StudentProfileId)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
