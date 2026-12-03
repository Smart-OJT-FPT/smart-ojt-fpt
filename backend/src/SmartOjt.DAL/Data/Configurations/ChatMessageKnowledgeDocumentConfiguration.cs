using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class ChatMessageKnowledgeDocumentConfiguration : IEntityTypeConfiguration<ChatMessageKnowledgeDocument>
{
    public void Configure(EntityTypeBuilder<ChatMessageKnowledgeDocument> builder)
    {
        builder.ToTable("ChatMessage_KnowledgeDocument");
        builder.HasKey(e => new { e.ChatMessageId, e.KnowledgeDocumentId });
        builder.Property(e => e.ChatMessageId).HasColumnName("Chat_Message_ID").IsRequired();
        builder.Property(e => e.KnowledgeDocumentId).HasColumnName("Knowledge_Document_ID").IsRequired();
        builder.Property(e => e.CitationOrder).HasColumnName("Citation_Order").IsRequired();
        builder.Property(e => e.RelevanceScore).HasColumnName("Relevance_Score").HasPrecision(5, 4);
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
