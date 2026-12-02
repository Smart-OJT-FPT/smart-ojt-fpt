using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class MajorConfiguration : IEntityTypeConfiguration<Major>
{
    public void Configure(EntityTypeBuilder<Major> builder)
    {
        builder.ToTable("Major");
        builder.HasKey(e => e.MajorId);
        builder.Property(e => e.MajorId).HasColumnName("Major_ID").IsRequired();
        builder.Property(e => e.MajorCode).HasColumnName("Major_Code").IsRequired();
        builder.Property(e => e.MajorName).HasColumnName("Major_Name").IsRequired();
        builder.Property(e => e.IsActive).HasColumnName("Is_Active").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
