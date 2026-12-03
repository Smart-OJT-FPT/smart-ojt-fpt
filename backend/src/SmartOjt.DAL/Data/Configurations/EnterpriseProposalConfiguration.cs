using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class EnterpriseProposalConfiguration : IEntityTypeConfiguration<EnterpriseProposal>
{
    public void Configure(EntityTypeBuilder<EnterpriseProposal> builder)
    {
        builder.ToTable("EnterpriseProposal");
        builder.HasKey(e => e.EnterpriseProposalId);
        builder.Property(e => e.EnterpriseProposalId).HasColumnName("Enterprise_Proposal_ID").IsRequired();
        builder.Property(e => e.TermEnrollmentId).HasColumnName("Term_Enrollment_ID").IsRequired();
        builder.Property(e => e.ConditionType).HasColumnName("Condition_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.TimeConditionConfirmed).HasColumnName("Time_Condition_Confirmed").IsRequired();
        builder.Property(e => e.MouAgreementConfirmed).HasColumnName("Mou_Agreement_Confirmed").IsRequired();
        builder.Property(e => e.DeferMou).HasColumnName("Defer_Mou").IsRequired();
        builder.Property(e => e.StudentCommitmentConfirmed).HasColumnName("Student_Commitment_Confirmed").IsRequired();
        builder.Property(e => e.CompanyName).HasColumnName("Company_Name").IsRequired();
        builder.Property(e => e.PositionTitle).HasColumnName("Position_Title").IsRequired();
        builder.Property(e => e.JobDescription).HasColumnName("Job_Description").IsRequired();
        builder.Property(e => e.WeeklyHours).HasColumnName("Weekly_Hours").IsRequired();
        builder.Property(e => e.SalaryText).HasColumnName("Salary_Text");
        builder.Property(e => e.CompanyAddress).HasColumnName("Company_Address").IsRequired();
        builder.Property(e => e.CompanyWebsite).HasColumnName("Company_Website");
        builder.Property(e => e.CompanyNationality).HasColumnName("Company_Nationality");
        builder.Property(e => e.CompanySize).HasColumnName("Company_Size");
        builder.Property(e => e.IndustryField).HasColumnName("Industry_Field").IsRequired();
        builder.Property(e => e.ContactName).HasColumnName("Contact_Name").IsRequired();
        builder.Property(e => e.ContactTitle).HasColumnName("Contact_Title");
        builder.Property(e => e.ContactPhone).HasColumnName("Contact_Phone").IsRequired();
        builder.Property(e => e.ContactEmail).HasColumnName("Contact_Email").IsRequired();
        builder.Property(e => e.ProposalStatus).HasColumnName("Proposal_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.ReviewNote).HasColumnName("Review_Note");
        builder.Property(e => e.ReviewedByAccountId).HasColumnName("Reviewed_By_Account_ID");
        builder.Property(e => e.SubmittedAt).HasColumnName("Submitted_At");
        builder.Property(e => e.SlaDeadlineAt).HasColumnName("Sla_Deadline_At");
        builder.Property(e => e.ReviewedAt).HasColumnName("Reviewed_At");
        builder.Property(e => e.HardcopyReceivedAt).HasColumnName("Hardcopy_Received_At");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
