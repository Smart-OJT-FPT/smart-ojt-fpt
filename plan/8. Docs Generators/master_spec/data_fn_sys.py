# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module SYS (FN-SYS-01..05). Schema: master_spec/FN_SCHEMA.md."""

TAM = "Nguyễn Văn Minh Tâm"
DUONG = "Quách Thế Dương"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


FN_DETAILS = {
    "FN-SYS-01": {
        "created_by": DUONG,
        "description_vi": "Tác vụ nền HostedService chạy định kỳ tự động đóng các tin tuyển dụng PUBLISHED đã quá hạn Deadline_At hoặc không còn chỉ tiêu trống.",
        "description_en": "Periodic HostedService job that automatically closes PUBLISHED job postings past Deadline_At or with zero remaining quota.",
        "preconditions": [
            "PRE-1. BackgroundService ExpirePostingsJob hoạt động theo chu kỳ JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (mặc định 5 phút).",
        ],
        "postconditions": [
            "POST-1. Các JobPosting đủ điều kiện đóng được chuyển Posting_Status = CLOSED, Closed_At = SYSDATETIME() (BR-SYS-JOB-001, BR-REC-POS-004).",
        ],
        "request": None,
        "steps_vi": [
            "1. Đọc SystemConfig JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (mặc định 5 phút).",
            "2. Truy vấn JobPosting WHERE Posting_Status = 'PUBLISHED' AND Deleted_At IS NULL AND (Deadline_At < SYSDATETIME() OR Quota_Count <= (SELECT COUNT(*) FROM Offer o JOIN Application a ON o.Application_ID = a.Application_ID WHERE a.Job_Posting_ID = JobPosting.Job_Posting_ID AND o.Offer_Status IN ('OFFERED', 'ACCEPTED'))) (BR-SYS-JOB-001).",
            "3. Cập nhật hàng loạt Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME() (BR-REC-POS-004).",
            "4. Ghi log số lượng tin đã đóng.",
        ],
        "steps_en": [
            "1. Read JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (default 5 minutes).",
            "2. Query PUBLISHED postings where Deadline_At < SYSDATETIME() or remaining quota <= 0 (BR-SYS-JOB-001).",
            "3. Update matching postings to CLOSED with Closed_At = SYSDATETIME() (BR-REC-POS-004).",
            "4. Log the count of closed postings.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hoàn tất chu kỳ đóng tin hết hạn.",
            "message_en": "ExpirePostingsJob cycle completed.",
            "data_example": {"closedPostingCount": 3},
            "data_fields": [
                {"name": "closedPostingCount", "type": "integer", "desc": "Số tin đã tự động đóng."},
            ],
        },
        "errors": [
            _e("ERR_INTERNAL", "Lỗi kết nối SQL Server trong chu kỳ chạy job.", "Database error during job run."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES'",
            "SELECT JobPosting, Offer, Application WHERE Posting_Status = 'PUBLISHED'",
            "UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME()",
        ],
        "ai_call": None,
    },

    "FN-SYS-02": {
        "created_by": DUONG,
        "description_vi": "Tác vụ nền HostedService thu hồi các lời mời (Offer) ở trạng thái OFFERED đã quá Expires_At, chuyển đơn về EXPIRED để hoàn lại chỉ tiêu cho tin tuyển dụng và thông báo hai bên.",
        "description_en": "Periodic HostedService job that expires overdue OFFERED offers, updates applications to EXPIRED, restores posting quota, and queues notifications.",
        "preconditions": [
            "PRE-1. BackgroundService ExpireOffersJob chạy theo chu kỳ JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (mặc định 5 phút).",
        ],
        "postconditions": [
            "POST-1. Offer_Status = EXPIRED, Application_Status = EXPIRED, ghi ApplicationStatusHistory và tạo Notification cho Recruiter và Student (BR-SYS-JOB-002).",
        ],
        "request": None,
        "steps_vi": [
            "1. Đọc SystemConfig JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (mặc định 5 phút).",
            "2. Mở transaction: tìm Offer WHERE Offer_Status = 'OFFERED' AND Expires_At < SYSDATETIME() (BR-SYS-JOB-002, BR-REC-OFR-004).",
            "3. Với mỗi Offer quá hạn: UPDATE Offer SET Offer_Status = 'EXPIRED', Updated_At = SYSDATETIME(); UPDATE Application SET Application_Status = 'EXPIRED'; INSERT ApplicationStatusHistory (Changed_By_Account_ID = NULL, Change_Reason = 'Offer hết hạn tự động') (BR-STU-APP-004).",
            "4. Tạo bản ghi Notification (chỉ tiêu được tự động hoàn lại vì không còn giữ chỗ OFFERED/ACCEPTED). Commit transaction.",
        ],
        "steps_en": [
            "1. Read JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (default 5 minutes).",
            "2. Within a transaction, select OFFERED rows with Expires_At < SYSDATETIME() (BR-SYS-JOB-002, BR-REC-OFR-004).",
            "3. Set Offer_Status = EXPIRED, Application_Status = EXPIRED, and log ApplicationStatusHistory (BR-STU-APP-004).",
            "4. Enqueue Notification rows for both Student and Recruiter and commit.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hoàn tất chu kỳ thu hồi Offer quá hạn.",
            "message_en": "ExpireOffersJob cycle completed.",
            "data_example": {"expiredOfferCount": 2},
            "data_fields": [
                {"name": "expiredOfferCount", "type": "integer", "desc": "Số Offer quá hạn đã thu hồi."},
            ],
        },
        "errors": [
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu khi cập nhật Offer quá hạn.", "Database error expiring offers."),
        ],
        "db": [
            "SELECT Offer, Application WHERE Offer_Status = 'OFFERED' AND Expires_At < SYSDATETIME()",
            "UPDATE Offer, UPDATE Application, INSERT ApplicationStatusHistory, INSERT Notification",
        ],
        "ai_call": None,
    },

    "FN-SYS-03": {
        "created_by": DUONG,
        "description_vi": "Tác vụ nền tạo thông báo nhắc trước các mốc 24 giờ và 1 giờ cho ca phỏng vấn CONFIRMED và lời mời OFFERED, chống gửi trùng bằng Deduplication_Key.",
        "description_en": "Periodic job generating 24-hour and 1-hour reminder notifications for CONFIRMED interviews and OFFERED offers using Deduplication_Key idempotency.",
        "preconditions": [
            "PRE-1. Tham số REMINDER_FIRST_HOURS (24) và REMINDER_SECOND_HOURS (1) tồn tại trong TermSetting.",
        ],
        "postconditions": [
            "POST-1. Tạo Notification (IN_APP và EMAIL) kèm Deduplication_Key duy nhất để đảm bảo mỗi mốc chỉ nhắc đúng một lần (BR-SYS-NOT-001, BR-SYS-NOT-002, BR-SYS-NOT-003).",
        ],
        "request": None,
        "steps_vi": [
            "1. Đọc TermSetting REMINDER_FIRST_HOURS (24) và REMINDER_SECOND_HOURS (1).",
            "2. Truy vấn các ca Interview có Interview_Status = 'CONFIRMED' sắp diễn ra trong cửa sổ REMINDER_FIRST_HOURS hoặc REMINDER_SECOND_HOURS (BR-SYS-NOT-001).",
            "3. Truy vấn các Offer có Offer_Status = 'OFFERED' sắp hết hạn trong cửa sổ trên (BR-SYS-NOT-002).",
            "4. Với mỗi đối tượng, sinh Deduplication_Key dạng REMIND:{entityType}:{entityId}:{hours}h:{channel}; bỏ qua nếu khóa đã tồn tại trong Notification (BR-SYS-NOT-003).",
            "5. INSERT Notification với Delivery_Status = PENDING, Scheduled_At = SYSDATETIME().",
        ],
        "steps_en": [
            "1. Read TermSetting REMINDER_FIRST_HOURS and REMINDER_SECOND_HOURS.",
            "2. Find CONFIRMED interviews falling into the 24h or 1h reminder windows (BR-SYS-NOT-001).",
            "3. Find OFFERED offers expiring within the reminder windows (BR-SYS-NOT-002).",
            "4. Check Deduplication_Key uniqueness before inserting Notification records (BR-SYS-NOT-003).",
            "5. Insert PENDING notifications for dispatch by FN-SYS-05.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hoàn tất tạo thông báo nhắc lịch.",
            "message_en": "ReminderJob cycle completed.",
            "data_example": {"createdNotificationCount": 6},
            "data_fields": [
                {"name": "createdNotificationCount", "type": "integer", "desc": "Số thông báo nhắc lịch mới tạo."},
            ],
        },
        "errors": [
            _e("ERR_INTERNAL", "Lỗi truy vấn hoặc ghi bảng Notification.", "Error creating reminder notifications."),
        ],
        "db": [
            "SELECT TermSetting WHERE Setting_Code IN ('REMINDER_FIRST_HOURS', 'REMINDER_SECOND_HOURS')",
            "SELECT Interview WHERE Interview_Status = 'CONFIRMED'; SELECT Offer WHERE Offer_Status = 'OFFERED'",
            "SELECT Notification (Notification_ID) WHERE Deduplication_Key = @key; INSERT Notification",
        ],
        "ai_call": None,
    },

    "FN-SYS-04": {
        "created_by": DUONG,
        "description_vi": "Tác vụ nền phát hiện các ca phỏng vấn CONFIRMED đã qua quá số ngày quy định (mặc định 7 ngày) nhưng đơn vị chưa ghi nhận kết quả, tạo thông báo nhắc đơn vị và cảnh báo QHDN.",
        "description_en": "Periodic job detecting interviews past the response threshold (default 7 days) without recorded results and queuing escalation notifications.",
        "preconditions": [
            "PRE-1. Tham số NO_RESPONSE_ESCALATION_DAYS (mặc định 7) cấu hình trong TermSetting.",
        ],
        "postconditions": [
            "POST-1. Tạo Notification nhắc Recruiter (và thông báo P. QHDN) có Deduplication_Key tránh lặp.",
        ],
        "request": None,
        "steps_vi": [
            "1. Đọc TermSetting NO_RESPONSE_ESCALATION_DAYS (mặc định 7) (BR-SYS-ESC-001).",
            "2. Truy vấn Interview JOIN Application JOIN JobPosting WHERE Interview_Status = 'CONFIRMED' AND Interview_Result IS NULL AND DATEDIFF(day, Ends_At, SYSDATETIME()) >= @days AND Application_Status = 'INTERVIEW_SCHEDULED'.",
            "3. Tạo Notification nhắc đơn vị (IN_APP + EMAIL) với Deduplication_Key = ESCALATE:INT:{interviewId} (BR-SYS-NOT-003).",
            "4. Ghi log số trường hợp đã gửi nhắc.",
        ],
        "steps_en": [
            "1. Read NO_RESPONSE_ESCALATION_DAYS (default 7) (BR-SYS-ESC-001).",
            "2. Find CONFIRMED interviews past Ends_At + @days with Interview_Result IS NULL.",
            "3. Insert idempotent Notification records using Deduplication_Key (BR-SYS-NOT-003).",
            "4. Log escalation count.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hoàn tất kiểm tra đơn vị chậm phản hồi.",
            "message_en": "NoResponseEscalationJob cycle completed.",
            "data_example": {"escalatedInterviewCount": 1},
            "data_fields": [
                {"name": "escalatedInterviewCount", "type": "integer", "desc": "Số ca quá hạn phản hồi đã tạo nhắc."},
            ],
        },
        "errors": [
            _e("ERR_INTERNAL", "Lỗi khi kiểm tra ca phỏng vấn quá hạn phản hồi.", "Error during escalation check."),
        ],
        "db": [
            "SELECT TermSetting WHERE Setting_Code = 'NO_RESPONSE_ESCALATION_DAYS'",
            "SELECT Interview, Application, JobPosting WHERE Interview_Status = 'CONFIRMED' AND Interview_Result IS NULL",
            "INSERT Notification",
        ],
        "ai_call": None,
    },

    "FN-SYS-05": {
        "created_by": DUONG,
        "description_vi": "Tác vụ nền gửi các Notification đang chờ (PENDING với Retry_Count < NOTIFICATION_MAX_RETRY_COUNT) qua kênh SignalR (IN_APP) hoặc Gmail SMTP (EMAIL) và tự thử lại theo số lần tối đa.",
        "description_en": "Background dispatcher sending queued PENDING notifications via SignalR or Gmail SMTP with bounded retry.",
        "preconditions": [
            "PRE-1. Cấu hình Gmail SMTP và SignalR hub khả dụng.",
        ],
        "postconditions": [
            "POST-1. Notification thành công chuyển SENT (Sent_At = SYSDATETIME()); lỗi tăng Retry_Count, giữ PENDING để thử lại hoặc chuyển FAILED nếu đạt NOTIFICATION_MAX_RETRY_COUNT (BR-SYS-NOT-004).",
        ],
        "request": None,
        "steps_vi": [
            "1. Đọc SystemConfig NOTIFICATION_MAX_RETRY_COUNT (mặc định 3).",
            "2. Lấy lô Notification có Delivery_Status = 'PENDING' AND Retry_Count < @maxRetry AND (Scheduled_At IS NULL OR Scheduled_At <= SYSDATETIME()).",
            "3. Nếu Notification_Channel = 'IN_APP': đẩy sự kiện ReceiveNotification qua NotificationHub (FN-NOTI-03) tới group user:{accountId} và cập nhật SENT (BR-SYS-NOT-003).",
            "4. Nếu Notification_Channel = 'EMAIL': gọi IEmailSender gửi qua Gmail SMTP; thành công đặt SENT, thất bại tăng Retry_Count: nếu >= NOTIFICATION_MAX_RETRY_COUNT đặt FAILED, ngược lại giữ PENDING để thử lại ở chu kỳ sau (BR-SYS-NOT-004).",
        ],
        "steps_en": [
            "1. Read NOTIFICATION_MAX_RETRY_COUNT (default 3).",
            "2. Fetch due PENDING notifications with Retry_Count < @maxRetry.",
            "3. For IN_APP: emit ReceiveNotification via NotificationHub and mark SENT (BR-SYS-NOT-003).",
            "4. For EMAIL: send via IEmailSender (Gmail SMTP); on failure increment Retry_Count and either keep PENDING for retry or mark FAILED when max reached (BR-SYS-NOT-004).",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hoàn tất chu kỳ gửi thông báo.",
            "message_en": "NotificationDispatchJob cycle completed.",
            "data_example": {"sentCount": 14, "failedCount": 0},
            "data_fields": [
                {"name": "sentCount", "type": "integer", "desc": "Số thông báo đã gửi thành công."},
                {"name": "failedCount", "type": "integer", "desc": "Số thông báo chuyển FAILED."},
            ],
        },
        "errors": [
            _e("ERR_INTERNAL", "Lỗi kết nối Gmail SMTP hoặc hàng đợi thông báo.", "SMTP or notification queue failure."),
        ],
        "db": [
            "SELECT SystemConfig WHERE Config_Code = 'NOTIFICATION_MAX_RETRY_COUNT'",
            "SELECT Notification, Account WHERE Delivery_Status = 'PENDING'",
            "UPDATE Notification SET Delivery_Status, Retry_Count, Sent_At, Updated_At",
        ],
        "ai_call": None,
    },
}
