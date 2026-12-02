using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class ChatSessionConfiguration : IEntityTypeConfiguration<ChatSession>
{
    public void Configure(EntityTypeBuilder<ChatSession> builder)
    {
        builder.ToTable("ChatSession");
        builder.HasKey(e => e.ChatSessionId);
        builder.Property(e => e.ChatSessionId).HasColumnName("Chat_Session_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.ContextTermCode).HasColumnName("Context_Term_Code");
        builder.Property(e => e.IsClosed).HasColumnName("Is_Closed").IsRequired();
        builder.Property(e => e.ClosedAt).HasColumnName("Closed_At");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
