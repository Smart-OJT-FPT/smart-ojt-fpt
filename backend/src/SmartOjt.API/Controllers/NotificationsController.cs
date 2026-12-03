using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("NOTI")]
public sealed class NotificationsController : BaseApiController
{
    private readonly INotificationService _notificationService;

    public NotificationsController(INotificationService notificationService) => _notificationService = notificationService;

    /// <summary>FN-NOTI-01: Danh sách thông báo của tài khoản hiện tại (UC-10).</summary>
    [HttpGet("notifications")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<NotificationListDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> ListMyNotifications(
        [FromQuery] bool? unreadOnly = null, [FromQuery] int page = 1, [FromQuery] int pageSize = 20, [FromQuery] string? category = null, CancellationToken ct = default)
        => OkEnvelope(await _notificationService.ListMyNotificationsAsync(GetCurrentUser(), unreadOnly, page, pageSize, ct, category), "Lấy danh sách thông báo thành công.");

    [HttpPatch("notifications/read-all")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    public async Task<IActionResult> MarkAllAsRead(CancellationToken ct)
        => OkEnvelope(await _notificationService.MarkAllAsReadAsync(GetCurrentUser(), ct), "Đánh dấu tất cả thông báo đã đọc thành công.");

    /// <summary>FN-NOTI-02: Đánh dấu thông báo đã đọc (UC-10).</summary>
    [HttpPatch("notifications/{notificationId:long}/read")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<MarkNotificationReadDto>), StatusCodes.Status200OK)]
    public async Task<IActionResult> MarkNotificationAsRead(long notificationId, CancellationToken ct)
        => OkEnvelope(await _notificationService.MarkAsReadAsync(GetCurrentUser(), notificationId, ct), "Đánh dấu đã đọc thành công.");
}
