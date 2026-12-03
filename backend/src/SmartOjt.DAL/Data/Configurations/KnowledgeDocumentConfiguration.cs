using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class KnowledgeDocumentConfiguration : IEntityTypeConfiguration<KnowledgeDocument>
{
    public void Configure(EntityTypeBuilder<KnowledgeDocument> builder)
    {
        builder.ToTable("KnowledgeDocument");
        builder.HasKey(e => e.KnowledgeDocumentId);
        builder.Property(e => e.KnowledgeDocumentId).HasColumnName("Knowledge_Document_ID").IsRequired();
        builder.Property(e => e.DocumentTitle).HasColumnName("Document_Title").IsRequired();
        builder.Property(e => e.SourceName).HasColumnName("Source_Name").IsRequired();
        builder.Property(e => e.DocumentType).HasColumnName("Document_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.ApplicableTermCode).HasColumnName("Applicable_Term_Code");
        builder.Property(e => e.EffectiveFromAt).HasColumnName("Effective_From_At").IsRequired();
        builder.Property(e => e.EffectiveToAt).HasColumnName("Effective_To_At");
        builder.Property(e => e.ConfidenceLevel).HasColumnName("Confidence_Level").HasConversion<string>().IsRequired();
        builder.Property(e => e.StoragePath).HasColumnName("Storage_Path");
        builder.Property(e => e.VectorPointId).HasColumnName("Vector_Point_ID");
        builder.Property(e => e.IsActive).HasColumnName("Is_Active").IsRequired();
        builder.Property(e => e.IsMandatory).HasColumnName("Is_Mandatory").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
