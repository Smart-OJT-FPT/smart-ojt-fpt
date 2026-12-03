using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class OfferConfiguration : IEntityTypeConfiguration<Offer>
{
    public void Configure(EntityTypeBuilder<Offer> builder)
    {
        builder.ToTable("Offer");
        builder.HasKey(e => e.OfferId);
        builder.Property(e => e.OfferId).HasColumnName("Offer_ID").IsRequired();
        builder.Property(e => e.ApplicationId).HasColumnName("Application_ID").IsRequired();
        builder.Property(e => e.OfferConditionText).HasColumnName("Offer_Condition_Text").IsRequired();
        builder.Property(e => e.SentAt).HasColumnName("Sent_At").IsRequired();
        builder.Property(e => e.ExpiresAt).HasColumnName("Expires_At").IsRequired();
        builder.Property(e => e.RespondedAt).HasColumnName("Responded_At");
        builder.Property(e => e.OfferStatus).HasColumnName("Offer_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
