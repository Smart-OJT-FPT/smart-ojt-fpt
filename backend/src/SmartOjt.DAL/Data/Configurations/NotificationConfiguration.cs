using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class NotificationConfiguration : IEntityTypeConfiguration<Notification>
{
    public void Configure(EntityTypeBuilder<Notification> builder)
    {
        builder.ToTable("Notification");
        builder.HasKey(e => e.NotificationId);
        builder.Property(e => e.NotificationId).HasColumnName("Notification_ID").IsRequired();
        builder.Property(e => e.AccountId).HasColumnName("Account_ID").IsRequired();
        builder.Property(e => e.NotificationChannel).HasColumnName("Notification_Channel").HasConversion<string>().IsRequired();
        builder.Property(e => e.NotificationType).HasColumnName("Notification_Type").IsRequired();
        builder.Property(e => e.RelatedEntityType).HasColumnName("Related_Entity_Type");
        builder.Property(e => e.RelatedEntityId).HasColumnName("Related_Entity_ID");
        builder.Property(e => e.TitleText).HasColumnName("Title_Text").IsRequired();
        builder.Property(e => e.BodyText).HasColumnName("Body_Text").IsRequired();
        builder.Property(e => e.DeduplicationKey).HasColumnName("Deduplication_Key").IsRequired();
        builder.Property(e => e.ScheduledAt).HasColumnName("Scheduled_At").IsRequired();
        builder.Property(e => e.SentAt).HasColumnName("Sent_At");
        builder.Property(e => e.ReadAt).HasColumnName("Read_At");
        builder.Property(e => e.DeliveryStatus).HasColumnName("Delivery_Status").HasConversion<string>().IsRequired();
        builder.Property(e => e.RetryCount).HasColumnName("Retry_Count").IsRequired();
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
    }
}
