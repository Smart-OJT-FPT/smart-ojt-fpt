using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class MockInterviewEvaluationConfiguration : IEntityTypeConfiguration<MockInterviewEvaluation>
{
    public void Configure(EntityTypeBuilder<MockInterviewEvaluation> builder)
    {
        builder.ToTable("MockInterviewEvaluation");
        builder.HasKey(e => e.EvaluationId);
        builder.Property(e => e.EvaluationId).HasColumnName("Evaluation_ID").IsRequired();
        builder.Property(e => e.SessionId).HasColumnName("Session_ID").IsRequired();
        builder.Property(e => e.OverallScore).HasColumnName("Overall_Score").IsRequired();
        builder.Property(e => e.FluencyScore).HasColumnName("Fluency_Score").IsRequired();
        builder.Property(e => e.ClarityScore).HasColumnName("Clarity_Score").IsRequired();
        builder.Property(e => e.TechnicalScore).HasColumnName("Technical_Score").IsRequired();
        builder.Property(e => e.CvConsistencyScore).HasColumnName("Cv_Consistency_Score").IsRequired();
        builder.Property(e => e.AcousticSummaryJson).HasColumnName("Acoustic_Summary_Json").IsRequired();
        builder.Property(e => e.SummaryFeedback).HasColumnName("Summary_Feedback").IsRequired();
        builder.Property(e => e.TurnBreakdownsJson).HasColumnName("Turn_Breakdowns_Json").IsRequired();
        builder.Property(e => e.ImprovementPlanJson).HasColumnName("Improvement_Plan_Json").IsRequired();
        builder.Property(e => e.ModelVersion).HasColumnName("Model_Version").HasMaxLength(100).IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();

        builder.HasOne(e => e.Session)
            .WithOne(s => s.Evaluation)
            .HasForeignKey<MockInterviewEvaluation>(e => e.SessionId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}
