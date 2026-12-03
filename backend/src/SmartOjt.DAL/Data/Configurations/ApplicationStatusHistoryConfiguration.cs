using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class ApplicationStatusHistoryConfiguration : IEntityTypeConfiguration<ApplicationStatusHistory>
{
    public void Configure(EntityTypeBuilder<ApplicationStatusHistory> builder)
    {
        builder.ToTable("ApplicationStatusHistory");
        builder.HasKey(e => e.ApplicationStatusHistoryId);
        builder.Property(e => e.ApplicationStatusHistoryId).HasColumnName("Application_Status_History_ID").IsRequired();
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID").IsRequired();
        builder.Property(e => e.FromStatus).HasColumnName("From_Status").HasConversion<string>();
        builder.Property(e => e.ToStatus).HasColumnName("To_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.ChangedByAccountId).HasColumnName("Changed_By_Account_ID");
        builder.Property(e => e.ChangeReason).HasColumnName("Change_Reason");
        builder.Property(e => e.ChangedAt).HasColumnName("Changed_At").IsRequired();
    }
}
