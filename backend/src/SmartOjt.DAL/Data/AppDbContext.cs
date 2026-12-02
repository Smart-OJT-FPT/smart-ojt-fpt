using Microsoft.EntityFrameworkCore;
using SmartOjt.DAL.Data.Configurations;
using SmartOjt.DAL.Entities;

namespace SmartOjt.DAL.Data;

/// <summary>
/// EF Core DbContext ánh xạ 1:1 tới database SQL Server [SmartOjt] (28 bảng, 273 cột).
/// Nguồn: docs/06. Logical Data Model Specification.docx & plan/4/model_data.py.
/// </summary>
public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

    public DbSet<Account> Accounts => Set<Account>();
    public DbSet<StudentProfile> StudentProfiles => Set<StudentProfile>();
    public DbSet<Organization> Organizations => Set<Organization>();
    public DbSet<OrganizationMember> OrganizationMembers => Set<OrganizationMember>();
    public DbSet<Major> Majors => Set<Major>();
    public DbSet<Skill> Skills => Set<Skill>();
    public DbSet<OjtTerm> OjtTerms => Set<OjtTerm>();
    public DbSet<TermMilestone> TermMilestones => Set<TermMilestone>();
    public DbSet<TermSetting> TermSettings => Set<TermSetting>();
    public DbSet<SystemConfig> SystemConfigs => Set<SystemConfig>();
    public DbSet<TermEnrollment> TermEnrollments => Set<TermEnrollment>();
    public DbSet<JobPosting> JobPostings => Set<JobPosting>();
    public DbSet<Cv> Cvs => Set<Cv>();
    public DbSet<Application> Applications => Set<Application>();
    public DbSet<ApplicationStatusHistory> ApplicationStatusHistories => Set<ApplicationStatusHistory>();
    public DbSet<Interview> Interviews => Set<Interview>();
    public DbSet<Offer> Offers => Set<Offer>();
    public DbSet<AiAnalysis> AiAnalyses => Set<AiAnalysis>();
    public DbSet<AiAnalysisItem> AiAnalysisItems => Set<AiAnalysisItem>();
    public DbSet<KnowledgeDocument> KnowledgeDocuments => Set<KnowledgeDocument>();
    public DbSet<ChatSession> ChatSessions => Set<ChatSession>();
    public DbSet<ChatMessage> ChatMessages => Set<ChatMessage>();
    public DbSet<Notification> Notifications => Set<Notification>();
    public DbSet<JobPostingSkill> JobPostingSkills => Set<JobPostingSkill>();
    public DbSet<JobPostingMajor> JobPostingMajors => Set<JobPostingMajor>();
    public DbSet<CvSkill> CvSkills => Set<CvSkill>();
    public DbSet<InterviewOrganizationMember> InterviewOrganizationMembers => Set<InterviewOrganizationMember>();
    public DbSet<ChatMessageKnowledgeDocument> ChatMessageKnowledgeDocuments => Set<ChatMessageKnowledgeDocument>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);
        modelBuilder.ApplyConfiguration(new AccountConfiguration());
        modelBuilder.ApplyConfiguration(new StudentProfileConfiguration());
        modelBuilder.ApplyConfiguration(new OrganizationConfiguration());
        modelBuilder.ApplyConfiguration(new OrganizationMemberConfiguration());
        modelBuilder.ApplyConfiguration(new MajorConfiguration());
        modelBuilder.ApplyConfiguration(new SkillConfiguration());
        modelBuilder.ApplyConfiguration(new OjtTermConfiguration());
        modelBuilder.ApplyConfiguration(new TermMilestoneConfiguration());
        modelBuilder.ApplyConfiguration(new TermSettingConfiguration());
        modelBuilder.ApplyConfiguration(new SystemConfigConfiguration());
        modelBuilder.ApplyConfiguration(new TermEnrollmentConfiguration());
        modelBuilder.ApplyConfiguration(new JobPostingConfiguration());
        modelBuilder.ApplyConfiguration(new CvConfiguration());
        modelBuilder.ApplyConfiguration(new ApplicationConfiguration());
        modelBuilder.ApplyConfiguration(new ApplicationStatusHistoryConfiguration());
        modelBuilder.ApplyConfiguration(new InterviewConfiguration());
        modelBuilder.ApplyConfiguration(new OfferConfiguration());
        modelBuilder.ApplyConfiguration(new AiAnalysisConfiguration());
        modelBuilder.ApplyConfiguration(new AiAnalysisItemConfiguration());
        modelBuilder.ApplyConfiguration(new KnowledgeDocumentConfiguration());
        modelBuilder.ApplyConfiguration(new ChatSessionConfiguration());
        modelBuilder.ApplyConfiguration(new ChatMessageConfiguration());
        modelBuilder.ApplyConfiguration(new NotificationConfiguration());
        modelBuilder.ApplyConfiguration(new JobPostingSkillConfiguration());
        modelBuilder.ApplyConfiguration(new JobPostingMajorConfiguration());
        modelBuilder.ApplyConfiguration(new CvSkillConfiguration());
        modelBuilder.ApplyConfiguration(new InterviewOrganizationMemberConfiguration());
        modelBuilder.ApplyConfiguration(new ChatMessageKnowledgeDocumentConfiguration());
    }
}
