using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class ApplicationConfiguration : IEntityTypeConfiguration<Application>
{
    public void Configure(EntityTypeBuilder<Application> builder)
    {
        builder.ToTable("Application");
        builder.HasKey(e => e.ApplicationId);
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID").IsRequired();
        builder.Property(e => e.TermEnrollmentId).HasColumnName("Term_Enrollment_ID").IsRequired();
        builder.Property(e => e.JobPostingId).HasColumnName("Job_Posting_ID").IsRequired();
        builder.Property(e => e.CvId).HasColumnName("CV_ID").IsRequired();
        builder.Property(e => e.ApplicationStatus).HasColumnName("Application_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.SubmittedAt).HasColumnName("Submitted_At").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
