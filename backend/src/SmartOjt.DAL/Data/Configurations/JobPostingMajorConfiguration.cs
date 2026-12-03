using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class JobPostingMajorConfiguration : IEntityTypeConfiguration<JobPostingMajor>
{
    public void Configure(EntityTypeBuilder<JobPostingMajor> builder)
    {
        builder.ToTable("JobPosting_Major");
        builder.HasKey(e => new { e.JobPostingId, e.MajorId });
        builder.Property(e => e.JobPostingId).HasColumnName("Job_Posting_ID").IsRequired();
        builder.Property(e => e.MajorId).HasColumnName("Major_ID").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
