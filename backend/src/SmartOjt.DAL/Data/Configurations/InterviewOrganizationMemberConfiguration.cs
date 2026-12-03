using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class InterviewOrganizationMemberConfiguration : IEntityTypeConfiguration<InterviewOrganizationMember>
{
    public void Configure(EntityTypeBuilder<InterviewOrganizationMember> builder)
    {
        builder.ToTable("Interview_OrganizationMember");
        builder.HasKey(e => new { e.InterviewId, e.OrganizationMemberId });
        builder.Property(e => e.InterviewId).HasColumnName("Interview_ID").IsRequired();
        builder.Property(e => e.OrganizationMemberId).HasColumnName("Organization_Member_ID").IsRequired();
        builder.Property(e => e.PanelRole).HasColumnName("Panel_Role").HasConversion<string>().IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
