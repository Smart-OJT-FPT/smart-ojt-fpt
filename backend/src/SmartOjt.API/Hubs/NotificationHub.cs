using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.SignalR;

namespace SmartOjt.API.Hubs;

/// <summary>
/// FN-NOTI-03: Kênh SignalR đẩy thông báo tức thời (/api/v1/hubs/notifications).
/// Nguồn: catalog_fn.py (FN-NOTI-03), docs/05 §2.2, UC-10, SV-11.
/// </summary>
[Authorize]
public sealed class NotificationHub : Hub
{
    public override Task OnConnectedAsync() => base.OnConnectedAsync();
}
