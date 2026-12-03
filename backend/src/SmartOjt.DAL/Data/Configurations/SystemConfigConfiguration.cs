using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class SystemConfigConfiguration : IEntityTypeConfiguration<SystemConfig>
{
    public void Configure(EntityTypeBuilder<SystemConfig> builder)
    {
        builder.ToTable("SystemConfig");
        builder.HasKey(e => e.SystemConfigId);
        builder.Property(e => e.SystemConfigId).HasColumnName("System_Config_ID").IsRequired();
        builder.Property(e => e.UpdatedByAccountId).HasColumnName("Updated_By_Account_ID");
        builder.Property(e => e.ConfigCode).HasColumnName("Config_Code").IsRequired();
        builder.Property(e => e.ConfigValue).HasColumnName("Config_Value").IsRequired();
        builder.Property(e => e.ValueType).HasColumnName("Value_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.DescriptionText).HasColumnName("Description_Text");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
