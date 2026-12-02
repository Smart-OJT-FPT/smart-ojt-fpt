using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class AiAnalysisItemConfiguration : IEntityTypeConfiguration<AiAnalysisItem>
{
    public void Configure(EntityTypeBuilder<AiAnalysisItem> builder)
    {
        builder.ToTable("AiAnalysisItem");
        builder.HasKey(e => e.AiAnalysisItemId);
        builder.Property(e => e.AiAnalysisItemId).HasColumnName("Ai_Analysis_Item_ID").IsRequired();
        builder.Property(e => e.AiAnalysisId).HasColumnName("Ai_Analysis_ID").IsRequired();
        builder.Property(e => e.ItemType).HasColumnName("Item_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.ItemOrder).HasColumnName("Item_Order").IsRequired();
        builder.Property(e => e.ContentText).HasColumnName("Content_Text").IsRequired();
        builder.Property(e => e.SourcePageNumber).HasColumnName("Source_Page_Number");
        builder.Property(e => e.SourceStartOffset).HasColumnName("Source_Start_Offset");
        builder.Property(e => e.SourceEndOffset).HasColumnName("Source_End_Offset");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
