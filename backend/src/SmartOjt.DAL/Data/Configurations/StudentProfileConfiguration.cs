using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class StudentProfileConfiguration : IEntityTypeConfiguration<StudentProfile>
{
    public void Configure(EntityTypeBuilder<StudentProfile> builder)
    {
        builder.ToTable("StudentProfile");
        builder.HasKey(e => e.StudentProfileId);
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.AccountId).HasColumnName("Account_ID").IsRequired();
        builder.Property(e => e.MajorId).HasColumnName("Major_ID").IsRequired();
        builder.Property(e => e.StudentCode).HasColumnName("Student_Code").IsRequired();
        builder.Property(e => e.FullName).HasColumnName("Full_Name").IsRequired();
        builder.Property(e => e.GpaValue).HasColumnName("Gpa_Value").HasPrecision(3, 2);
        builder.Property(e => e.LanguageProficiencyText).HasColumnName("Language_Proficiency_Text");
        builder.Property(e => e.PhoneNumber).HasColumnName("Phone_Number");
        builder.Property(e => e.SummaryText).HasColumnName("Summary_Text");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
