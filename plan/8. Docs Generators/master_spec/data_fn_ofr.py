# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module OFR (FN-OFR-01..07). Schema: master_spec/FN_SCHEMA.md."""

TAM = "Nguyễn Văn Minh Tâm"
DUONG = "Quách Thế Dương"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


FN_DETAILS = {
    "FN-OFR-01": {
        "created_by": TAM,
        "description_vi": "Recruiter gửi lời mời thực tập (Offer) cho ứng viên đã ở trạng thái INTERVIEWED_PASSED. Giao dịch khóa dòng JobPosting bằng UPDLOCK để kiểm tra chỉ tiêu còn lại và hạn phản hồi tối thiểu trước khi giữ chỗ.",
        "description_en": "Send an internship Offer to an INTERVIEWED_PASSED application. Locks the JobPosting row with UPDLOCK to verify remaining quota and enforces minimum offer TTL before reserving a slot.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Đơn ở trạng thái INTERVIEWED_PASSED và chưa có Offer đang OFFERED (BR-REC-OFR-001, BR-REC-OFR-003).",
        ],
        "postconditions": [
            "POST-1. Tạo Offer (Offer_Status = OFFERED) giữ 1 chỉ tiêu; Application chuyển sang OFFERED và ghi ApplicationStatusHistory.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "applicationId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Application.Application_ID."},
            ],
            "body": [
                {"name": "expiresInHours", "type": "integer", "required": False, "rule": ">= OFFER_MIN_TTL_HOURS, mặc định OFFER_DEFAULT_TTL_HOURS", "desc": "Thời hạn hiệu lực lời mời (giờ)."},
                {"name": "offerConditionText", "type": "string", "required": True, "rule": "10..2000 ký tự", "desc": "Điều kiện thực tập, trợ cấp, ngày bắt đầu dự kiến."},
            ],
            "example": {"expiresInHours": 72, "offerConditionText": "Thực tập 14 tuần (560h), trợ cấp 3.000.000 VNĐ/tháng, bắt đầu 05/01/2027."},
        },
        "steps_vi": [
            "1. Xác thực JWT và quyền đơn vị sở hữu đơn (BR-AUTH-004); khác đơn vị trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Đọc TermSetting OFFER_MIN_TTL_HOURS (mặc định 24) và OFFER_DEFAULT_TTL_HOURS (mặc định 72). Nếu expiresInHours < OFFER_MIN_TTL_HOURS trả ERR_OFR_TTL_TOO_SHORT (BR-REC-OFR-002).",
            "3. Mở transaction, khóa JobPosting bằng UPDLOCK. Kiểm tra Application_Status = INTERVIEWED_PASSED; sai trả ERR_STATE_INVALID_TRANSITION (BR-REC-OFR-001).",
            "4. Kiểm tra chưa có Offer nào cho Application_ID ở trạng thái OFFERED/ACCEPTED (BR-REC-OFR-003); nếu có trả ERR_OFR_ALREADY_EXISTS.",
            "5. Tính remainingQuota = Quota_Count - COUNT(Offer IN ('OFFERED', 'ACCEPTED')); nếu <= 0 trả ERR_POS_EXPIRED_OR_NO_QUOTA (BR-REC-OFR-001).",
            "6. INSERT Offer (Offer_Status = OFFERED, Sent_At = SYSDATETIME(), Expires_At = DATEADD(hour, @hours, SYSDATETIME())), UPDATE Application SET Application_Status = 'OFFERED', INSERT ApplicationStatusHistory (BR-STU-APP-004).",
            "7. Commit, tạo Notification gửi sinh viên và trả 201.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm organization ownership (BR-AUTH-004).",
            "2. Read OFFER_MIN_TTL_HOURS and OFFER_DEFAULT_TTL_HOURS; reject shorter TTL with ERR_OFR_TTL_TOO_SHORT (BR-REC-OFR-002).",
            "3. Open transaction with UPDLOCK on JobPosting; require Application_Status = INTERVIEWED_PASSED (else ERR_STATE_INVALID_TRANSITION, BR-REC-OFR-001).",
            "4. Check no existing active Offer for this application (else ERR_OFR_ALREADY_EXISTS, BR-REC-OFR-003).",
            "5. Compute remainingQuota; if <= 0 return ERR_POS_EXPIRED_OR_NO_QUOTA.",
            "6. Insert Offer (OFFERED), update Application to OFFERED, and log ApplicationStatusHistory.",
            "7. Commit, notify student, and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Gửi lời mời thực tập thành công.",
            "message_en": "Offer sent successfully.",
            "data_example": {"offerId": 901, "applicationId": 5012, "offerStatus": "OFFERED", "expiresAt": "2026-12-05T14:00:00Z"},
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer vừa tạo."},
                {"name": "applicationId", "type": "integer", "desc": "Mã đơn."},
                {"name": "offerStatus", "type": "string", "desc": "OFFERED."},
                {"name": "expiresAt", "type": "string (ISO 8601)", "desc": "Hạn phản hồi."},
            ],
        },
        "errors": [
            _e("ERR_OFR_TTL_TOO_SHORT", "Thời hạn phản hồi nhỏ hơn OFFER_MIN_TTL_HOURS.", "Offer TTL is below minimum."),
            _e("ERR_STATE_INVALID_TRANSITION", "Đơn chưa ở trạng thái INTERVIEWED_PASSED.", "Application is not INTERVIEWED_PASSED."),
            _e("ERR_OFR_ALREADY_EXISTS", "Đơn đã có lời mời đang hiệu lực.", "Active offer already exists."),
            _e("ERR_POS_EXPIRED_OR_NO_QUOTA", "Tin tuyển dụng đã hết chỉ tiêu.", "Posting has no remaining quota."),
        ],
        "db": [
            "SELECT JobPosting WITH (UPDLOCK), Application, TermSetting WHERE Application_ID = @appId",
            "SELECT Offer WHERE Application_ID = @appId AND Offer_Status IN ('OFFERED', 'ACCEPTED')",
            "INSERT Offer, UPDATE Application, INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-OFR-02": {
        "created_by": TAM,
        "description_vi": "Recruiter thu hồi lời mời (Offer) đang ở trạng thái OFFERED trước khi sinh viên phản hồi, giải phóng 1 chỉ tiêu giữ chỗ cho tin tuyển dụng.",
        "description_en": "Withdraw an active OFFERED offer before student response, releasing the held quota slot.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Offer ở trạng thái OFFERED.",
        ],
        "postconditions": [
            "POST-1. Offer_Status = WITHDRAWN; Application chuyển về INTERVIEWED_PASSED (hoặc WITHDRAWN theo lý do) và hoàn lại 1 chỉ tiêu.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "offerId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Offer.Offer_ID."},
            ],
            "body": [
                {"name": "reason", "type": "string", "required": False, "rule": "Tối đa 500 ký tự", "desc": "Lý do thu hồi lời mời."},
            ],
            "example": {"reason": "Điều chỉnh lại kế hoạch tiếp nhận vị trí."},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu đơn vị (BR-AUTH-004); sai trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Đọc Offer JOIN Application JOIN JobPosting; không có trả ERR_NOT_FOUND.",
            "3. Yêu cầu Offer_Status = OFFERED; nếu đã ACCEPTED/DECLINED/EXPIRED/WITHDRAWN trả ERR_STATE_INVALID_TRANSITION (BR-REC-OFR-004).",
            "4. Mở transaction: UPDATE Offer SET Offer_Status = 'WITHDRAWN', Responded_At = SYSDATETIME(), Updated_At = SYSDATETIME().",
            "5. Chuyển Application_Status về INTERVIEWED_PASSED và INSERT ApplicationStatusHistory (BR-STU-APP-004).",
            "6. Commit, tạo Notification cho sinh viên và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm organization ownership (BR-AUTH-004).",
            "2. Load Offer, Application, and JobPosting; return ERR_NOT_FOUND if absent.",
            "3. Require Offer_Status = OFFERED; otherwise return ERR_STATE_INVALID_TRANSITION (BR-REC-OFR-004).",
            "4. Within transaction: update Offer_Status to WITHDRAWN.",
            "5. Revert Application_Status to INTERVIEWED_PASSED and insert ApplicationStatusHistory (BR-STU-APP-004).",
            "6. Commit, notify student, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Thu hồi lời mời thành công.",
            "message_en": "Offer withdrawn successfully.",
            "data_example": {"offerId": 901, "offerStatus": "WITHDRAWN", "applicationStatus": "INTERVIEWED_PASSED"},
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
                {"name": "offerStatus", "type": "string", "desc": "WITHDRAWN."},
                {"name": "applicationStatus", "type": "string", "desc": "Trạng thái đơn sau thu hồi."},
            ],
        },
        "errors": [
            _e("ERR_STATE_INVALID_TRANSITION", "Chỉ thu hồi được Offer đang ở trạng thái OFFERED.", "Only OFFERED offers can be withdrawn."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Offer thuộc đơn vị khác.", "Offer belongs to another organization."),
            _e("ERR_NOT_FOUND", "Không tìm thấy lời mời.", "Offer not found."),
        ],
        "db": [
            "SELECT Offer, Application, JobPosting WHERE Offer_ID = @offerId",
            "UPDATE Offer SET Offer_Status = 'WITHDRAWN', Responded_At = SYSDATETIME(), Updated_At = SYSDATETIME()",
            "UPDATE Application SET Application_Status = 'INTERVIEWED_PASSED'; INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-OFR-03": {
        "created_by": TAM,
        "description_vi": "Sinh viên xem danh sách các lời mời (Offer) đã nhận trong kỳ OJT hiện tại kèm đếm ngược thời gian hết hạn.",
        "description_en": "List all offers received by the authenticated student with expiration countdowns.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò STUDENT (BR-AUTH-003).",
        ],
        "postconditions": [
            "POST-1. Trả danh sách Offer của đúng sinh viên đó.",
        ],
        "request": None,
        "steps_vi": [
            "1. Xác thực JWT, lấy Student_Profile_ID từ token (BR-AUTH-003).",
            "2. Truy vấn Offer JOIN Application JOIN TermEnrollment JOIN JobPosting JOIN Organization WHERE Student_Profile_ID = @studentProfileId (BR-STU-OFR-001).",
            "3. Tính remainingSeconds = MAX(0, DATEDIFF(second, SYSDATETIME(), Expires_At)) cho mỗi Offer đang OFFERED.",
            "4. Sắp xếp Sent_At giảm dần và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and resolve Student_Profile_ID (BR-AUTH-003).",
            "2. Query Offer joined with Application, TermEnrollment, JobPosting, and Organization for the student (BR-STU-OFR-001).",
            "3. Compute remainingSeconds for OFFERED entries.",
            "4. Sort by Sent_At DESC and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách lời mời thành công.",
            "message_en": "Offers retrieved successfully.",
            "data_example": [
                {
                    "offerId": 901, "applicationId": 5012, "postingTitle": ".NET Backend Intern",
                    "organizationName": "FPT Software HCM", "offerStatus": "OFFERED",
                    "expiresAt": "2026-12-05T14:00:00Z", "remainingSeconds": 259200,
                }
            ],
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
                {"name": "applicationId", "type": "integer", "desc": "Mã đơn."},
                {"name": "postingTitle", "type": "string", "desc": "Vị trí."},
                {"name": "organizationName", "type": "string", "desc": "Tên đơn vị."},
                {"name": "offerStatus", "type": "string", "desc": "OFFERED | ACCEPTED | DECLINED | EXPIRED | WITHDRAWN."},
                {"name": "expiresAt", "type": "string (ISO 8601)", "desc": "Hạn phản hồi."},
                {"name": "remainingSeconds", "type": "integer", "desc": "Số giây còn lại."},
            ],
        },
        "errors": [
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Không được phép truy cập Offer của sinh viên khác.", "Forbidden."),
        ],
        "db": [
            "SELECT Offer, Application, TermEnrollment, JobPosting, Organization WHERE Student_Profile_ID = @studentProfileId",
        ],
        "ai_call": None,
    },

    "FN-OFR-04": {
        "created_by": TAM,
        "description_vi": "Xem chi tiết một lời mời (Offer) kèm điều kiện thực tập, trạng thái và bộ đếm thời gian hiệu lực.",
        "description_en": "Get details of a single Offer including conditions, status, and remaining TTL.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, người gọi là sinh viên nhận Offer hoặc Recruiter của đơn vị gửi Offer (BR-AUTH-003, BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "offerId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Offer.Offer_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra offerId > 0.",
            "2. Đọc Offer JOIN Application JOIN TermEnrollment JOIN JobPosting JOIN Organization; không thấy trả ERR_NOT_FOUND.",
            "3. Kiểm tra quyền sở hữu theo Student_Profile_ID hoặc Organization_ID; sai trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003, BR-AUTH-004).",
            "4. Trả 200 kèm Offer_Condition_Text, Sent_At, Expires_At, remainingSeconds (BR-STU-OFR-001).",
        ],
        "steps_en": [
            "1. Authenticate JWT and validate offerId > 0.",
            "2. Load Offer joined with Application, TermEnrollment, JobPosting, and Organization; return ERR_NOT_FOUND if absent.",
            "3. Enforce ownership for STUDENT or RECRUITER (BR-AUTH-003, BR-AUTH-004).",
            "4. Return 200 with condition text and TTL countdown (BR-STU-OFR-001).",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy chi tiết lời mời thành công.",
            "message_en": "Offer detail retrieved successfully.",
            "data_example": {
                "offerId": 901, "applicationId": 5012, "offerStatus": "OFFERED",
                "offerConditionText": "Thực tập 14 tuần (560h), trợ cấp 3.000.000 VNĐ/tháng.",
                "sentAt": "2026-12-02T14:00:00Z", "expiresAt": "2026-12-05T14:00:00Z", "remainingSeconds": 259200,
            },
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
                {"name": "applicationId", "type": "integer", "desc": "Mã đơn."},
                {"name": "offerStatus", "type": "string", "desc": "Trạng thái Offer."},
                {"name": "offerConditionText", "type": "string", "desc": "Điều kiện thực tập."},
                {"name": "sentAt", "type": "string (ISO 8601)", "desc": "Thời điểm gửi."},
                {"name": "expiresAt", "type": "string (ISO 8601)", "desc": "Hạn phản hồi."},
                {"name": "remainingSeconds", "type": "integer", "desc": "Số giây còn lại."},
            ],
        },
        "errors": [
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Không có quyền xem Offer này.", "Cross-tenant access denied."),
            _e("ERR_NOT_FOUND", "Không tìm thấy Offer.", "Offer not found."),
        ],
        "db": [
            "SELECT Offer, Application, TermEnrollment, JobPosting, Organization WHERE Offer_ID = @offerId",
        ],
        "ai_call": None,
    },

    "FN-OFR-05": {
        "created_by": TAM,
        "description_vi": "Sinh viên chấp nhận một lời mời (Offer) trong hạn hiệu lực để chốt vị trí OJT duy nhất của học kỳ. Một transaction duy nhất sẽ chốt TermEnrollment sang PLACED, VOID tất cả đơn đang hoạt động khác và WITHDRAWN các Offer còn lại.",
        "description_en": "Student accepts an active Offer before expiration to lock a single OJT placement. Atomically marks TermEnrollment as PLACED, voids all other active applications, and withdraws remaining offers.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò STUDENT sở hữu Offer (BR-AUTH-003).",
            "PRE-2. TermEnrollment chưa ở trạng thái PLACED (BR-STU-OFR-002).",
            "PRE-3. Offer ở trạng thái OFFERED và Expires_At >= SYSDATETIME() (BR-STU-OFR-001).",
        ],
        "postconditions": [
            "POST-1. Offer_Status = ACCEPTED; Application_Status = ACCEPTED.",
            "POST-2. TermEnrollment.Enrollment_Status = PLACED, Placed_Application_ID = Application_ID, Placed_At = SYSDATETIME().",
            "POST-3. Các đơn hoạt động khác cùng Term_Enrollment_ID chuyển VOIDED; các Offer OFFERED khác chuyển WITHDRAWN.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "offerId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Offer.Offer_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu sinh viên (BR-AUTH-003); sai trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Mở transaction với UPDLOCK trên TermEnrollment và JobPosting.",
            "3. Nếu TermEnrollment.Enrollment_Status = PLACED trả ERR_APP_ALREADY_PLACED (BR-STU-OFR-002).",
            "4. Kiểm tra Offer_Status: nếu đã EXPIRED/WITHDRAWN/DECLINED trả ERR_STATE_INVALID_TRANSITION hoặc nếu OFFERED nhưng Expires_At < SYSDATETIME() trả ERR_OFR_EXPIRED_OR_INACTIVE (BR-STU-OFR-001, BR-REC-OFR-004).",
            "5. UPDATE Offer SET Offer_Status = 'ACCEPTED', Responded_At = SYSDATETIME(); UPDATE Application SET Application_Status = 'ACCEPTED'; INSERT ApplicationStatusHistory (BR-STU-APP-004).",
            "6. UPDATE TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @appId, Placed_At = SYSDATETIME().",
            "7. UPDATE tất cả Application khác của Term_Enrollment_ID đang hoạt động sang VOIDED (kèm ApplicationStatusHistory) và UPDATE các Offer OFFERED khác sang WITHDRAWN (BR-STU-OFR-002).",
            "8. Commit, tạo Notification cho Recruiter và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm STUDENT ownership (BR-AUTH-003).",
            "2. Open transaction locking TermEnrollment and JobPosting.",
            "3. Return ERR_APP_ALREADY_PLACED if TermEnrollment is already PLACED (BR-STU-OFR-002).",
            "4. Check Offer_Status and Expires_At; return ERR_OFR_EXPIRED_OR_INACTIVE if expired or ERR_STATE_INVALID_TRANSITION otherwise.",
            "5. Set Offer to ACCEPTED, Application to ACCEPTED, and log ApplicationStatusHistory (BR-STU-APP-004).",
            "6. Set TermEnrollment to PLACED with Placed_Application_ID and Placed_At.",
            "7. Void all other active applications and withdraw all other OFFERED offers for the same Term_Enrollment_ID (BR-STU-OFR-002).",
            "8. Commit, notify Recruiter, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Chấp nhận lời mời và chốt vị trí OJT thành công.",
            "message_en": "Offer accepted and OJT placement locked.",
            "data_example": {"offerId": 901, "offerStatus": "ACCEPTED", "applicationStatus": "ACCEPTED", "enrollmentStatus": "PLACED"},
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
                {"name": "offerStatus", "type": "string", "desc": "ACCEPTED."},
                {"name": "applicationStatus", "type": "string", "desc": "ACCEPTED."},
                {"name": "enrollmentStatus", "type": "string", "desc": "PLACED."},
            ],
        },
        "errors": [
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Offer không thuộc sinh viên này.", "Cross-tenant access denied."),
            _e("ERR_APP_ALREADY_PLACED", "Sinh viên đã chốt vị trí OJT trong kỳ.", "Student already placed this term."),
            _e("ERR_OFR_EXPIRED_OR_INACTIVE", "Lời mời đã quá hạn phản hồi.", "Offer has expired."),
            _e("ERR_STATE_INVALID_TRANSITION", "Trạng thái Offer không hợp lệ để chấp nhận.", "Invalid offer status."),
        ],
        "db": [
            "SELECT Offer, Application, TermEnrollment WITH (UPDLOCK), JobPosting WITH (UPDLOCK) WHERE Offer_ID = @offerId",
            "UPDATE Offer, UPDATE Application, INSERT ApplicationStatusHistory, UPDATE TermEnrollment",
            "UPDATE Application SET Application_Status = 'VOIDED'; UPDATE Offer SET Offer_Status = 'WITHDRAWN'",
        ],
        "ai_call": None,
    },

    "FN-OFR-06": {
        "created_by": TAM,
        "description_vi": "Sinh viên từ chối một lời mời (Offer) đang ở trạng thái OFFERED; giải phóng 1 chỉ tiêu cho tin tuyển dụng và kiểm tra điều kiện chuyển AWAITING_ASSIGNMENT nếu bị từ chối/không thành nhiều lần.",
        "description_en": "Student declines an active OFFERED offer, releasing the held quota slot.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò STUDENT sở hữu Offer (BR-AUTH-003).",
            "PRE-2. Offer ở trạng thái OFFERED và chưa quá hạn.",
        ],
        "postconditions": [
            "POST-1. Offer_Status = DECLINED, Application_Status = DECLINED kèm ApplicationStatusHistory; hoàn lại 1 chỉ tiêu tin tuyển dụng.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "offerId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Offer.Offer_ID."},
            ],
            "body": [
                {"name": "reason", "type": "string", "required": False, "rule": "Tối đa 500 ký tự", "desc": "Lý do từ chối."},
            ],
            "example": {"reason": "Em đã lựa chọn định hướng chuyên ngành phù hợp hơn."},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu sinh viên (BR-AUTH-003); sai trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "2. Đọc Offer JOIN Application; không có trả ERR_NOT_FOUND.",
            "3. Nếu Offer_Status != OFFERED trả ERR_STATE_INVALID_TRANSITION; nếu Expires_At < SYSDATETIME() trả ERR_OFR_EXPIRED_OR_INACTIVE (BR-STU-OFR-001).",
            "4. Mở transaction: UPDATE Offer SET Offer_Status = 'DECLINED', Responded_At = SYSDATETIME(); UPDATE Application SET Application_Status = 'DECLINED'; INSERT ApplicationStatusHistory (BR-STU-APP-004, BR-REC-OFR-004).",
            "5. Nếu số đơn không thành của TermEnrollment đạt ngưỡng tham số thì đánh dấu theo dõi AWAITING_ASSIGNMENT (BR-STU-OFR-003).",
            "6. Commit, thông báo Recruiter và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm STUDENT ownership (BR-AUTH-003).",
            "2. Load Offer and Application; return ERR_NOT_FOUND if absent.",
            "3. Validate Offer_Status = OFFERED and Expires_At >= SYSDATETIME().",
            "4. Update Offer and Application to DECLINED and log ApplicationStatusHistory (BR-STU-APP-004, BR-REC-OFR-004).",
            "5. Evaluate AWAITING_ASSIGNMENT rule (BR-STU-OFR-003).",
            "6. Commit, notify Recruiter, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Từ chối lời mời thành công.",
            "message_en": "Offer declined successfully.",
            "data_example": {"offerId": 901, "offerStatus": "DECLINED", "applicationStatus": "DECLINED"},
            "data_fields": [
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
                {"name": "offerStatus", "type": "string", "desc": "DECLINED."},
                {"name": "applicationStatus", "type": "string", "desc": "DECLINED."},
            ],
        },
        "errors": [
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Offer không thuộc sinh viên này.", "Cross-tenant access denied."),
            _e("ERR_OFR_EXPIRED_OR_INACTIVE", "Lời mời đã hết hạn.", "Offer expired."),
            _e("ERR_STATE_INVALID_TRANSITION", "Trạng thái Offer không hợp lệ.", "Invalid offer status."),
        ],
        "db": [
            "SELECT Offer, Application, TermEnrollment WHERE Offer_ID = @offerId",
            "UPDATE Offer SET Offer_Status = 'DECLINED', Responded_At = SYSDATETIME()",
            "UPDATE Application SET Application_Status = 'DECLINED'; INSERT ApplicationStatusHistory",
        ],
        "ai_call": None,
    },

    "FN-OFR-07": {
        "created_by": TAM,
        "description_vi": "Recruiter xem danh sách sinh viên đã chấp nhận Offer (ACCEPTED) và chốt vị trí (PLACED) tại đơn vị mình theo kỳ OJT.",
        "description_en": "List students who accepted an offer and confirmed placement at the caller's organization.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị (BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Trả danh sách sinh viên đã xác nhận thuộc đơn vị.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "termId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Ojt_Term_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, lấy Organization_ID của Recruiter (BR-AUTH-004).",
            "2. Truy vấn Offer JOIN Application JOIN JobPosting JOIN TermEnrollment JOIN StudentProfile WHERE JobPosting.Organization_ID = @orgId AND Offer_Status = 'ACCEPTED' AND TermEnrollment.Enrollment_Status = 'PLACED' (BR-STU-SRC-002).",
            "3. Sắp xếp theo TermEnrollment.Placed_At giảm dần và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and resolve Organization_ID (BR-AUTH-004).",
            "2. Query accepted offers and PLACED enrollments for @orgId.",
            "3. Order by Placed_At DESC and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách sinh viên đã xác nhận thành công.",
            "message_en": "Confirmed students retrieved successfully.",
            "data_example": [
                {
                    "studentCode": "SE170001", "fullName": "Nguyễn Văn A", "postingTitle": ".NET Backend Intern",
                    "placedAt": "2026-12-03T08:00:00Z", "offerId": 901,
                }
            ],
            "data_fields": [
                {"name": "studentCode", "type": "string", "desc": "MSSV."},
                {"name": "fullName", "type": "string", "desc": "Họ tên sinh viên."},
                {"name": "postingTitle", "type": "string", "desc": "Vị trí tiếp nhận."},
                {"name": "placedAt", "type": "string (ISO 8601)", "desc": "Thời điểm chốt vị trí."},
                {"name": "offerId", "type": "integer", "desc": "Mã Offer."},
            ],
        },
        "errors": [
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Không có quyền truy cập dữ liệu đơn vị khác.", "Cross-tenant access denied."),
        ],
        "db": [
            "SELECT Offer, Application, JobPosting, TermEnrollment, StudentProfile WHERE Organization_ID = @orgId AND Offer_Status = 'ACCEPTED'",
        ],
        "ai_call": None,
    },
}
