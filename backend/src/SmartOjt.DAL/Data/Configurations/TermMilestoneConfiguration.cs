using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class TermMilestoneConfiguration : IEntityTypeConfiguration<TermMilestone>
{
    public void Configure(EntityTypeBuilder<TermMilestone> builder)
    {
        builder.ToTable("TermMilestone");
        builder.HasKey(e => e.TermMilestoneId);
        builder.Property(e => e.TermMilestoneId).HasColumnName("Term_Milestone_ID").IsRequired();
        builder.Property(e => e.OjtTermId).HasColumnName("Ojt_Term_ID").IsRequired();
        builder.Property(e => e.MilestoneType).HasColumnName("Milestone_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.StartsAt).HasColumnName("Starts_At").IsRequired();
        builder.Property(e => e.EndsAt).HasColumnName("Ends_At");
        builder.Property(e => e.DescriptionText).HasColumnName("Description_Text");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
