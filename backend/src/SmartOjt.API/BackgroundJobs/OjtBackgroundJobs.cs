namespace SmartOjt.API.BackgroundJobs;

/// <summary>
/// FN-SYS-01: Tự đóng tin tuyển dụng hết hạn (JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES = 5 phút).
/// Nguồn: docs/05 §4.1 Table 5, catalog_fn.py, BR-SYS-JOB-001.
/// </summary>
public sealed class ExpirePostingsJob : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            // TODO: Gọi IPostingService đóng tin hết hạn dưới khóa phân tán Redis lock:job:ExpirePostingsJob
        }
    }
}

/// <summary>
/// FN-SYS-02: Thu hồi Offer quá hạn TTL và hoàn trả chỉ tiêu (JOB_EXPIRE_OFFERS_INTERVAL_MINUTES = 5 phút).
/// Nguồn: docs/05 §4.1 Table 5, BR-SYS-JOB-002.
/// </summary>
public sealed class ExpireOffersJob : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            // TODO: Gọi IOfferService xử lý Offer EXPIRED
        }
    }
}

/// <summary>
/// FN-SYS-03: Nhắc lịch phỏng vấn và hạn Offer trước 24h và 1h (REMINDER_FIRST_HOURS / REMINDER_SECOND_HOURS).
/// Nguồn: docs/05 §4.1 Table 5, BR-SYS-NOT-001/002/003.
/// </summary>
public sealed class ReminderJob : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(5));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            // TODO: Tạo Notification có Deduplication_Key
        }
    }
}

/// <summary>
/// FN-SYS-04: Nhắc đơn vị chưa phản hồi sau phỏng vấn quá NO_RESPONSE_ESCALATION_DAYS = 7 ngày.
/// Nguồn: docs/05 §4.1 Table 5, BR-SYS-ESC-001 (chờ xác nhận C-11).
/// </summary>
public sealed class NoResponseEscalationJob : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromHours(24));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            // TODO: Nhắc đơn vị quá hạn phản hồi
        }
    }
}

/// <summary>
/// FN-SYS-05: Gửi thông báo đến hạn qua SignalR / Gmail SMTP và thử lại tối đa NOTIFICATION_MAX_RETRY_COUNT = 3 lần.
/// Nguồn: docs/05 §4.1 Table 5, BR-SYS-NOT-003/004.
/// </summary>
public sealed class NotificationDispatchJob : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMinutes(1));
        while (!stoppingToken.IsCancellationRequested && await timer.WaitForNextTickAsync(stoppingToken))
        {
            // TODO: Dispatch Notification PENDING
        }
    }
}
