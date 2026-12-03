using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class EnterpriseProposalDocumentConfiguration : IEntityTypeConfiguration<EnterpriseProposalDocument>
{
    public void Configure(EntityTypeBuilder<EnterpriseProposalDocument> builder)
    {
        builder.ToTable("EnterpriseProposalDocument");
        builder.HasKey(e => e.ProposalDocumentId);
        builder.Property(e => e.ProposalDocumentId).HasColumnName("Proposal_Document_ID").IsRequired();
        builder.Property(e => e.EnterpriseProposalId).HasColumnName("Enterprise_Proposal_ID").IsRequired();
        builder.Property(e => e.DocumentType).HasColumnName("Document_Type").HasConversion<string>().IsRequired();
        builder.Property(e => e.OriginalFileName).HasColumnName("Original_File_Name").IsRequired();
        builder.Property(e => e.StorageUrl).HasColumnName("Storage_Url").IsRequired();
        builder.Property(e => e.StoragePublicId).HasColumnName("Storage_Public_Id");
        builder.Property(e => e.ContentType).HasColumnName("Content_Type").IsRequired();
        builder.Property(e => e.FileSizeByte).HasColumnName("File_Size_Byte").IsRequired();
        builder.Property(e => e.UploadedAt).HasColumnName("Uploaded_At").IsRequired();
    }
}
