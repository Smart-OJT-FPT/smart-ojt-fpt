using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class StudentFapScheduleConfiguration : IEntityTypeConfiguration<StudentFapSchedule>
{
    public void Configure(EntityTypeBuilder<StudentFapSchedule> builder)
    {
        builder.ToTable("StudentFapSchedule");
        builder.HasKey(e => e.FapScheduleId);
        builder.Property(e => e.FapScheduleId).HasColumnName("Fap_Schedule_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.CourseCode).HasColumnName("Course_Code").IsRequired();
        builder.Property(e => e.SlotLabel).HasColumnName("Slot_Label").IsRequired();
        builder.Property(e => e.StartsAt).HasColumnName("Starts_At").IsRequired();
        builder.Property(e => e.EndsAt).HasColumnName("Ends_At").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();

        builder.HasOne(e => e.StudentProfile)
            .WithMany()
            .HasForeignKey(e => e.StudentProfileId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}
