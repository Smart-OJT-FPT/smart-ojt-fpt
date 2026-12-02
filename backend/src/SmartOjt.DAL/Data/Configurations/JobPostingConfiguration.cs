using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class JobPostingConfiguration : IEntityTypeConfiguration<JobPosting>
{
    public void Configure(EntityTypeBuilder<JobPosting> builder)
    {
        builder.ToTable("JobPosting");
        builder.HasKey(e => e.JobPostingId);
        builder.Property(e => e.JobPostingId).HasColumnName("Job_Posting_ID").IsRequired();
        builder.Property(e => e.OrganizationId).HasColumnName("Organization_ID").IsRequired();
        builder.Property(e => e.OjtTermId).HasColumnName("Ojt_Term_ID").IsRequired();
        builder.Property(e => e.PostingTitle).HasColumnName("Posting_Title").IsRequired();
        builder.Property(e => e.JobDescriptionText).HasColumnName("Job_Description_Text").IsRequired();
        builder.Property(e => e.RequirementText).HasColumnName("Requirement_Text").IsRequired();
        builder.Property(e => e.BenefitText).HasColumnName("Benefit_Text");
        builder.Property(e => e.QuotaCount).HasColumnName("Quota_Count").IsRequired();
        builder.Property(e => e.DeadlineAt).HasColumnName("Deadline_At").IsRequired();
        builder.Property(e => e.WorkMode).HasColumnName("Work_Mode").HasConversion<string>().IsRequired();
        builder.Property(e => e.WorkLocationText).HasColumnName("Work_Location_Text");
        builder.Property(e => e.HasAllowance).HasColumnName("Has_Allowance").IsRequired();
        builder.Property(e => e.AllowanceAmount).HasColumnName("Allowance_Amount").HasPrecision(12, 2);
        builder.Property(e => e.EnglishRequirementText).HasColumnName("English_Requirement_Text");
        builder.Property(e => e.MinimumGpa).HasColumnName("Minimum_Gpa").HasPrecision(3, 2);
        builder.Property(e => e.WeeklyHourCount).HasColumnName("Weekly_Hour_Count");
        builder.Property(e => e.ContactName).HasColumnName("Contact_Name");
        builder.Property(e => e.ContactEmail).HasColumnName("Contact_Email");
        builder.Property(e => e.ContactPhone).HasColumnName("Contact_Phone");
        builder.Property(e => e.PostingStatus).HasColumnName("Posting_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.PublishedAt).HasColumnName("Published_At");
        builder.Property(e => e.ClosedAt).HasColumnName("Closed_At");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
