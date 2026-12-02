using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class SkillConfiguration : IEntityTypeConfiguration<Skill>
{
    public void Configure(EntityTypeBuilder<Skill> builder)
    {
        builder.ToTable("Skill");
        builder.HasKey(e => e.SkillId);
        builder.Property(e => e.SkillId).HasColumnName("Skill_ID").IsRequired();
        builder.Property(e => e.SkillName).HasColumnName("Skill_Name").IsRequired();
        builder.Property(e => e.SkillCategory).HasColumnName("Skill_Category");
        builder.Property(e => e.IsActive).HasColumnName("Is_Active").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
