using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.API.Auth;
using SmartOjt.BLL.Common;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

[Tags("NOTI")]
public sealed class NotificationsController : BaseApiController
{
    private readonly INotificationService _notificationService;

    public NotificationsController(INotificationService notificationService) => _notificationService = notificationService;

    /// <summary>FN-NOTI-01: Danh sách thông báo trong ứng dụng của người dùng (UC-10, SV-11).</summary>
    [HttpGet("notifications")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<PagedResult<object>>), StatusCodes.Status200OK)]
    public IActionResult ListMyNotifications([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
        => NotImplementedShell("FN-NOTI-01", "List my notifications");

    /// <summary>FN-NOTI-02: Đánh dấu thông báo đã đọc (UC-10, SV-11).</summary>
    [HttpPatch("notifications/{notificationId:long}/read")]
    [Authorize(Policy = RolePolicies.AuthenticatedAll)]
    [ProducesResponseType(typeof(ApiResponse<object>), StatusCodes.Status200OK)]
    public IActionResult MarkNotificationAsRead([FromRoute] long notificationId)
        => NotImplementedShell("FN-NOTI-02", "Mark notification as read");
}
