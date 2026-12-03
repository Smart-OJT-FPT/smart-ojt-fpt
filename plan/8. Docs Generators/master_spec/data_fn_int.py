# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module INT (FN-INT-01..07). Schema: master_spec/FN_SCHEMA.md."""

TAM = "Nguyễn Văn Minh Tâm"
DUONG = "Quách Thế Dương"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


FN_DETAILS = {
    "FN-INT-01": {
        "created_by": DUONG,
        "description_vi": "Recruiter đề xuất ca phỏng vấn cho một đơn ứng tuyển ở trạng thái SHORTLISTED. Hệ thống kiểm tra trùng lịch hai chiều (cùng sinh viên và cùng người phỏng vấn) trước khi tạo ca PROPOSED.",
        "description_en": "Propose an interview slot for a SHORTLISTED application after validating two-way schedule conflicts for both the student and assigned interviewers.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Đơn ở trạng thái SHORTLISTED (BR-REC-INT-001).",
        ],
        "postconditions": [
            "POST-1. Tạo Interview (Interview_Status = PROPOSED) và các bản ghi Interview_OrganizationMember.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "applicationId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Application.Application_ID."},
            ],
            "body": [
                {"name": "startsAt", "type": "string (ISO 8601)", "required": True, "rule": "Trong tương lai", "desc": "Thời gian bắt đầu."},
                {"name": "endsAt", "type": "string (ISO 8601)", "required": True, "rule": "Sau startsAt", "desc": "Thời gian kết thúc."},
                {"name": "interviewFormat", "type": "string", "required": True, "rule": "ONLINE | ONSITE", "desc": "Hình thức phỏng vấn."},
                {"name": "locationText", "type": "string", "required": False, "rule": "Bắt buộc nếu ONSITE", "desc": "Địa điểm phỏng vấn."},
                {"name": "meetingUrl", "type": "string", "required": False, "rule": "Bắt buộc nếu ONLINE", "desc": "Đường dẫn phòng họp trực tuyến."},
                {"name": "interviewerMemberIds", "type": "array<integer>", "required": True, "rule": "Ít nhất 1 thành viên hoạt động của đơn vị", "desc": "Danh sách Organization_Member_ID."},
            ],
            "example": {
                "startsAt": "2026-12-08T09:00:00Z", "endsAt": "2026-12-08T09:45:00Z",
                "interviewFormat": "ONLINE", "meetingUrl": "https://meet.google.com/abc-defg-hij",
                "interviewerMemberIds": [31, 32],
            },
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu đơn qua JobPosting.Organization_ID (BR-AUTH-004); khác đơn vị trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Kiểm tra Starts_At < Ends_At và format hợp lệ; sai trả ERR_VALIDATION.",
            "3. Kiểm tra Application_Status = SHORTLISTED (BR-REC-INT-001); nếu không trả ERR_STATE_INVALID_TRANSITION.",
            "4. Kiểm tra trùng lịch hai chiều với các ca Interview ở trạng thái PROPOSED/CONFIRMED (BR-REC-INT-002): (a) trùng với sinh viên (cùng Term_Enrollment_ID), (b) trùng với bất kỳ interviewerMemberIds nào qua Interview_OrganizationMember. Trùng trả ERR_INT_SCHEDULE_CONFLICT.",
            "5. Mở transaction: xác định Round_Number = MAX(Round_Number) + 1; INSERT Interview (Interview_Status = PROPOSED), INSERT Interview_OrganizationMember; nếu trước đó có ca RESCHEDULE_REQUESTED thì chuyển ca cũ sang CANCELLED (BR-REC-INT-003).",
            "6. Commit và tạo Notification mời sinh viên xác nhận ca. Trả 201.",
        ],
        "steps_en": [
            "1. Authenticate JWT and check organization ownership of the application (BR-AUTH-004).",
            "2. Validate time range and interview format fields.",
            "3. Verify Application_Status = SHORTLISTED (BR-REC-INT-001); otherwise return ERR_STATE_INVALID_TRANSITION.",
            "4. Run two-way conflict detection against active PROPOSED/CONFIRMED interviews for both the student and all assigned interviewers (BR-REC-INT-002); conflict returns ERR_INT_SCHEDULE_CONFLICT.",
            "5. Within a transaction: compute Round_Number, INSERT Interview (PROPOSED) and Interview_OrganizationMember; cancel any prior RESCHEDULE_REQUESTED slot (BR-REC-INT-003).",
            "6. Commit, enqueue student notification, and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Đề xuất ca phỏng vấn thành công.",
            "message_en": "Interview slot proposed successfully.",
            "data_example": {"interviewId": 801, "applicationId": 5012, "roundNumber": 1, "interviewStatus": "PROPOSED"},
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "applicationId", "type": "integer", "desc": "Mã đơn."},
                {"name": "roundNumber", "type": "integer", "desc": "Vòng phỏng vấn."},
                {"name": "interviewStatus", "type": "string", "desc": "PROPOSED."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Khung giờ hoặc hình thức phỏng vấn không hợp lệ.", "Invalid slot timing or format."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Đơn không thuộc đơn vị của bạn.", "Application belongs to another organization."),
            _e("ERR_STATE_INVALID_TRANSITION", "Đơn chưa ở trạng thái SHORTLISTED.", "Application is not SHORTLISTED."),
            _e("ERR_INT_SCHEDULE_CONFLICT", "Khung giờ trùng với lịch của sinh viên hoặc người phỏng vấn.", "Slot conflicts with student or interviewer schedule."),
        ],
        "db": [
            "SELECT Application, JobPosting, TermEnrollment WHERE Application_ID = @appId",
            "SELECT Interview, Interview_OrganizationMember WHERE Interview_Status IN ('PROPOSED', 'CONFIRMED')",
            "INSERT Interview, INSERT Interview_OrganizationMember, UPDATE Interview",
        ],
        "ai_call": None,
    },

    "FN-INT-02": {
        "created_by": DUONG,
        "description_vi": "Kiểm tra trước xem một khung giờ phỏng vấn dự kiến có bị trùng lịch với sinh viên hoặc danh sách người phỏng vấn của đơn vị hay không.",
        "description_en": "Pre-check whether a candidate interview time range conflicts with the student's or selected interviewers' active schedules.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER (BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu; trả danh sách xung đột nếu có.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "applicationId", "in": "body", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã đơn ứng tuyển."},
                {"name": "startsAt", "type": "string (ISO 8601)", "required": True, "rule": "Hợp lệ", "desc": "Bắt đầu dự kiến."},
                {"name": "endsAt", "type": "string (ISO 8601)", "required": True, "rule": "Sau startsAt", "desc": "Kết thúc dự kiến."},
                {"name": "interviewerMemberIds", "type": "array<integer>", "required": True, "rule": "Không rỗng", "desc": "Danh sách thành viên phỏng vấn."},
            ],
            "example": {"applicationId": 5012, "startsAt": "2026-12-08T09:00:00Z", "endsAt": "2026-12-08T09:45:00Z", "interviewerMemberIds": [31]},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra applicationId thuộc đơn vị người gọi.",
            "2. Kiểm tra khoảng thời gian hợp lệ; sai trả ERR_VALIDATION.",
            "3. Truy vấn tất cả Interview có Interview_Status IN ('PROPOSED', 'CONFIRMED') giao với [startsAt, endsAt] của sinh viên và của interviewerMemberIds (BR-REC-INT-002).",
            "4. Nếu có xung đột, trả 200 với hasConflict = true và chi tiết khung giờ trùng (hoặc lỗi ERR_INT_SCHEDULE_CONFLICT nếu tham số strict = true).",
        ],
        "steps_en": [
            "1. Authenticate JWT and verify application ownership.",
            "2. Validate time interval; return ERR_VALIDATION on invalid range.",
            "3. Query active PROPOSED/CONFIRMED interviews overlapping [startsAt, endsAt] for the student and interviewers (BR-REC-INT-002).",
            "4. Return conflict report (hasConflict and overlapping slots) or ERR_INT_SCHEDULE_CONFLICT when requested.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Kiểm tra trùng lịch hoàn tất.",
            "message_en": "Conflict check completed.",
            "data_example": {"hasConflict": False, "studentConflicts": [], "interviewerConflicts": []},
            "data_fields": [
                {"name": "hasConflict", "type": "boolean", "desc": "true nếu có trùng lịch."},
                {"name": "studentConflicts", "type": "array<object>", "desc": "Các khung giờ trùng phía sinh viên."},
                {"name": "interviewerConflicts", "type": "array<object>", "desc": "Các khung giờ trùng phía người phỏng vấn."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu kiểm tra không hợp lệ.", "Invalid conflict check input."),
            _e("ERR_INT_SCHEDULE_CONFLICT", "Phát hiện trùng lịch phỏng vấn.", "Schedule conflict detected."),
        ],
        "db": [
            "SELECT Interview, Interview_OrganizationMember, Application WHERE Interview_Status IN ('PROPOSED', 'CONFIRMED')",
        ],
        "ai_call": None,
    },

    "FN-INT-03": {
        "created_by": DUONG,
        "description_vi": "Sinh viên xác nhận tham gia ca phỏng vấn đang PROPOSED. Hệ thống chuyển Interview sang CONFIRMED và đồng bộ Application sang INTERVIEW_SCHEDULED.",
        "description_en": "Student confirms a PROPOSED interview slot, transitioning Interview to CONFIRMED and Application to INTERVIEW_SCHEDULED.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò STUDENT là chủ sở hữu đơn (BR-AUTH-003).",
            "PRE-2. Ca phỏng vấn ở trạng thái PROPOSED.",
        ],
        "postconditions": [
            "POST-1. Interview_Status = CONFIRMED; Application_Status chuyển SHORTLISTED -> INTERVIEW_SCHEDULED và ghi ApplicationStatusHistory (chốt C-07).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "interviewId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Interview.Interview_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra vai trò STUDENT và quyền sở hữu đơn (BR-AUTH-003); khác sinh viên trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Đọc Interview JOIN Application; không có trả ERR_NOT_FOUND.",
            "3. Kiểm tra Interview_Status = PROPOSED và Application_Status = SHORTLISTED; sai trả ERR_STATE_INVALID_TRANSITION.",
            "4. Kiểm tra lại xung đột lịch với các ca CONFIRMED khác của sinh viên (BR-STU-INT-002, BR-REC-INT-002); trùng trả ERR_INT_SCHEDULE_CONFLICT.",
            "5. Trong transaction: UPDATE Interview SET Interview_Status = 'CONFIRMED', UPDATE Application SET Application_Status = 'INTERVIEW_SCHEDULED', INSERT ApplicationStatusHistory (BR-STU-APP-004).",
            "6. Commit, tạo Notification cho Recruiter và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm STUDENT ownership (BR-AUTH-003); otherwise ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Load Interview and Application; return ERR_NOT_FOUND if absent.",
            "3. Require Interview_Status = PROPOSED and Application_Status = SHORTLISTED; else ERR_STATE_INVALID_TRANSITION.",
            "4. Re-verify no conflict against other CONFIRMED slots for the student (BR-STU-INT-002, BR-REC-INT-002).",
            "5. Within transaction: set Interview = CONFIRMED, Application = INTERVIEW_SCHEDULED, and insert ApplicationStatusHistory (BR-STU-APP-004).",
            "6. Commit, notify Recruiter, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Xác nhận ca phỏng vấn thành công.",
            "message_en": "Interview slot confirmed successfully.",
            "data_example": {"interviewId": 801, "interviewStatus": "CONFIRMED", "applicationStatus": "INTERVIEW_SCHEDULED"},
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "interviewStatus", "type": "string", "desc": "CONFIRMED."},
                {"name": "applicationStatus", "type": "string", "desc": "INTERVIEW_SCHEDULED."},
            ],
        },
        "errors": [
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Ca phỏng vấn không thuộc sinh viên này.", "Interview does not belong to caller."),
            _e("ERR_STATE_INVALID_TRANSITION", "Ca phỏng vấn không ở trạng thái PROPOSED.", "Interview is not PROPOSED."),
            _e("ERR_INT_SCHEDULE_CONFLICT", "Ca này bị trùng với một lịch CONFIRMED khác.", "Conflicts with another confirmed slot."),
            _e("ERR_NOT_FOUND", "Không tìm thấy ca phỏng vấn.", "Interview not found."),
        ],
        "db": [
            "SELECT Interview, Application WHERE Interview_ID = @interviewId",
            "UPDATE Interview SET Interview_Status = 'CONFIRMED', Updated_At = SYSDATETIME()",
            "UPDATE Application SET Application_Status = 'INTERVIEW_SCHEDULED'; INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-INT-04": {
        "created_by": DUONG,
        "description_vi": "Sinh viên gửi yêu cầu đổi ca phỏng vấn kèm lý do. Áp dụng ngưỡng thời gian tối thiểu trước giờ phỏng vấn và giới hạn số lần đổi ca tối đa mỗi đơn.",
        "description_en": "Student submits an interview reschedule request with a reason, subject to minimum lead time and maximum reschedule limit.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò STUDENT sở hữu đơn (BR-AUTH-003).",
            "PRE-2. Ca phỏng vấn đang PROPOSED hoặc CONFIRMED.",
        ],
        "postconditions": [
            "POST-1. Interview chuyển sang RESCHEDULE_REQUESTED và lưu Reschedule_Reason; thông báo Recruiter đề xuất ca mới.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "interviewId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Interview.Interview_ID."},
            ],
            "body": [
                {"name": "reason", "type": "string", "required": True, "rule": "5..500 ký tự", "desc": "Lý do xin đổi ca (có thể kèm khung giờ mong muốn)."},
            ],
            "example": {"reason": "Em có lịch thi môn SWD392 từ 8:30 đến 10:00, xin đổi sang chiều cùng ngày."},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu sinh viên (BR-AUTH-003); sai trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Đọc Interview; không có trả ERR_NOT_FOUND; kiểm tra Interview_Status IN ('PROPOSED', 'CONFIRMED'), sai trả ERR_STATE_INVALID_TRANSITION.",
            "3. Đọc SystemConfig RESCHEDULE_MIN_HOURS_BEFORE (mặc định 12h) và MAX_RESCHEDULE_PER_APPLICATION (mặc định 2) (BR-STU-INT-001).",
            "4. Kiểm tra (Starts_At - SYSDATETIME()) >= RESCHEDULE_MIN_HOURS_BEFORE và số lần đã đổi ca của Application_ID < MAX_RESCHEDULE_PER_APPLICATION; vi phạm trả ERR_INT_RESCHEDULE_POLICY_VIOLATION.",
            "5. UPDATE Interview SET Interview_Status = 'RESCHEDULE_REQUESTED', Reschedule_Reason = @reason, Updated_At = SYSDATETIME().",
            "6. Tạo Notification gửi Recruiter (BR-REC-INT-003) và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm STUDENT ownership (BR-AUTH-003).",
            "2. Load Interview; validate Interview_Status IN ('PROPOSED', 'CONFIRMED').",
            "3. Read RESCHEDULE_MIN_HOURS_BEFORE and MAX_RESCHEDULE_PER_APPLICATION (BR-STU-INT-001).",
            "4. Enforce lead time and max reschedule count; return ERR_INT_RESCHEDULE_POLICY_VIOLATION on violation.",
            "5. Update Interview_Status to RESCHEDULE_REQUESTED and save Reschedule_Reason.",
            "6. Notify Recruiter (BR-REC-INT-003) and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Gửi yêu cầu đổi ca phỏng vấn thành công.",
            "message_en": "Reschedule request submitted successfully.",
            "data_example": {"interviewId": 801, "interviewStatus": "RESCHEDULE_REQUESTED"},
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "interviewStatus", "type": "string", "desc": "RESCHEDULE_REQUESTED."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Lý do đổi ca thiếu hoặc quá ngắn.", "Invalid reschedule reason."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Ca phỏng vấn không thuộc sinh viên.", "Cross-tenant access denied."),
            _e("ERR_STATE_INVALID_TRANSITION", "Trạng thái ca phỏng vấn không cho phép đổi ca.", "Invalid status for rescheduling."),
            _e("ERR_INT_RESCHEDULE_POLICY_VIOLATION", "Quá cận giờ hoặc vượt quá số lần đổi ca cho phép.", "Lead time too short or max reschedules exceeded."),
        ],
        "db": [
            "SELECT Interview, Application WHERE Interview_ID = @interviewId",
            "SELECT COUNT(*) FROM Interview WHERE Application_ID = @appId AND Interview_Status = 'RESCHEDULE_REQUESTED'",
            "SELECT SystemConfig WHERE Config_Code IN ('RESCHEDULE_MIN_HOURS_BEFORE', 'MAX_RESCHEDULE_PER_APPLICATION')",
            "UPDATE Interview SET Interview_Status = 'RESCHEDULE_REQUESTED', Reschedule_Reason, Updated_At",
        ],
        "ai_call": None,
    },

    "FN-INT-05": {
        "created_by": DUONG,
        "description_vi": "Recruiter hủy một ca phỏng vấn đang PROPOSED, CONFIRMED hoặc RESCHEDULE_REQUESTED. Nếu đơn đang ở INTERVIEW_SCHEDULED thì trả về SHORTLISTED để có thể đặt lại ca.",
        "description_en": "Cancel an interview slot by the Recruiter. Reverts INTERVIEW_SCHEDULED application back to SHORTLISTED if no other active slot exists.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Interview_Status = CANCELLED; nếu đơn đang INTERVIEW_SCHEDULED thì chuyển về SHORTLISTED và ghi ApplicationStatusHistory.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "interviewId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Interview.Interview_ID."},
            ],
            "body": [
                {"name": "reason", "type": "string", "required": False, "rule": "Tối đa 500 ký tự", "desc": "Lý do hủy ca."},
            ],
            "example": {"reason": "Người phỏng vấn bận đột xuất, sẽ đề xuất khung giờ mới."},
        },
        "steps_vi": [
            "1. Xác thực JWT và kiểm tra quyền đơn vị sở hữu đơn.",
            "2. Đọc Interview; không có trả ERR_NOT_FOUND; nếu Interview_Status đã là COMPLETED hoặc CANCELLED trả ERR_STATE_INVALID_TRANSITION.",
            "3. Mở transaction: UPDATE Interview SET Interview_Status = 'CANCELLED', Result_Note = @reason, Updated_At = SYSDATETIME() (BR-REC-INT-003).",
            "4. Nếu Application_Status = INTERVIEW_SCHEDULED, chuyển về SHORTLISTED và ghi ApplicationStatusHistory (BR-STU-APP-004).",
            "5. Commit, thông báo sinh viên và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm organization ownership.",
            "2. Load Interview; reject COMPLETED or CANCELLED slots with ERR_STATE_INVALID_TRANSITION.",
            "3. Within transaction: update Interview_Status to CANCELLED (BR-REC-INT-003).",
            "4. Revert Application_Status from INTERVIEW_SCHEDULED to SHORTLISTED and log ApplicationStatusHistory (BR-STU-APP-004).",
            "5. Commit, notify student, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Hủy ca phỏng vấn thành công.",
            "message_en": "Interview slot cancelled successfully.",
            "data_example": {"interviewId": 801, "interviewStatus": "CANCELLED", "applicationStatus": "SHORTLISTED"},
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "interviewStatus", "type": "string", "desc": "CANCELLED."},
                {"name": "applicationStatus", "type": "string", "desc": "Trạng thái đơn sau hủy ca."},
            ],
        },
        "errors": [
            _e("ERR_STATE_INVALID_TRANSITION", "Ca phỏng vấn đã hoàn tất hoặc đã hủy trước đó.", "Interview already completed or cancelled."),
            _e("ERR_NOT_FOUND", "Không tìm thấy ca phỏng vấn.", "Interview not found."),
            _e("ERR_FORBIDDEN", "Không có quyền hủy ca phỏng vấn của đơn vị khác.", "Forbidden."),
        ],
        "db": [
            "SELECT Interview, Application, JobPosting WHERE Interview_ID = @interviewId",
            "UPDATE Interview SET Interview_Status = 'CANCELLED', Result_Note, Updated_At",
            "UPDATE Application SET Application_Status = 'SHORTLISTED'; INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-INT-06": {
        "created_by": DUONG,
        "description_vi": "Recruiter ghi nhận kết quả phỏng vấn (PASSED hoặc FAILED), điểm số và nhận xét cho ca CONFIRMED; đồng bộ trạng thái Application sang INTERVIEWED_PASSED hoặc INTERVIEWED_FAILED.",
        "description_en": "Record the interview outcome (PASSED or FAILED), score, and notes for a CONFIRMED interview and update Application status accordingly.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị (BR-AUTH-004).",
            "PRE-2. Interview_Status = CONFIRMED.",
        ],
        "postconditions": [
            "POST-1. Interview_Status = COMPLETED, Interview_Result = PASSED/FAILED; Application chuyển INTERVIEWED_PASSED hoặc INTERVIEWED_FAILED kèm ApplicationStatusHistory (BR-REC-INT-004).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "interviewId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Interview.Interview_ID."},
            ],
            "body": [
                {"name": "result", "type": "string", "required": True, "rule": "PASSED | FAILED", "desc": "Kết quả phỏng vấn."},
                {"name": "scoreValue", "type": "number", "required": False, "rule": "0..10", "desc": "Điểm đánh giá tổng hợp."},
                {"name": "resultNote", "type": "string", "required": True, "rule": "5..2000 ký tự", "desc": "Nhận xét chi tiết."},
            ],
            "example": {"result": "PASSED", "scoreValue": 8.5, "resultNote": "Nắm chắc ASP.NET Core và SQL, giao tiếp rõ ràng."},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu đơn vị (BR-AUTH-004); khác đơn vị trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Kiểm tra result thuộc PASSED/FAILED và scoreValue hợp lệ; sai trả ERR_VALIDATION.",
            "3. Đọc Interview JOIN Application; yêu cầu Interview_Status = CONFIRMED, sai trả ERR_STATE_INVALID_TRANSITION.",
            "4. Mở transaction: UPDATE Interview SET Interview_Status = 'COMPLETED', Interview_Result = @result, Score_Value = @score, Result_Note = @note.",
            "5. Chuyển Application_Status sang INTERVIEWED_PASSED (nếu PASSED) hoặc INTERVIEWED_FAILED (nếu FAILED), INSERT ApplicationStatusHistory (BR-REC-INT-004, BR-STU-APP-004).",
            "6. Nếu FAILED và đạt ngưỡng bị từ chối liên tiếp, kiểm tra đánh dấu theo dõi AWAITING_ASSIGNMENT (BR-STU-OFR-003). Commit và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm organization ownership (BR-AUTH-004).",
            "2. Validate result (PASSED/FAILED) and optional scoreValue.",
            "3. Load Interview and Application; require Interview_Status = CONFIRMED, else ERR_STATE_INVALID_TRANSITION.",
            "4. Within transaction: update Interview to COMPLETED with result, score, and note.",
            "5. Update Application_Status to INTERVIEWED_PASSED or INTERVIEWED_FAILED and insert ApplicationStatusHistory (BR-REC-INT-004, BR-STU-APP-004).",
            "6. Commit and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Ghi nhận kết quả phỏng vấn thành công.",
            "message_en": "Interview result recorded successfully.",
            "data_example": {"interviewId": 801, "interviewStatus": "COMPLETED", "interviewResult": "PASSED", "applicationStatus": "INTERVIEWED_PASSED"},
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "interviewStatus", "type": "string", "desc": "COMPLETED."},
                {"name": "interviewResult", "type": "string", "desc": "PASSED | FAILED."},
                {"name": "applicationStatus", "type": "string", "desc": "INTERVIEWED_PASSED | INTERVIEWED_FAILED."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Kết quả hoặc điểm phỏng vấn không hợp lệ.", "Invalid interview result or score."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Ca phỏng vấn thuộc đơn vị khác.", "Cross-tenant access denied."),
            _e("ERR_STATE_INVALID_TRANSITION", "Chỉ ghi kết quả cho ca đang CONFIRMED.", "Only CONFIRMED interviews can record results."),
            _e("ERR_NOT_FOUND", "Không tìm thấy ca phỏng vấn.", "Interview not found."),
        ],
        "db": [
            "SELECT Interview, Application, JobPosting WHERE Interview_ID = @interviewId",
            "UPDATE Interview SET Interview_Status = 'COMPLETED', Interview_Result, Score_Value, Result_Note, Updated_At",
            "UPDATE Application SET Application_Status; INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-INT-07": {
        "created_by": DUONG,
        "description_vi": "Lấy danh sách lịch phỏng vấn theo vai trò người gọi: sinh viên chỉ xem lịch của mình, Recruiter chỉ xem lịch của đơn vị mình.",
        "description_en": "List interviews scoped by caller role: students see their own interviews; recruiters see interviews for their organization.",
        "preconditions": [
            "PRE-1. JWT hợp lệ với vai trò STUDENT hoặc RECRUITER (BR-AUTH-003, BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Trả danh sách lịch phỏng vấn kèm hội đồng phỏng vấn và trạng thái ca.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "PROPOSED | CONFIRMED | RESCHEDULE_REQUESTED | COMPLETED | CANCELLED", "desc": "Lọc trạng thái ca."},
                {"name": "from", "in": "query", "type": "string (ISO 8601)", "required": False, "rule": "Hợp lệ", "desc": "Từ ngày."},
                {"name": "to", "in": "query", "type": "string (ISO 8601)", "required": False, "rule": "Hợp lệ", "desc": "Đến ngày."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, xác định vai trò STUDENT hoặc RECRUITER.",
            "2. Nếu STUDENT: lọc theo TermEnrollment.Student_Profile_ID = @studentProfileId (BR-AUTH-003). Nếu RECRUITER: lọc theo JobPosting.Organization_ID = @orgId (BR-AUTH-004).",
            "3. Áp dụng bộ lọc status, from, to; JOIN Interview_OrganizationMember để lấy tên người phỏng vấn.",
            "4. Sắp xếp theo Starts_At tăng dần và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and determine caller role.",
            "2. Scope query to caller's Student_Profile_ID (STUDENT) or Organization_ID (RECRUITER) per BR-AUTH-003/004.",
            "3. Filter by status, from, and to; join Interview_OrganizationMember for interviewer details.",
            "4. Sort by Starts_At ascending and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy lịch phỏng vấn thành công.",
            "message_en": "Interviews retrieved successfully.",
            "data_example": [
                {
                    "interviewId": 801, "applicationId": 5012, "postingTitle": ".NET Backend Intern",
                    "startsAt": "2026-12-08T09:00:00Z", "endsAt": "2026-12-08T09:45:00Z",
                    "interviewFormat": "ONLINE", "interviewStatus": "CONFIRMED",
                }
            ],
            "data_fields": [
                {"name": "interviewId", "type": "integer", "desc": "Mã ca phỏng vấn."},
                {"name": "applicationId", "type": "integer", "desc": "Mã đơn."},
                {"name": "postingTitle", "type": "string", "desc": "Vị trí tuyển."},
                {"name": "startsAt", "type": "string (ISO 8601)", "desc": "Giờ bắt đầu."},
                {"name": "endsAt", "type": "string (ISO 8601)", "desc": "Giờ kết thúc."},
                {"name": "interviewFormat", "type": "string", "desc": "ONLINE | ONSITE."},
                {"name": "interviewStatus", "type": "string", "desc": "Trạng thái ca."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Bộ lọc thời gian hoặc trạng thái không hợp lệ.", "Invalid filter parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
        ],
        "db": [
            "SELECT Interview, Application, JobPosting, Interview_OrganizationMember",
        ],
        "ai_call": None,
    },
}
