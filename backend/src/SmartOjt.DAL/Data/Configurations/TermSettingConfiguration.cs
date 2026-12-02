using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class TermSettingConfiguration : IEntityTypeConfiguration<TermSetting>
{
    public void Configure(EntityTypeBuilder<TermSetting> builder)
    {
        builder.ToTable("TermSetting");
        builder.HasKey(e => e.TermSettingId);
        builder.Property(e => e.TermSettingId).HasColumnName("Term_Setting_ID").IsRequired();
        builder.Property(e => e.OjtTermId).HasColumnName("Ojt_Term_ID").IsRequired();
        builder.Property(e => e.SettingCode).HasColumnName("Setting_Code").IsRequired();
        builder.Property(e => e.SettingValue).HasColumnName("Setting_Value").IsRequired();
        builder.Property(e => e.ValueType).HasColumnName("Value_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.DescriptionText).HasColumnName("Description_Text");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
