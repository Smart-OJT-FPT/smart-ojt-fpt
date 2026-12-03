using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Integrations;
using SmartOjt.BLL.Interfaces;
using SmartOjt.BLL.Rules;
using SmartOjt.BLL.Services;
using SmartOjt.DAL;

namespace SmartOjt.BLL;

public static class DependencyInjection
{
    public static IServiceCollection AddBusinessLogic(
        this IServiceCollection services,
        IConfiguration configuration,
        bool isDevelopment = true)
    {
        services.AddDataAccess(configuration);

        services.AddSingleton<IJwtSigningKeyProvider>(_ => new JwtSigningKeyProvider(configuration, isDevelopment));
        services.AddSingleton<IJwtTokenService, JwtTokenService>();
        services.AddScoped<IDynamicConfigService, DynamicConfigService>();

        // Business Services (catalog_fn.py)
        services.AddScoped<IAuthService, AuthService>();
        services.AddScoped<IProfileService, ProfileService>();
        services.AddScoped<IOrganizationService, OrganizationService>();
        services.AddScoped<IPostingService, PostingService>();
        services.AddScoped<IApplicationService, ApplicationService>();
        services.AddScoped<IInterviewService, InterviewService>();
        services.AddScoped<IOfferService, OfferService>();
        services.AddScoped<IAiService, AiService>();
        services.AddScoped<INotificationService, NotificationService>();
        services.AddScoped<ITermService, TermService>();
        services.AddScoped<IReportService, ReportService>();
        services.AddScoped<IAdminWorkflowService, AdminWorkflowService>();
        services.AddScoped<IKnowledgeService, KnowledgeService>();
        services.AddScoped<IHealthCheckService, HealthCheckService>();
        services.AddScoped<IEnterpriseProposalService, EnterpriseProposalService>();
        services.AddScoped<IMockInterviewService, MockInterviewService>();

        // External Integrations (plan/6 §4)
        services.AddScoped<IGoogleAuthVerifier, GoogleAuthVerifier>();
        var hasCloudinary = !string.IsNullOrWhiteSpace(configuration["Cloudinary:Url"])
            || (!string.IsNullOrWhiteSpace(configuration["Cloudinary:CloudName"]) && !string.IsNullOrWhiteSpace(configuration["Cloudinary:ApiKey"]));
        if (hasCloudinary && !string.Equals(configuration["Storage:Provider"], "Local", StringComparison.OrdinalIgnoreCase))
            services.AddScoped<IFileStorage, CloudinaryStorage>();
        else
            services.AddSingleton<IFileStorage, LocalFileStorage>();
        services.AddScoped<IEmailSender, GmailSmtpSender>();
        services.AddScoped<IFapGateway, FapGateway>();
        services.AddScoped<HttpClient>();
        services.AddScoped<IAiClient, AiServiceClient>();

        // Business Rules BR-01..BR-10 (plan/6 §4)
        services.AddScoped<IBusinessRule, Br01SinglePlacementRule>();
        services.AddScoped<IBusinessRule, Br02MaxConcurrentApplicationsRule>();
        services.AddScoped<IBusinessRule, Br03PostingDeadlineAndQuotaRule>();
        services.AddScoped<IBusinessRule, Br04OfferTtlAndQuotaRestoreRule>();
        services.AddScoped<IBusinessRule, Br05TwoWayInterviewConflictRule>();
        services.AddScoped<IBusinessRule, Br06CrossTenantIsolationRule>();
        services.AddScoped<IBusinessRule, Br07OrgAndPostingApprovalRule>();
        services.AddScoped<IBusinessRule, Br08AiAdvisoryAndPiiMaskingRule>();
        services.AddScoped<IBusinessRule, Br09DynamicConfigNoHardcodeRule>();
        services.AddScoped<IBusinessRule, Br10StudentEligibilityRule>();

        return services;
    }
}
