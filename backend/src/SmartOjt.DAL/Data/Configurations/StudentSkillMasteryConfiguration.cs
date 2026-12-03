using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class StudentSkillMasteryConfiguration : IEntityTypeConfiguration<StudentSkillMastery>
{
    public void Configure(EntityTypeBuilder<StudentSkillMastery> builder)
    {
        builder.ToTable("StudentSkillMastery");
        builder.HasKey(e => e.MasteryId);
        builder.Property(e => e.MasteryId).HasColumnName("Mastery_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.SkillName).HasColumnName("Skill_Name").HasMaxLength(120).IsRequired();
        builder.Property(e => e.MasteryLevel).HasColumnName("Mastery_Level").IsRequired();
        builder.Property(e => e.PracticeCount).HasColumnName("Practice_Count").IsRequired();
        builder.Property(e => e.LastFeedback).HasColumnName("Last_Feedback").HasMaxLength(500);
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();

        builder.HasIndex(e => new { e.StudentProfileId, e.SkillName }).IsUnique();
        builder.HasOne(e => e.StudentProfile)
            .WithMany()
            .HasForeignKey(e => e.StudentProfileId)
            .OnDelete(DeleteBehavior.Restrict);
    }
}
