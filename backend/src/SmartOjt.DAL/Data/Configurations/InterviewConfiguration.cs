using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class InterviewConfiguration : IEntityTypeConfiguration<Interview>
{
    public void Configure(EntityTypeBuilder<Interview> builder)
    {
        builder.ToTable("Interview");
        builder.HasKey(e => e.InterviewId);
        builder.Property(e => e.InterviewId).HasColumnName("Interview_ID").IsRequired();
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID").IsRequired();
        builder.Property(e => e.RoundNumber).HasColumnName("Round_Number").IsRequired();
        builder.Property(e => e.StartsAt).HasColumnName("Starts_At").IsRequired();
        builder.Property(e => e.EndsAt).HasColumnName("Ends_At").IsRequired();
        builder.Property(e => e.InterviewFormat).HasColumnName("Interview_Format").HasConversion<string>().IsRequired();
        builder.Property(e => e.LocationText).HasColumnName("Location_Text");
        builder.Property(e => e.MeetingUrl).HasColumnName("Meeting_Url");
        builder.Property(e => e.InterviewStatus).HasColumnName("Interview_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.InterviewResult).HasColumnName("Interview_Result").HasConversion<string>();
        builder.Property(e => e.ScoreValue).HasColumnName("Score_Value").HasPrecision(5, 2);
        builder.Property(e => e.ResultNote).HasColumnName("Result_Note");
        builder.Property(e => e.RescheduleReason).HasColumnName("Reschedule_Reason");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
