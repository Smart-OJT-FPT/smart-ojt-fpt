using Microsoft.AspNetCore.SignalR;
using SmartOjt.API.Hubs;
using SmartOjt.BLL.Interfaces;
using SmartOjt.DAL.Caching;

namespace SmartOjt.API.BackgroundJobs;

/// <summary>
/// FN-SYS-01: Tự đóng tin tuyển dụng hết hạn (JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES = 5 phút).
/// </summary>
public sealed class ExpirePostingsJob : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly ILogger<ExpirePostingsJob> _logger;

    public ExpirePostingsJob(IServiceScopeFactory scopeFactory, ILogger<ExpirePostingsJob> logger)
    {
        _scopeFactory = scopeFactory;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = _scopeFactory.CreateScope();
                var cache = scope.ServiceProvider.GetRequiredService<IRedisCacheService>();
                if (!await cache.TryAcquireLockAsync(RedisKeys.JobLock(nameof(ExpirePostingsJob)), TimeSpan.FromMinutes(4), stoppingToken))
                    continue;
                var svc = scope.ServiceProvider.GetRequiredService<IPostingService>();
                var count = await svc.CloseExpiredPostingsAsync(stoppingToken);
                if (count > 0) _logger.LogInformation("ExpirePostingsJob closed {Count} postings.", count);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogError(ex, "ExpirePostingsJob failed.");
            }
        }
    }
}

/// <summary>
/// FN-SYS-02: Thu hồi Offer quá hạn TTL và hoàn trả chỉ tiêu (JOB_EXPIRE_OFFERS_INTERVAL_MINUTES = 5 phút).
/// </summary>
public sealed class ExpireOffersJob : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly ILogger<ExpireOffersJob> _logger;

    public ExpireOffersJob(IServiceScopeFactory scopeFactory, ILogger<ExpireOffersJob> logger)
    {
        _scopeFactory = scopeFactory;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = _scopeFactory.CreateScope();
                var cache = scope.ServiceProvider.GetRequiredService<IRedisCacheService>();
                if (!await cache.TryAcquireLockAsync(RedisKeys.JobLock(nameof(ExpireOffersJob)), TimeSpan.FromMinutes(4), stoppingToken))
                    continue;
                var svc = scope.ServiceProvider.GetRequiredService<IOfferService>();
                var count = await svc.ExpireOverdueOffersAsync(stoppingToken);
                if (count > 0) _logger.LogInformation("ExpireOffersJob expired {Count} offers.", count);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogError(ex, "ExpireOffersJob failed.");
            }
        }
    }
}

/// <summary>
/// FN-SYS-03: Nhắc lịch phỏng vấn và hạn Offer trước 24h và 1h.
/// </summary>
public sealed class ReminderJob : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly ILogger<ReminderJob> _logger;

    public ReminderJob(IServiceScopeFactory scopeFactory, ILogger<ReminderJob> logger)
    {
        _scopeFactory = scopeFactory;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = _scopeFactory.CreateScope();
                var cache = scope.ServiceProvider.GetRequiredService<IRedisCacheService>();
                if (!await cache.TryAcquireLockAsync(RedisKeys.JobLock(nameof(ReminderJob)), TimeSpan.FromMinutes(4), stoppingToken))
                    continue;
                var svc = scope.ServiceProvider.GetRequiredService<INotificationService>();
                await svc.GenerateRemindersAsync(stoppingToken);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogError(ex, "ReminderJob failed.");
            }
        }
    }
}

/// <summary>
/// FN-SYS-04: Nhắc đơn vị chưa phản hồi sau phỏng vấn quá NO_RESPONSE_ESCALATION_DAYS = 7 ngày.
/// </summary>
public sealed class NoResponseEscalationJob : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly ILogger<NoResponseEscalationJob> _logger;

    public NoResponseEscalationJob(IServiceScopeFactory scopeFactory, ILogger<NoResponseEscalationJob> logger)
    {
        _scopeFactory = scopeFactory;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromHours(24));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = _scopeFactory.CreateScope();
                var cache = scope.ServiceProvider.GetRequiredService<IRedisCacheService>();
                if (!await cache.TryAcquireLockAsync(RedisKeys.JobLock(nameof(NoResponseEscalationJob)), TimeSpan.FromHours(12), stoppingToken))
                    continue;
                var svc = scope.ServiceProvider.GetRequiredService<INotificationService>();
                await svc.EscalateNoResponseInterviewsAsync(stoppingToken);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogError(ex, "NoResponseEscalationJob failed.");
            }
        }
    }
}

/// <summary>
/// FN-SYS-05: Gửi thông báo đến hạn qua SignalR / Gmail SMTP và thử lại tối đa 3 lần.
/// </summary>
public sealed class NotificationDispatchJob : BackgroundService
{
    private readonly IServiceScopeFactory _scopeFactory;
    private readonly IHubContext<NotificationHub> _hubContext;
    private readonly ILogger<NotificationDispatchJob> _logger;

    public NotificationDispatchJob(
        IServiceScopeFactory scopeFactory,
        IHubContext<NotificationHub> hubContext,
        ILogger<NotificationDispatchJob> logger)
    {
        _scopeFactory = scopeFactory;
        _hubContext = hubContext;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(1));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            try
            {
                using var scope = _scopeFactory.CreateScope();
                var cache = scope.ServiceProvider.GetRequiredService<IRedisCacheService>();
                if (!await cache.TryAcquireLockAsync(RedisKeys.JobLock(nameof(NotificationDispatchJob)), TimeSpan.FromSeconds(50), stoppingToken))
                    continue;
                var svc = scope.ServiceProvider.GetRequiredService<INotificationService>();
                await svc.DispatchPendingNotificationsAsync(
                    (accountId, payload, ct) =>
                        _hubContext.Clients.Group($"user:{accountId}").SendAsync("ReceiveNotification", payload, ct),
                    stoppingToken);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                _logger.LogError(ex, "NotificationDispatchJob failed.");
            }
        }
    }
}
