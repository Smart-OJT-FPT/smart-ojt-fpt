using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class AiAnalysisConfiguration : IEntityTypeConfiguration<AiAnalysis>
{
    public void Configure(EntityTypeBuilder<AiAnalysis> builder)
    {
        builder.ToTable("AiAnalysis");
        builder.HasKey(e => e.AiAnalysisId);
        builder.Property(e => e.AiAnalysisId).HasColumnName("Ai_Analysis_ID").IsRequired();
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID");
        builder.Property(e => e.JobPostingId).HasColumnName("Job_Posting_ID");
        builder.Property(e => e.CvId).HasColumnName("CV_ID");
        builder.Property(e => e.AnalysisType).HasColumnName("Analysis_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.ScoreValue).HasColumnName("Score_Value").HasPrecision(5, 2);
        builder.Property(e => e.SummaryText).HasColumnName("Summary_Text").IsRequired();
        builder.Property(e => e.ModelVersion).HasColumnName("Model_Version").IsRequired();
        builder.Property(e => e.PromptVersion).HasColumnName("Prompt_Version");
        builder.Property(e => e.RequestedByAccountId).HasColumnName("Requested_By_Account_ID");
        builder.Property(e => e.ReviewStatus).HasColumnName("Review_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.ReviewedAt).HasColumnName("Reviewed_At");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
