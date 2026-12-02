using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class AccountConfiguration : IEntityTypeConfiguration<Account>
{
    public void Configure(EntityTypeBuilder<Account> builder)
    {
        builder.ToTable("Account");
        builder.HasKey(e => e.AccountId);
        builder.Property(e => e.AccountId).HasColumnName("Account_ID").IsRequired();
        builder.Property(e => e.Email).HasColumnName("Email").IsRequired();
        builder.Property(e => e.DisplayName).HasColumnName("Display_Name").IsRequired();
        builder.Property(e => e.LoginProvider).HasColumnName("Login_Provider").HasConversion<string>().IsRequired();
        builder.Property(e => e.ExternalSubjectId).HasColumnName("External_Subject_ID");
        builder.Property(e => e.FeidUsername).HasColumnName("Feid_Username");
        builder.Property(e => e.PasswordHash).HasColumnName("Password_Hash");
        builder.Property(e => e.IsPasswordChangeRequired).HasColumnName("Is_Password_Change_Required").IsRequired();
        builder.Property(e => e.FailedLoginCount).HasColumnName("Failed_Login_Count").IsRequired();
        builder.Property(e => e.LockoutEndsAt).HasColumnName("Lockout_Ends_At");
        builder.Property(e => e.AccountRole).HasColumnName("Account_Role").HasConversion<string>().IsRequired();
        builder.Property(e => e.AccountStatus).HasColumnName("Account_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.LockReason).HasColumnName("Lock_Reason");
        builder.Property(e => e.LastLoginAt).HasColumnName("Last_Login_At");
        builder.Property(e => e.LastLoginIp).HasColumnName("Last_Login_IP");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
