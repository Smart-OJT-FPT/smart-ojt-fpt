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
    public DbSet<EnterpriseProposal> EnterpriseProposals => Set<EnterpriseProposal>();
    public DbSet<EnterpriseProposalDocument> EnterpriseProposalDocuments => Set<EnterpriseProposalDocument>();
    public DbSet<StudentFapSchedule> StudentFapSchedules => Set<StudentFapSchedule>();
    public DbSet<MockInterviewSession> MockInterviewSessions => Set<MockInterviewSession>();
    public DbSet<MockInterviewTurn> MockInterviewTurns => Set<MockInterviewTurn>();
    public DbSet<MockInterviewEvaluation> MockInterviewEvaluations => Set<MockInterviewEvaluation>();
    public DbSet<StudentSkillMastery> StudentSkillMasteries => Set<StudentSkillMastery>();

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
        modelBuilder.ApplyConfiguration(new EnterpriseProposalConfiguration());
        modelBuilder.ApplyConfiguration(new EnterpriseProposalDocumentConfiguration());
        modelBuilder.ApplyConfiguration(new StudentFapScheduleConfiguration());
        modelBuilder.ApplyConfiguration(new MockInterviewSessionConfiguration());
        modelBuilder.ApplyConfiguration(new MockInterviewTurnConfiguration());
        modelBuilder.ApplyConfiguration(new MockInterviewEvaluationConfiguration());
        modelBuilder.ApplyConfiguration(new StudentSkillMasteryConfiguration());

        modelBuilder.Entity<Account>()
            .HasOne(a => a.StudentProfile)
            .WithOne(s => s.Account)
            .HasForeignKey<StudentProfile>(s => s.AccountId);

        modelBuilder.Entity<StudentProfile>()
            .HasOne(s => s.Major).WithMany().HasForeignKey(s => s.MajorId);

        modelBuilder.Entity<OrganizationMember>()
            .HasOne(m => m.Organization).WithMany(o => o.Members).HasForeignKey(m => m.OrganizationId);
        modelBuilder.Entity<OrganizationMember>()
            .HasOne(m => m.Account).WithMany(a => a.OrganizationMembers).HasForeignKey(m => m.AccountId);

        modelBuilder.Entity<TermMilestone>()
            .HasOne(m => m.OjtTerm).WithMany(t => t.TermMilestones).HasForeignKey(m => m.OjtTermId);
        modelBuilder.Entity<TermSetting>()
            .HasOne(s => s.OjtTerm).WithMany(t => t.TermSettings).HasForeignKey(s => s.OjtTermId);
        modelBuilder.Entity<SystemConfig>()
            .HasOne(c => c.UpdatedByAccount).WithMany().HasForeignKey(c => c.UpdatedByAccountId);

        modelBuilder.Entity<TermEnrollment>()
            .HasOne(e => e.StudentProfile).WithMany(s => s.TermEnrollments).HasForeignKey(e => e.StudentProfileId);
        modelBuilder.Entity<TermEnrollment>()
            .HasOne(e => e.OjtTerm).WithMany().HasForeignKey(e => e.OjtTermId);
        modelBuilder.Entity<TermEnrollment>()
            .HasOne(e => e.PlacedApplication).WithMany().HasForeignKey(e => e.PlacedApplicationId);
        modelBuilder.Entity<TermEnrollment>()
            .HasOne(e => e.PlacedProposal).WithMany().HasForeignKey(e => e.PlacedProposalId);

        modelBuilder.Entity<EnterpriseProposal>()
            .HasOne(p => p.TermEnrollment).WithMany().HasForeignKey(p => p.TermEnrollmentId);
        modelBuilder.Entity<EnterpriseProposal>()
            .HasOne(p => p.ReviewedByAccount).WithMany().HasForeignKey(p => p.ReviewedByAccountId);
        modelBuilder.Entity<EnterpriseProposalDocument>()
            .HasOne(d => d.EnterpriseProposal).WithMany(p => p.Documents).HasForeignKey(d => d.EnterpriseProposalId);

        modelBuilder.Entity<JobPosting>()
            .HasOne(p => p.Organization).WithMany(o => o.JobPostings).HasForeignKey(p => p.OrganizationId);
        modelBuilder.Entity<JobPosting>()
            .HasOne(p => p.OjtTerm).WithMany().HasForeignKey(p => p.OjtTermId);

        modelBuilder.Entity<JobPostingSkill>()
            .HasOne(js => js.JobPosting).WithMany(p => p.JobPostingSkills).HasForeignKey(js => js.JobPostingId);
        modelBuilder.Entity<JobPostingSkill>()
            .HasOne(js => js.Skill).WithMany().HasForeignKey(js => js.SkillId);

        modelBuilder.Entity<JobPostingMajor>()
            .HasOne(jm => jm.JobPosting).WithMany(p => p.JobPostingMajors).HasForeignKey(jm => jm.JobPostingId);
        modelBuilder.Entity<JobPostingMajor>()
            .HasOne(jm => jm.Major).WithMany().HasForeignKey(jm => jm.MajorId);

        modelBuilder.Entity<Cv>()
            .HasOne(c => c.StudentProfile).WithMany(s => s.Cvs).HasForeignKey(c => c.StudentProfileId);
        modelBuilder.Entity<CvSkill>()
            .HasOne(cs => cs.Cv).WithMany(c => c.CvSkills).HasForeignKey(cs => cs.CvId);
        modelBuilder.Entity<CvSkill>()
            .HasOne(cs => cs.Skill).WithMany().HasForeignKey(cs => cs.SkillId);

        modelBuilder.Entity<Application>()
            .HasOne(a => a.TermEnrollment).WithMany().HasForeignKey(a => a.TermEnrollmentId);
        modelBuilder.Entity<Application>()
            .HasOne(a => a.JobPosting).WithMany(p => p.Applications).HasForeignKey(a => a.JobPostingId);
        modelBuilder.Entity<Application>()
            .HasOne(a => a.Cv).WithMany().HasForeignKey(a => a.CvId);

        modelBuilder.Entity<Interview>()
            .HasOne(i => i.Application).WithMany(a => a.Interviews).HasForeignKey(i => i.ApplicationId);
        modelBuilder.Entity<InterviewOrganizationMember>()
            .HasOne(im => im.Interview).WithMany(i => i.InterviewOrganizationMembers).HasForeignKey(im => im.InterviewId);
        modelBuilder.Entity<InterviewOrganizationMember>()
            .HasOne(im => im.OrganizationMember).WithMany().HasForeignKey(im => im.OrganizationMemberId);

        modelBuilder.Entity<Offer>()
            .HasOne(o => o.Application).WithMany(a => a.Offers).HasForeignKey(o => o.ApplicationId);

        modelBuilder.Entity<ChatSession>()
            .HasOne(s => s.StudentProfile).WithMany().HasForeignKey(s => s.StudentProfileId);
        modelBuilder.Entity<ChatMessage>()
            .HasOne(m => m.ChatSession).WithMany(s => s.ChatMessages).HasForeignKey(m => m.ChatSessionId);
        modelBuilder.Entity<ChatMessageKnowledgeDocument>()
            .HasOne(c => c.ChatMessage).WithMany(m => m.Citations).HasForeignKey(c => c.ChatMessageId);
        modelBuilder.Entity<ChatMessageKnowledgeDocument>()
            .HasOne(c => c.KnowledgeDocument).WithMany().HasForeignKey(c => c.KnowledgeDocumentId);
    }
}
