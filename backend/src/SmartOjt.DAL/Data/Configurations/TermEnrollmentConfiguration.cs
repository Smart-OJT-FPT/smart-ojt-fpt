using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class TermEnrollmentConfiguration : IEntityTypeConfiguration<TermEnrollment>
{
    public void Configure(EntityTypeBuilder<TermEnrollment> builder)
    {
        builder.ToTable("TermEnrollment");
        builder.HasKey(e => e.TermEnrollmentId);
        builder.Property(e => e.TermEnrollmentId).HasColumnName("Term_Enrollment_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.OjtTermId).HasColumnName("Ojt_Term_ID").IsRequired();
        builder.Property(e => e.PlacedApplicationId).HasColumnName("Placed_Application_ID");
        builder.Property(e => e.PlacedProposalId).HasColumnName("Placed_Proposal_ID");
        builder.Property(e => e.EnrollmentStatus).HasColumnName("Enrollment_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.HasAttendedOrientation).HasColumnName("Has_Attended_Orientation").IsRequired();
        builder.Property(e => e.TuitionPaid).HasColumnName("Tuition_Paid").IsRequired();
        builder.Property(e => e.CreditPercent).HasColumnName("Credit_Percent").HasColumnType("decimal(5,2)").IsRequired();
        builder.Property(e => e.EligibilityNote).HasColumnName("Eligibility_Note");
        builder.Property(e => e.EligibilitySyncedAt).HasColumnName("Eligibility_Synced_At");
        builder.Property(e => e.PlacedAt).HasColumnName("Placed_At");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
