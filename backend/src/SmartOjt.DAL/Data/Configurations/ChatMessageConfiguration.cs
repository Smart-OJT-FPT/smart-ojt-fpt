using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class ChatMessageConfiguration : IEntityTypeConfiguration<ChatMessage>
{
    public void Configure(EntityTypeBuilder<ChatMessage> builder)
    {
        builder.ToTable("ChatMessage");
        builder.HasKey(e => e.ChatMessageId);
        builder.Property(e => e.ChatMessageId).HasColumnName("Chat_Message_ID").IsRequired();
        builder.Property(e => e.ChatSessionId).HasColumnName("Chat_Session_ID").IsRequired();
        builder.Property(e => e.SenderRole).HasColumnName("Sender_Role").HasConversion<string>().IsRequired();
        builder.Property(e => e.MessageText).HasColumnName("Message_Text").IsRequired();
        builder.Property(e => e.FeedbackRating).HasColumnName("Feedback_Rating").HasConversion<string>();
        builder.Property(e => e.IsEscalated).HasColumnName("Is_Escalated").IsRequired();
        builder.Property(e => e.HandlingStatus).HasColumnName("Handling_Status").HasConversion<string>();
        builder.Property(e => e.EscalatedAt).HasColumnName("Escalated_At");
        builder.Property(e => e.SentAt).HasColumnName("Sent_At").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
    }
}
