# -*- coding: utf-8 -*-
"""Bang ma loi ERR_* dung chung cho 03/07/08/09. Nguon chinh: docs/01 muc 3 (ERROR_ROWS trong generate_01_business_rules.py).
Co `generic: True`  -> ma chung, khong co trong 01 (chi dung o tang middleware).
Co `pending_01: True` -> ma chi co trong catalog, se bo sung vao ma tran loi cua 01 sau.
used_by: danh sach FN id hoac ["*"] = moi ham. br: BR-01..BR-10 (plan/1); brs_detailed: ma BR chi tiet cua 01."""

AI_FNS = ["FN-AI-01", "FN-AI-02", "FN-AI-03", "FN-AI-05", "FN-AI-08", "FN-AI-09", "FN-AI-10", "FN-AI-11"]


def _e(code, status, vi, en, used, br="", brd=(), generic=False, pending=False):
    return dict(code=code, http_status=status, message_vi=vi, message_en=en, used_by=list(used), br=br,
                brs_detailed=list(brd), generic=generic, pending_01=pending)


ERRORS = [
    # ---- Chung (khong co trong 01)
    _e("ERR_VALIDATION", 400, "Dữ liệu gửi lên không hợp lệ.", "The request data is invalid.", ["*"], generic=True),
    _e("ERR_UNAUTHORIZED", 401, "Chưa đăng nhập hoặc phiên đã hết hạn.", "Authentication is required or the session has expired.", ["*"], generic=True),
    _e("ERR_FORBIDDEN", 403, "Bạn không có quyền thực hiện thao tác này.", "You do not have permission to perform this action.", ["*"], "BR-06", generic=True),
    _e("ERR_NOT_FOUND", 404, "Không tìm thấy dữ liệu yêu cầu.", "The requested resource was not found.", ["*"], generic=True),
    _e("ERR_CONFLICT", 409, "Dữ liệu xung đột với trạng thái hiện tại.", "The request conflicts with the current state.", ["*"], generic=True),
    _e("ERR_RATE_LIMITED", 429, "Bạn thao tác quá nhanh. Vui lòng thử lại sau.", "Too many requests. Please try again later.", ["*"], generic=True),
    _e("ERR_INTERNAL", 500, "Lỗi hệ thống. Vui lòng thử lại sau.", "An internal error occurred.", ["*"], generic=True),
    _e("ERR_AI_UNAVAILABLE", 503, "Trợ lý AI tạm thời không khả dụng. Bạn vẫn có thể tiếp tục thao tác thủ công.",
       "The AI assistant is temporarily unavailable. You can continue manually.", AI_FNS + ["FN-ADM-20", "FN-ADM-22", "FN-PROF-03"], "BR-08", generic=True),
    # ---- Ma loi cua 01 (muc 3)
    _e("ERR_AUTH_INVALID_GOOGLE_TOKEN", 401, "ID Token Google không hợp lệ hoặc email không thuộc miền được phép.",
       "The Google ID token is invalid or the email domain is not allowed.", ["FN-AUTH-01", "FN-ORG-01"], "", ["BR-AUTH-001"]),
    _e("ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED", 401, "Phiên đăng nhập đã hết hạn hoặc bị thu hồi (kể cả khi tài khoản bị khóa).",
       "The session has expired or been revoked (including when the account is locked).", ["FN-AUTH-03"], "", ["BR-AUTH-002", "BR-ADM-USR-002"]),
    _e("ERR_AUTH_INVALID_CREDENTIALS", 401, "Mã số sinh viên hoặc mật khẩu không đúng.", "The student code or password is incorrect.",
       ["FN-AUTH-02"], "", ["BR-AUTH-013"]),
    _e("ERR_AUTH_TEMPORARILY_LOCKED", 423, "Tài khoản bị khóa tạm do nhập sai mật khẩu nhiều lần. Vui lòng thử lại sau.",
       "The account is temporarily locked after too many failed attempts. Try again later.", ["FN-AUTH-02"], "", ["BR-AUTH-013"]),
    _e("ERR_AUTH_PASSWORD_CHANGE_REQUIRED", 403, "Bạn phải đổi mật khẩu trước khi sử dụng hệ thống.",
       "You must change your password before continuing.", ["*"], "", ["BR-AUTH-012"]),
    _e("ERR_AUTH_WEAK_PASSWORD", 422, "Mật khẩu mới không đáp ứng yêu cầu: độ dài tối thiểu, có chữ cái và chữ số, khác mật khẩu hiện tại.",
       "The new password does not meet the requirements.", ["FN-AUTH-05"], "", ["BR-AUTH-011", "BR-AUTH-012"]),
    _e("ERR_AUTH_FEID_NOT_ELIGIBLE", 422, "Không thể cấp tài khoản FEID: sinh viên không đủ điều kiện hoặc mã số sinh viên / email đã gắn với tài khoản khác.",
       "Cannot issue a FEID account: the student is not eligible or the code/email is already linked.", ["FN-ADM-17"], "BR-10", ["BR-AUTH-009", "BR-AUTH-010"]),
    _e("ERR_ORG_NOT_APPROVED", 403, "Đơn vị chưa được Quản trị viên phê duyệt.", "The organization has not been approved.",
       ["FN-POST-03", "FN-POST-04", "FN-POST-05", "FN-ORG-02"], "BR-07", ["BR-ADM-ORG-001", "BR-REC-POS-001", "BR-STU-APP-003"]),
    _e("ERR_AUTH_CROSS_TENANT_ACCESS", 403, "Bạn không có quyền truy cập dữ liệu của người dùng hoặc đơn vị khác.",
       "You cannot access another user's or organization's data.",
       ["FN-PROF-04", "FN-PROF-05", "FN-PROF-06", "FN-APP-03", "FN-APP-05", "FN-APP-06", "FN-APP-07", "FN-INT-01", "FN-INT-03", "FN-INT-04",
        "FN-INT-06", "FN-INT-07", "FN-OFR-01", "FN-OFR-03", "FN-OFR-04", "FN-OFR-05", "FN-OFR-06", "FN-OFR-07", "FN-AI-06", "FN-AI-07"],
       "BR-06", ["BR-AUTH-003", "BR-AUTH-004"]),
    _e("ERR_STU_NOT_ELIGIBLE_OJT", 403, "Bạn chưa đủ điều kiện tham gia OJT kỳ này.", "You are not eligible for OJT this term.",
       ["FN-APP-01", "FN-AI-01"], "BR-10", ["BR-STU-ELG-001", "BR-ADM-ELG-001"]),
    _e("ERR_CV_INVALID_FILE_OR_NAME", 422, "CV phải là PDF, không quá dung lượng cho phép và đặt tên theo quy ước MSSV_HỌ VÀ TÊN.",
       "The CV must be a PDF within the size limit and follow the naming convention.", ["FN-PROF-03"], "", ["BR-STU-CV-001", "BR-STU-CV-002"]),
    _e("ERR_APP_DUPLICATE_POSTING", 409, "Bạn đã nộp đơn vào vị trí này.", "You have already applied to this position.", ["FN-APP-01"], "BR-02", ["BR-STU-APP-001"]),
    _e("ERR_APP_MAX_CONCURRENT_REACHED", 409, "Bạn đã đạt số đơn đang hoạt động tối đa trong kỳ.", "You have reached the maximum number of active applications.",
       ["FN-APP-01"], "BR-02", ["BR-STU-APP-002"]),
    _e("ERR_APP_ALREADY_PLACED", 409, "Bạn đã chốt một vị trí OJT trong kỳ này.", "You have already confirmed a placement in this term.",
       ["FN-APP-01", "FN-OFR-05"], "BR-01", ["BR-STU-OFR-002"]),
    _e("ERR_POS_EXPIRED_OR_NO_QUOTA", 422, "Tin tuyển dụng đã đóng, hết hạn hoặc hết chỉ tiêu.", "The posting is closed, expired or has no remaining quota.",
       ["FN-APP-01", "FN-OFR-01", "FN-POST-05"], "BR-03", ["BR-STU-APP-003", "BR-STU-SRC-002", "BR-REC-OFR-001", "BR-REC-POS-002"]),
    _e("ERR_STATE_INVALID_TRANSITION", 422, "Không thể chuyển sang trạng thái này từ trạng thái hiện tại.", "The state transition is not allowed from the current state.",
       ["FN-POST-05", "FN-POST-06", "FN-APP-04", "FN-APP-07", "FN-INT-01", "FN-INT-03", "FN-INT-04", "FN-INT-05", "FN-INT-06", "FN-OFR-01", "FN-OFR-02",
        "FN-OFR-05", "FN-OFR-06", "FN-ADM-02", "FN-ADM-04"], "", ["BR-REC-SCR-001", "BR-STU-APP-005", "BR-REC-INT-001", "BR-REC-INT-004", "BR-REC-OFR-001"]),
    _e("ERR_INT_SCHEDULE_CONFLICT", 409, "Ca phỏng vấn bị trùng lịch với sinh viên hoặc người phỏng vấn.", "The interview slot conflicts with the student's or an interviewer's schedule.",
       ["FN-INT-01", "FN-INT-02", "FN-INT-03"], "BR-05", ["BR-REC-INT-002", "BR-STU-INT-002"]),
    _e("ERR_INT_RESCHEDULE_POLICY_VIOLATION", 422, "Không thể đổi ca: quá muộn hoặc đã vượt số lần đổi ca cho phép.", "Rescheduling is not allowed: too late or limit reached.",
       ["FN-INT-04"], "BR-05", ["BR-STU-INT-001"]),
    _e("ERR_OFR_EXPIRED_OR_INACTIVE", 410, "Lời mời đã quá hạn hoặc không còn hiệu lực.", "The offer has expired or is no longer active.",
       ["FN-OFR-05", "FN-OFR-06"], "BR-04", ["BR-STU-OFR-001", "BR-REC-OFR-004"]),
    _e("ERR_ADM_LAST_ACTIVE_ADMIN", 409, "Không thể khóa hoặc hạ quyền Quản trị viên cuối cùng.", "The last active administrator cannot be locked or demoted.",
       ["FN-ADM-06"], "", ["BR-ADM-USR-001"]),
    _e("ERR_CFG_INVALID_VALUE_TYPE", 422, "Giá trị tham số không đúng kiểu hoặc ngoài khoảng cho phép.", "The configuration value has an invalid type or range.",
       ["FN-ADM-14", "FN-ADM-16"], "BR-09", ["BR-ADM-CFG-001", "BR-ADM-CFG-002"]),
    _e("ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED", 429, "Bạn đã dùng hết lượt gọi tính năng AI trong ngày.", "You have exceeded the daily AI usage limit.",
       AI_FNS, "", ["BR-AUTH-008"]),
    _e("ERR_AI_SERVICE_FALLBACK_ACTIVE", 503, "Dịch vụ AI quá tải hoặc lỗi, đang dùng chế độ dự phòng.", "The AI service failed or timed out; fallback mode is active.",
       AI_FNS + ["FN-ADM-20"], "BR-08", ["BR-AI-FLB-001"]),
    # ---- Chi co trong catalog (pending_01: bo sung vao ma tran loi cua 01 sau)
    _e("ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", 403, "Tài khoản đang chờ duyệt hoặc đã bị Quản trị viên khóa.", "The account is pending approval or locked by an administrator.",
       ["FN-AUTH-01", "FN-AUTH-02", "FN-AUTH-03"], "BR-07", ["BR-AUTH-002", "BR-ADM-USR-002"], pending=True),
    _e("ERR_AUTH_CURRENT_PASSWORD_INCORRECT", 422, "Mật khẩu hiện tại không đúng.", "The current password is incorrect.", ["FN-AUTH-05"], "", ["BR-AUTH-012"], pending=True),
    _e("ERR_ORG_ALREADY_REGISTERED", 409, "Email hoặc đơn vị đã được đăng ký.", "The email or organization is already registered.", ["FN-ORG-01"], "BR-07", ["BR-AUTH-009"], pending=True),
    _e("ERR_POS_REGISTRATION_WINDOW_CLOSED", 422, "Ngoài thời gian đăng ký của kỳ OJT.", "The registration window of the OJT term is closed.", ["FN-APP-01"], "BR-09", ["BR-ADM-TRM-002"], pending=True),
    _e("ERR_OFR_ALREADY_EXISTS", 409, "Đơn này đã có lời mời còn hiệu lực.", "An active offer already exists for this application.", ["FN-OFR-01"], "BR-04", ["BR-REC-OFR-003"], pending=True),
    _e("ERR_OFR_TTL_TOO_SHORT", 422, "Hạn phản hồi nhỏ hơn mức tối thiểu cho phép.", "The response deadline is below the minimum allowed.", ["FN-OFR-01"], "BR-04", ["BR-REC-OFR-002"], pending=True),
    _e("ERR_ADM_CATALOG_DUPLICATE", 409, "Mã hoặc tên danh mục đã tồn tại.", "The catalog code or name already exists.", ["FN-ADM-09", "FN-ADM-10"], "BR-09", ["BR-ADM-CAT-001"], pending=True),
    _e("ERR_ADM_TERM_CURRENT_CONFLICT", 409, "Chỉ được có một kỳ OJT hiện tại.", "Only one OJT term can be current.", ["FN-ADM-12", "FN-ADM-13"], "BR-09", ["BR-ADM-TRM-001"], pending=True),
    _e("ERR_ADM_IMPORT_FORMAT_INVALID", 422, "Tệp danh sách sinh viên không đúng định dạng.", "The student list file has an invalid format.", ["FN-ADM-17"], "BR-10", ["BR-SYS-FAP-001"], pending=True),
    _e("ERR_FAP_UNAVAILABLE", 502, "Không kết nối được FAP (giả lập).", "The FAP (simulated) service is unavailable.", ["FN-ADM-17", "FN-ADM-26"], "", ["BR-SYS-FAP-001"], pending=True),
    _e("ERR_FILE_STORAGE_UNAVAILABLE", 502, "Không thể lưu hoặc truy cập tệp lúc này.", "File storage is currently unavailable.", ["FN-PROF-03", "FN-PROF-06", "FN-ADM-22"], "", ["BR-AUTH-005"], pending=True),
]
