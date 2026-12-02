using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class OrganizationMemberConfiguration : IEntityTypeConfiguration<OrganizationMember>
{
    public void Configure(EntityTypeBuilder<OrganizationMember> builder)
    {
        builder.ToTable("OrganizationMember");
        builder.HasKey(e => e.OrganizationMemberId);
        builder.Property(e => e.OrganizationMemberId).HasColumnName("Organization_Member_ID").IsRequired();
        builder.Property(e => e.OrganizationId).HasColumnName("Organization_ID").IsRequired();
        builder.Property(e => e.AccountId).HasColumnName("Account_ID");
        builder.Property(e => e.FullName).HasColumnName("Full_Name").IsRequired();
        builder.Property(e => e.Email).HasColumnName("Email");
        builder.Property(e => e.JobTitle).HasColumnName("Job_Title");
        builder.Property(e => e.MemberRole).HasColumnName("Member_Role").HasConversion<string>().IsRequired();
        builder.Property(e => e.IsActive).HasColumnName("Is_Active").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
