# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module AUTH (FN-AUTH-01..06). Dinh danh lay tu master_spec.catalog."""

TAM = "Nguyễn Văn Minh Tâm"
THU = "Nguyễn Lê Kỳ Thư"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


_TOKEN_FIELDS = [
    {"name": "accessToken", "type": "string", "desc": "JWT truy cập, hết hạn sau JWT_ACCESS_EXPIRY_MINUTES phút."},
    {"name": "refreshToken", "type": "string", "desc": "Token làm mới, hết hạn sau JWT_REFRESH_EXPIRY_DAYS ngày; lưu trong Redis."},
    {"name": "expiresInSeconds", "type": "integer", "desc": "Thời gian sống còn lại của accessToken (giây)."},
    {"name": "user", "type": "object", "desc": "Thông tin tóm tắt: accountId, email, displayName, role, status, organizationId (nếu có), isPasswordChangeRequired."},
]
_USER_EX = {"accountId": 12, "email": "tamnvm@fpt.edu.vn", "displayName": "Nguyễn Văn Minh Tâm", "role": "STUDENT",
            "status": "ACTIVE", "organizationId": None, "isPasswordChangeRequired": False}

FN_DETAILS = {
    "FN-AUTH-01": {
        "created_by": TAM,
        "description_vi": "Đăng nhập bằng Google OAuth 2.0 cho mọi vai trò. Backend xác thực Google ID Token, đối chiếu tài khoản theo Email, kiểm tra miền email sinh viên và trạng thái tài khoản rồi phát hành cặp JWT truy cập và refresh token. Email chưa có tài khoản thì không tự tạo mà trả cờ yêu cầu đăng ký đơn vị.",
        "description_en": "Google OAuth 2.0 login for every role. The backend verifies the Google ID token, matches the account by email, checks the student email domain and account status, then issues a JWT access token and a refresh token. An unknown non-student email is not auto-created; a flag requiring organization registration is returned.",
        "preconditions": [
            "PRE-1. Người dùng đã lấy được Google ID Token từ Google Sign-In phía Frontend.",
            "PRE-2. Với sinh viên: tài khoản đã được cấp qua dữ liệu FAP giả lập hoặc đã tồn tại trong Account (hệ thống không có chức năng tự đăng ký).",
            "PRE-3. Dịch vụ xác thực Google (Google Public Keys) truy cập được từ Backend.",
        ],
        "postconditions": [
            "POST-1. Đăng nhập thành công: Account.Last_Login_At, Last_Login_IP được cập nhật; lần đầu đăng nhập Google thì External_Subject_ID được gắn.",
            "POST-2. Refresh token được lưu trong Redis với khóa auth:refresh:{accountId}:{tokenId}, TTL = JWT_REFRESH_EXPIRY_DAYS ngày.",
            "POST-3. Email chưa có tài khoản và không thuộc miền sinh viên: không có bản ghi nào được tạo; phản hồi mang cờ registrationRequired = true.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "idToken", "type": "string", "required": True, "rule": "JWT do Google cấp, không rỗng", "desc": "Google ID Token cần xác thực."},
            ],
            "example": {"idToken": "eyJhbGciOiJSUzI1NiIsImtpZCI6Ij..."},
        },
        "steps_vi": [
            "1. Kiểm tra body: idToken bắt buộc và không rỗng; sai thì trả ERR_VALIDATION.",
            "2. Gọi IGoogleAuthVerifier xác thực chữ ký ID Token với Google Public Keys, kiểm tra aud, iss, exp; lấy email, email_verified, sub, name (BR-AUTH-001). Không hợp lệ: trả ERR_AUTH_INVALID_GOOGLE_TOKEN.",
            "3. Truy vấn Account theo Email (không phân biệt hoa thường), loại bản ghi có Deleted_At khác NULL (BR-AUTH-009: mỗi người một Account, Email duy nhất).",
            "4. Nếu có Account với Account_Role = STUDENT: kiểm tra miền email thuộc ALLOWED_STUDENT_EMAIL_DOMAINS (mặc định @fpt.edu.vn); không thuộc thì trả ERR_AUTH_INVALID_GOOGLE_TOKEN (BR-AUTH-001).",
            "5. Nếu chưa có Account: không tạo bản ghi nào (không có chức năng tự đăng ký). Trả 200 với registrationRequired = true và email đã xác thực để Frontend chuyển sang FN-ORG-01; sinh viên chưa được Admin cấp tài khoản sẽ nhận cùng phản hồi và được hướng dẫn liên hệ Admin (BR-AUTH-009, BR-ADM-ORG-001).",
            "6. Kiểm tra Account_Status: PENDING hoặc LOCKED thì trả ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING và không phát hành token (BR-AUTH-002, BR-ADM-USR-002).",
            "7. Nếu Account.External_Subject_ID là NULL thì gán bằng sub của Google; nếu đã có và khác sub thì từ chối với ERR_AUTH_INVALID_GOOGLE_TOKEN.",
            "8. Đặt Failed_Login_Count = 0, Lockout_Ends_At = NULL (nếu có); cập nhật Last_Login_At, Last_Login_IP.",
            "9. Ký JWT truy cập (claim sub = Account_ID, role, organizationId nếu là RECRUITER từ OrganizationMember đang hoạt động) với thời gian sống JWT_ACCESS_EXPIRY_MINUTES (BR-AUTH-002).",
            "10. Sinh refresh token ngẫu nhiên (tokenId), lưu băm vào Redis với khóa auth:refresh:{accountId}:{tokenId}, TTL = JWT_REFRESH_EXPIRY_DAYS ngày.",
            "11. Endpoint giả lập dev-login không thuộc hàm này và chỉ tồn tại ở môi trường Development (BR-AUTH-007); môi trường Staging/Production không đăng ký route.",
            "12. Trả 200 với envelope chứa accessToken, refreshToken, expiresInSeconds, user, registrationRequired = false.",
        ],
        "steps_en": [
            "1. Validate the body: idToken is required and non-empty; otherwise return ERR_VALIDATION.",
            "2. Call IGoogleAuthVerifier to verify the ID token signature against Google public keys and check aud, iss, exp; extract email, email_verified, sub, name (BR-AUTH-001). Invalid: return ERR_AUTH_INVALID_GOOGLE_TOKEN.",
            "3. Query Account by Email (case-insensitive), excluding rows with Deleted_At not NULL (BR-AUTH-009: one Account per person, unique Email).",
            "4. If the Account has Account_Role = STUDENT, check the email domain is in ALLOWED_STUDENT_EMAIL_DOMAINS (default @fpt.edu.vn); otherwise return ERR_AUTH_INVALID_GOOGLE_TOKEN (BR-AUTH-001).",
            "5. If no Account exists: nothing is created (no self-registration). Return 200 with registrationRequired = true and the verified email so the Frontend moves to FN-ORG-01 (BR-AUTH-009, BR-ADM-ORG-001).",
            "6. Check Account_Status: PENDING or LOCKED returns ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING and no token is issued (BR-AUTH-002, BR-ADM-USR-002).",
            "7. If Account.External_Subject_ID is NULL, set it to the Google sub; if it is set and differs, reject with ERR_AUTH_INVALID_GOOGLE_TOKEN.",
            "8. Reset Failed_Login_Count = 0 and Lockout_Ends_At = NULL; update Last_Login_At and Last_Login_IP.",
            "9. Sign the access JWT (sub = Account_ID, role, organizationId for recruiters from the active OrganizationMember) with lifetime JWT_ACCESS_EXPIRY_MINUTES (BR-AUTH-002).",
            "10. Generate a random refresh token (tokenId); store its hash in Redis under auth:refresh:{accountId}:{tokenId} with TTL = JWT_REFRESH_EXPIRY_DAYS days.",
            "11. The dev-login endpoint is not part of this function and is only registered in the Development environment (BR-AUTH-007).",
            "12. Return 200 with accessToken, refreshToken, expiresInSeconds, user and registrationRequired = false.",
        ],
        "success": {
            "status": 200, "message_vi": "Đăng nhập thành công.", "message_en": "Login successful.",
            "data_example": {"accessToken": "eyJhbGciOi...", "refreshToken": "9f1c2e...", "expiresInSeconds": 3600,
                             "user": _USER_EX, "registrationRequired": False},
            "data_fields": _TOKEN_FIELDS + [
                {"name": "registrationRequired", "type": "boolean", "desc": "true khi email chưa có tài khoản và cần đăng ký đơn vị (FN-ORG-01); khi đó token và user là null."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "idToken thiếu hoặc rỗng.", "idToken is missing or empty."),
            _e("ERR_AUTH_INVALID_GOOGLE_TOKEN", "ID Token sai chữ ký, hết hạn, không đúng audience, hoặc email sinh viên không thuộc ALLOWED_STUDENT_EMAIL_DOMAINS.", "The ID token is invalid/expired, or a student email is outside ALLOWED_STUDENT_EMAIL_DOMAINS."),
            _e("ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", "Account_Status là PENDING (chờ duyệt) hoặc LOCKED.", "Account_Status is PENDING or LOCKED."),
            _e("ERR_RATE_LIMITED", "Vượt RATE_LIMIT_API_PER_MINUTE.", "RATE_LIMIT_API_PER_MINUTE exceeded."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi (Redis, DB).", "Unexpected system error (Redis, DB)."),
        ],
        "db": [
            "SELECT Account (Account_ID, Email, Account_Role, Account_Status, External_Subject_ID, Login_Provider, Deleted_At) WHERE Email = @email",
            "SELECT OrganizationMember (Organization_ID, Member_Role, Is_Active) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "UPDATE Account SET External_Subject_ID, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At, Last_Login_IP",
            "Redis SET auth:refresh:{accountId}:{tokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS ngày)",
        ],
        "ai_call": None,
    },

    "FN-AUTH-02": {
        "created_by": TAM,
        "description_vi": "Đăng nhập tài khoản nội bộ FEID dành cho sinh viên bằng MSSV (Feid_Username) và mật khẩu. Áp dụng khóa tạm sau nhiều lần sai và buộc đổi mật khẩu lần đầu.",
        "description_en": "Internal FEID login for students using the student code (Feid_Username) and password, with temporary lockout after repeated failures and a forced first-time password change.",
        "preconditions": [
            "PRE-1. Quản trị viên đã cấp tài khoản FEID cho sinh viên ELIGIBLE (BR-AUTH-010).",
            "PRE-2. Tài khoản có Login_Provider = FEID và Account_Role = STUDENT.",
        ],
        "postconditions": [
            "POST-1. Đăng nhập đúng: Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At cập nhật; refresh token lưu Redis tại auth:refresh:{accountId}:{tokenId}.",
            "POST-2. Đăng nhập sai: Failed_Login_Count tăng 1; đạt LOGIN_MAX_FAILED_ATTEMPTS thì Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES phút, Account_Status không đổi.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "username", "type": "string", "required": True, "rule": "Không rỗng, tối đa 50 ký tự; bằng Student_Code", "desc": "Tên đăng nhập FEID (Feid_Username, chính là MSSV)."},
                {"name": "password", "type": "string", "required": True, "rule": "Không rỗng", "desc": "Mật khẩu nội bộ."},
            ],
            "example": {"username": "SE170001", "password": "Abc12345"},
        },
        "steps_vi": [
            "1. Kiểm tra body: username và password bắt buộc; sai thì ERR_VALIDATION.",
            "2. Tra Account theo Feid_Username = username AND Login_Provider = 'FEID' (không JOIN StudentProfile). Không tồn tại: chạy so sánh BCrypt giả để cân bằng thời gian rồi trả ERR_AUTH_INVALID_CREDENTIALS, không tiết lộ tên đăng nhập có tồn tại (BR-AUTH-013).",
            "3. Nếu Lockout_Ends_At > Now(): trả ERR_AUTH_TEMPORARILY_LOCKED kèm thời điểm được thử lại, không so sánh mật khẩu và không tăng bộ đếm (BR-AUTH-013).",
            "4. Nếu Account_Status = LOCKED hoặc PENDING: trả ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING (BR-AUTH-002).",
            "5. So sánh mật khẩu với Password_Hash bằng BCrypt (BR-AUTH-011). Sai: tăng Failed_Login_Count; nếu đạt LOGIN_MAX_FAILED_ATTEMPTS (mặc định 5) thì đặt Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES (mặc định 15 phút); trả ERR_AUTH_INVALID_CREDENTIALS (hoặc ERR_AUTH_TEMPORARILY_LOCKED nếu vừa bị khóa) (BR-AUTH-013).",
            "6. Đúng: đặt Failed_Login_Count = 0, Lockout_Ends_At = NULL; cập nhật Last_Login_At, Last_Login_IP.",
            "7. Ký JWT truy cập (JWT_ACCESS_EXPIRY_MINUTES) kèm claim pwdChangeRequired = Is_Password_Change_Required; sinh refresh token và lưu Redis tại auth:refresh:{accountId}:{tokenId}, TTL = JWT_REFRESH_EXPIRY_DAYS ngày (BR-AUTH-002).",
            "8. Nếu Is_Password_Change_Required = 1: vẫn trả token nhưng mọi API nghiệp vụ khác ngoài FN-AUTH-05, FN-AUTH-04, FN-AUTH-06 bị middleware chặn bằng ERR_AUTH_PASSWORD_CHANGE_REQUIRED (BR-AUTH-012).",
            "9. Trả 200 với accessToken, refreshToken, expiresInSeconds, user (kèm isPasswordChangeRequired).",
        ],
        "steps_en": [
            "1. Validate the body: username and password are required; otherwise ERR_VALIDATION.",
            "2. Look up Account by Feid_Username = username AND Login_Provider = 'FEID' (no StudentProfile join). If not found, run a dummy BCrypt compare to equalize timing and return ERR_AUTH_INVALID_CREDENTIALS without revealing whether the username exists (BR-AUTH-013).",
            "3. If Lockout_Ends_At > Now(): return ERR_AUTH_TEMPORARILY_LOCKED with the retry time; do not compare the password or increment the counter (BR-AUTH-013).",
            "4. If Account_Status is LOCKED or PENDING: return ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING (BR-AUTH-002).",
            "5. Compare the password with Password_Hash using BCrypt (BR-AUTH-011). On mismatch increment Failed_Login_Count; when it reaches LOGIN_MAX_FAILED_ATTEMPTS (default 5) set Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES (default 15); return ERR_AUTH_INVALID_CREDENTIALS (or ERR_AUTH_TEMPORARILY_LOCKED if just locked) (BR-AUTH-013).",
            "6. On match reset Failed_Login_Count = 0 and Lockout_Ends_At = NULL; update Last_Login_At and Last_Login_IP.",
            "7. Sign the access JWT (JWT_ACCESS_EXPIRY_MINUTES) with claim pwdChangeRequired = Is_Password_Change_Required; create a refresh token stored in Redis at auth:refresh:{accountId}:{tokenId}, TTL = JWT_REFRESH_EXPIRY_DAYS days (BR-AUTH-002).",
            "8. If Is_Password_Change_Required = 1 the tokens are still returned, but middleware blocks every business API other than FN-AUTH-05, FN-AUTH-04 and FN-AUTH-06 with ERR_AUTH_PASSWORD_CHANGE_REQUIRED (BR-AUTH-012).",
            "9. Return 200 with accessToken, refreshToken, expiresInSeconds and user (including isPasswordChangeRequired).",
        ],
        "success": {
            "status": 200, "message_vi": "Đăng nhập thành công.", "message_en": "Login successful.",
            "data_example": {"accessToken": "eyJhbGciOi...", "refreshToken": "9f1c2e...", "expiresInSeconds": 3600,
                             "user": dict(_USER_EX, isPasswordChangeRequired=True)},
            "data_fields": _TOKEN_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu username hoặc password.", "username or password is missing."),
            _e("ERR_AUTH_INVALID_CREDENTIALS", "Tên đăng nhập không tồn tại hoặc mật khẩu sai (thông báo chung).", "Unknown username or wrong password (generic message)."),
            _e("ERR_AUTH_TEMPORARILY_LOCKED", "Lockout_Ends_At còn hiệu lực sau chuỗi đăng nhập sai.", "Lockout_Ends_At is still in the future after repeated failures."),
            _e("ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", "Admin khóa tài khoản (LOCKED) hoặc tài khoản PENDING.", "Account locked by admin (LOCKED) or PENDING."),
            _e("ERR_RATE_LIMITED", "Vượt RATE_LIMIT_API_PER_MINUTE theo IP.", "RATE_LIMIT_API_PER_MINUTE exceeded for the IP."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT Account (Account_ID, Account_Role, Account_Status, Password_Hash, Is_Password_Change_Required, Failed_Login_Count, Lockout_Ends_At) WHERE Feid_Username = @username AND Login_Provider = 'FEID'",
            "UPDATE Account SET Failed_Login_Count = Failed_Login_Count + 1, Lockout_Ends_At (khi sai)",
            "UPDATE Account SET Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At, Last_Login_IP (khi đúng)",
            "Redis SET auth:refresh:{accountId}:{tokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS ngày)",
        ],
        "ai_call": None,
    },

    "FN-AUTH-03": {
        "created_by": THU,
        "description_vi": "Đổi refresh token hợp lệ lấy cặp access token và refresh token mới (xoay vòng token). Refresh token cũ bị thu hồi ngay.",
        "description_en": "Exchange a valid refresh token for a new access/refresh token pair (token rotation). The old refresh token is revoked immediately.",
        "preconditions": [
            "PRE-1. Client giữ refresh token còn hạn do FN-AUTH-01 hoặc FN-AUTH-02 phát hành.",
            "PRE-2. Khóa Redis auth:refresh:{accountId}:{tokenId} của token còn tồn tại (chưa bị thu hồi).",
        ],
        "postconditions": [
            "POST-1. Khóa Redis của refresh token cũ bị xóa; khóa mới auth:refresh:{accountId}:{newTokenId} được tạo với TTL = JWT_REFRESH_EXPIRY_DAYS ngày.",
            "POST-2. Client nhận access token mới sống JWT_ACCESS_EXPIRY_MINUTES phút.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "refreshToken", "type": "string", "required": True, "rule": "Chuỗi dạng {accountId}.{tokenId}.{secret}, không rỗng", "desc": "Refresh token hiện hành."},
            ],
            "example": {"refreshToken": "12.7c1d4f.9f1c2e..."},
        },
        "steps_vi": [
            "1. Kiểm tra refreshToken không rỗng và đúng định dạng; sai thì ERR_VALIDATION.",
            "2. Tách accountId, tokenId; đọc khóa Redis auth:refresh:{accountId}:{tokenId}. Không có khóa hoặc băm secret không khớp: trả ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED (BR-AUTH-002).",
            "3. Tra Account theo Account_ID; Account_Status khác ACTIVE hoặc Deleted_At khác NULL thì xóa khóa Redis và trả ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED (tài khoản bị khóa thu hồi phiên, BR-ADM-USR-002).",
            "4. Xóa khóa Redis của token cũ (xoay vòng); nếu phát hiện token đã dùng lại (khóa không còn nhưng chữ ký hợp lệ), xóa mọi khóa auth:refresh:{accountId}:* để thu hồi toàn bộ phiên.",
            "5. Ký access token mới (JWT_ACCESS_EXPIRY_MINUTES), sinh refresh token mới, lưu Redis tại auth:refresh:{accountId}:{newTokenId} với TTL = JWT_REFRESH_EXPIRY_DAYS ngày.",
            "6. Trả 200 với accessToken, refreshToken, expiresInSeconds.",
        ],
        "steps_en": [
            "1. Validate that refreshToken is non-empty and well-formed; otherwise ERR_VALIDATION.",
            "2. Split accountId and tokenId; read Redis key auth:refresh:{accountId}:{tokenId}. If the key is missing or the secret hash mismatches, return ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED (BR-AUTH-002).",
            "3. Load Account by Account_ID; if Account_Status is not ACTIVE or Deleted_At is set, delete the Redis key and return ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED (locking an account revokes sessions, BR-ADM-USR-002).",
            "4. Delete the old token key (rotation); if reuse of an already-rotated token is detected, delete every auth:refresh:{accountId}:* key to revoke all sessions.",
            "5. Sign a new access token (JWT_ACCESS_EXPIRY_MINUTES), create a new refresh token and store it at auth:refresh:{accountId}:{newTokenId} with TTL = JWT_REFRESH_EXPIRY_DAYS days.",
            "6. Return 200 with accessToken, refreshToken and expiresInSeconds.",
        ],
        "success": {
            "status": 200, "message_vi": "Làm mới phiên đăng nhập thành công.", "message_en": "Session refreshed.",
            "data_example": {"accessToken": "eyJhbGciOi...", "refreshToken": "12.b83a11.4d2e...", "expiresInSeconds": 3600},
            "data_fields": [
                {"name": "accessToken", "type": "string", "desc": "JWT truy cập mới."},
                {"name": "refreshToken", "type": "string", "desc": "Refresh token mới (token cũ đã bị thu hồi)."},
                {"name": "expiresInSeconds", "type": "integer", "desc": "Thời gian sống của accessToken (giây)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "refreshToken thiếu hoặc sai định dạng.", "refreshToken is missing or malformed."),
            _e("ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED", "Token hết hạn, không còn trong Redis, đã bị thu hồi hoặc tài khoản bị khóa.", "The token expired, is no longer in Redis, was revoked, or the account is locked."),
            _e("ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", "Account_Status không còn ACTIVE (trường hợp đọc trạng thái trước khi thu hồi).", "Account_Status is no longer ACTIVE."),
            _e("ERR_INTERNAL", "Redis hoặc DB không khả dụng.", "Redis or DB unavailable."),
        ],
        "db": [
            "Redis GET auth:refresh:{accountId}:{tokenId}",
            "SELECT Account (Account_ID, Account_Role, Account_Status, Is_Password_Change_Required, Deleted_At) WHERE Account_ID = @accountId",
            "SELECT OrganizationMember (Organization_ID) WHERE Account_ID = @accountId AND Is_Active = 1 AND Deleted_At IS NULL",
            "Redis DEL auth:refresh:{accountId}:{tokenId}; Redis SET auth:refresh:{accountId}:{newTokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS ngày)",
        ],
        "ai_call": None,
    },

    "FN-AUTH-04": {
        "created_by": THU,
        "description_vi": "Đăng xuất: thu hồi refresh token hiện tại (hoặc mọi phiên của tài khoản) trong Redis. Access token hiện hành hết hạn tự nhiên.",
        "description_en": "Log out: revoke the current refresh token (or all sessions of the account) in Redis. The current access token expires naturally.",
        "preconditions": [
            "PRE-1. Yêu cầu mang access token hợp lệ (Authorization: Bearer).",
            "PRE-2. Vai trò thuộc STUDENT, RECRUITER, ADMIN.",
        ],
        "postconditions": [
            "POST-1. Khóa Redis auth:refresh:{accountId}:{tokenId} bị xóa; refresh token đó không dùng lại được.",
            "POST-2. Nếu allSessions = true: mọi khóa auth:refresh:{accountId}:* bị xóa.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [{"name": "Authorization", "in": "header", "type": "string", "required": True, "rule": "Bearer <accessToken>", "desc": "Access token hợp lệ."}],
            "body": [
                {"name": "refreshToken", "type": "string", "required": True, "rule": "Không rỗng", "desc": "Refresh token của phiên cần thu hồi."},
                {"name": "allSessions", "type": "boolean", "required": False, "rule": "Mặc định false", "desc": "true: thu hồi mọi phiên của tài khoản."},
            ],
            "example": {"refreshToken": "12.7c1d4f.9f1c2e...", "allSessions": False},
        },
        "steps_vi": [
            "1. Xác thực access token; lấy accountId từ claim sub (BR-AUTH-002).",
            "2. Kiểm tra body: refreshToken bắt buộc; sai thì ERR_VALIDATION.",
            "3. Tách tokenId từ refreshToken; xác nhận accountId trong token trùng claim sub, khác thì trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "4. Nếu allSessions = true: xóa mọi khóa Redis auth:refresh:{accountId}:*; ngược lại xóa duy nhất khóa auth:refresh:{accountId}:{tokenId}.",
            "5. Thao tác idempotent: khóa không tồn tại vẫn trả 200.",
            "6. Trả 200 với data = null.",
        ],
        "steps_en": [
            "1. Authenticate the access token; take accountId from the sub claim (BR-AUTH-002).",
            "2. Validate the body: refreshToken is required; otherwise ERR_VALIDATION.",
            "3. Extract tokenId from refreshToken and confirm its accountId equals the sub claim; otherwise return ERR_AUTH_CROSS_TENANT_ACCESS.",
            "4. If allSessions = true delete every Redis key auth:refresh:{accountId}:*; otherwise delete only auth:refresh:{accountId}:{tokenId}.",
            "5. The operation is idempotent: a missing key still returns 200.",
            "6. Return 200 with data = null.",
        ],
        "success": {"status": 200, "message_vi": "Đăng xuất thành công.", "message_en": "Logged out.", "data_example": None, "data_fields": []},
        "errors": [
            _e("ERR_VALIDATION", "refreshToken thiếu.", "refreshToken is missing."),
            _e("ERR_UNAUTHORIZED", "Access token thiếu hoặc không hợp lệ.", "Access token missing or invalid."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "refreshToken thuộc tài khoản khác.", "The refresh token belongs to another account."),
            _e("ERR_INTERNAL", "Redis không khả dụng.", "Redis unavailable."),
        ],
        "db": [
            "Redis DEL auth:refresh:{accountId}:{tokenId}",
            "Redis SCAN + DEL auth:refresh:{accountId}:* (khi allSessions = true)",
        ],
        "ai_call": None,
    },

    "FN-AUTH-05": {
        "created_by": TAM,
        "description_vi": "Sinh viên dùng tài khoản FEID đổi mật khẩu; bắt buộc ở lần đăng nhập đầu hoặc sau khi Admin đặt lại. Sau khi đổi thành công cờ buộc đổi mật khẩu được xóa và các phiên cũ bị thu hồi.",
        "description_en": "A FEID student changes the password; mandatory on first login or after an admin reset. On success the forced-change flag is cleared and old sessions are revoked.",
        "preconditions": [
            "PRE-1. Tài khoản đăng nhập có Login_Provider = FEID và Account_Role = STUDENT.",
            "PRE-2. Access token hợp lệ (được phép gọi dù Is_Password_Change_Required = 1).",
        ],
        "postconditions": [
            "POST-1. Account.Password_Hash là băm BCrypt của mật khẩu mới; Is_Password_Change_Required = 0.",
            "POST-2. Mọi refresh token cũ của tài khoản bị xóa; phiên hiện tại nhận cặp token mới.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "currentPassword", "type": "string", "required": True, "rule": "Không rỗng", "desc": "Mật khẩu hiện tại."},
                {"name": "newPassword", "type": "string", "required": True, "rule": ">= FEID_PASSWORD_MIN_LENGTH ký tự (mặc định 8), có chữ cái và chữ số, khác mật khẩu hiện tại", "desc": "Mật khẩu mới."},
            ],
            "example": {"currentPassword": "Tmp9xK2q", "newPassword": "NewPass2026"},
        },
        "steps_vi": [
            "1. Xác thực access token; lấy accountId. Tài khoản có Login_Provider khác FEID: trả ERR_FORBIDDEN.",
            "2. Kiểm tra body: currentPassword, newPassword bắt buộc; sai thì ERR_VALIDATION.",
            "3. Đọc Account (Password_Hash, Login_Provider). So sánh currentPassword với Password_Hash bằng BCrypt; sai thì trả ERR_AUTH_CURRENT_PASSWORD_INCORRECT (BR-AUTH-012).",
            "4. Kiểm tra newPassword: độ dài >= FEID_PASSWORD_MIN_LENGTH, có ít nhất một chữ cái và một chữ số, không trùng mật khẩu hiện tại; vi phạm thì trả ERR_AUTH_WEAK_PASSWORD (BR-AUTH-011, BR-AUTH-012).",
            "5. Băm newPassword bằng BCrypt; UPDATE Account SET Password_Hash, Is_Password_Change_Required = 0, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At. Không ghi log mật khẩu dạng văn bản (BR-AUTH-011).",
            "6. Xóa mọi khóa Redis auth:refresh:{accountId}:*, sinh cặp token mới cho phiên hiện tại và lưu tại auth:refresh:{accountId}:{newTokenId}.",
            "7. Trả 200 với accessToken, refreshToken, expiresInSeconds.",
        ],
        "steps_en": [
            "1. Authenticate the access token and take accountId. If Login_Provider is not FEID return ERR_FORBIDDEN.",
            "2. Validate the body: currentPassword and newPassword are required; otherwise ERR_VALIDATION.",
            "3. Read Account (Password_Hash, Login_Provider). Compare currentPassword with Password_Hash via BCrypt; mismatch returns ERR_AUTH_CURRENT_PASSWORD_INCORRECT (BR-AUTH-012).",
            "4. Check newPassword: length >= FEID_PASSWORD_MIN_LENGTH, at least one letter and one digit, different from the current password; otherwise ERR_AUTH_WEAK_PASSWORD (BR-AUTH-011, BR-AUTH-012).",
            "5. Hash newPassword with BCrypt; UPDATE Account SET Password_Hash, Is_Password_Change_Required = 0, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At. Never log plaintext passwords (BR-AUTH-011).",
            "6. Delete every Redis key auth:refresh:{accountId}:*, issue a new token pair for the current session and store it at auth:refresh:{accountId}:{newTokenId}.",
            "7. Return 200 with accessToken, refreshToken and expiresInSeconds.",
        ],
        "success": {
            "status": 200, "message_vi": "Đổi mật khẩu thành công.", "message_en": "Password changed.",
            "data_example": {"accessToken": "eyJhbGciOi...", "refreshToken": "12.c20b77.1e9a...", "expiresInSeconds": 3600},
            "data_fields": [
                {"name": "accessToken", "type": "string", "desc": "JWT truy cập mới (claim pwdChangeRequired = false)."},
                {"name": "refreshToken", "type": "string", "desc": "Refresh token mới."},
                {"name": "expiresInSeconds", "type": "integer", "desc": "Thời gian sống của accessToken (giây)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu currentPassword hoặc newPassword.", "currentPassword or newPassword is missing."),
            _e("ERR_UNAUTHORIZED", "Access token thiếu hoặc không hợp lệ.", "Access token missing or invalid."),
            _e("ERR_FORBIDDEN", "Tài khoản không phải FEID/STUDENT.", "The account is not a FEID/STUDENT account."),
            _e("ERR_AUTH_CURRENT_PASSWORD_INCORRECT", "Mật khẩu hiện tại không khớp Password_Hash.", "The current password does not match Password_Hash."),
            _e("ERR_AUTH_WEAK_PASSWORD", "Mật khẩu mới ngắn, thiếu chữ cái/chữ số hoặc trùng mật khẩu cũ.", "The new password is short, lacks letters/digits, or equals the old one."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT Account (Account_ID, Login_Provider, Password_Hash, Is_Password_Change_Required)",
            "UPDATE Account SET Password_Hash, Is_Password_Change_Required = 0, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At",
            "Redis DEL auth:refresh:{accountId}:*; Redis SET auth:refresh:{accountId}:{newTokenId}",
        ],
        "ai_call": None,
    },

    "FN-AUTH-06": {
        "created_by": THU,
        "description_vi": "Trả thông tin người dùng đang đăng nhập (tài khoản, vai trò, hồ sơ sinh viên hoặc thông tin đơn vị) để Frontend dựng phiên và điều hướng.",
        "description_en": "Return the signed-in user's information (account, role, student profile or organization membership) so the Frontend can build the session and route the user.",
        "preconditions": [
            "PRE-1. Access token hợp lệ.",
            "PRE-2. Account tồn tại và chưa bị xóa mềm.",
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [{"name": "Authorization", "in": "header", "type": "string", "required": True, "rule": "Bearer <accessToken>", "desc": "Access token hợp lệ."}],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực access token; lấy accountId và role từ claim (BR-AUTH-002).",
            "2. SELECT Account (Email, Display_Name, Account_Role, Account_Status, Login_Provider, Is_Password_Change_Required). Không tìm thấy hoặc Account_Status khác ACTIVE thì trả ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING.",
            "3. Nếu Account_Role = STUDENT: SELECT StudentProfile (Student_Profile_ID, Student_Code, Full_Name, Major_ID) theo Account_ID.",
            "4. Nếu Account_Role = RECRUITER: SELECT OrganizationMember (Organization_Member_ID, Organization_ID, Member_Role) WHERE Account_ID = @accountId AND Is_Active = 1 AND Deleted_At IS NULL.",
            "5. Trả 200 với thông tin tài khoản và khối profile hoặc organization tương ứng; không trả Password_Hash hay dữ liệu nhạy cảm.",
        ],
        "steps_en": [
            "1. Authenticate the access token; read accountId and role from claims (BR-AUTH-002).",
            "2. SELECT Account (Email, Display_Name, Account_Role, Account_Status, Login_Provider, Is_Password_Change_Required). If not found or Account_Status is not ACTIVE return ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING.",
            "3. If Account_Role = STUDENT: SELECT StudentProfile (Student_Profile_ID, Student_Code, Full_Name, Major_ID) by Account_ID.",
            "4. If Account_Role = RECRUITER: SELECT OrganizationMember (Organization_Member_ID, Organization_ID, Member_Role) WHERE Account_ID = @accountId AND Is_Active = 1 AND Deleted_At IS NULL.",
            "5. Return 200 with the account data and the matching profile or organization block; never return Password_Hash or other sensitive data.",
        ],
        "success": {
            "status": 200, "message_vi": "Lấy thông tin người dùng thành công.", "message_en": "Current user retrieved.",
            "data_example": {"accountId": 12, "email": "tamnvm@fpt.edu.vn", "displayName": "Nguyễn Văn Minh Tâm", "role": "STUDENT",
                             "status": "ACTIVE", "loginProvider": "GOOGLE", "isPasswordChangeRequired": False,
                             "studentProfile": {"studentProfileId": 5, "studentCode": "SE170001", "fullName": "Nguyễn Văn Minh Tâm", "majorId": 3},
                             "organization": None},
            "data_fields": [
                {"name": "accountId", "type": "integer", "desc": "Account_ID."},
                {"name": "email", "type": "string", "desc": "Account.Email."},
                {"name": "displayName", "type": "string", "desc": "Account.Display_Name."},
                {"name": "role", "type": "string", "desc": "STUDENT, RECRUITER hoặc ADMIN."},
                {"name": "status", "type": "string", "desc": "ACTIVE, LOCKED hoặc PENDING."},
                {"name": "loginProvider", "type": "string", "desc": "GOOGLE hoặc FEID."},
                {"name": "isPasswordChangeRequired", "type": "boolean", "desc": "Cờ buộc đổi mật khẩu."},
                {"name": "studentProfile", "type": "object", "desc": "Chỉ với STUDENT: studentProfileId, studentCode, fullName, majorId."},
                {"name": "organization", "type": "object", "desc": "Chỉ với RECRUITER: organizationId, memberId, memberRole."},
            ],
        },
        "errors": [
            _e("ERR_UNAUTHORIZED", "Access token thiếu, hết hạn hoặc không hợp lệ.", "Access token missing, expired or invalid."),
            _e("ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", "Tài khoản không còn ACTIVE.", "The account is no longer ACTIVE."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT Account (Account_ID, Email, Display_Name, Account_Role, Account_Status, Login_Provider, Is_Password_Change_Required)",
            "SELECT StudentProfile (Student_Profile_ID, Student_Code, Full_Name, Major_ID) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "SELECT OrganizationMember (Organization_Member_ID, Organization_ID, Member_Role, Is_Active) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
        ],
        "ai_call": None,
    },
}
