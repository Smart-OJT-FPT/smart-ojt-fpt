using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class OjtTermConfiguration : IEntityTypeConfiguration<OjtTerm>
{
    public void Configure(EntityTypeBuilder<OjtTerm> builder)
    {
        builder.ToTable("OjtTerm");
        builder.HasKey(e => e.OjtTermId);
        builder.Property(e => e.OjtTermId).HasColumnName("Ojt_Term_ID").IsRequired();
        builder.Property(e => e.TermCode).HasColumnName("Term_Code").IsRequired();
        builder.Property(e => e.TermName).HasColumnName("Term_Name").IsRequired();
        builder.Property(e => e.StartsAt).HasColumnName("Starts_At").IsRequired();
        builder.Property(e => e.EndsAt).HasColumnName("Ends_At").IsRequired();
        builder.Property(e => e.IsCurrent).HasColumnName("Is_Current").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
