using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class OrganizationConfiguration : IEntityTypeConfiguration<Organization>
{
    public void Configure(EntityTypeBuilder<Organization> builder)
    {
        builder.ToTable("Organization");
        builder.HasKey(e => e.OrganizationId);
        builder.Property(e => e.OrganizationId).HasColumnName("Organization_ID").IsRequired();
        builder.Property(e => e.OrganizationName).HasColumnName("Organization_Name").IsRequired();
        builder.Property(e => e.IndustryField).HasColumnName("Industry_Field");
        builder.Property(e => e.AddressText).HasColumnName("Address_Text");
        builder.Property(e => e.WebsiteUrl).HasColumnName("Website_Url");
        builder.Property(e => e.IntroductionText).HasColumnName("Introduction_Text");
        builder.Property(e => e.ApprovalStatus).HasColumnName("Approval_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.ApprovedByAccountId).HasColumnName("Approved_By_Account_ID");
        builder.Property(e => e.ApprovedAt).HasColumnName("Approved_At");
        builder.Property(e => e.RejectionReason).HasColumnName("Rejection_Reason");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
