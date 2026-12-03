using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class JobPostingSkillConfiguration : IEntityTypeConfiguration<JobPostingSkill>
{
    public void Configure(EntityTypeBuilder<JobPostingSkill> builder)
    {
        builder.ToTable("JobPosting_Skill");
        builder.HasKey(e => new { e.JobPostingId, e.SkillId });
        builder.Property(e => e.JobPostingId).HasColumnName("Job_Posting_ID").IsRequired();
        builder.Property(e => e.SkillId).HasColumnName("Skill_ID").IsRequired();
        builder.Property(e => e.IsRequired).HasColumnName("Is_Required").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
