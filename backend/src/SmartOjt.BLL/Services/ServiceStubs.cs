using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;

namespace SmartOjt.BLL.Services;

// Nguồn: plan/8. Docs Generators/master_spec/catalog_fn.py & plan/6. Sourcecode Structure/README.md §4

public class AuthService : IAuthService { }
public class ProfileService : IProfileService { }
public class OrganizationService : IOrganizationService { }
public class PostingService : IPostingService { }
public class ApplicationService : IApplicationService { }
public class InterviewService : IInterviewService { }
public class OfferService : IOfferService { }
public class AiService : IAiService { }
public class NotificationService : INotificationService { }
public class TermService : ITermService { }
public class ReportService : IReportService { }
public class KnowledgeService : IKnowledgeService { }

public class HealthCheckService : IHealthCheckService
{
    private readonly AppDbContext _db;
    private readonly IRedisCacheService _redis;

    public HealthCheckService(AppDbContext db, IRedisCacheService redis)
    {
        _db = db;
        _redis = redis;
    }

    public async Task<(bool SqlHealthy, bool RedisHealthy)> CheckDependenciesAsync(CancellationToken cancellationToken = default)
    {
        var sqlOk = await _db.Database.CanConnectAsync(cancellationToken);
        var redisOk = await _redis.IsConnectedAsync(cancellationToken);
        return (sqlOk, redisOk);
    }
}
