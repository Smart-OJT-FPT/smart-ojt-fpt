using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data.Configurations;

public class CvConfiguration : IEntityTypeConfiguration<Cv>
{
    public void Configure(EntityTypeBuilder<Cv> builder)
    {
        builder.ToTable("CV");
        builder.HasKey(e => e.CvId);
        builder.Property(e => e.CvId).HasColumnName("CV_ID").IsRequired();
        builder.Property(e => e.StudentProfileId).HasColumnName("Student_Profile_ID").IsRequired();
        builder.Property(e => e.OriginalFileName).HasColumnName("Original_File_Name").IsRequired();
        builder.Property(e => e.StoragePath).HasColumnName("Storage_Path").IsRequired();
        builder.Property(e => e.FileSizeByte).HasColumnName("File_Size_Byte").IsRequired();
        builder.Property(e => e.ContentType).HasColumnName("Content_Type").IsRequired();
        builder.Property(e => e.VectorPointId).HasColumnName("Vector_Point_ID");
        builder.Property(e => e.CreatedAt).HasColumnName("Created_At").IsRequired();
        builder.Property(e => e.UpdatedAt).HasColumnName("Updated_At").IsRequired();
        builder.Property(e => e.DeletedAt).HasColumnName("Deleted_At");
    }
}
