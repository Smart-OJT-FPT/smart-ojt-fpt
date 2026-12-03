# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module NOTI (FN-NOTI-01..03). Schema: master_spec/FN_SCHEMA.md."""

DUONG = "Quách Thế Dương"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


FN_DETAILS = {
    "FN-NOTI-01": {
        "created_by": DUONG,
        "description_vi": "Lấy danh sách thông báo trong ứng dụng của tài khoản đang đăng nhập kèm số thông báo chưa đọc.",
        "description_en": "Retrieve paginated in-app notifications and unread count for the authenticated account.",
        "preconditions": [
            "PRE-1. JWT hợp lệ (STUDENT, RECRUITER hoặc ADMIN) (BR-AUTH-002).",
        ],
        "postconditions": [
            "POST-1. Chỉ trả các bản ghi Notification thuộc Account_ID của người gọi.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "unreadOnly", "in": "query", "type": "boolean", "required": False, "rule": "true | false", "desc": "Chỉ lọc thông báo chưa đọc."},
                {"name": "page", "in": "query", "type": "integer", "required": False, "rule": ">= 1, mặc định 1", "desc": "Số trang."},
                {"name": "pageSize", "in": "query", "type": "integer", "required": False, "rule": "1..100, mặc định 20", "desc": "Số dòng/trang."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, lấy Account_ID từ token (BR-AUTH-003, BR-AUTH-004).",
            "2. Truy vấn Notification WHERE Account_ID = @accountId AND Notification_Channel = 'IN_APP' (lọc Read_At IS NULL nếu unreadOnly = true).",
            "3. Đếm unreadCount = COUNT(*) WHERE Account_ID = @accountId AND Read_At IS NULL.",
            "4. Sắp xếp Created_At giảm dần, phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and extract Account_ID (BR-AUTH-003, BR-AUTH-004).",
            "2. Query IN_APP notifications for @accountId with optional unreadOnly filter.",
            "3. Count unread notifications where Read_At IS NULL.",
            "4. Sort by Created_At DESC, paginate, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách thông báo thành công.",
            "message_en": "Notifications retrieved successfully.",
            "data_example": {
                "unreadCount": 2,
                "items": [{"notificationId": 1201, "notificationType": "INTERVIEW_PROPOSED", "titleText": "Lời mời phỏng vấn mới", "bodyText": "FPT Software HCM đề xuất ca 09:00 08/12", "readAt": None, "createdAt": "2026-12-02T10:00:00Z"}],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "unreadCount", "type": "integer", "desc": "Tổng số thông báo chưa đọc."},
                {"name": "items", "type": "array<object>", "desc": "Danh sách thông báo."},
                {"name": "page", "type": "integer", "desc": "Trang hiện tại."},
                {"name": "pageSize", "type": "integer", "desc": "Kích thước trang."},
                {"name": "totalItems", "type": "integer", "desc": "Tổng số bản ghi."},
                {"name": "totalPages", "type": "integer", "desc": "Tổng số trang."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số phân trang không hợp lệ.", "Invalid pagination parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
        ],
        "db": [
            "SELECT Notification (Notification_ID, Notification_Type, Title_Text, Body_Text, Related_Entity_Type, Related_Entity_ID, Read_At, Created_At) WHERE Account_ID = @accountId",
        ],
        "ai_call": None,
    },

    "FN-NOTI-02": {
        "created_by": DUONG,
        "description_vi": "Đánh dấu một thông báo thuộc tài khoản hiện tại là đã đọc (cập nhật Read_At).",
        "description_en": "Mark a specific notification owned by the authenticated user as read.",
        "preconditions": [
            "PRE-1. JWT hợp lệ (BR-AUTH-002).",
        ],
        "postconditions": [
            "POST-1. Notification.Read_At được gán SYSDATETIME() (bất biến nếu đã đọc trước đó).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "notificationId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Notification.Notification_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra notificationId > 0.",
            "2. Đọc Notification theo Notification_ID; không thấy trả ERR_NOT_FOUND.",
            "3. Nếu Notification.Account_ID != @accountId trả ERR_FORBIDDEN (BR-AUTH-003, BR-AUTH-004).",
            "4. Nếu Read_At IS NULL thì UPDATE Notification SET Read_At = SYSDATETIME(), Updated_At = SYSDATETIME().",
            "5. Trả 200 kèm readAt.",
        ],
        "steps_en": [
            "1. Authenticate JWT and validate notificationId > 0.",
            "2. Load Notification; return ERR_NOT_FOUND if absent.",
            "3. Verify Notification.Account_ID == @accountId (else ERR_FORBIDDEN).",
            "4. Set Read_At = SYSDATETIME() if currently NULL.",
            "5. Return 200 with readAt.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Đánh dấu đã đọc thành công.",
            "message_en": "Notification marked as read.",
            "data_example": {"notificationId": 1201, "readAt": "2026-12-02T12:30:00Z"},
            "data_fields": [
                {"name": "notificationId", "type": "integer", "desc": "Mã thông báo."},
                {"name": "readAt", "type": "string (ISO 8601)", "desc": "Thời điểm đọc."},
            ],
        },
        "errors": [
            _e("ERR_NOT_FOUND", "Không tìm thấy thông báo.", "Notification not found."),
            _e("ERR_FORBIDDEN", "Thông báo thuộc người dùng khác.", "Notification belongs to another user."),
        ],
        "db": [
            "SELECT Notification (Notification_ID, Account_ID, Read_At) WHERE Notification_ID = @notificationId",
            "UPDATE Notification SET Read_At = SYSDATETIME(), Updated_At = SYSDATETIME() WHERE Notification_ID = @notificationId",
        ],
        "ai_call": None,
    },

    "FN-NOTI-03": {
        "created_by": DUONG,
        "description_vi": "Kênh SignalR WebSocket (/hubs/notifications) đẩy thông báo thời gian thực tới đúng người dùng dựa trên JWT khi kết nối.",
        "description_en": "SignalR WebSocket hub (/hubs/notifications) delivering real-time in-app notifications scoped by authenticated Account_ID.",
        "preconditions": [
            "PRE-1. Client gửi JWT truy cập hợp lệ qua query string access_token hoặc Authorization header khi bắt tay SignalR (BR-AUTH-002).",
        ],
        "postconditions": [
            "POST-1. Kết nối được gắn vào group user:{accountId}; nhận sự kiện ReceiveNotification khi NotificationDispatchJob đẩy tin.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "access_token", "in": "query", "type": "string", "required": True, "rule": "JWT truy cập hợp lệ", "desc": "Token xác thực kết nối WebSocket."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Middleware SignalR giải mã JWT từ access_token hoặc header; không hợp lệ hoặc bị khóa thì từ chối bắt tay với ERR_UNAUTHORIZED (BR-AUTH-002).",
            "2. Trong OnConnectedAsync, đọc claim sub (Account_ID) và đưa ConnectionId vào group user:{accountId}.",
            "3. Khi FN-SYS-05 xử lý bản ghi Notification IN_APP, hub phát sự kiện ReceiveNotification tới group user:{accountId}.",
            "4. Trong OnDisconnectedAsync, gỡ ConnectionId khỏi group.",
        ],
        "steps_en": [
            "1. SignalR authentication middleware validates the JWT from access_token or Authorization header; reject invalid tokens with ERR_UNAUTHORIZED (BR-AUTH-002).",
            "2. OnConnectedAsync binds the connection to group user:{accountId}.",
            "3. When FN-SYS-05 dispatches an IN_APP notification, push ReceiveNotification event to user:{accountId}.",
            "4. OnDisconnectedAsync cleans up group membership.",
        ],
        "success": {
            "status": 101,
            "message_vi": "Thiết lập kênh SignalR thành công; phát sự kiện ReceiveNotification.",
            "message_en": "SignalR WebSocket established; emits ReceiveNotification payloads.",
            "data_example": {"event": "ReceiveNotification", "payload": {"notificationId": 1201, "titleText": "Lời mời phỏng vấn mới", "notificationType": "INTERVIEW_PROPOSED"}},
            "data_fields": [
                {"name": "notificationId", "type": "integer", "desc": "Mã thông báo."},
                {"name": "titleText", "type": "string", "desc": "Tiêu đề thông báo."},
                {"name": "notificationType", "type": "string", "desc": "Loại thông báo."},
            ],
        },
        "errors": [
            _e("ERR_UNAUTHORIZED", "JWT thiếu, hết hạn hoặc tài khoản đã bị khóa.", "Missing, expired, or locked JWT."),
        ],
        "db": [
            "SELECT Account (Account_Status) WHERE Account_ID = @accountId",
        ],
        "ai_call": None,
    },
}
