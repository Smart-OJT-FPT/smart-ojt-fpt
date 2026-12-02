using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class CvSkillConfiguration : IEntityTypeConfiguration<CvSkill>
{
    public void Configure(EntityTypeBuilder<CvSkill> builder)
    {
        builder.ToTable("CV_Skill");
        builder.HasKey(e => new { e.CvId, e.SkillId });
        builder.Property(e => e.CvId).HasColumnName("CV_ID").IsRequired();
        builder.Property(e => e.SkillId).HasColumnName("Skill_ID").IsRequired();
        builder.Property(e => e.ExtractionMethod).HasColumnName("Extraction_Method").HasConversion<string>().IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
