namespace SmartOjt.BLL.Interfaces;

// Nguồn: plan/8. Docs Generators/master_spec/catalog_fn.py (12 Services) & docs/05 §10 (/health)

public interface IAuthService { }
public interface IProfileService { }
public interface IOrganizationService { }
public interface IPostingService { }
public interface IApplicationService { }
public interface IInterviewService { }
public interface IOfferService { }
public interface IAiService { }
public interface INotificationService { }
public interface ITermService { }
public interface IReportService { }
public interface IKnowledgeService { }

public interface IHealthCheckService
{
    Task<(bool SqlHealthy, bool RedisHealthy)> CheckDependenciesAsync(CancellationToken cancellationToken = default);
}
