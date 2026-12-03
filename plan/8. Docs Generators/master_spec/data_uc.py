# -*- coding: utf-8 -*-
"""data_uc.py - Dac ta chi tiet 15 truong Karl Wiegers cho 42 Use Case SmartOJT (song ngu VI/EN).

Nguon su that:
- ID, ten, actor, priority, phase, quan he: master_spec/catalog_uc.py
- Ham backend anh xa: master_spec/catalog_fn.py
- Ma BR chi tiet: generate_01_business_rules.py (78 BR)
- Tham so & trang thai: appendix_data_01.py (APPX_A, APPX_B)
- Luong nghiep vu: plan/3. Mainflows - Swimplane/README.md & plan/9. Usecase Diagram/README.md

Dung chung cho:
- generate_02_use_cases.py -> docs/02. Use Case Specification.docx (tieng Viet)
- generate_10_srs.py       -> docs/10. SRS: SmartOJT System.docx (tieng Anh)
"""

TAM = "Nguyễn Văn Minh Tâm (Tech Lead & BA)"
DATE_STD = "02/12/2026"


def _uc(
    diagram_label,
    desc_vi, desc_en,
    trig_vi, trig_en,
    pre_vi, pre_en,
    post_vi, post_en,
    nf_vi, nf_en,
    af_vi, af_en,
    exc_vi, exc_en,
    freq_vi, freq_en,
    brs,
    assump_vi, assump_en,
    other_vi="", other_en="",
    created_by=TAM, date_created=DATE_STD,
):
    return {
        "created_by": created_by,
        "date_created": date_created,
        "diagram_label": diagram_label,
        "description_vi": desc_vi,
        "description_en": desc_en,
        "trigger_vi": trig_vi,
        "trigger_en": trig_en,
        "preconditions_vi": list(pre_vi),
        "preconditions_en": list(pre_en),
        "postconditions_vi": list(post_vi),
        "postconditions_en": list(post_en),
        "normal_flow_vi": list(nf_vi),
        "normal_flow_en": list(nf_en),
        "alternative_flows_vi": list(af_vi),
        "alternative_flows_en": list(af_en),
        "exceptions_vi": list(exc_vi),
        "exceptions_en": list(exc_en),
        "frequency_vi": freq_vi,
        "frequency_en": freq_en,
        "brs": list(brs),
        "other_vi": other_vi,
        "other_en": other_en,
        "assumptions_vi": assump_vi,
        "assumptions_en": assump_en,
    }


UC_DETAILS = {
    # =========================================================================
    # COMMON USE CASES (UC-01, UC-38, UC-39, UC-41)
    # =========================================================================
    "UC-01": _uc(
        diagram_label="Log in",
        desc_vi="Use Case cha (abstract generalization) mô tả quy trình xác thực người dùng, duy trì phiên làm việc bằng JWT Access/Refresh Token và đăng xuất khỏi hệ thống SmartOJT. Hai phương thức đăng nhập cụ thể là Google OAuth 2.0 (UC-38) và FEID nội bộ (UC-39).",
        desc_en="Abstract parent use case describing user authentication, JWT access/refresh session management, and logout on SmartOJT. Concrete login specializations are Google OAuth 2.0 (UC-38) and internal FEID credentials (UC-39).",
        trig_vi="Người dùng truy cập tài nguyên yêu cầu xác thực, khởi tạo phiên làm việc hoặc yêu cầu làm mới/kết thúc phiên.",
        trig_en="A user accesses a protected resource, initiates a login session, or requests token refresh/logout.",
        pre_vi=[
            "PRE-1. Tài khoản người dùng đã được cấp bởi Quản trị viên (đối với sinh viên/Admin) hoặc đơn vị tiếp nhận đăng nhập Google lần đầu để đăng ký (UC-38).",
            "PRE-2. Trạng thái tài khoản không ở trạng thái bị khóa (LOCKED).",
        ],
        pre_en=[
            "PRE-1. The user account has been provisioned by an Admin (for students/Admins) or a recruiter authenticates via Google for organization registration (UC-38).",
            "PRE-2. The account is not manually locked (LOCKED).",
        ],
        post_vi=[
            "POST-1. Khi đăng nhập hoặc làm mới phiên thành công: người dùng sở hữu cặp Access Token (hiệu lực JWT_ACCESS_EXPIRY_MINUTES phút) và Refresh Token (hiệu lực JWT_REFRESH_EXPIRY_DAYS ngày).",
            "POST-2. Khi đăng xuất: Refresh Token hiện hành bị thu hồi khỏi bộ nhớ phiên, kết thúc phiên truy cập.",
        ],
        post_en=[
            "POST-1. On successful login or refresh: the user holds a valid Access Token (JWT_ACCESS_EXPIRY_MINUTES) and Refresh Token (JWT_REFRESH_EXPIRY_DAYS).",
            "POST-2. On logout: the active Refresh Token is revoked from session storage, terminating the session.",
        ],
        nf_vi=[
            ("1.0 Xác thực và quản lý phiên người dùng", [
                "1. Người dùng lựa chọn phương thức đăng nhập phù hợp với vai trò: Google OAuth 2.0 (UC-38) hoặc tài khoản FEID nội bộ (UC-39).",
                "2. Hệ thống kiểm tra danh tính, đối chiếu trạng thái tài khoản (BR-AUTH-002, BR-ADM-USR-002) và phát hành cặp Access Token và Refresh Token.",
                "3. Trong quá trình làm việc, khi Access Token hết hạn, hệ thống tiếp nhận Refresh Token hợp lệ để cấp lại cặp token mới và thu hồi Refresh Token cũ.",
                "4. Khi người dùng chọn đăng xuất, hệ thống thu hồi Refresh Token hiện tại và đóng phiên làm việc.",
            ]),
        ],
        nf_en=[
            ("1.0 Authenticate and manage user session", [
                "1. The user selects a role-appropriate authentication method: Google OAuth 2.0 (UC-38) or internal FEID credentials (UC-39).",
                "2. The system verifies identity, checks account status (BR-AUTH-002, BR-ADM-USR-002), and issues an Access Token and Refresh Token pair.",
                "3. During active usage, when the Access Token expires, the system accepts a valid Refresh Token to issue a rotated token pair.",
                "4. When the user logs out, the system revokes the active Refresh Token and terminates the session.",
            ]),
        ],
        af_vi=[
            ("1.1 Làm mới phiên tự động", [
                "1. Phiên người dùng gửi Refresh Token còn hiệu lực trước hoặc ngay khi Access Token hết hạn.",
                "2. Hệ thống xác thực Refresh Token, kiểm tra tài khoản vẫn đang ở trạng thái ACTIVE rồi phát hành Access Token mới.",
            ]),
        ],
        af_en=[
            ("1.1 Automatic session refresh", [
                "1. The client submits a valid Refresh Token when the Access Token expires.",
                "2. The system validates the Refresh Token, confirms the account remains ACTIVE, and issues a new Access Token.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Token hết hạn hoặc tài khoản bị khóa", [
                "1. Nếu Refresh Token hết hạn, đã bị thu hồi hoặc tài khoản bị chuyển sang LOCKED (BR-ADM-USR-002), hệ thống từ chối cấp phiên mới và yêu cầu đăng nhập lại.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Expired token or locked account", [
                "1. If the Refresh Token is expired, revoked, or the account is LOCKED (BR-ADM-USR-002), the system rejects renewal and requires re-authentication.",
            ]),
        ],
        freq_vi="Hàng ngày, mọi người dùng đã có tài khoản trong kỳ OJT.",
        freq_en="Daily, for all authenticated users throughout the OJT term.",
        brs=["BR-AUTH-001", "BR-AUTH-002", "BR-AUTH-007", "BR-AUTH-009", "BR-ADM-USR-002"],
        assump_vi="Dịch vụ lưu trữ phiên hoạt động ổn định; người dùng có kết nối mạng.",
        assump_en="Session storage is operational and users have network connectivity.",
    ),

    "UC-38": _uc(
        diagram_label="Log in with Google",
        desc_vi="Chuyên biệt hóa của UC-01 cho phép Sinh viên, Đơn vị tiếp nhận và Quản trị viên đăng nhập bằng Google OAuth 2.0. Trường hợp email doanh nghiệp chưa tồn tại trong hệ thống, luồng chuyển tiếp sang bước đăng ký hồ sơ Đơn vị tiếp nhận chờ Admin phê duyệt (BR-ADM-ORG-001).",
        desc_en="Specialization of UC-01 enabling Students, Recruiters, and Admins to log in via Google OAuth 2.0. If a recruiter email does not yet exist, the flow directs them to submit an organization registration pending Admin approval (BR-ADM-ORG-001).",
        trig_vi="Người dùng chọn đăng nhập bằng tài khoản Google.",
        trig_en="A user chooses to sign in using Google.",
        pre_vi=[
            "PRE-1. Người dùng có tài khoản Google hợp lệ; sinh viên sử dụng email thuộc miền ALLOWED_STUDENT_EMAIL_DOMAINS.",
            "PRE-2. Hệ thống không hỗ trợ tự đăng ký tài khoản sinh viên hoặc Admin; sinh viên phải đã được cấp danh sách từ FAP hoặc tài khoản tồn tại sẵn (BR-AUTH-009).",
        ],
        pre_en=[
            "PRE-1. The user has a valid Google account; students must use an email matching ALLOWED_STUDENT_EMAIL_DOMAINS.",
            "PRE-2. Self-registration is disabled for students and Admins; student accounts must exist from FAP provisioning (BR-AUTH-009).",
        ],
        post_vi=[
            "POST-1. Tài khoản hợp lệ được cấp JWT Access Token và Refresh Token; cập nhật dấu thời gian đăng nhập gần nhất.",
            "POST-2. Nếu là đơn vị tiếp nhận đăng ký mới: tạo tài khoản Account ở trạng thái PENDING, bản ghi Organization ở trạng thái PENDING và thành viên OWNER chờ Admin phê duyệt.",
        ],
        post_en=[
            "POST-1. Valid accounts receive JWT Access and Refresh Tokens; last-login metadata is updated.",
            "POST-2. For new recruiter registration: Account (PENDING), Organization (PENDING), and OrganizationMember (OWNER) records are created awaiting Admin approval.",
        ],
        nf_vi=[
            ("1.0 Đăng nhập bằng Google cho tài khoản đã tồn tại", [
                "1. Người dùng thực hiện xác thực với Google OAuth 2.0 và cấp mã định danh ID Token cho hệ thống.",
                "2. Hệ thống xác thực chữ ký ID Token với khóa công khai của Google và trích xuất địa chỉ email đã xác minh (BR-AUTH-001). (xem 1.0.E1)",
                "3. Hệ thống tra cứu tài khoản theo địa chỉ email duy nhất (BR-AUTH-009). (xem 1.1)",
                "4. Nếu tài khoản thuộc vai trò STUDENT, hệ thống kiểm tra miền email thuộc danh sách ALLOWED_STUDENT_EMAIL_DOMAINS (BR-AUTH-001). (xem 1.0.E2)",
                "5. Hệ thống kiểm tra trạng thái tài khoản là ACTIVE (BR-AUTH-002, BR-ADM-USR-002). (xem 1.0.E3)",
                "6. Hệ thống gắn định danh Google nếu là lần đầu liên kết, đặt lại bộ đếm đăng nhập sai và cấp cặp JWT Access/Refresh Token. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Sign in with Google for an existing account", [
                "1. The user authenticates with Google OAuth 2.0 and provides a verified Google ID Token.",
                "2. The system verifies the ID Token signature against Google public keys and extracts the verified email (BR-AUTH-001). (see 1.0.E1)",
                "3. The system looks up the unique account by email (BR-AUTH-009). (see 1.1)",
                "4. If the account role is STUDENT, the system verifies the email domain belongs to ALLOWED_STUDENT_EMAIL_DOMAINS (BR-AUTH-001). (see 1.0.E2)",
                "5. The system verifies the account status is ACTIVE (BR-AUTH-002, BR-ADM-USR-002). (see 1.0.E3)",
                "6. The system links the Google subject identifier on first use, resets failed login counters, and issues JWT Access/Refresh Tokens.",
            ]),
        ],
        af_vi=[
            ("1.1 Đăng ký Đơn vị tiếp nhận lần đầu khi email chưa có tài khoản", [
                "1. Tại bước 3, nếu email chưa tồn tại trong hệ thống và không thuộc luồng sinh viên tự đăng ký, hệ thống thông báo cần hoàn tất hồ sơ đơn vị tiếp nhận.",
                "2. Đại diện đơn vị cung cấp thông tin tổ chức (tên doanh nghiệp, mã số thuế, website, địa chỉ, thông tin người liên hệ).",
                "3. Hệ thống xác thực lại Google ID Token, tạo tài khoản Account ở trạng thái PENDING, tổ chức Organization ở trạng thái PENDING (BR-ADM-ORG-001) và thành viên OWNER.",
                "4. Hệ thống thông báo hồ sơ đơn vị đang chờ Phòng QHDN phê duyệt trước khi được đăng tin tuyển dụng (BR-07). Use case kết thúc.",
            ]),
        ],
        af_en=[
            ("1.1 First-time organization registration when email is unknown", [
                "1. At step 3, if no account matches the verified email, the system indicates organization registration is required.",
                "2. The recruiter representative provides organization details (name, tax code, website, address, contact information).",
                "3. The system re-verifies the Google ID Token and creates Account (PENDING), Organization (PENDING) (BR-ADM-ORG-001), and OrganizationMember (OWNER).",
                "4. The system informs the recruiter that Admin approval is required before posting jobs (BR-07).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Google ID Token không hợp lệ hoặc hết hạn", [
                "1. Hệ thống từ chối cấp phiên, thông báo lỗi xác thực Google và yêu cầu đăng nhập lại.",
            ]),
            ("1.0.E2 Email sinh viên sai miền quy định", [
                "1. Hệ thống từ chối đăng nhập và yêu cầu sử dụng đúng email Google Workspace của trường thuộc ALLOWED_STUDENT_EMAIL_DOMAINS (BR-AUTH-001).",
            ]),
            ("1.0.E3 Tài khoản đang PENDING hoặc bị LOCKED", [
                "1. Hệ thống từ chối cấp token (BR-AUTH-002); nếu PENDING thì thông báo chờ duyệt, nếu LOCKED thì hiển thị lý do khóa Lock_Reason (BR-ADM-USR-002).",
            ]),
            ("1.1.E1 Đơn vị hoặc email đã được đăng ký", [
                "1. Hệ thống từ chối tạo trùng bản ghi và hướng dẫn đăng nhập bằng tài khoản đã có hoặc liên hệ Phòng QHDN.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid or expired Google ID Token", [
                "1. The system rejects authentication and asks the user to retry Google sign-in.",
            ]),
            ("1.0.E2 Invalid student email domain", [
                "1. The system rejects login and prompts the student to use an allowed university email domain (ALLOWED_STUDENT_EMAIL_DOMAINS, BR-AUTH-001).",
            ]),
            ("1.0.E3 Account is PENDING or LOCKED", [
                "1. The system denies token issuance (BR-AUTH-002); displays pending approval status or Lock_Reason if locked (BR-ADM-USR-002).",
            ]),
            ("1.1.E1 Organization or email already registered", [
                "1. The system prevents duplicate registration and directs the user to log in or contact the OJT Office.",
            ]),
        ],
        freq_vi="Hàng ngày cho mọi vai trò; cao điểm đầu kỳ khi đơn vị tiếp nhận đăng ký mới.",
        freq_en="Daily across all roles; peaks at term start during recruiter onboarding.",
        brs=["BR-AUTH-001", "BR-AUTH-002", "BR-AUTH-007", "BR-AUTH-009", "BR-ADM-ORG-001", "BR-ADM-USR-002"],
        assump_vi="Google OAuth 2.0 Identity Provider hoạt động bình thường.",
        assump_en="Google OAuth 2.0 Identity Provider is reachable and operational.",
    ),

    "UC-39": _uc(
        diagram_label="Log in with FEID",
        desc_vi="Chuyên biệt hóa của UC-01 cho phép Sinh viên đăng nhập bằng tài khoản FEID nội bộ (tên đăng nhập là MSSV và mật khẩu băm BCrypt do Quản trị viên cấp qua UC-40). Áp dụng cơ chế khóa tạm khi nhập sai liên tiếp và bắt buộc đổi mật khẩu ở lần đăng nhập đầu tiên (UC-41).",
        desc_en="Specialization of UC-01 enabling Students to log in with internal FEID credentials (username = student code and BCrypt password issued by Admin in UC-40). Enforces temporary lockout after repeated failures and mandatory first-login password change (UC-41).",
        trig_vi="Sinh viên chọn đăng nhập bằng tài khoản FEID nội bộ.",
        trig_en="A student chooses to sign in using internal FEID credentials.",
        pre_vi=[
            "PRE-1. Sinh viên đã được Quản trị viên nhập từ FAP giả lập và cấp tài khoản FEID (UC-40), mật khẩu khởi tạo đã được gửi qua email trường.",
            "PRE-2. Tài khoản không trong thời gian khóa tạm do sai mật khẩu (Lockout_Ends_At) và không bị khóa thủ công (LOCKED).",
        ],
        pre_en=[
            "PRE-1. The student has been imported from simulated FAP and issued an FEID account (UC-40) with initial password sent via university email.",
            "PRE-2. The account is neither temporarily locked (Lockout_Ends_At) nor manually LOCKED.",
        ],
        post_vi=[
            "POST-1. Đăng nhập thành công: bộ đếm Failed_Login_Count đặt lại về 0, Lockout_Ends_At xóa về rỗng và cấp cặp JWT Access/Refresh Token.",
            "POST-2. Nếu Is_Password_Change_Required = 1, phiên được gắn cờ bắt buộc hoàn thành UC-41 trước khi gọi bất kỳ chức năng nghiệp vụ nào khác.",
        ],
        post_en=[
            "POST-1. On success: Failed_Login_Count is reset to 0, Lockout_Ends_At is cleared, and JWT Access/Refresh Tokens are issued.",
            "POST-2. If Is_Password_Change_Required = 1, the session enforces completion of UC-41 before any business operation is permitted.",
        ],
        nf_vi=[
            ("1.0 Đăng nhập bằng tài khoản FEID nội bộ", [
                "1. Sinh viên cung cấp tên đăng nhập FEID (mã số sinh viên) và mật khẩu.",
                "2. Hệ thống tra cứu tài khoản có Login_Provider = FEID theo Feid_Username (BR-AUTH-009). (xem 1.0.E1)",
                "3. Hệ thống kiểm tra trạng thái tài khoản Account_Status phải là ACTIVE (BR-AUTH-002, BR-ADM-USR-002). (xem 1.0.E2)",
                "4. Hệ thống kiểm tra thời điểm hiện tại có vượt qua Lockout_Ends_At hay chưa (BR-AUTH-013). (xem 1.0.E3)",
                "5. Hệ thống đối chiếu mật khẩu nhập vào với Password_Hash (BCrypt) (BR-AUTH-011). (xem 1.0.E1)",
                "6. Hệ thống đặt lại Failed_Login_Count = 0, Lockout_Ends_At = NULL, cập nhật dấu thời gian đăng nhập và phát hành cặp JWT Access/Refresh Token kèm trạng thái Is_Password_Change_Required.",
                "7. Nếu Is_Password_Change_Required = 1, hệ thống điều hướng sinh viên thực hiện UC-41 (Change password) trước khi truy cập các chức năng OJT (BR-AUTH-012). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Sign in with internal FEID credentials", [
                "1. The student provides their FEID username (student code) and password.",
                "2. The system looks up the account with Login_Provider = FEID by Feid_Username (BR-AUTH-009). (see 1.0.E1)",
                "3. The system verifies Account_Status is ACTIVE (BR-AUTH-002, BR-ADM-USR-002). (see 1.0.E2)",
                "4. The system verifies that current time is past Lockout_Ends_At if set (BR-AUTH-013). (see 1.0.E3)",
                "5. The system verifies the password against Password_Hash (BCrypt) (BR-AUTH-011). (see 1.0.E1)",
                "6. The system resets Failed_Login_Count = 0, clears Lockout_Ends_At, updates last login timestamp, and issues JWT tokens including Is_Password_Change_Required.",
                "7. If Is_Password_Change_Required = 1, the system directs the student to complete UC-41 before accessing business features (BR-AUTH-012).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Sai tên đăng nhập hoặc mật khẩu", [
                "1. Nếu tìm thấy tài khoản, hệ thống tăng Failed_Login_Count thêm 1; khi đạt LOGIN_MAX_FAILED_ATTEMPTS lần (mặc định 5), hệ thống đặt Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES phút (mặc định 15) mà không thay đổi Account_Status (BR-AUTH-013).",
                "2. Hệ thống trả thông báo sai thông tin đăng nhập chung (không tiết lộ tên đăng nhập có tồn tại hay không). Use case kết thúc.",
            ]),
            ("1.0.E2 Tài khoản bị khóa thủ công (LOCKED)", [
                "1. Hệ thống từ chối cấp phiên và hiển thị lý do khóa Lock_Reason (BR-ADM-USR-002).",
            ]),
            ("1.0.E3 Tài khoản đang trong thời gian khóa tạm", [
                "1. Hệ thống từ chối đăng nhập cho đến hết Lockout_Ends_At và thông báo thời điểm có thể thử lại (BR-AUTH-013).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid username or password", [
                "1. If the account exists, the system increments Failed_Login_Count; upon reaching LOGIN_MAX_FAILED_ATTEMPTS (default 5), sets Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES (default 15) without altering Account_Status (BR-AUTH-013).",
                "2. The system returns a generic invalid credentials error without disclosing username existence.",
            ]),
            ("1.0.E2 Account manually LOCKED", [
                "1. The system denies authentication and displays Lock_Reason (BR-ADM-USR-002).",
            ]),
            ("1.0.E3 Account temporarily locked out", [
                "1. The system rejects login until Lockout_Ends_At and shows the retry timestamp (BR-AUTH-013).",
            ]),
        ],
        freq_vi="Hàng ngày đối với sinh viên sử dụng tài khoản FEID nội bộ.",
        freq_en="Daily for students authenticating via internal FEID credentials.",
        brs=["BR-AUTH-002", "BR-AUTH-009", "BR-AUTH-011", "BR-AUTH-012", "BR-AUTH-013", "BR-ADM-USR-002"],
        assump_vi="Sinh viên đã nhận được mật khẩu khởi tạo qua email trường từ Quản trị viên.",
        assump_en="Students have received their initial FEID password via university email.",
    ),

    "UC-41": _uc(
        diagram_label="Change password",
        desc_vi="Cho phép người dùng có tài khoản FEID nội bộ chủ động đổi mật khẩu hoặc thực hiện đổi mật khẩu bắt buộc ở lần đăng nhập đầu tiên và sau khi được Quản trị viên đặt lại mật khẩu.",
        desc_en="Allows users with an internal FEID account to change their password voluntarily or complete the mandatory password change on first login and after an Admin password reset.",
        trig_vi="Người dùng truy cập chức năng đổi mật khẩu hoặc bị hệ thống điều hướng bắt buộc khi Is_Password_Change_Required = 1.",
        trig_en="The user initiates password change or is forcibly redirected when Is_Password_Change_Required = 1.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập thành công với tài khoản có Login_Provider = FEID (BR-AUTH-009).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with an account whose Login_Provider = FEID (BR-AUTH-009).",
        ],
        post_vi=[
            "POST-1. Mật khẩu mới được băm bằng BCrypt và lưu vào Password_Hash (BR-AUTH-011).",
            "POST-2. Cờ Is_Password_Change_Required được đặt về 0, mở khóa quyền truy cập toàn bộ các chức năng OJT cho sinh viên (BR-AUTH-012).",
        ],
        post_en=[
            "POST-1. The new password is hashed with BCrypt and stored in Password_Hash (BR-AUTH-011).",
            "POST-2. Is_Password_Change_Required is cleared to 0, unlocking access to all OJT features (BR-AUTH-012).",
        ],
        nf_vi=[
            ("1.0 Đổi mật khẩu tài khoản FEID", [
                "1. Người dùng cung cấp mật khẩu hiện tại, mật khẩu mới và xác nhận mật khẩu mới.",
                "2. Hệ thống kiểm tra tài khoản thuộc loại Login_Provider = FEID và xác thực mật khẩu hiện tại khớp với Password_Hash hiện lưu. (xem 1.0.E1)",
                "3. Hệ thống kiểm tra mật khẩu mới đạt độ dài tối thiểu FEID_PASSWORD_MIN_LENGTH ký tự (mặc định 8), gồm cả chữ cái và chữ số, và khác mật khẩu hiện tại (BR-AUTH-011, BR-AUTH-012). (xem 1.0.E2)",
                "4. Hệ thống băm mật khẩu mới bằng BCrypt, cập nhật Password_Hash và đặt Is_Password_Change_Required = 0.",
                "5. Hệ thống xác nhận đổi mật khẩu thành công và cho phép người dùng tiếp tục sử dụng hệ thống. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Change FEID account password", [
                "1. The user provides the current password, new password, and confirmation.",
                "2. The system verifies Login_Provider = FEID and validates the current password against stored Password_Hash. (see 1.0.E1)",
                "3. The system validates that the new password has at least FEID_PASSWORD_MIN_LENGTH characters (default 8), contains both letters and digits, and differs from the current password (BR-AUTH-011, BR-AUTH-012). (see 1.0.E2)",
                "4. The system computes the BCrypt hash, updates Password_Hash, and sets Is_Password_Change_Required = 0.",
                "5. The system confirms success and allows full access to OJT features.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Mật khẩu hiện tại không đúng hoặc tài khoản dùng Google", [
                "1. Hệ thống từ chối cập nhật, giữ nguyên mật khẩu cũ và yêu cầu kiểm tra lại.",
            ]),
            ("1.0.E2 Mật khẩu mới không đạt chuẩn bảo mật", [
                "1. Hệ thống thông báo chi tiết tiêu chí chưa đạt (độ dài tối thiểu, chữ cái, chữ số, trùng mật khẩu cũ) và yêu cầu nhập lại.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Incorrect current password or Google account", [
                "1. The system rejects the update, preserves the existing hash, and requests re-entry.",
            ]),
            ("1.0.E2 New password violates complexity policy", [
                "1. The system specifies the unmet policy rule (minimum length, letters, digits, or reuse of current password) and asks for a valid password.",
            ]),
        ],
        freq_vi="Ít nhất 1 lần cho mỗi sinh viên sử dụng FEID ở đầu kỳ OJT hoặc sau khi được đặt lại mật khẩu.",
        freq_en="At least once per FEID student at term start or after an Admin password reset.",
        brs=["BR-AUTH-009", "BR-AUTH-011", "BR-AUTH-012"],
        assump_vi="Sinh viên nhớ mật khẩu hiện tại (hoặc mật khẩu khởi tạo từ email trường).",
        assump_en="The student knows their current or Admin-issued initial password.",
    ),

    # =========================================================================
    # STUDENT USE CASES (UC-02 .. UC-15)
    # =========================================================================
    "UC-02": _uc(
        diagram_label="Manage CV",
        desc_vi="Cho phép Sinh viên tải lên CV định dạng PDF đúng chuẩn đặt tên, xem danh sách CV cá nhân, xem lại bản gốc qua đường dẫn ký tạm và xóa mềm CV không còn sử dụng mà không làm ảnh hưởng các đơn ứng tuyển đã nộp.",
        desc_en="Enables Students to upload standardized PDF CVs, list personal CVs, preview original PDFs via temporary signed URLs, and soft-delete unused CVs without affecting submitted applications.",
        trig_vi="Sinh viên truy cập kho CV cá nhân để bổ sung, kiểm tra hoặc dọn dẹp CV phục vụ ứng tuyển OJT.",
        trig_en="A student accesses their CV repository to upload, inspect, or clean up CVs for OJT applications.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT và hoàn tất đổi mật khẩu bắt buộc (nếu có).",
            "PRE-2. Dịch vụ lưu trữ tệp riêng tư và dịch vụ trích xuất kỹ năng AI khả dụng.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT and has completed mandatory password change if required.",
            "PRE-2. Private file storage and AI skill-indexing services are reachable.",
        ],
        post_vi=[
            "POST-1. Khi tải lên thành công: tệp PDF được lưu trên kho lưu trữ riêng tư, bản ghi CV mới được tạo kèm danh sách kỹ năng trích xuất và chỉ mục vector (nếu AI khả dụng).",
            "POST-2. Khi xóa mềm: trường Deleted_At của CV được đánh dấu; các đơn ứng tuyển đã gắn CV trước đó vẫn giữ nguyên liên kết tới bản gốc (BR-STU-CV-003).",
        ],
        post_en=[
            "POST-1. On upload: the PDF is stored in private storage, a new CV record is persisted with extracted skills and vector index (when AI is available).",
            "POST-2. On soft delete: CV.Deleted_At is stamped; previously submitted applications retain intact references to the original CV (BR-STU-CV-003).",
        ],
        nf_vi=[
            ("1.0 Tải lên CV PDF mới", [
                "1. Sinh viên chọn tệp CV từ thiết bị cá nhân để tải lên hệ thống.",
                "2. Hệ thống kiểm tra tệp có định dạng application/pdf, dung lượng lớn hơn 0 và không vượt quá MAX_CV_FILE_SIZE_MB (mặc định 10 MB) (BR-STU-CV-001). (xem 1.0.E1)",
                "3. Hệ thống kiểm tra tên tệp tuân thủ mẫu chuẩn CV_FILENAME_PATTERN (mặc định MSSV_HỌ VÀ TÊN viết hoa) (BR-STU-CV-002). (xem 1.0.E1)",
                "4. Hệ thống tải tệp lên kho lưu trữ riêng tư và tạo bản ghi CV gắn với Student_Profile_ID của sinh viên (BR-AUTH-003). (xem 1.0.E2)",
                "5. Hệ thống che thông tin định danh cá nhân (BR-AI-PII-001) và gửi nội dung CV cho dịch vụ AI để trích xuất kỹ năng (CV_Skill) và lập chỉ mục vector phục vụ CV Coach và Matching. (xem 1.0.E3)",
                "6. Hệ thống hiển thị bản CV mới trong danh sách CV cá nhân. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Upload a new PDF CV", [
                "1. The student selects a CV file from their device for upload.",
                "2. The system verifies MIME type application/pdf and file size > 0 and <= MAX_CV_FILE_SIZE_MB (default 10 MB) (BR-STU-CV-001). (see 1.0.E1)",
                "3. The system validates the filename against CV_FILENAME_PATTERN (default uppercase STUDENTCODE_FULLNAME) (BR-STU-CV-002). (see 1.0.E1)",
                "4. The system stores the PDF in private object storage and creates a CV record owned by the student (BR-AUTH-003). (see 1.0.E2)",
                "5. The system masks PII (BR-AI-PII-001) and invokes the AI service to extract skills (CV_Skill) and create a vector index. (see 1.0.E3)",
                "6. The system displays the newly created CV in the student's CV list.",
            ]),
        ],
        af_vi=[
            ("1.1 Xem danh sách và xem bản gốc CV", [
                "1. Sinh viên xem danh sách các CV chưa bị xóa mềm của chính mình (BR-AUTH-003).",
                "2. Khi sinh viên chọn xem một CV, hệ thống kiểm tra quyền sở hữu và cấp đường dẫn ký tạm có thời hạn SIGNED_URL_TTL_SECONDS giây để mở tệp PDF gốc (BR-AUTH-005).",
            ]),
            ("1.2 Xóa mềm CV cá nhân", [
                "1. Sinh viên chọn xóa một CV trong danh sách cá nhân.",
                "2. Hệ thống kiểm tra quyền sở hữu (BR-AUTH-003) và đánh dấu Deleted_At cho bản ghi CV.",
                "3. Các đơn ứng tuyển đã đính kèm CV này trước đó vẫn bảo toàn khả năng xem bản gốc cho sinh viên và đơn vị tiếp nhận liên quan (BR-STU-CV-003).",
            ]),
        ],
        af_en=[
            ("1.1 List CVs and view original PDF", [
                "1. The student retrieves their non-deleted CVs (BR-AUTH-003).",
                "2. When viewing a CV, the system verifies ownership and issues a short-lived signed URL valid for SIGNED_URL_TTL_SECONDS seconds (BR-AUTH-005).",
            ]),
            ("1.2 Soft-delete personal CV", [
                "1. The student requests deletion of a CV from their list.",
                "2. The system verifies ownership (BR-AUTH-003) and sets CV.Deleted_At.",
                "3. Previously submitted applications referencing this CV retain access to the original file (BR-STU-CV-003).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Định dạng, dung lượng hoặc tên tệp không hợp lệ", [
                "1. Hệ thống từ chối tải lên, nêu rõ quy chuẩn PDF <= MAX_CV_FILE_SIZE_MB hoặc mẫu tên MSSV_HỌ VÀ TÊN cần sửa (BR-STU-CV-001, BR-STU-CV-002).",
            ]),
            ("1.0.E2 Kho lưu trữ tệp không khả dụng", [
                "1. Hệ thống hủy thao tác, không tạo bản ghi CV thiếu tệp và thông báo thử lại sau.",
            ]),
            ("1.0.E3 Dịch vụ AI trích xuất kỹ năng tạm gián đoạn", [
                "1. Hệ thống vẫn hoàn tất lưu bản ghi CV PDF và đánh dấu chưa lập chỉ mục AI để xử lý bổ sung sau, không làm mất tệp CV của sinh viên (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid file format, size, or filename", [
                "1. The system rejects upload and specifies the required PDF <= MAX_CV_FILE_SIZE_MB or naming pattern constraint (BR-STU-CV-001, BR-STU-CV-002).",
            ]),
            ("1.0.E2 File storage unavailable", [
                "1. The system aborts without creating an orphan CV record and asks the user to retry later.",
            ]),
            ("1.0.E3 AI skill-indexing unavailable", [
                "1. The system still persists the PDF CV record without blocking upload and logs pending indexing for fallback resilience (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="1–3 lần mỗi sinh viên ở đầu kỳ OJT và khi cập nhật CV.",
        freq_en="1–3 times per student at term start and upon CV updates.",
        brs=["BR-STU-CV-001", "BR-STU-CV-002", "BR-STU-CV-003", "BR-AUTH-003", "BR-AUTH-005", "BR-AI-PII-001", "BR-AI-FLB-001"],
        assump_vi="Sinh viên chuẩn bị sẵn tệp CV xuất dưới dạng PDF đọc được văn bản.",
        assump_en="The student has prepared a text-readable PDF CV.",
    ),

    "UC-03": _uc(
        diagram_label="Manage profile",
        desc_vi="Cho phép Sinh viên xem và cập nhật thông tin hồ sơ cá nhân (chuyên ngành, GPA, trình độ ngoại ngữ, chứng chỉ, đường dẫn GitHub/LinkedIn) đồng thời theo dõi trạng thái điều kiện tham gia OJT do hệ thống đồng bộ từ FAP.",
        desc_en="Enables Students to view and update personal profile details (major, GPA, foreign languages, certificates, GitHub/LinkedIn URLs) and inspect their OJT eligibility status synced from FAP.",
        trig_vi="Sinh viên mở trang hồ sơ cá nhân sau khi đăng nhập hoặc trước khi tìm kiếm vị trí ứng tuyển.",
        trig_en="A student opens their profile page after login or prior to applying for positions.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT.",
        ],
        post_vi=[
            "POST-1. Thông tin cá nhân do sinh viên tự khai báo được cập nhật; các trường điều kiện OJT từ FAP (số tín chỉ tích lũy, tình trạng Orientation, trạng thái TermEnrollment) được giữ nguyên chế độ chỉ đọc.",
        ],
        post_en=[
            "POST-1. Self-reported student profile fields are updated; FAP-synced eligibility attributes (credit completion, orientation attendance, TermEnrollment status) remain read-only.",
        ],
        nf_vi=[
            ("1.0 Xem và cập nhật hồ sơ sinh viên", [
                "1. Sinh viên yêu cầu xem thông tin hồ sơ cá nhân và điều kiện tham gia kỳ OJT hiện tại.",
                "2. Hệ thống truy xuất thông tin StudentProfile, danh mục ngành Major và bản ghi TermEnrollment của kỳ OJT hiện tại thuộc chính tài khoản sinh viên (BR-AUTH-003, BR-ADM-ELG-001).",
                "3. Hệ thống hiển thị thông tin cá nhân cùng trạng thái điều kiện OJT (ELIGIBLE / INELIGIBLE / ACTIVE / PLACED) và ghi chú Eligibility_Note nếu chưa đạt (BR-STU-ELG-001).",
                "4. Sinh viên chỉnh sửa các trường thông tin cá nhân cho phép (GPA, ngoại ngữ, chứng chỉ, liên kết GitHub/LinkedIn, số điện thoại) và xác nhận lưu.",
                "5. Hệ thống kiểm tra tính hợp lệ của dữ liệu (thang điểm GPA, định dạng liên kết, mã ngành thuộc danh mục chuẩn Major), lưu cập nhật và thông báo thành công. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View and update student profile", [
                "1. The student requests to view their profile and current OJT term eligibility status.",
                "2. The system retrieves StudentProfile, Major, and current TermEnrollment data belonging strictly to the authenticated student (BR-AUTH-003, BR-ADM-ELG-001).",
                "3. The system presents profile fields alongside OJT eligibility status (ELIGIBLE / INELIGIBLE / ACTIVE / PLACED) and Eligibility_Note when ineligible (BR-STU-ELG-001).",
                "4. The student edits permitted profile fields (GPA, languages, certificates, GitHub/LinkedIn URLs, phone) and submits changes.",
                "5. The system validates field constraints (GPA range, valid URLs, active Major ID), persists updates, and confirms completion.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Dữ liệu hồ sơ không hợp lệ", [
                "1. Hệ thống từ chối lưu khi GPA ngoài khoảng hợp lệ hoặc mã ngành không tồn tại trong danh mục và thông báo lỗi cụ thể.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid profile input", [
                "1. The system rejects invalid GPA ranges or unknown Major IDs and prompts correction.",
            ]),
        ],
        freq_vi="1–2 lần mỗi sinh viên trong kỳ OJT.",
        freq_en="1–2 times per student per OJT term.",
        brs=["BR-AUTH-003", "BR-ADM-ELG-001", "BR-STU-ELG-001", "BR-ADM-CAT-001"],
        assump_vi="Danh sách sinh viên đủ điều kiện từ FAP đã được Quản trị viên nhập vào kỳ hiện tại.",
        assump_en="Eligible student records from FAP have been imported for the current OJT term.",
    ),

    "UC-04": _uc(
        diagram_label="Search & filter positions",
        desc_vi="Cho phép Sinh viên tìm kiếm theo từ khóa và lọc danh sách các vị trí thực tập OJT đang được công bố và còn hạn nộp trong kỳ hiện tại theo ngành học, kỹ năng, doanh nghiệp, hình thức làm việc và chế độ trợ cấp.",
        desc_en="Enables Students to search by keyword and filter published, non-expired OJT job postings in the current term by major, skills, organization, work mode, and allowance availability.",
        trig_vi="Sinh viên tìm kiếm cơ hội thực tập phù hợp trong kỳ OJT hiện tại.",
        trig_en="A student searches for suitable OJT positions in the current term.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT.",
            "PRE-2. Hệ thống có kỳ OJT hiện tại (Is_Current = 1) và có các tin tuyển dụng ở trạng thái PUBLISHED.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT.",
            "PRE-2. A current OJT term (Is_Current = 1) exists with PUBLISHED postings.",
        ],
        post_vi=[
            "POST-1. Sinh viên nhận được danh sách vị trí phân trang thỏa điều kiện lọc, hiển thị kèm số chỉ tiêu còn lại được tính động và hạn nộp hồ sơ.",
        ],
        post_en=[
            "POST-1. The student receives a paginated list of matching postings showing dynamically computed remaining quota and application deadlines.",
        ],
        nf_vi=[
            ("1.0 Tìm kiếm và lọc vị trí OJT", [
                "1. Sinh viên nhập từ khóa tìm kiếm hoặc chọn các bộ lọc (chuyên ngành, kỹ năng, doanh nghiệp, hình thức làm việc onsite/hybrid/remote, có trợ cấp hay không).",
                "2. Hệ thống truy vấn các tin tuyển dụng thuộc kỳ OJT hiện tại có Posting_Status = PUBLISHED và Deadline_At >= Now() thuộc các đơn vị có Approval_Status = APPROVED (BR-STU-SRC-001).",
                "3. Với mỗi tin thỏa điều kiện, hệ thống tính động chỉ tiêu còn lại theo công thức Quota_Count - COUNT(Offer ở trạng thái OFFERED hoặc ACCEPTED) (BR-STU-SRC-002, BR-ADM-REP-001).",
                "4. Hệ thống trả về kết quả phân trang theo tiêu chí sắp xếp (hạn nộp gần nhất, mới nhất hoặc nhiều chỉ tiêu còn lại). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Search and filter OJT positions", [
                "1. The student enters search keywords or selects filters (major, skills, organization, work mode, allowance availability).",
                "2. The system queries postings in the current term with Posting_Status = PUBLISHED, Deadline_At >= Now(), and approved organizations (BR-STU-SRC-001).",
                "3. For each posting, the system dynamically calculates remaining quota as Quota_Count - COUNT(Offer in OFFERED or ACCEPTED) (BR-STU-SRC-002, BR-ADM-REP-001).",
                "4. The system returns paginated results ordered by the selected sort criterion.",
            ]),
        ],
        af_vi=[
            ("1.1 Không có tin phù hợp bộ lọc", [
                "1. Nếu không tìm thấy vị trí nào thỏa mãn, hệ thống trả về danh sách rỗng kèm gợi ý nới lỏng bộ lọc.",
            ]),
        ],
        af_en=[
            ("1.1 No matching postings", [
                "1. If no postings match the criteria, the system returns an empty list and suggests relaxing filters.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Tham số lọc hoặc phân trang không hợp lệ", [
                "1. Hệ thống từ chối truy vấn và yêu cầu giá trị trang/kích thước trang hợp lệ.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid filter or pagination parameters", [
                "1. The system rejects invalid page/pageSize parameters and asks for valid inputs.",
            ]),
        ],
        freq_vi="Thường xuyên hàng ngày trong giai đoạn mở cổng đăng ký OJT.",
        freq_en="Frequently daily during the OJT application window.",
        brs=["BR-STU-SRC-001", "BR-STU-SRC-002", "BR-ADM-REP-001"],
        assump_vi="Các đơn vị tiếp nhận đã được Admin duyệt và công bố tin tuyển dụng.",
        assump_en="Approved organizations have published active job postings.",
    ),

    "UC-05": _uc(
        diagram_label="View position details",
        desc_vi="Cho phép người dùng xem thông tin chi tiết của một vị trí tuyển dụng OJT gồm mô tả công việc, yêu cầu kỹ năng/ngành học, quyền lợi trợ cấp, thông tin đơn vị tiếp nhận, chỉ tiêu còn lại thực tế và thời gian đếm ngược đến hạn nộp.",
        desc_en="Enables users to inspect full details of a job posting, including job description, skill/major requirements, allowance terms, organization profile, real-time remaining quota, and deadline countdown.",
        trig_vi="Sinh viên (hoặc người dùng được phép) chọn một vị trí từ danh sách để xem chi tiết.",
        trig_en="A student (or authorized user) selects a job posting to view its full details.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập; nếu là Sinh viên, vị trí phải ở trạng thái PUBLISHED (BR-STU-SRC-001).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated; for Students, the posting must be PUBLISHED (BR-STU-SRC-001).",
        ],
        post_vi=[
            "POST-1. Thông tin chi tiết vị trí, chỉ tiêu còn lại tính động và thời hạn nộp hồ sơ được hiển thị đầy đủ.",
        ],
        post_en=[
            "POST-1. Full posting specifications, dynamically calculated remaining quota, and deadline countdown are displayed.",
        ],
        nf_vi=[
            ("1.0 Xem chi tiết vị trí tuyển dụng", [
                "1. Người dùng yêu cầu xem chi tiết một vị trí tuyển dụng theo mã định danh vị trí.",
                "2. Hệ thống kiểm tra sự tồn tại của vị trí và phạm vi quyền xem theo vai trò (Sinh viên chỉ xem tin PUBLISHED; Đơn vị tiếp nhận chỉ xem tin của đơn vị mình; Admin xem mọi tin) (BR-STU-SRC-001, BR-AUTH-004). (xem 1.0.E1)",
                "3. Hệ thống tính động chỉ tiêu còn lại bằng Quota_Count - COUNT(Offer OFFERED/ACCEPTED) và thời gian còn lại tới Deadline_At (BR-STU-SRC-002).",
                "4. Hệ thống trả về đầy đủ mô tả công việc, ngành học phù hợp, kỹ năng yêu cầu, mức trợ cấp (nếu Has_Allowance = 1), thông tin doanh nghiệp và trạng thái còn nhận đơn hay không. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View job posting details", [
                "1. The user requests full details of a specific job posting.",
                "2. The system verifies posting existence and role-based visibility (Students see PUBLISHED postings; Recruiters see their own organization's postings; Admins see all) (BR-STU-SRC-001, BR-AUTH-004). (see 1.0.E1)",
                "3. The system dynamically computes remaining quota as Quota_Count - COUNT(Offer OFFERED/ACCEPTED) and time remaining until Deadline_At (BR-STU-SRC-002).",
                "4. The system presents job description, majors, skills, allowance info, organization summary, and application availability.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Không tìm thấy vị trí hoặc không có quyền truy cập", [
                "1. Hệ thống từ chối hiển thị khi tin chưa được công bố đối với sinh viên hoặc không thuộc tổ chức của nhà tuyển dụng.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Posting not found or unauthorized", [
                "1. The system denies access if the posting is unpublished for students or belongs to another organization for recruiters.",
            ]),
        ],
        freq_vi="Thường xuyên trước khi sinh viên sử dụng CV Coach (UC-13) hoặc nộp đơn (UC-06).",
        freq_en="Frequently prior to invoking CV Coach (UC-13) or applying (UC-06).",
        brs=["BR-STU-SRC-001", "BR-STU-SRC-002", "BR-AUTH-004", "BR-ADM-REP-001"],
        assump_vi="Số lượng Offer giữ chỗ được cập nhật nhất quán trong cơ sở dữ liệu.",
        assump_en="Held offer counts are consistently stored in the database.",
    ),

    "UC-06": _uc(
        diagram_label="Apply to position",
        desc_vi="Cho phép Sinh viên đủ điều kiện chọn một CV PDF đã tải lên để nộp đơn ứng tuyển vào vị trí đang mở. Use Case bắt buộc bao gồm UC-12 (Validate deadline & quota) và có thể được mở rộng tùy chọn bởi UC-13 (Pre-Apply CV Coach with AI).",
        desc_en="Enables eligible Students to select an uploaded PDF CV and submit an application to an open position. Mandatory inclusion of UC-12 (Validate deadline & quota), optionally extended by UC-13 (Pre-Apply CV Coach with AI).",
        trig_vi="Sinh viên chọn nộp đơn vào một vị trí OJT đang mở.",
        trig_en="A student chooses to apply for an open OJT position.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT và sở hữu ít nhất một CV chưa bị xóa mềm.",
            "PRE-2. Nếu muốn, sinh viên đã chạy hoặc kích hoạt UC-13 (Pre-Apply CV Coach) để soát CV trước khi nộp.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT and owns at least one active (non-deleted) CV.",
            "PRE-2. Optionally, the student may invoke UC-13 (Pre-Apply CV Coach) before submitting.",
        ],
        post_vi=[
            "POST-1. Một bản ghi Application được tạo ở trạng thái SUBMITTED gắn cố định với phiên bản CV đã chọn.",
            "POST-2. Một bản ghi bất biến được thêm vào ApplicationStatusHistory và trạng thái TermEnrollment chuyển sang ACTIVE nếu trước đó là ELIGIBLE (C-08).",
        ],
        post_en=[
            "POST-1. An Application record is created in SUBMITTED status bound to the selected CV snapshot.",
            "POST-2. An immutable ApplicationStatusHistory entry is logged and TermEnrollment transitions from ELIGIBLE to ACTIVE (C-08).",
        ],
        nf_vi=[
            ("1.0 Nộp đơn ứng tuyển vào vị trí OJT", [
                "1. Sinh viên chọn vị trí ứng tuyển, chọn một CV thuộc quyền sở hữu của mình (BR-AUTH-003) và nhập lời nhắn ứng tuyển (nếu có).",
                "2. (Tùy chọn mở rộng UC-13) Sinh viên có thể chạy Pre-Apply CV Coach để tham khảo mức độ khớp trước khi xác nhận nộp.",
                "3. Hệ thống thực hiện UC-12 (Validate deadline & quota) trong giao dịch khóa dữ liệu để kiểm tra điều kiện OJT của sinh viên, mốc đăng ký kỳ, trạng thái đơn vị, hạn nộp và chỉ tiêu còn lại. (xem 1.0.E1, 1.0.E2)",
                "4. Hệ thống kiểm tra sinh viên chưa từng nộp đơn cho chính vị trí này trong kỳ (BR-STU-APP-001) và số đơn đang ở trạng thái hoạt động chưa đạt ngưỡng MAX_CONCURRENT_APPLICATIONS (BR-STU-APP-002). (xem 1.0.E3, 1.0.E4)",
                "5. Hệ thống tạo đơn Application ở trạng thái SUBMITTED, ghi dòng lịch sử trạng thái đầu tiên vào ApplicationStatusHistory (BR-STU-APP-004), cập nhật TermEnrollment sang ACTIVE nếu đang ở ELIGIBLE và gửi thông báo xác nhận. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Submit application to an OJT position", [
                "1. The student selects the target position, chooses one of their own active CVs (BR-AUTH-003), and optionally adds a cover note.",
                "2. (Optional extension UC-13) The student may run Pre-Apply CV Coach to inspect fit and missing skills prior to submission.",
                "3. The system executes UC-12 (Validate deadline & quota) within a locked transaction to verify student eligibility, term window, organization approval, deadline, and remaining quota. (see 1.0.E1, 1.0.E2)",
                "4. The system verifies no duplicate application exists for this posting (BR-STU-APP-001) and active applications are below MAX_CONCURRENT_APPLICATIONS (BR-STU-APP-002). (see 1.0.E3, 1.0.E4)",
                "5. The system inserts the Application in SUBMITTED status, writes the initial ApplicationStatusHistory record (BR-STU-APP-004), transitions TermEnrollment to ACTIVE if ELIGIBLE, and dispatches confirmation notifications.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Sinh viên không đủ điều kiện OJT hoặc đã chốt vị trí", [
                "1. Từ UC-12: nếu sinh viên có trạng thái INELIGIBLE, đã PLACED (BR-STU-OFR-002) hoặc ngoài thời gian đăng ký kỳ (BR-ADM-TRM-002), hệ thống từ chối tạo đơn và hiển thị lý do.",
            ]),
            ("1.0.E2 Tin tuyển dụng đã đóng, quá hạn hoặc hết chỉ tiêu", [
                "1. Từ UC-12: hệ thống từ chối nhận đơn theo BR-STU-APP-003 và cập nhật trạng thái tin.",
            ]),
            ("1.0.E3 Đã nộp đơn vào vị trí này trước đó", [
                "1. Hệ thống từ chối tạo đơn trùng (BR-STU-APP-001) và dẫn sinh viên tới đơn hiện có.",
            ]),
            ("1.0.E4 Đạt giới hạn số đơn đang hoạt động đồng thời", [
                "1. Hệ thống từ chối nộp thêm khi số đơn hoạt động >= MAX_CONCURRENT_APPLICATIONS (BR-STU-APP-002) và hướng dẫn theo dõi hoặc rút đơn hiện tại nếu cần.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Ineligible student, already placed, or registration window closed", [
                "1. From UC-12: if the student is INELIGIBLE, already PLACED (BR-STU-OFR-002), or outside TermMilestone window (BR-ADM-TRM-002), submission is rejected with reason.",
            ]),
            ("1.0.E2 Posting closed, expired, or no remaining quota", [
                "1. From UC-12: the system rejects the application per BR-STU-APP-003.",
            ]),
            ("1.0.E3 Duplicate application to the same posting", [
                "1. The system prevents duplicate applications (BR-STU-APP-001) and directs to the existing application.",
            ]),
            ("1.0.E4 Maximum concurrent applications reached", [
                "1. The system rejects submission when active applications >= MAX_CONCURRENT_APPLICATIONS (BR-STU-APP-002).",
            ]),
        ],
        freq_vi="1–3 lần mỗi sinh viên trong kỳ OJT (tùy giá trị MAX_CONCURRENT_APPLICATIONS).",
        freq_en="1–3 times per student per OJT term (depending on MAX_CONCURRENT_APPLICATIONS).",
        brs=["BR-STU-ELG-001", "BR-STU-APP-001", "BR-STU-APP-002", "BR-STU-APP-003", "BR-STU-APP-004", "BR-STU-OFR-002", "BR-ADM-TRM-002", "BR-POL-TRK-001"],
        assump_vi="Mỗi sinh viên chỉ tham gia duy nhất một lộ trình OJT trong kỳ (BR-POL-TRK-001).",
        assump_en="Each student participates in only one OJT track per term (BR-POL-TRK-001).",
    ),

    "UC-07": _uc(
        diagram_label="Track application status",
        desc_vi="Cho phép Sinh viên theo dõi danh sách toàn bộ đơn ứng tuyển của mình, xem dòng thời gian chuyển đổi trạng thái chi tiết của từng đơn và chủ động rút đơn khi đơn chưa chốt hoặc chưa kết thúc.",
        desc_en="Enables Students to view all their submitted applications, inspect the immutable status history timeline of each application, and withdraw an active application before finalization.",
        trig_vi="Sinh viên kiểm tra tiến độ xử lý hồ sơ hoặc muốn rút một đơn đang hoạt động.",
        trig_en="A student checks application progress or decides to withdraw an active application.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT.",
        ],
        post_vi=[
            "POST-1. Nếu xem: hệ thống hiển thị trạng thái hiện tại và toàn bộ lịch sử chuyển trạng thái bất biến.",
            "POST-2. Nếu rút đơn: đơn chuyển sang WITHDRAWN, ghi ApplicationStatusHistory và hoàn trả TermEnrollment về ELIGIBLE nếu không còn đơn hoạt động nào khác.",
        ],
        post_en=[
            "POST-1. When viewing: current status and full immutable ApplicationStatusHistory timeline are displayed.",
            "POST-2. When withdrawing: Application becomes WITHDRAWN, ApplicationStatusHistory is logged, and TermEnrollment reverts to ELIGIBLE if no active applications remain.",
        ],
        nf_vi=[
            ("1.0 Theo dõi danh sách và dòng thời gian đơn ứng tuyển", [
                "1. Sinh viên yêu cầu xem danh sách đơn ứng tuyển của bản thân.",
                "2. Hệ thống truy xuất các đơn thuộc về sinh viên đó (BR-AUTH-003) kèm thông tin vị trí, doanh nghiệp và trạng thái mới nhất (SUBMITTED, UNDER_REVIEW, SHORTLISTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED/FAILED, OFFERED, ACCEPTED, REJECTED, WITHDRAWN, VOIDED, EXPIRED).",
                "3. Sinh viên chọn một đơn cụ thể để xem dòng thời gian chi tiết.",
                "4. Hệ thống trả về chuỗi mốc thời gian bất biến từ ApplicationStatusHistory (trạng thái cũ, trạng thái mới, tác nhân thực hiện, lý do, thời điểm) (BR-STU-APP-004) cùng lịch phỏng vấn hoặc Offer liên quan nếu có. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Track applications and status timeline", [
                "1. The student requests their list of submitted applications.",
                "2. The system retrieves applications owned by the student (BR-AUTH-003) with position, organization, and latest status.",
                "3. The student selects a specific application to view its detailed timeline.",
                "4. The system returns the immutable chronological sequence from ApplicationStatusHistory (old status, new status, actor, reason, timestamp) (BR-STU-APP-004) along with linked interview or offer summaries.",
            ]),
        ],
        af_vi=[
            ("1.1 Rút đơn ứng tuyển chủ động", [
                "1. Sinh viên yêu cầu rút một đơn đang ở trạng thái hoạt động và nhập lý do (tùy chọn).",
                "2. Hệ thống kiểm tra quyền sở hữu (BR-AUTH-003) và xác nhận đơn chưa chuyển sang ACCEPTED hoặc trạng thái kết thúc (REJECTED, INTERVIEWED_FAILED, DECLINED, EXPIRED, CANCELLED, VOIDED) (BR-STU-APP-005). (xem 1.1.E1)",
                "3. Hệ thống chuyển đơn sang WITHDRAWN, ghi ApplicationStatusHistory (BR-STU-APP-004) và chuyển TermEnrollment về ELIGIBLE nếu không còn đơn nào đang hoạt động (C-08). Use case kết thúc.",
            ]),
        ],
        af_en=[
            ("1.1 Withdraw an active application", [
                "1. The student requests withdrawal of an active application and optionally enters a reason.",
                "2. The system verifies ownership (BR-AUTH-003) and confirms the status is not ACCEPTED or terminal (REJECTED, INTERVIEWED_FAILED, DECLINED, EXPIRED, CANCELLED, VOIDED) (BR-STU-APP-005). (see 1.1.E1)",
                "3. The system updates the application to WITHDRAWN, logs ApplicationStatusHistory (BR-STU-APP-004), and reverts TermEnrollment to ELIGIBLE if no active applications remain (C-08).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Truy cập đơn của sinh viên khác", [
                "1. Hệ thống từ chối truy cập vì vi phạm phân quyền sở hữu dữ liệu (BR-AUTH-003).",
            ]),
            ("1.1.E1 Không thể rút đơn đã chốt hoặc đã kết thúc", [
                "1. Hệ thống từ chối chuyển trạng thái (BR-STU-APP-005) và thông báo trạng thái hiện tại của đơn.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Cross-student application access", [
                "1. The system denies access due to ownership enforcement (BR-AUTH-003).",
            ]),
            ("1.1.E1 Cannot withdraw finalized or terminal application", [
                "1. The system rejects the transition (BR-STU-APP-005) and reports the current status.",
            ]),
        ],
        freq_vi="Nhiều lần mỗi tuần trong suốt quá trình ứng tuyển OJT.",
        freq_en="Multiple times per week throughout the OJT application cycle.",
        brs=["BR-AUTH-003", "BR-STU-APP-004", "BR-STU-APP-005"],
        assump_vi="Mọi thay đổi trạng thái từ các luồng khác đều được ghi đầy đủ vào ApplicationStatusHistory.",
        assump_en="All status transitions across workflows are faithfully logged in ApplicationStatusHistory.",
    ),

    "UC-08": _uc(
        diagram_label="Confirm or reschedule interview",
        desc_vi="Cho phép Sinh viên xem danh sách ca phỏng vấn do Đơn vị tiếp nhận đề xuất (PROPOSED), xác nhận tham gia để chốt lịch (CONFIRMED) hoặc gửi yêu cầu đổi ca trong phạm vi quy chế. Có thể được mở rộng bởi UC-14 (Reschedule by natural language with AI).",
        desc_en="Enables Students to view proposed interview slots (PROPOSED), confirm attendance (CONFIRMED), or request rescheduling within policy limits. Optionally extended by UC-14 (Reschedule by natural language with AI).",
        trig_vi="Sinh viên nhận được thông báo đề xuất ca phỏng vấn mới hoặc cần điều chỉnh lịch phỏng vấn đề xuất.",
        trig_en="A student receives an interview slot proposal or needs to adjust a proposed slot.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT.",
            "PRE-2. Có bản ghi Interview ở trạng thái PROPOSED thuộc về đơn ứng tuyển của chính sinh viên.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT.",
            "PRE-2. An Interview record in PROPOSED status exists for the student's application.",
        ],
        post_vi=[
            "POST-1. Khi xác nhận: Interview chuyển sang CONFIRMED, Application chuyển sang INTERVIEW_SCHEDULED (C-07) và ghi ApplicationStatusHistory.",
            "POST-2. Khi xin đổi ca: Interview chuyển sang RESCHEDULE_REQUESTED kèm lý do/khung giờ mong muốn để Đơn vị tiếp nhận sắp xếp lại.",
        ],
        post_en=[
            "POST-1. On confirmation: Interview becomes CONFIRMED, Application transitions to INTERVIEW_SCHEDULED (C-07), and ApplicationStatusHistory is logged.",
            "POST-2. On reschedule request: Interview becomes RESCHEDULE_REQUESTED with preferred slots/reason for recruiter follow-up.",
        ],
        nf_vi=[
            ("1.0 Xem và xác nhận ca phỏng vấn", [
                "1. Sinh viên xem danh sách lịch phỏng vấn thuộc về mình (BR-AUTH-003), bao gồm thông tin thời gian [Starts_At, Ends_At), hình thức, địa điểm/liên kết họp và trạng thái.",
                "2. Sinh viên chọn xác nhận tham gia một ca phỏng vấn đang ở trạng thái PROPOSED.",
                "3. Hệ thống kiểm tra trong giao dịch khóa dữ liệu rằng ca phỏng vấn không xung đột hai chiều với bất kỳ ca CONFIRMED nào khác của sinh viên hoặc hội đồng phỏng vấn (BR-STU-INT-002, BR-REC-INT-002). (xem 1.0.E1)",
                "4. Hệ thống cập nhật Interview thành CONFIRMED, chuyển trạng thái đơn Application từ SHORTLISTED sang INTERVIEW_SCHEDULED (C-07), ghi ApplicationStatusHistory (BR-STU-APP-004) và gửi thông báo cho đơn vị tiếp nhận. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View and confirm an interview slot", [
                "1. The student views their interview schedule (BR-AUTH-003), including [Starts_At, Ends_At), format, location/meeting link, and status.",
                "2. The student confirms attendance for an interview slot currently in PROPOSED status.",
                "3. Within a locked transaction, the system verifies no two-sided schedule conflict exists against other CONFIRMED slots of the student or interviewers (BR-STU-INT-002, BR-REC-INT-002). (see 1.0.E1)",
                "4. The system updates Interview to CONFIRMED, transitions Application from SHORTLISTED to INTERVIEW_SCHEDULED (C-07), logs ApplicationStatusHistory (BR-STU-APP-004), and notifies the recruiter.",
            ]),
        ],
        af_vi=[
            ("1.1 Yêu cầu đổi ca phỏng vấn", [
                "1. (Tùy chọn mở rộng UC-14) Sinh viên có thể mô tả thời gian rảnh/bận bằng ngôn ngữ tự nhiên để AI gợi ý tối đa NL_RESCHEDULE_TOP_K khung giờ không trùng lịch.",
                "2. Sinh viên gửi yêu cầu đổi ca kèm lý do và các khung giờ thay thế mong muốn.",
                "3. Hệ thống kiểm tra thời gian còn lại trước Starts_At phải >= RESCHEDULE_MIN_HOURS_BEFORE (mặc định 12 giờ) và số lần đổi ca của đơn < MAX_RESCHEDULE_PER_APPLICATION (mặc định 2) (BR-STU-INT-001). (xem 1.1.E1)",
                "4. Hệ thống chuyển ca sang trạng thái RESCHEDULE_REQUESTED và gửi thông báo tới đơn vị tiếp nhận để đề xuất ca mới (BR-REC-INT-003). Use case kết thúc.",
            ]),
        ],
        af_en=[
            ("1.1 Request interview rescheduling", [
                "1. (Optional extension UC-14) The student may describe availability in natural language to receive up to NL_RESCHEDULE_TOP_K conflict-free slot suggestions.",
                "2. The student submits a reschedule request with reason and preferred time options.",
                "3. The system verifies remaining lead time before Starts_At >= RESCHEDULE_MIN_HOURS_BEFORE (default 12h) and reschedule count < MAX_RESCHEDULE_PER_APPLICATION (default 2) (BR-STU-INT-001). (see 1.1.E1)",
                "4. The system sets Interview status to RESCHEDULE_REQUESTED and notifies the recruiter to propose a replacement slot (BR-REC-INT-003).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Ca phỏng vấn bị trùng lịch hoặc không ở trạng thái PROPOSED", [
                "1. Hệ thống hủy giao dịch xác nhận (BR-STU-INT-002) và hướng dẫn sinh viên đề nghị đổi ca hoặc chọn ca khác.",
            ]),
            ("1.1.E1 Vi phạm chính sách đổi ca (quá sát giờ hoặc hết lượt đổi)", [
                "1. Hệ thống từ chối tạo yêu cầu đổi ca tự động (BR-STU-INT-001) và hướng dẫn sinh viên liên hệ trực tiếp đơn vị tiếp nhận hoặc Phòng QHDN.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Schedule conflict or non-PROPOSED interview", [
                "1. The system aborts confirmation (BR-STU-INT-002) and prompts the student to request rescheduling.",
            ]),
            ("1.1.E1 Reschedule policy violation (too late or limit exceeded)", [
                "1. The system rejects automated rescheduling (BR-STU-INT-001) and advises contacting the recruiter or OJT Office directly.",
            ]),
        ],
        freq_vi="1–3 lần mỗi sinh viên trong giai đoạn phỏng vấn (FLOW-03).",
        freq_en="1–3 times per student during the interview phase (FLOW-03).",
        brs=["BR-AUTH-003", "BR-STU-INT-001", "BR-STU-INT-002", "BR-REC-INT-002", "BR-REC-INT-003", "BR-STU-APP-004"],
        assump_vi="Đơn vị tiếp nhận đã đề xuất ca phỏng vấn hợp lệ trước đó qua UC-20.",
        assump_en="The recruiter has previously proposed a valid interview slot via UC-20.",
    ),

    "UC-09": _uc(
        diagram_label="Respond to offer",
        desc_vi="Cho phép Sinh viên xem chi tiết lời mời thực tập (Offer) kèm đồng hồ đếm ngược thời hạn phản hồi (TTL) và chọn Chấp nhận (Accept) hoặc Từ chối (Decline). Khi Accept, hệ thống bắt buộc thực hiện UC-15 (Lock single placement).",
        desc_en="Enables Students to inspect internship offer details with a response deadline countdown (TTL) and choose to Accept or Decline. Accepting mandatory includes UC-15 (Lock single placement).",
        trig_vi="Sinh viên nhận được lời mời thực tập (OFFERED) và thực hiện phản hồi trước khi hết hạn.",
        trig_en="A student receives an internship offer (OFFERED) and responds prior to expiration.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT.",
            "PRE-2. Offer tồn tại ở trạng thái OFFERED thuộc về sinh viên và thời điểm hiện tại <= Offer.Expires_At.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated with role STUDENT.",
            "PRE-2. An Offer exists in OFFERED status belonging to the student with current time <= Offer.Expires_At.",
        ],
        post_vi=[
            "POST-1. Nếu Accept: thực hiện UC-15 chốt một vị trí duy nhất (Offer và Application thành ACCEPTED, TermEnrollment thành PLACED, các đơn/Offer khác bị vô hiệu).",
            "POST-2. Nếu Decline: Offer thành DECLINED, Application thành DECLINED, ghi ApplicationStatusHistory và suất giữ chỗ trên tin tuyển dụng tự động được giải phóng (BR-REC-OFR-004).",
        ],
        post_en=[
            "POST-1. On Accept: UC-15 locks a single placement (Offer and Application become ACCEPTED, TermEnrollment becomes PLACED, remaining applications/offers are voided/withdrawn).",
            "POST-2. On Decline: Offer and Application become DECLINED, ApplicationStatusHistory is logged, and the held posting quota slot is automatically released (BR-REC-OFR-004).",
        ],
        nf_vi=[
            ("1.0 Xem và chấp nhận lời mời thực tập (Accept)", [
                "1. Sinh viên xem danh sách Offer của bản thân (BR-AUTH-003) và mở chi tiết Offer cùng thời gian đếm ngược đến Expires_At.",
                "2. Sinh viên quyết định Chấp nhận (Accept) lời mời.",
                "3. Hệ thống kiểm tra Offer đang ở trạng thái OFFERED và thời điểm hiện tại máy chủ <= Expires_At (BR-STU-OFR-001). (xem 1.0.E1)",
                "4. Hệ thống kiểm tra sinh viên chưa chốt vị trí nào trước đó trong kỳ (TermEnrollment.Enrollment_Status khác PLACED) (BR-STU-OFR-002). (xem 1.0.E2)",
                "5. Hệ thống thực thi UC-15 (Lock single placement) trong một transaction ACID duy nhất để chốt vị trí và vô hiệu các đơn/Offer còn lại. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View and accept an internship offer", [
                "1. The student views their offers (BR-AUTH-003) and inspects offer conditions alongside the countdown to Expires_At.",
                "2. The student chooses to Accept the offer.",
                "3. The system verifies the Offer is OFFERED and current server time <= Expires_At (BR-STU-OFR-001). (see 1.0.E1)",
                "4. The system verifies the student has not already confirmed a placement (TermEnrollment.Enrollment_Status != PLACED) (BR-STU-OFR-002). (see 1.0.E2)",
                "5. The system executes UC-15 (Lock single placement) inside a single ACID transaction to finalize placement and void/withdraw remaining applications and offers.",
            ]),
        ],
        af_vi=[
            ("1.1 Từ chối lời mời thực tập (Decline)", [
                "1. Sinh viên chọn Từ chối (Decline) lời mời và nhập lý do (tùy chọn).",
                "2. Hệ thống kiểm tra Offer đang ở trạng thái OFFERED và chưa quá hạn Expires_At (BR-STU-OFR-001). (xem 1.0.E1)",
                "3. Hệ thống cập nhật Offer sang DECLINED, đơn Application sang DECLINED, ghi ApplicationStatusHistory (BR-STU-APP-004) và giải phóng 01 suất chỉ tiêu giữ chỗ của tin tuyển dụng (BR-REC-OFR-004).",
                "4. Nếu tổng số đơn bị từ chối/rớt của sinh viên đạt ngưỡng AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT, hệ thống xử lý theo quy chế phân bổ (BR-STU-OFR-003). Use case kết thúc.",
            ]),
        ],
        af_en=[
            ("1.1 Decline an internship offer", [
                "1. The student chooses to Decline the offer and optionally states a reason.",
                "2. The system verifies the Offer is OFFERED and not expired (BR-STU-OFR-001). (see 1.0.E1)",
                "3. The system sets Offer and Application to DECLINED, logs ApplicationStatusHistory (BR-STU-APP-004), and releases the held quota slot on the posting (BR-REC-OFR-004).",
                "4. If cumulative rejections reach AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT, the system applies assignment escalation policy (BR-STU-OFR-003).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Offer đã hết hạn hoặc không còn hiệu lực", [
                "1. Hệ thống từ chối Accept/Decline dù tác vụ nền chưa kịp quét, đồng bộ trạng thái Offer sang EXPIRED nếu quá hạn (BR-STU-OFR-001) và thông báo cho sinh viên.",
            ]),
            ("1.0.E2 Sinh viên đã chốt vị trí OJT trước đó", [
                "1. Hệ thống từ chối giao dịch (BR-STU-OFR-002) và hiển thị vị trí OJT đã xác nhận.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Offer expired or inactive", [
                "1. The system rejects the response even if the background job has not yet run, synchronizes expired status when past Expires_At (BR-STU-OFR-001), and informs the student.",
            ]),
            ("1.0.E2 Student already placed", [
                "1. The system blocks duplicate placement (BR-STU-OFR-002) and displays the already confirmed placement.",
            ]),
        ],
        freq_vi="1–2 lần mỗi sinh viên khi nhận Offer ở giai đoạn FLOW-04.",
        freq_en="1–2 times per student upon receiving offers in FLOW-04.",
        brs=["BR-STU-OFR-001", "BR-STU-OFR-002", "BR-STU-OFR-003", "BR-REC-OFR-004", "BR-STU-APP-004", "BR-AUTH-003"],
        assump_vi="Offer đã được đơn vị tiếp nhận gửi hợp lệ qua UC-22.",
        assump_en="The offer was validly sent by the recruiter via UC-22.",
    ),

    "UC-10": _uc(
        diagram_label="View notifications",
        desc_vi="Cho phép Sinh viên (và người dùng đã xác thực) nhận thông báo thời gian thực trong ứng dụng qua kênh SignalR, xem danh sách thông báo và đánh dấu thông báo đã đọc.",
        desc_en="Enables Students (and authenticated users) to receive real-time in-app notifications via SignalR, browse notification history, and mark notifications as read.",
        trig_vi="Hệ thống phát sinh sự kiện nghiệp vụ/nhắc lịch hoặc người dùng mở hộp thông báo.",
        trig_en="A business/reminder event occurs or the user opens their notification center.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với JWT hợp lệ (BR-AUTH-002).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with a valid JWT (BR-AUTH-002).",
        ],
        post_vi=[
            "POST-1. Thông báo mới được đẩy tức thời qua kênh SignalR; khi người dùng đánh dấu đã đọc, trạng thái đọc và thời điểm đọc được lưu trữ.",
        ],
        post_en=[
            "POST-1. New notifications are pushed via SignalR; marking a notification updates its read status and timestamp.",
        ],
        nf_vi=[
            ("1.0 Xem thông báo và đánh dấu đã đọc", [
                "1. Khi phiên người dùng hoạt động, hệ thống kết nối kênh SignalR riêng theo định danh Account_ID để đẩy thông báo mới theo thời gian thực.",
                "2. Người dùng yêu cầu xem danh sách thông báo của bản thân (có thể lọc theo chưa đọc).",
                "3. Hệ thống truy xuất danh sách Notification thuộc đúng tài khoản người dùng (BR-AUTH-003, BR-AUTH-004) cùng tổng số thông báo chưa đọc.",
                "4. Người dùng chọn một thông báo để đánh dấu đã đọc.",
                "5. Hệ thống kiểm tra quyền sở hữu và cập nhật trạng thái Is_Read = 1 kèm dấu thời gian đọc. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View notifications and mark as read", [
                "1. During an active session, the system connects the user to a scoped SignalR hub channel by Account_ID for real-time delivery.",
                "2. The user requests their notification list (optionally filtering unread items).",
                "3. The system retrieves Notification records belonging strictly to the authenticated user (BR-AUTH-003, BR-AUTH-004) with unread count.",
                "4. The user selects a notification to mark as read.",
                "5. The system verifies ownership and updates Is_Read = 1 with read timestamp.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Truy cập thông báo của người dùng khác", [
                "1. Hệ thống từ chối cập nhật hoặc đọc thông báo không thuộc Account_ID hiện tại (BR-AUTH-003).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Cross-user notification access", [
                "1. The system denies reading or updating notifications belonging to another Account_ID (BR-AUTH-003).",
            ]),
        ],
        freq_vi="Hàng ngày trong suốt kỳ OJT.",
        freq_en="Daily throughout the OJT term.",
        brs=["BR-AUTH-002", "BR-AUTH-003", "BR-AUTH-004", "BR-SYS-NOT-003"],
        assump_vi="Kênh SignalR và dịch vụ nền gửi thông báo hoạt động ổn định.",
        assump_en="The SignalR hub and background notification dispatcher are operational.",
    ),

    "UC-11": _uc(
        diagram_label="Ask OJT chatbot",
        desc_vi="Cho phép Sinh viên trò chuyện với Chatbot AI kiến trúc RAG để giải đáp thắc mắc về quy chế, điều kiện tín chỉ, mốc thời gian và quy trình OJT dựa trên kho tri thức đã kiểm duyệt có trích nguồn. Các câu hỏi rủi ro hoặc có nguồn mâu thuẫn được chuyển tiếp lên Phòng QHDN (UC-42).",
        desc_en="Enables Students to consult the RAG-based OJT Chatbot regarding OJT regulations, credit eligibility, milestones, and procedures using curated knowledge documents with citations. Risky or conflicting queries are escalated to the OJT Office (UC-42).",
        trig_vi="Sinh viên cần tra cứu quy định, điều kiện hoặc lịch trình OJT.",
        trig_en="A student asks about OJT regulations, eligibility rules, or official schedules.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT và chưa vượt quá hạn mức RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
            "PRE-2. Kho tri thức KnowledgeDocument (Is_Active = 1) và bảng TermMilestone/TermSetting của kỳ hiện tại đã được nạp.",
        ],
        pre_en=[
            "PRE-1. The student is authenticated as STUDENT and has not exceeded RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
            "PRE-2. Curated KnowledgeDocument records (Is_Active = 1) and current TermMilestone/TermSetting data are populated.",
        ],
        post_vi=[
            "POST-1. Câu hỏi và câu trả lời được lưu vào ChatSession / ChatMessage kèm danh sách trích dẫn nguồn (ChatMessage_KnowledgeDocument).",
            "POST-2. Nếu là câu hỏi rủi ro hoặc dưới ngưỡng tương đồng: cờ Is_Escalated = 1 được bật để Phòng QHDN xử lý (UC-42).",
        ],
        post_en=[
            "POST-1. Both prompt and answer are saved to ChatSession / ChatMessage with source citations (ChatMessage_KnowledgeDocument).",
            "POST-2. For risky or low-similarity queries: Is_Escalated = 1 is flagged for OJT Office resolution (UC-42).",
        ],
        nf_vi=[
            ("1.0 Hỏi đáp quy trình OJT qua Chatbot RAG", [
                "1. Sinh viên tạo phiên chat mới (hoặc chọn phiên chat hiện có thuộc quyền sở hữu của mình) và gửi câu hỏi.",
                "2. Hệ thống kiểm tra giới hạn tần suất gọi AI trong ngày RATE_LIMIT_AI_PER_DAY (BR-AUTH-008). (xem 1.0.E1)",
                "3. Hệ thống gửi câu hỏi qua cổng nội bộ (BR-AUTH-006) tới AI-Service kèm ngữ cảnh mốc thời gian chính thức từ TermMilestone và quy định từ TermSetting (BR-ADM-TRM-002, BR-POL-ELG-001, BR-POL-DUR-001).",
                "4. AI-Service truy xuất các đoạn tri thức liên quan từ Vector DB (chỉ thuộc KnowledgeDocument đang hoạt động) với điểm tương đồng >= RAG_MIN_SIMILARITY_SCORE (BR-AI-RAG-001). (xem 1.1)",
                "5. AI-Service tổng hợp câu trả lời gắn trích dẫn tài liệu nguồn (ChatMessage_KnowledgeDocument); nếu phát hiện hai nguồn có mốc thời gian mâu thuẫn, hệ thống đính kèm cảnh báo và đánh dấu Is_Escalated = 1 (BR-AI-RAG-002).",
                "6. Hệ thống lưu tin nhắn, trả câu trả lời kèm trích dẫn cho sinh viên và cho phép sinh viên đánh giá mức độ hữu ích. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Ask OJT process questions via RAG Chatbot", [
                "1. The student creates or selects an existing owned ChatSession and submits a question.",
                "2. The system enforces daily AI usage quota RATE_LIMIT_AI_PER_DAY (BR-AUTH-008). (see 1.0.E1)",
                "3. The system calls AI-Service over the internal gateway (BR-AUTH-006) passing authoritative dates from TermMilestone and rules from TermSetting (BR-ADM-TRM-002, BR-POL-ELG-001, BR-POL-DUR-001).",
                "4. AI-Service retrieves relevant chunks from Vector DB (restricted to active KnowledgeDocument items) meeting RAG_MIN_SIMILARITY_SCORE (BR-AI-RAG-001). (see 1.1)",
                "5. AI-Service synthesizes an answer with document citations (ChatMessage_KnowledgeDocument); if conflicting source dates are detected, a verification warning is attached and Is_Escalated = 1 is set (BR-AI-RAG-002).",
                "6. The system persists the exchange, displays the cited answer, and lets the student rate feedback.",
            ]),
        ],
        af_vi=[
            ("1.1 Chuyển tiếp câu hỏi rủi ro hoặc ngoài kho tri thức lên Phòng QHDN", [
                "1. Nếu câu hỏi thuộc nhóm rủi ro (xin đặc cách tín chỉ, hoãn OJT, đổi doanh nghiệp sau chốt, tranh chấp trợ cấp) hoặc độ tương đồng < RAG_MIN_SIMILARITY_SCORE (BR-AI-RAG-001, BR-AI-RAG-002).",
                "2. Chatbot không tự khẳng định mà trả lời khuyến cáo xác nhận chính thức, đặt Is_Escalated = 1 và chuyển câu hỏi vào hàng đợi giải đáp của Phòng QHDN (UC-42).",
            ]),
            ("1.2 Xem lịch sử phiên chat và đánh giá câu trả lời", [
                "1. Sinh viên xem lại lịch sử các câu hỏi và trích dẫn nguồn trong phiên chat của mình (BR-AUTH-003) hoặc gửi đánh giá hữu ích/chưa hữu ích cho câu trả lời.",
            ]),
        ],
        af_en=[
            ("1.1 Escalate risky or low-confidence questions to OJT Office", [
                "1. If the query involves high-risk policies (credit waivers, OJT deferral, post-placement transfer, allowance disputes) or similarity < RAG_MIN_SIMILARITY_SCORE (BR-AI-RAG-001, BR-AI-RAG-002).",
                "2. The chatbot refrains from definitive claims, advises official verification, sets Is_Escalated = 1, and queues the question for Admin response (UC-42).",
            ]),
            ("1.2 View chat history and rate answers", [
                "1. The student reviews past messages and citations in their owned sessions (BR-AUTH-003) or submits helpfulness feedback.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Vượt hạn mức gọi AI trong ngày", [
                "1. Hệ thống tạm chặn gọi LLM và thông báo thời điểm đặt lại hạn mức (BR-AUTH-008).",
            ]),
            ("1.0.E2 Dịch vụ AI quá tải hoặc lỗi kết nối", [
                "1. Hệ thống kích hoạt chế độ fallback tra cứu FAQ cơ bản và cho phép chuyển trực tiếp câu hỏi lên Phòng QHDN (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Daily AI rate limit exceeded", [
                "1. The system blocks further LLM calls for the day and shows the reset time (BR-AUTH-008).",
            ]),
            ("1.0.E2 AI service timeout or failure", [
                "1. The system activates safe fallback to basic FAQ lookup and allows direct escalation to the OJT Office (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Thường xuyên trong giai đoạn chuẩn bị hồ sơ và đăng ký OJT.",
        freq_en="Frequently during OJT preparation and registration.",
        brs=["BR-AI-RAG-001", "BR-AI-RAG-002", "BR-AI-FLB-001", "BR-AUTH-003", "BR-AUTH-006", "BR-AUTH-008", "BR-ADM-TRM-002", "BR-POL-ELG-001", "BR-POL-DUR-001", "BR-POL-COM-001", "BR-POL-EVL-001"],
        assump_vi="Phòng QHDN đã nạp các tài liệu hướng dẫn và FAQ chính thức vào kho tri thức.",
        assump_en="The OJT Office has ingested official guidelines and FAQs into the knowledge base.",
    ),

    "UC-12": _uc(
        diagram_label="Validate deadline & quota",
        desc_vi="Use Case dùng chung (được UC-06 bao gồm bắt buộc) nhằm kiểm tra toàn diện điều kiện tham gia OJT của sinh viên, mốc thời gian mở/đóng đăng ký của kỳ, trạng thái phê duyệt đơn vị, hạn nộp hồ sơ và chỉ tiêu còn lại của vị trí trước khi tiếp nhận đơn.",
        desc_en="Included sub-use case (mandatorily invoked by UC-06) that validates student OJT eligibility, term registration window, organization approval status, posting deadline, and real-time remaining quota before accepting an application.",
        trig_vi="Được kích hoạt tự động trong quá trình Sinh viên nộp đơn ứng tuyển (UC-06).",
        trig_en="Automatically triggered during student application submission (UC-06).",
        pre_vi=[
            "PRE-1. Đã xác định được Student_Profile_ID, Job_Posting_ID và kỳ OJT hiện tại.",
        ],
        pre_en=[
            "PRE-1. Target Student_Profile_ID, Job_Posting_ID, and current OJT term are identified.",
        ],
        post_vi=[
            "POST-1. Trả về kết quả hợp lệ để UC-06 tiếp tục tạo đơn, hoặc từ chối kèm mã lỗi cụ thể nếu vi phạm bất kỳ điều kiện nào.",
        ],
        post_en=[
            "POST-1. Returns validation pass so UC-06 can create the application, or rejects with a specific rule violation error.",
        ],
        nf_vi=[
            ("1.0 Kiểm tra điều kiện, hạn nộp và chỉ tiêu", [
                "1. Hệ thống kiểm tra bản ghi TermEnrollment của sinh viên trong kỳ OJT hiện tại phải ở trạng thái ELIGIBLE hoặc ACTIVE (không phải INELIGIBLE hoặc PLACED) (BR-STU-ELG-001, BR-STU-OFR-002). (xem 1.0.E1)",
                "2. Hệ thống đọc mốc mở/đóng đăng ký từ TermMilestone của kỳ hiện tại và kiểm tra thời điểm hiện tại nằm trong khoảng hợp lệ (BR-ADM-TRM-002). (xem 1.0.E2)",
                "3. Hệ thống khóa đọc dòng JobPosting liên quan và kiểm tra Organization.Approval_Status = APPROVED, JobPosting.Posting_Status = PUBLISHED và Deadline_At >= Now() (BR-STU-APP-003). (xem 1.0.E3)",
                "4. Hệ thống tính chỉ tiêu còn lại bằng Quota_Count - COUNT(Offer có Offer_Status IN ('OFFERED', 'ACCEPTED')) và xác nhận kết quả > 0 (BR-STU-SRC-002, BR-STU-APP-003). (xem 1.0.E3)",
                "5. Hệ thống xác nhận đạt tất cả kiểm tra và trả quyền điều khiển về UC-06. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Validate eligibility, deadline, and quota", [
                "1. The system verifies the student's current TermEnrollment status is ELIGIBLE or ACTIVE (neither INELIGIBLE nor PLACED) (BR-STU-ELG-001, BR-STU-OFR-002). (see 1.0.E1)",
                "2. The system reads registration open/close dates from TermMilestone and confirms current server time is within window (BR-ADM-TRM-002). (see 1.0.E2)",
                "3. The system row-locks the target JobPosting and verifies Organization.Approval_Status = APPROVED, Posting_Status = PUBLISHED, and Deadline_At >= Now() (BR-STU-APP-003). (see 1.0.E3)",
                "4. The system computes remaining quota as Quota_Count - COUNT(Offer in OFFERED or ACCEPTED) and confirms it is > 0 (BR-STU-SRC-002, BR-STU-APP-003). (see 1.0.E3)",
                "5. The system returns validation success to UC-06.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Sinh viên chưa đủ điều kiện OJT hoặc đã chốt vị trí", [
                "1. Hệ thống trả về lỗi không đủ điều kiện (kèm Eligibility_Note) hoặc đã PLACED để UC-06 dừng giao dịch.",
            ]),
            ("1.0.E2 Ngoài thời gian đăng ký của kỳ OJT", [
                "1. Hệ thống trả về thông báo ngoài khung thời gian mở cổng của TermMilestone.",
            ]),
            ("1.0.E3 Tin tuyển dụng đã đóng, quá hạn hoặc hết chỉ tiêu", [
                "1. Hệ thống trả về lỗi hết hạn hoặc hết chỉ tiêu (BR-STU-APP-003, BR-STU-SRC-002) để UC-06 hủy thao tác nộp đơn.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Student ineligible or already placed", [
                "1. The system returns an eligibility error (with Eligibility_Note) or already-placed conflict to abort UC-06.",
            ]),
            ("1.0.E2 Outside OJT term registration window", [
                "1. The system reports the registration window from TermMilestone is closed.",
            ]),
            ("1.0.E3 Posting closed, expired, or quota exhausted", [
                "1. The system returns a deadline/quota error (BR-STU-APP-003, BR-STU-SRC-002) to abort UC-06.",
            ]),
        ],
        freq_vi="Mỗi lần Sinh viên thực hiện nộp đơn ở UC-06.",
        freq_en="On every application submission in UC-06.",
        brs=["BR-STU-ELG-001", "BR-STU-OFR-002", "BR-ADM-TRM-002", "BR-STU-SRC-002", "BR-STU-APP-003"],
        assump_vi="Đồng hồ máy chủ Backend được đồng bộ chuẩn NTP và dữ liệu kỳ OJT đã thiết lập đầy đủ.",
        assump_en="Backend server clock is NTP-synchronized and term milestones are configured.",
    ),

    "UC-13": _uc(
        diagram_label="Pre-Apply CV Coach with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-06 giúp Sinh viên đánh giá mức độ khớp giữa CV và mô tả công việc (JD) trước khi bấm nộp đơn, chỉ ra các kỹ năng còn thiếu, trích dẫn nguyên văn bằng chứng trên CV và gợi ý chỉnh sửa theo phương pháp STAR.",
        desc_en="Optional extension of UC-06 enabling Students to analyze CV-to-JD fit before submitting an application, highlighting missing skills, citing verbatim evidence from the CV, and suggesting STAR-method improvements.",
        trig_vi="Sinh viên đang xem chi tiết vị trí hoặc chuẩn bị nộp đơn (UC-06) và yêu cầu AI soát CV.",
        trig_en="A student viewing a job posting or preparing to apply (UC-06) requests AI CV coaching.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT và sở hữu ít nhất 01 CV PDF hợp lệ.",
            "PRE-2. Tin tuyển dụng đang ở trạng thái PUBLISHED; sinh viên chưa vượt quá hạn mức RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
        ],
        pre_en=[
            "PRE-1. The student is authenticated as STUDENT and owns at least one valid PDF CV.",
            "PRE-2. The target posting is PUBLISHED and the student is within RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
        ],
        post_vi=[
            "POST-1. Kết quả phân tích được lưu thành bản ghi AiAnalysis và các mục chi tiết AiAnalysisItem (điểm khớp, kỹ năng thiếu, trích dẫn nguyên văn và gợi ý STAR).",
            "POST-2. Sinh viên tự quyết định chỉnh sửa CV (UC-02) hoặc tiếp tục nộp đơn (UC-06); AI không tự động chặn nộp đơn (BR-AI-HUM-001).",
        ],
        post_en=[
            "POST-1. Analysis output is persisted as AiAnalysis and AiAnalysisItem records (fit score, missing skills, verbatim citations, STAR suggestions).",
            "POST-2. The student decides whether to revise their CV (UC-02) or proceed with applying (UC-06); AI never blocks submission (BR-AI-HUM-001).",
        ],
        nf_vi=[
            ("1.0 Phân tích và góp ý CV trước khi nộp đơn", [
                "1. Sinh viên chọn một CV cá nhân của mình (BR-AUTH-003) và vị trí tuyển dụng mục tiêu để chạy Pre-Apply CV Coach.",
                "2. Hệ thống kiểm tra hạn mức RATE_LIMIT_AI_PER_DAY (BR-AUTH-008) và điều kiện truy cập CV/tin tuyển dụng. (xem 1.0.E1)",
                "3. Hệ thống thực hiện che thông tin định danh cá nhân (họ tên, số điện thoại, email, địa chỉ) qua lớp bảo vệ PII trước khi gửi dữ liệu tới AI-Service (BR-AI-PII-001, BR-AUTH-006).",
                "4. AI-Service đối chiếu kỹ năng và kinh nghiệm trên CV với yêu cầu JD, tính điểm tham khảo, liệt kê kỹ năng còn thiếu, trích dẫn nguyên văn đoạn phù hợp kèm vị trí trang/offset và đề xuất viết lại theo chuẩn STAR (BR-AI-EVD-001). (xem 1.0.E2)",
                "5. Hệ thống lưu kết quả phân tích (AiAnalysis, AiAnalysisItem) và hiển thị cho sinh viên tham khảo trước khi quyết định nộp đơn ở UC-06 (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Run Pre-Apply CV Coach analysis", [
                "1. The student selects an owned CV (BR-AUTH-003) and target posting to run Pre-Apply CV Coach.",
                "2. The system verifies RATE_LIMIT_AI_PER_DAY (BR-AUTH-008) and resource access rights. (see 1.0.E1)",
                "3. The system masks PII (name, phone, email, address) prior to invoking AI-Service via the internal gateway (BR-AI-PII-001, BR-AUTH-006).",
                "4. AI-Service compares CV content against JD requirements, computes a reference score, lists missing skills, provides verbatim CV citations with page/offset metadata, and generates STAR rewrite suggestions (BR-AI-EVD-001). (see 1.0.E2)",
                "5. The system persists AiAnalysis and AiAnalysisItem rows and presents advisory feedback to the student prior to UC-06 submission (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Vượt hạn mức gọi AI trong ngày", [
                "1. Hệ thống từ chối gọi AI mới, trả kết quả phân tích đã lưu gần nhất nếu có và cho phép sinh viên vẫn nộp đơn bình thường (BR-AUTH-008, BR-AI-HUM-001).",
            ]),
            ("1.0.E2 Dịch vụ AI quá tải hoặc lỗi schema", [
                "1. Hệ thống kích hoạt cơ chế fallback an toàn trong thời gian AI_CALL_TIMEOUT_SECONDS và không làm gián đoạn luồng nộp đơn UC-06 (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Daily AI quota exceeded", [
                "1. The system rejects new LLM analysis, returns cached analysis if available, and still permits normal application submission (BR-AUTH-008, BR-AI-HUM-001).",
            ]),
            ("1.0.E2 AI service timeout or malformed output", [
                "1. The system activates safe fallback after AI_CALL_TIMEOUT_SECONDS without blocking UC-06 submission (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="1–3 lần mỗi sinh viên trước khi nộp đơn.",
        freq_en="1–3 times per student prior to submitting applications.",
        brs=["BR-AI-PII-001", "BR-AI-EVD-001", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-003", "BR-AUTH-006", "BR-AUTH-008"],
        assump_vi="Nội dung văn bản CV đã được trích xuất thành công khi tải lên ở UC-02.",
        assump_en="Text content of the PDF CV was extracted upon upload in UC-02.",
    ),

    "UC-14": _uc(
        diagram_label="Reschedule by natural language with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-08 cho phép Sinh viên nhập khung giờ bận/rảnh bằng ngôn ngữ tự nhiên; AI trích xuất ràng buộc thời gian và Backend đối chiếu kiểm tra trùng lịch hai chiều để gợi ý tối đa NL_RESCHEDULE_TOP_K (mặc định 3) khung giờ thay thế khả dụng.",
        desc_en="Optional extension of UC-08 enabling Students to describe busy/available times in natural language; AI parses time constraints and the Backend runs two-sided conflict checks to suggest up to NL_RESCHEDULE_TOP_K (default 3) conflict-free replacement slots.",
        trig_vi="Sinh viên cần đổi ca phỏng vấn ở UC-08 và muốn tìm nhanh khung giờ thay thế bằng câu mô tả tự nhiên.",
        trig_en="A student needs to reschedule in UC-08 and uses natural language to find replacement slots.",
        pre_vi=[
            "PRE-1. Sinh viên đã đăng nhập với vai trò STUDENT và có ca phỏng vấn đang ở trạng thái PROPOSED.",
            "PRE-2. Sinh viên chưa vượt quá giới hạn đổi ca (BR-STU-INT-001) và hạn mức AI (BR-AUTH-008).",
        ],
        pre_en=[
            "PRE-1. The student is authenticated as STUDENT and has a PROPOSED interview.",
            "PRE-2. The student has not exceeded reschedule limits (BR-STU-INT-001) or AI quota (BR-AUTH-008).",
        ],
        post_vi=[
            "POST-1. Sinh viên nhận được danh sách tối đa NL_RESCHEDULE_TOP_K khung giờ thay thế đã vượt qua kiểm tra trùng lịch hai chiều để đưa vào yêu cầu đổi ca ở UC-08.",
        ],
        post_en=[
            "POST-1. The student receives up to NL_RESCHEDULE_TOP_K conflict-free candidate slots to attach to their reschedule request in UC-08.",
        ],
        nf_vi=[
            ("1.0 Gợi ý ca phỏng vấn thay thế bằng ngôn ngữ tự nhiên", [
                "1. Sinh viên nhập mô tả bằng ngôn ngữ tự nhiên về các khung giờ bận hoặc rảnh trong những ngày sắp tới (ví dụ lịch học, lịch thi).",
                "2. Hệ thống gọi AI-Service qua cổng nội bộ (BR-AUTH-006) để phân tích ý định và trích xuất các khoảng thời gian ứng viên.",
                "3. Với từng khoảng thời gian ứng viên do AI trích xuất, Backend chạy quy tắc kiểm tra trùng lịch hai chiều với lịch hiện có của sinh viên và toàn bộ hội đồng phỏng vấn liên quan (BR-REC-INT-002, BR-AI-NLR-001). (xem 1.0.E1)",
                "4. Hệ thống lọc và trả về tối đa NL_RESCHEDULE_TOP_K (mặc định 3) khung giờ hợp lệ, không trùng lịch cho sinh viên lựa chọn gửi kèm yêu cầu đổi ca trong UC-08 (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Suggest replacement interview slots via natural language", [
                "1. The student enters a natural-language description of busy or available times over upcoming days.",
                "2. The system calls AI-Service via the internal gateway (BR-AUTH-006) to parse intent and extract candidate time windows.",
                "3. For each candidate window, the Backend executes two-sided conflict checks against both the student's and the interview panel's schedules (BR-REC-INT-002, BR-AI-NLR-001). (see 1.0.E1)",
                "4. The system returns up to NL_RESCHEDULE_TOP_K (default 3) verified conflict-free options for the student to select and submit in UC-08 (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Không tìm thấy khung giờ không trùng hoặc câu mô tả mơ hồ", [
                "1. Hệ thống thông báo không có khung giờ trống phù hợp và cho phép sinh viên tự nhập khung giờ thủ công trong UC-08.",
            ]),
            ("1.0.E2 Dịch vụ AI gián đoạn", [
                "1. Hệ thống fallback cho phép sinh viên chọn trực tiếp khung giờ mong muốn trong UC-08 mà không phụ thuộc AI (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 No conflict-free slots found or ambiguous input", [
                "1. The system informs the student and lets them specify preferred slots manually in UC-08.",
            ]),
            ("1.0.E2 AI service unavailable", [
                "1. The system falls back to manual time-slot selection in UC-08 without blocking rescheduling (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Khi phát sinh trùng lịch học/lịch cá nhân với ca phỏng vấn đề xuất.",
        freq_en="Whenever a proposed interview conflicts with academic or personal schedules.",
        brs=["BR-AI-NLR-001", "BR-REC-INT-002", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-006", "BR-AUTH-008"],
        assump_vi="Lịch các ca phỏng vấn hiện hành của sinh viên và hội đồng được cập nhật chính xác.",
        assump_en="Current interview schedules for both student and interviewers are up to date.",
    ),

    "UC-15": _uc(
        diagram_label="Lock single placement",
        desc_vi="Use Case dùng chung (được UC-09 bao gồm bắt buộc khi Sinh viên Accept một Offer) nhằm bảo đảm quy tắc cốt lõi mỗi sinh viên chỉ chốt duy nhất một vị trí OJT trong kỳ: chốt Offer/Application được chọn, cập nhật TermEnrollment sang PLACED và tự động vô hiệu hóa toàn bộ các đơn và Offer còn lại.",
        desc_en="Included sub-use case (mandatorily invoked by UC-09 upon Offer Acceptance) enforcing the single-placement rule per student per term: confirms the chosen Offer/Application, marks TermEnrollment as PLACED, and atomically voids/withdraws all remaining active applications and offers.",
        trig_vi="Được kích hoạt tự động trong cùng transaction khi Sinh viên chấp nhận một Offer ở UC-09.",
        trig_en="Automatically triggered within the same transaction when a student accepts an offer in UC-09.",
        pre_vi=[
            "PRE-1. Sinh viên có Offer hợp lệ ở trạng thái OFFERED và TermEnrollment chưa ở trạng thái PLACED.",
        ],
        pre_en=[
            "PRE-1. The student holds an active OFFERED offer and TermEnrollment is not yet PLACED.",
        ],
        post_vi=[
            "POST-1. Offer được chọn chuyển sang ACCEPTED; Application tương ứng chuyển sang ACCEPTED.",
            "POST-2. TermEnrollment chuyển sang PLACED và gán Placed_Application_ID duy nhất.",
            "POST-3. Toàn bộ các Application đang hoạt động khác chuyển sang VOIDED; các Offer đang ở trạng thái OFFERED khác chuyển sang WITHDRAWN và giải phóng chỉ tiêu giữ chỗ cho các đơn vị tương ứng.",
        ],
        post_en=[
            "POST-1. The chosen Offer and its Application transition to ACCEPTED.",
            "POST-2. TermEnrollment transitions to PLACED with unique Placed_Application_ID.",
            "POST-3. All other active Applications transition to VOIDED; all other OFFERED Offers transition to WITHDRAWN, releasing their held posting quotas.",
        ],
        nf_vi=[
            ("1.0 Chốt một vị trí duy nhất và vô hiệu các đơn/Offer còn lại", [
                "1. Hệ thống mở một transaction ACID duy nhất và khóa bản ghi TermEnrollment của sinh viên.",
                "2. Hệ thống xác nhận lại TermEnrollment.Enrollment_Status khác PLACED và Offer vẫn đang OFFERED chưa quá hạn (BR-STU-OFR-001, BR-STU-OFR-002). (xem 1.0.E1)",
                "3. Hệ thống cập nhật Offer được chọn thành ACCEPTED và Application tương ứng thành ACCEPTED, ghi ApplicationStatusHistory (BR-STU-APP-004). Lưu ý Offer đã giữ 01 suất chỉ tiêu từ lúc OFFERED nên không trừ thêm chỉ tiêu khi Accept (BR-REC-OFR-004).",
                "4. Hệ thống cập nhật TermEnrollment.Enrollment_Status = PLACED và gán Placed_Application_ID.",
                "5. Hệ thống tìm toàn bộ các Application còn hiệu lực khác của sinh viên trong kỳ để chuyển sang VOIDED, đồng thời chuyển các Offer đang ở trạng thái OFFERED khác sang WITHDRAWN (giải phóng suất giữ chỗ cho các tin tuyển dụng kia theo BR-REC-OFR-004) và ghi đầy đủ ApplicationStatusHistory.",
                "6. Hệ thống commit transaction và phát thông báo xác nhận chốt vị trí tới sinh viên và đơn vị tiếp nhận. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Lock single placement and void remaining applications/offers", [
                "1. The system starts a single ACID transaction and locks the student's TermEnrollment record.",
                "2. The system re-verifies TermEnrollment.Enrollment_Status != PLACED and the Offer remains OFFERED and unexpired (BR-STU-OFR-001, BR-STU-OFR-002). (see 1.0.E1)",
                "3. The system updates the accepted Offer and Application to ACCEPTED and records ApplicationStatusHistory (BR-STU-APP-004). Quota is unchanged because it was already held upon OFFERED (BR-REC-OFR-004).",
                "4. The system sets TermEnrollment.Enrollment_Status = PLACED and assigns Placed_Application_ID.",
                "5. The system transitions all other active Applications of the student in the term to VOIDED and all other OFFERED Offers to WITHDRAWN (releasing held quotas per BR-REC-OFR-004), logging ApplicationStatusHistory for each.",
                "6. The system commits the transaction and notifies both the student and affected recruiters.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Xung đột đồng thời hoặc sinh viên đã chốt vị trí khác", [
                "1. Transaction rollback hoàn toàn, bảo đảm không có hai vị trí cùng được chốt (BR-STU-OFR-002).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Concurrency conflict or duplicate placement attempt", [
                "1. The transaction rolls back atomically, guaranteeing at most one confirmed placement per term (BR-STU-OFR-002).",
            ]),
        ],
        freq_vi="Tối đa 01 lần thành công cho mỗi sinh viên trong một kỳ OJT.",
        freq_en="At most once successfully per student per OJT term.",
        brs=["BR-STU-OFR-001", "BR-STU-OFR-002", "BR-REC-OFR-004", "BR-STU-APP-004"],
        assump_vi="Cơ sở dữ liệu hỗ trợ mức cô lập transaction và ràng buộc duy nhất UQ_TermEnrollment_Placed.",
        assump_en="The database supports ACID transactions and the unique constraint UQ_TermEnrollment_Placed.",
    ),

    # =========================================================================
    # RECRUITER USE CASES (UC-17 .. UC-29, UC-26 IS PHASE2)
    # =========================================================================
    "UC-17": _uc(
        diagram_label="Manage job postings",
        desc_vi="Cho phép Đơn vị tiếp nhận đã được phê duyệt quản lý hồ sơ đơn vị và toàn bộ vòng đời tin tuyển dụng OJT: tạo bản nháp, chỉnh sửa, gửi duyệt hoặc công bố (tùy cờ POSTING_REQUIRES_ADMIN_APPROVAL), xem danh sách tin của đơn vị và chủ động đóng tin.",
        desc_en="Enables approved Recruiters to manage organization profile and the full OJT job posting lifecycle: create drafts, edit, submit for approval or publish (governed by POSTING_REQUIRES_ADMIN_APPROVAL), list organization postings, and close postings.",
        trig_vi="Đơn vị tiếp nhận cần đăng nhu cầu tuyển thực tập sinh mới hoặc cập nhật/đóng tin hiện có.",
        trig_en="A recruiter creates a new OJT internship posting or updates/closes an existing posting.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc OrganizationMember đang hoạt động.",
            "PRE-2. Để tạo mới, sửa hoặc công bố tin: đơn vị tiếp nhận phải ở trạng thái APPROVED (BR-REC-POS-001, BR-ADM-ORG-001).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role RECRUITER as an active OrganizationMember.",
            "PRE-2. To create, edit, or publish postings: the organization must be APPROVED (BR-REC-POS-001, BR-ADM-ORG-001).",
        ],
        post_vi=[
            "POST-1. Tin nháp được lưu ở trạng thái DRAFT kèm ngành học (JobPosting_Major) và kỹ năng (JobPosting_Skill).",
            "POST-2. Khi công bố: tin chuyển sang PENDING_APPROVAL (nếu POSTING_REQUIRES_ADMIN_APPROVAL = true) hoặc PUBLISHED ngay (nếu cờ tắt); khi đóng: tin chuyển sang CLOSED kèm Closed_At.",
        ],
        post_en=[
            "POST-1. Draft postings are saved in DRAFT status with linked majors (JobPosting_Major) and skills (JobPosting_Skill).",
            "POST-2. On publish: posting transitions to PENDING_APPROVAL (if POSTING_REQUIRES_ADMIN_APPROVAL = true) or PUBLISHED directly; on close: transitions to CLOSED with Closed_At.",
        ],
        nf_vi=[
            ("1.0 Tạo nháp và công bố tin tuyển dụng", [
                "1. Đơn vị tiếp nhận nhập thông tin vị trí (tiêu đề, mô tả công việc, yêu cầu, chỉ tiêu Quota_Count, hạn nộp Deadline_At, hình thức làm việc, thông tin trợ cấp Has_Allowance/Allowance_Amount, ngành học và kỹ năng từ danh mục chuẩn BR-ADM-CAT-001).",
                "2. Hệ thống kiểm tra tư cách thành viên thuộc tổ chức đã được duyệt (BR-REC-POS-001, BR-AUTH-004) và kiểm tra ràng buộc trợ cấp (nếu Has_Allowance = 0 thì Allowance_Amount phải rỗng, BR-REC-POS-003). (xem 1.0.E1)",
                "3. Hệ thống lưu tin ở trạng thái DRAFT.",
                "4. (Tùy chọn mở rộng UC-24) Đơn vị có thể yêu cầu AI đánh giá JD so với mặt bằng sinh viên trước khi công bố.",
                "5. Đơn vị yêu cầu công bố tin tuyển dụng.",
                "6. Hệ thống kiểm tra Quota_Count > 0, Deadline_At > Now() không vượt quá mốc kết thúc tiếp nhận kỳ OJT (BR-ADM-TRM-002) và có ít nhất 01 ngành học phù hợp (BR-REC-POS-002). (xem 1.0.E2)",
                "7. Hệ thống kiểm tra cờ cấu hình POSTING_REQUIRES_ADMIN_APPROVAL: nếu bật thì chuyển tin sang PENDING_APPROVAL chờ Admin duyệt (BR-ADM-POS-001), ngược lại chuyển sang PUBLISHED. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Create draft and publish a job posting", [
                "1. The recruiter enters position details (title, description, requirements, Quota_Count, Deadline_At, work mode, allowance settings Has_Allowance/Allowance_Amount, standardized majors and skills per BR-ADM-CAT-001).",
                "2. The system verifies active membership in an APPROVED organization (BR-REC-POS-001, BR-AUTH-004) and validates allowance rules (Allowance_Amount must be NULL if Has_Allowance = 0, BR-REC-POS-003). (see 1.0.E1)",
                "3. The system persists the posting in DRAFT status.",
                "4. (Optional extension UC-24) The recruiter may invoke AI JD review against the student skill pool before publishing.",
                "5. The recruiter requests to publish the posting.",
                "6. The system verifies Quota_Count > 0, Deadline_At > Now() within the term window (BR-ADM-TRM-002), and at least one linked major (BR-REC-POS-002). (see 1.0.E2)",
                "7. The system checks POSTING_REQUIRES_ADMIN_APPROVAL: if true, transitions to PENDING_APPROVAL for Admin review (BR-ADM-POS-001); otherwise transitions directly to PUBLISHED.",
            ]),
        ],
        af_vi=[
            ("1.1 Xem và cập nhật hồ sơ đơn vị / tin tuyển dụng", [
                "1. Đơn vị xem hoặc sửa thông tin hồ sơ tổ chức (Organization) hoặc chỉnh sửa tin thuộc tổ chức mình (BR-AUTH-004). Nếu sửa nội dung trọng yếu của tin đã công bố khi cờ POSTING_REQUIRES_ADMIN_APPROVAL bật, tin quay về PENDING_APPROVAL để duyệt lại (BR-ADM-POS-001).",
            ]),
            ("1.2 Chủ động đóng tin tuyển dụng", [
                "1. Đơn vị chọn đóng một tin đang PUBLISHED.",
                "2. Hệ thống cập nhật Posting_Status = CLOSED và ghi nhận Closed_At; các đơn đã nộp trước đó vẫn tiếp tục được xử lý bình thường (BR-REC-POS-004). Use case kết thúc.",
            ]),
        ],
        af_en=[
            ("1.1 View and update organization profile or posting", [
                "1. The recruiter views/updates their organization profile or edits an owned posting (BR-AUTH-004). Substantive edits while POSTING_REQUIRES_ADMIN_APPROVAL is enabled return the posting to PENDING_APPROVAL (BR-ADM-POS-001).",
            ]),
            ("1.2 Manually close a job posting", [
                "1. The recruiter closes a PUBLISHED posting.",
                "2. The system sets Posting_Status = CLOSED and records Closed_At; previously submitted applications remain unaffected (BR-REC-POS-004).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Đơn vị chưa được Admin phê duyệt", [
                "1. Hệ thống từ chối tạo hoặc công bố tin (BR-ADM-ORG-001, BR-REC-POS-001) và hiển thị trạng thái duyệt hiện tại của đơn vị.",
            ]),
            ("1.0.E2 Dữ liệu công bố không hợp lệ (chỉ tiêu <= 0, hạn quá khứ hoặc thiếu ngành học)", [
                "1. Hệ thống từ chối công bố (BR-REC-POS-002, BR-REC-POS-003) và giữ tin ở trạng thái DRAFT.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Organization not approved", [
                "1. The system rejects posting creation or publication (BR-ADM-ORG-001, BR-REC-POS-001) and displays the organization's approval state.",
            ]),
            ("1.0.E2 Invalid publication fields", [
                "1. The system rejects publication (BR-REC-POS-002, BR-REC-POS-003) and keeps the posting in DRAFT.",
            ]),
        ],
        freq_vi="1–5 tin mỗi đơn vị trong một kỳ OJT.",
        freq_en="1–5 postings per organization per OJT term.",
        brs=["BR-ADM-ORG-001", "BR-ADM-POS-001", "BR-ADM-CAT-001", "BR-ADM-TRM-002", "BR-AUTH-004", "BR-REC-POS-001", "BR-REC-POS-002", "BR-REC-POS-003", "BR-REC-POS-004"],
        assump_vi="Kỳ OJT hiện tại và danh mục ngành/kỹ năng đã được Quản trị viên thiết lập.",
        assump_en="The current OJT term and major/skill catalogs have been configured by Admin.",
    ),

    "UC-18": _uc(
        diagram_label="View applicants",
        desc_vi="Cho phép Đơn vị tiếp nhận xem danh sách các đơn ứng tuyển nộp vào các tin tuyển dụng thuộc tổ chức mình, mở chi tiết hồ sơ ứng viên và xem bản CV PDF gốc qua đường dẫn ký tạm. Khi mở xem lần đầu một đơn SUBMITTED, đơn tự động chuyển sang UNDER_REVIEW. Có thể mở rộng bởi UC-25 (Evidence-grounded matching with AI).",
        desc_en="Enables Recruiters to list applications belonging strictly to their own organization's postings, inspect applicant details, and view the original PDF CV via signed URL. Opening a SUBMITTED application for the first time transitions it to UNDER_REVIEW. Optionally extended by UC-25.",
        trig_vi="Đơn vị tiếp nhận mở danh sách ứng viên của một tin tuyển dụng để sàng lọc.",
        trig_en="A recruiter opens the applicant list of a job posting to screen candidates.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc OrganizationMember đang hoạt động.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role RECRUITER as an active OrganizationMember.",
        ],
        post_vi=[
            "POST-1. Đơn vị xem được danh sách ứng viên và bản CV PDF gốc thuộc đúng tổ chức mình.",
            "POST-2. Đơn đang ở trạng thái SUBMITTED khi được mở xem lần đầu sẽ chuyển sang UNDER_REVIEW và ghi vào ApplicationStatusHistory (BR-REC-SCR-001, BR-STU-APP-004).",
        ],
        post_en=[
            "POST-1. The recruiter accesses candidate profiles and original PDF CVs scoped strictly to their organization.",
            "POST-2. A SUBMITTED application viewed for the first time transitions to UNDER_REVIEW and logs ApplicationStatusHistory (BR-REC-SCR-001, BR-STU-APP-004).",
        ],
        nf_vi=[
            ("1.0 Xem danh sách ứng viên và chi tiết hồ sơ ứng viên", [
                "1. Đơn vị tiếp nhận chọn một tin tuyển dụng của tổ chức mình để xem danh sách ứng viên.",
                "2. Hệ thống kiểm tra tin tuyển dụng thuộc đúng Organization_ID của đơn vị (BR-AUTH-004). (xem 1.0.E1)",
                "3. Hệ thống trả về danh sách ứng viên (mã đơn, thông tin sinh viên, trạng thái đơn, thời điểm nộp, điểm khớp AI tham khảo nếu đã chạy UC-25).",
                "4. (Tùy chọn mở rộng UC-25) Đơn vị có thể kích hoạt Evidence-Grounded Matching để AI xếp hạng tham khảo kèm dẫn chứng từ CV.",
                "5. Đơn vị chọn xem chi tiết một ứng viên cụ thể.",
                "6. Nếu đơn đang ở trạng thái SUBMITTED, hệ thống chuyển trạng thái đơn sang UNDER_REVIEW và ghi một dòng bất biến vào ApplicationStatusHistory (BR-REC-SCR-001, BR-STU-APP-004).",
                "7. Khi đơn vị yêu cầu xem tệp CV gốc, hệ thống cấp Signed URL ngắn hạn có hiệu lực SIGNED_URL_TTL_SECONDS giây để hiển thị tệp PDF gốc (BR-AUTH-005, BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View posting applicants and candidate detail", [
                "1. The recruiter selects one of their organization's postings to view applicants.",
                "2. The system verifies the posting belongs to the recruiter's Organization_ID (BR-AUTH-004). (see 1.0.E1)",
                "3. The system returns the applicant list (application ID, student summary, status, submission time, optional AI match score from UC-25).",
                "4. (Optional extension UC-25) The recruiter may run Evidence-Grounded Matching for advisory ranking with CV citations.",
                "5. The recruiter opens an individual applicant's detail view.",
                "6. If the application is currently SUBMITTED, the system transitions it to UNDER_REVIEW and writes ApplicationStatusHistory (BR-REC-SCR-001, BR-STU-APP-004).",
                "7. When viewing the original CV, the system issues a short-lived signed URL valid for SIGNED_URL_TTL_SECONDS seconds (BR-AUTH-005, BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Truy cập tin hoặc ứng viên của đơn vị khác", [
                "1. Hệ thống từ chối hoàn toàn yêu cầu truy cập chéo tổ chức và ghi nhận cảnh báo bảo mật (BR-AUTH-004).",
            ]),
            ("1.0.E2 Kho lưu trữ tệp CV tạm thời không khả dụng", [
                "1. Hệ thống không cấp được Signed URL và thông báo cho đơn vị thử tải lại bản PDF sau.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Cross-organization access attempt", [
                "1. The system denies cross-tenant access and logs a security audit event (BR-AUTH-004).",
            ]),
            ("1.0.E2 CV storage unavailable", [
                "1. The system fails to issue a signed URL and asks the recruiter to retry shortly.",
            ]),
        ],
        freq_vi="Hàng ngày trong giai đoạn tuyển chọn (FLOW-03).",
        freq_en="Daily during candidate screening (FLOW-03).",
        brs=["BR-AUTH-004", "BR-AUTH-005", "BR-REC-SCR-001", "BR-STU-APP-004", "BR-AI-HUM-001"],
        assump_vi="Sinh viên đã nộp đơn kèm tệp CV PDF hợp lệ ở UC-06.",
        assump_en="Students have submitted applications with valid PDF CVs in UC-06.",
    ),

    "UC-19": _uc(
        diagram_label="Review application",
        desc_vi="Cho phép Đơn vị tiếp nhận đưa ra quyết định sàng lọc hồ sơ: đưa vào danh sách mời phỏng vấn (SHORTLISTED) hoặc từ chối (REJECTED) theo đúng đồ thị chuyển trạng thái hợp lệ. Quyết định cuối luôn thuộc về con người (BR-AI-HUM-001). Có thể mở rộng bởi UC-26 (Phase 2).",
        desc_en="Enables Recruiters to record human screening decisions: move an application to SHORTLISTED or REJECTED following valid state-machine transitions. Final decisions always remain human-controlled (BR-AI-HUM-001). Optionally extended by UC-26 (Phase 2).",
        trig_vi="Đơn vị tiếp nhận hoàn tất xem xét hồ sơ ứng viên và chọn duyệt vào vòng phỏng vấn hoặc từ chối.",
        trig_en="A recruiter finishes reviewing a candidate profile and decides to shortlist or reject.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc tổ chức sở hữu tin tuyển dụng.",
            "PRE-2. Đơn ứng tuyển đang ở trạng thái UNDER_REVIEW (BR-REC-SCR-001).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER belonging to the posting's organization.",
            "PRE-2. The application is currently in UNDER_REVIEW status (BR-REC-SCR-001).",
        ],
        post_vi=[
            "POST-1. Trạng thái đơn chuyển sang SHORTLISTED hoặc REJECTED kèm ghi chú/lý do và được ghi bất biến vào ApplicationStatusHistory.",
            "POST-2. Nếu REJECTED: kiểm tra ngưỡng từ chối liên tiếp của sinh viên (BR-STU-OFR-003) và cập nhật TermEnrollment về ELIGIBLE nếu sinh viên không còn đơn hoạt động nào khác.",
        ],
        post_en=[
            "POST-1. Application transitions to SHORTLISTED or REJECTED with notes/reason and an immutable ApplicationStatusHistory record.",
            "POST-2. On REJECTED: consecutive rejection threshold is evaluated (BR-STU-OFR-003) and TermEnrollment reverts to ELIGIBLE if no active applications remain.",
        ],
        nf_vi=[
            ("1.0 Chuyển trạng thái xét duyệt đơn ứng tuyển", [
                "1. Đơn vị tiếp nhận chọn quyết định SHORTLISTED hoặc REJECTED đối với một đơn đang UNDER_REVIEW (kèm lý do khi từ chối).",
                "2. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004) và tính hợp lệ của bước chuyển UNDER_REVIEW -> SHORTLISTED / REJECTED (BR-REC-SCR-001). (xem 1.0.E1)",
                "3. Hệ thống cập nhật Application_Status và ghi bản ghi bất biến vào ApplicationStatusHistory (BR-STU-APP-004).",
                "4. Nếu kết quả là REJECTED, hệ thống kiểm tra tổng số đơn bị từ chối/rớt phỏng vấn của sinh viên có đạt AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT để cập nhật/gợi ý trạng thái AWAITING_ASSIGNMENT hay không (BR-STU-OFR-003), hoặc trả TermEnrollment về ELIGIBLE nếu hết đơn hoạt động.",
                "5. Hệ thống gửi thông báo kết quả sàng lọc cho sinh viên (qua SignalR/Email). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Record application screening decision", [
                "1. The recruiter chooses SHORTLISTED or REJECTED for an UNDER_REVIEW application (providing a reason when rejecting).",
                "2. The system verifies organization ownership (BR-AUTH-004) and valid transition UNDER_REVIEW -> SHORTLISTED / REJECTED (BR-REC-SCR-001). (see 1.0.E1)",
                "3. The system updates Application_Status and inserts an immutable ApplicationStatusHistory entry (BR-STU-APP-004).",
                "4. If REJECTED, the system evaluates cumulative rejections against AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT (BR-STU-OFR-003) or reverts TermEnrollment to ELIGIBLE if no active applications remain.",
                "5. The system notifies the student of the screening outcome.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Chuyển trạng thái sai quy trình hoặc nhảy cóc", [
                "1. Hệ thống từ chối cập nhật (BR-REC-SCR-001) khi đơn chưa ở trạng thái UNDER_REVIEW hoặc đã kết thúc.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid state transition", [
                "1. The system rejects the update (BR-REC-SCR-001) if the application is not in UNDER_REVIEW.",
            ]),
        ],
        freq_vi="Theo từng hồ sơ ứng viên trong giai đoạn sàng lọc (FLOW-03).",
        freq_en="Per applicant during candidate screening (FLOW-03).",
        brs=["BR-AUTH-004", "BR-REC-SCR-001", "BR-STU-APP-004", "BR-STU-OFR-003", "BR-AI-HUM-001"],
        assump_vi="Đơn vị tiếp nhận đã mở xem chi tiết hồ sơ ứng viên ở UC-18.",
        assump_en="The recruiter has previously reviewed the candidate details in UC-18.",
    ),

    "UC-20": _uc(
        diagram_label="Schedule interview",
        desc_vi="Cho phép Đơn vị tiếp nhận quản lý thành viên/người phỏng vấn của tổ chức, xem lịch phỏng vấn, đề xuất ca phỏng vấn mới (hoặc đề xuất lại sau khi sinh viên xin đổi ca) và hủy ca phỏng vấn. Bắt buộc bao gồm UC-27 (Check interview conflicts) và có thể mở rộng bởi UC-28 (Generate interview questions with AI).",
        desc_en="Enables Recruiters to manage organization interviewers, view interview schedules, propose new interview slots (or re-propose after a reschedule request), and cancel slots. Mandatorily includes UC-27 (Check interview conflicts) and optionally extends to UC-28.",
        trig_vi="Đơn vị tiếp nhận cần sắp xếp lịch phỏng vấn cho ứng viên đã SHORTLISTED hoặc phản hồi yêu cầu đổi ca của sinh viên.",
        trig_en="A recruiter arranges an interview for a SHORTLISTED candidate or responds to a student's reschedule request.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc tổ chức sở hữu đơn ứng tuyển.",
            "PRE-2. Đơn ứng tuyển đang ở trạng thái SHORTLISTED hoặc đang có ca ở trạng thái RESCHEDULE_REQUESTED (BR-REC-INT-001).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the application.",
            "PRE-2. The application is SHORTLISTED or has an interview in RESCHEDULE_REQUESTED status (BR-REC-INT-001).",
        ],
        post_vi=[
            "POST-1. Một bản ghi Interview mới được tạo ở trạng thái PROPOSED kèm danh sách hội đồng phỏng vấn (Interview_OrganizationMember).",
            "POST-2. Nếu là đề xuất lại sau khi sinh viên đổi ca: ca cũ có trạng thái RESCHEDULE_REQUESTED tự động chuyển sang CANCELLED (BR-REC-INT-003).",
        ],
        post_en=[
            "POST-1. A new Interview record is created in PROPOSED status linked to assigned panel members (Interview_OrganizationMember).",
            "POST-2. If replacing a reschedule-requested slot, the previous slot automatically transitions to CANCELLED (BR-REC-INT-003).",
        ],
        nf_vi=[
            ("1.0 Đề xuất ca phỏng vấn cho ứng viên", [
                "1. Đơn vị tiếp nhận chọn đơn ứng tuyển ở trạng thái SHORTLISTED (hoặc có yêu cầu đổi ca), nhập khung giờ [Starts_At, Ends_At), hình thức (Online/Offline), địa điểm/liên kết họp và chọn thành viên hội đồng phỏng vấn từ danh sách thành viên đơn vị.",
                "2. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004) và trạng thái hợp lệ của đơn (BR-REC-INT-001). (xem 1.0.E1)",
                "3. Hệ thống thực hiện UC-27 (Check interview conflicts) trong transaction khóa dữ liệu để kiểm tra không trùng lịch hai chiều cho sinh viên và từng thành viên hội đồng phỏng vấn (BR-REC-INT-002). (xem 1.0.E2)",
                "4. Nếu đơn trước đó có ca đang ở trạng thái RESCHEDULE_REQUESTED, hệ thống chuyển ca cũ sang CANCELLED để bảo toàn lịch sử (BR-REC-INT-003).",
                "5. Hệ thống tạo bản ghi Interview mới ở trạng thái PROPOSED, gắn danh sách thành viên hội đồng (Interview_OrganizationMember) và gửi thông báo tới sinh viên để xác nhận (UC-08).",
                "6. (Tùy chọn mở rộng UC-28) Đơn vị có thể yêu cầu AI sinh bộ câu hỏi phỏng vấn xoáy điểm mờ trên CV. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Propose an interview slot", [
                "1. The recruiter selects a SHORTLISTED (or reschedule-pending) application, enters [Starts_At, Ends_At), mode (Online/Offline), location/meeting link, and assigns interviewers from organization members.",
                "2. The system verifies organization ownership (BR-AUTH-004) and eligible application status (BR-REC-INT-001). (see 1.0.E1)",
                "3. The system executes UC-27 (Check interview conflicts) inside a locked transaction to verify zero two-sided overlap for the student and all assigned interviewers (BR-REC-INT-002). (see 1.0.E2)",
                "4. If replacing a slot in RESCHEDULE_REQUESTED, the prior Interview transitions to CANCELLED to preserve history (BR-REC-INT-003).",
                "5. The system inserts the new Interview in PROPOSED status with Interview_OrganizationMember links and notifies the student for confirmation (UC-08).",
                "6. (Optional extension UC-28) The recruiter may generate CV-gap interview questions with AI.",
            ]),
        ],
        af_vi=[
            ("1.1 Quản lý thành viên / người phỏng vấn của đơn vị", [
                "1. Đơn vị xem danh sách, thêm mới hoặc cập nhật/vô hiệu hóa thành viên hội đồng phỏng vấn thuộc tổ chức mình (BR-AUTH-004).",
            ]),
            ("1.2 Hủy ca phỏng vấn", [
                "1. Đơn vị chọn hủy một ca phỏng vấn chưa hoàn tất (PROPOSED hoặc CONFIRMED) kèm lý do.",
                "2. Hệ thống chuyển Interview sang CANCELLED, đồng thời cập nhật trạng thái đơn về SHORTLISTED nếu trước đó là INTERVIEW_SCHEDULED để sẵn sàng đặt lại lịch mới, ghi ApplicationStatusHistory và thông báo cho sinh viên.",
            ]),
        ],
        af_en=[
            ("1.1 Manage organization interviewers", [
                "1. The recruiter lists, adds, updates, or deactivates interviewer members within their organization (BR-AUTH-004).",
            ]),
            ("1.2 Cancel an interview slot", [
                "1. The recruiter cancels an uncompleted interview (PROPOSED or CONFIRMED) with a reason.",
                "2. The system transitions Interview to CANCELLED, reverts Application to SHORTLISTED if it was INTERVIEW_SCHEDULED, logs ApplicationStatusHistory, and notifies the student.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Đơn không ở trạng thái được phép đặt lịch", [
                "1. Hệ thống từ chối tạo ca (BR-REC-INT-001) khi đơn chưa SHORTLISTED hoặc đã kết thúc.",
            ]),
            ("1.0.E2 Phát hiện xung đột lịch phỏng vấn hai chiều", [
                "1. Từ UC-27: hệ thống hủy giao dịch và trả về thông tin khung giờ xung đột để đơn vị chọn lại thời gian khác (BR-REC-INT-002).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Application ineligible for scheduling", [
                "1. The system rejects slot creation (BR-REC-INT-001) if the application is not SHORTLISTED or is closed.",
            ]),
            ("1.0.E2 Two-sided schedule conflict detected", [
                "1. From UC-27: the system aborts and returns conflicting time details so the recruiter can choose another slot (BR-REC-INT-002).",
            ]),
        ],
        freq_vi="Theo từng ứng viên được shortlist (FLOW-03).",
        freq_en="Per shortlisted candidate during FLOW-03.",
        brs=["BR-AUTH-004", "BR-REC-INT-001", "BR-REC-INT-002", "BR-REC-INT-003", "BR-STU-APP-004"],
        assump_vi="Các thành viên hội đồng phỏng vấn của đơn vị đã được khai báo trong OrganizationMember.",
        assump_en="Organization interviewers have been registered in OrganizationMember.",
    ),

    "UC-21": _uc(
        diagram_label="Record interview result",
        desc_vi="Cho phép Đơn vị tiếp nhận ghi nhận kết quả buổi phỏng vấn (PASSED hoặc FAILED) kèm nhận xét đánh giá. Có thể mở rộng bởi UC-29 (Draft rubric & reply email with AI).",
        desc_en="Enables Recruiters to record the outcome of an interview (PASSED or FAILED) along with evaluation notes. Optionally extended by UC-29 (Draft rubric & reply email with AI).",
        trig_vi="Đơn vị tiếp nhận hoàn thành buổi phỏng vấn và cập nhật kết quả đánh giá ứng viên.",
        trig_en="A recruiter completes an interview session and records the evaluation outcome.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc tổ chức sở hữu ca phỏng vấn.",
            "PRE-2. Ca phỏng vấn đang ở trạng thái CONFIRMED hoặc COMPLETED (BR-REC-INT-004).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the interview.",
            "PRE-2. The interview is currently in CONFIRMED or COMPLETED status (BR-REC-INT-004).",
        ],
        post_vi=[
            "POST-1. Ca phỏng vấn chuyển sang COMPLETED với Interview_Result = PASSED hoặc FAILED.",
            "POST-2. Đơn ứng tuyển chuyển sang INTERVIEWED_PASSED hoặc INTERVIEWED_FAILED và ghi vào ApplicationStatusHistory.",
        ],
        post_en=[
            "POST-1. Interview transitions to COMPLETED with Interview_Result = PASSED or FAILED.",
            "POST-2. Application transitions to INTERVIEWED_PASSED or INTERVIEWED_FAILED with an ApplicationStatusHistory entry.",
        ],
        nf_vi=[
            ("1.0 Ghi nhận kết quả phỏng vấn", [
                "1. (Tùy chọn mở rộng UC-29) Đơn vị có thể dùng AI để soạn rubric chấm điểm và bản nháp email phản hồi.",
                "2. Đơn vị chọn kết quả PASSED hoặc FAILED cho ca phỏng vấn và nhập nhận xét đánh giá.",
                "3. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004) và xác nhận ca phỏng vấn đang ở trạng thái CONFIRMED hoặc COMPLETED (BR-REC-INT-004). (xem 1.0.E1)",
                "4. Hệ thống cập nhật Interview thành COMPLETED với kết quả đã chọn, đồng thời chuyển trạng thái đơn Application sang INTERVIEWED_PASSED hoặc INTERVIEWED_FAILED và ghi ApplicationStatusHistory (BR-STU-APP-004).",
                "5. Nếu kết quả là FAILED, hệ thống kiểm tra ngưỡng từ chối/rớt của sinh viên theo BR-STU-OFR-003 và hoàn trả TermEnrollment về ELIGIBLE nếu sinh viên không còn đơn hoạt động nào khác.",
                "6. Hệ thống gửi thông báo kết quả tới sinh viên. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Record interview outcome", [
                "1. (Optional extension UC-29) The recruiter may draft an evaluation rubric and reply email with AI.",
                "2. The recruiter selects PASSED or FAILED for the interview and enters evaluation notes.",
                "3. The system verifies organization ownership (BR-AUTH-004) and confirms Interview status is CONFIRMED or COMPLETED (BR-REC-INT-004). (see 1.0.E1)",
                "4. The system sets Interview to COMPLETED with the recorded result, transitions Application to INTERVIEWED_PASSED or INTERVIEWED_FAILED, and logs ApplicationStatusHistory (BR-STU-APP-004).",
                "5. If FAILED, the system evaluates consecutive failure count per BR-STU-OFR-003 and reverts TermEnrollment to ELIGIBLE if no active applications remain.",
                "6. The system notifies the student of the interview result.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Ca phỏng vấn chưa được xác nhận hoặc đã hủy", [
                "1. Hệ thống từ chối ghi nhận kết quả khi ca phỏng vấn không ở trạng thái CONFIRMED hoặc COMPLETED (BR-REC-INT-004).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Interview not confirmed or already cancelled", [
                "1. The system rejects outcome recording if Interview is neither CONFIRMED nor COMPLETED (BR-REC-INT-004).",
            ]),
        ],
        freq_vi="Sau mỗi buổi phỏng vấn hoàn tất (FLOW-03).",
        freq_en="After each completed interview in FLOW-03.",
        brs=["BR-AUTH-004", "BR-REC-INT-004", "BR-STU-APP-004", "BR-STU-OFR-003", "BR-AI-HUM-001"],
        assump_vi="Sinh viên đã xác nhận tham gia ca phỏng vấn ở UC-08.",
        assump_en="The student confirmed the interview slot in UC-08.",
    ),

    "UC-22": _uc(
        diagram_label="Send offer",
        desc_vi="Cho phép Đơn vị tiếp nhận gửi lời mời thực tập (Offer) kèm điều kiện và thời hạn phản hồi (TTL) cho ứng viên đã vượt qua phỏng vấn (INTERVIEWED_PASSED), hoặc chủ động thu hồi Offer đang chờ phản hồi để giải phóng chỉ tiêu.",
        desc_en="Enables Recruiters to send internship offers with terms and a response deadline (TTL) to candidates who passed interviews (INTERVIEWED_PASSED), or withdraw pending offers to release held quota.",
        trig_vi="Đơn vị tiếp nhận muốn gửi lời mời thực tập cho ứng viên đạt phỏng vấn hoặc thu hồi Offer chưa được phản hồi.",
        trig_en="A recruiter issues an internship offer to a passed candidate or withdraws an unanswered offer.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc tổ chức sở hữu đơn ứng tuyển.",
            "PRE-2. Khi gửi mới: đơn ở trạng thái INTERVIEWED_PASSED, chưa có Offer hiệu lực (BR-REC-OFR-003) và tin còn chỉ tiêu (BR-REC-OFR-001).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the application.",
            "PRE-2. For sending: Application is INTERVIEWED_PASSED, has no active Offer (BR-REC-OFR-003), and posting has remaining quota (BR-REC-OFR-001).",
        ],
        post_vi=[
            "POST-1. Khi gửi Offer: bản ghi Offer tạo ở trạng thái OFFERED giữ ngay 01 suất chỉ tiêu (BR-REC-OFR-004), Application chuyển sang OFFERED và ghi ApplicationStatusHistory.",
            "POST-2. Khi thu hồi: Offer chuyển sang WITHDRAWN, suất giữ chỗ tự động giải phóng và Application quay về trạng thái phù hợp kèm nhật ký lịch sử.",
        ],
        post_en=[
            "POST-1. On send: an Offer is created in OFFERED status immediately holding 1 quota slot (BR-REC-OFR-004), Application transitions to OFFERED, and ApplicationStatusHistory is logged.",
            "POST-2. On withdrawal: Offer transitions to WITHDRAWN, held quota is released, and Application status is updated with history.",
        ],
        nf_vi=[
            ("1.0 Gửi lời mời thực tập (Offer)", [
                "1. Đơn vị tiếp nhận chọn ứng viên có đơn ở trạng thái INTERVIEWED_PASSED, nhập thông tin điều kiện thực tập (vị trí, trợ cấp, ngày dự kiến bắt đầu) và thời hạn phản hồi Expires_At (mặc định gợi ý theo OFFER_DEFAULT_TTL_HOURS).",
                "2. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004), trạng thái đơn INTERVIEWED_PASSED (BR-REC-OFR-001) và thời lượng hiệu lực Expires_At - Sent_At >= OFFER_MIN_TTL_HOURS (BR-REC-OFR-002). (xem 1.0.E1, 1.0.E2)",
                "3. Hệ thống khóa dòng tin tuyển dụng và kiểm tra còn chỉ tiêu trống (Remaining_Quota > 0) đồng thời đơn chưa có Offer hiệu lực nào (BR-REC-OFR-001, BR-REC-OFR-003). (xem 1.0.E3)",
                "4. Hệ thống tạo Offer ở trạng thái OFFERED (lập tức giữ 01 suất chỉ tiêu theo BR-REC-OFR-004), chuyển Application sang OFFERED, ghi ApplicationStatusHistory (BR-STU-APP-004) và gửi thông báo tới sinh viên. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Send an internship offer", [
                "1. The recruiter selects an INTERVIEWED_PASSED application, specifies offer terms (role, allowance, expected start date) and response deadline Expires_At (defaulting to OFFER_DEFAULT_TTL_HOURS).",
                "2. The system verifies organization ownership (BR-AUTH-004), application status INTERVIEWED_PASSED (BR-REC-OFR-001), and TTL duration >= OFFER_MIN_TTL_HOURS (BR-REC-OFR-002). (see 1.0.E1, 1.0.E2)",
                "3. The system row-locks the posting, confirms Remaining_Quota > 0, and verifies no active Offer exists for this application (BR-REC-OFR-001, BR-REC-OFR-003). (see 1.0.E3)",
                "4. The system creates the Offer in OFFERED status (immediately reserving 1 quota slot per BR-REC-OFR-004), transitions Application to OFFERED, logs ApplicationStatusHistory (BR-STU-APP-004), and notifies the student.",
            ]),
        ],
        af_vi=[
            ("1.1 Thu hồi lời mời đang chờ phản hồi", [
                "1. Đơn vị chọn thu hồi một Offer đang ở trạng thái OFFERED kèm lý do.",
                "2. Hệ thống cập nhật Offer sang WITHDRAWN (giải phóng ngay 01 suất chỉ tiêu giữ chỗ theo BR-REC-OFR-004), cập nhật Application về trạng thái INTERVIEWED_PASSED (hoặc CANCELLED tùy chính sách thu hồi) kèm ghi nhận ApplicationStatusHistory và thông báo cho sinh viên.",
            ]),
        ],
        af_en=[
            ("1.1 Withdraw a pending offer", [
                "1. The recruiter chooses to withdraw an OFFERED offer with a reason.",
                "2. The system sets Offer to WITHDRAWN (immediately releasing the held quota slot per BR-REC-OFR-004), updates Application status with ApplicationStatusHistory, and notifies the student.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Đơn chưa đạt phỏng vấn hoặc đã có Offer hiệu lực", [
                "1. Hệ thống từ chối gửi Offer mới khi đơn không ở INTERVIEWED_PASSED hoặc đã tồn tại Offer OFFERED/ACCEPTED (BR-REC-OFR-001, BR-REC-OFR-003).",
            ]),
            ("1.0.E2 Thời hạn phản hồi ngắn hơn mức tối thiểu", [
                "1. Hệ thống từ chối khi Expires_At - Sent_At < OFFER_MIN_TTL_HOURS và gợi ý sử dụng OFFER_DEFAULT_TTL_HOURS (BR-REC-OFR-002).",
            ]),
            ("1.0.E3 Vị trí tuyển dụng đã hết chỉ tiêu", [
                "1. Hệ thống từ chối gửi Offer do Remaining_Quota <= 0 (BR-REC-OFR-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Application not passed or active offer already exists", [
                "1. The system rejects offer creation when status != INTERVIEWED_PASSED or an active offer exists (BR-REC-OFR-001, BR-REC-OFR-003).",
            ]),
            ("1.0.E2 Offer TTL below minimum", [
                "1. The system rejects when Expires_At - Sent_At < OFFER_MIN_TTL_HOURS and suggests OFFER_DEFAULT_TTL_HOURS (BR-REC-OFR-002).",
            ]),
            ("1.0.E3 Posting quota exhausted", [
                "1. The system rejects offer issuance when Remaining_Quota <= 0 (BR-REC-OFR-001).",
            ]),
        ],
        freq_vi="Theo từng ứng viên vượt qua phỏng vấn (FLOW-04).",
        freq_en="Per candidate who passes interviews in FLOW-04.",
        brs=["BR-AUTH-004", "BR-REC-OFR-001", "BR-REC-OFR-002", "BR-REC-OFR-003", "BR-REC-OFR-004", "BR-STU-APP-004"],
        assump_vi="Các tham số OFFER_MIN_TTL_HOURS và OFFER_DEFAULT_TTL_HOURS đã cấu hình trong TermSetting.",
        assump_en="OFFER_MIN_TTL_HOURS and OFFER_DEFAULT_TTL_HOURS are configured in TermSetting.",
    ),

    "UC-23": _uc(
        diagram_label="Track confirmed students",
        desc_vi="Cho phép Đơn vị tiếp nhận theo dõi danh sách sinh viên đã chấp nhận Offer (ACCEPTED) của đơn vị trong kỳ OJT hiện tại kèm số lượng chỉ tiêu đã chốt và chỉ tiêu còn lại của từng vị trí.",
        desc_en="Enables Recruiters to track all students who have confirmed offers (ACCEPTED) for their organization in the current term, alongside filled and remaining quotas per posting.",
        trig_vi="Đơn vị tiếp nhận kiểm tra danh sách thực tập sinh đã chốt vị trí để chuẩn bị tiếp nhận.",
        trig_en="A recruiter reviews the list of confirmed OJT interns to prepare onboarding.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER thuộc OrganizationMember đang hoạt động.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER as an active OrganizationMember.",
        ],
        post_vi=[
            "POST-1. Đơn vị nắm được danh sách sinh viên đã xác nhận (họ tên, MSSV, chuyên ngành, email liên hệ, vị trí thực tập, thời điểm xác nhận) và chỉ tiêu còn lại thực tế của từng tin.",
        ],
        post_en=[
            "POST-1. The recruiter views confirmed interns (name, student code, major, contact email, position, confirmation timestamp) and real-time remaining quotas.",
        ],
        nf_vi=[
            ("1.0 Theo dõi danh sách sinh viên đã xác nhận", [
                "1. Đơn vị tiếp nhận yêu cầu xem danh sách sinh viên đã chốt vị trí OJT tại đơn vị mình (có thể lọc theo vị trí tuyển dụng hoặc kỳ OJT).",
                "2. Hệ thống lọc dữ liệu theo đúng Organization_ID của thành viên đang đăng nhập (BR-AUTH-004). (xem 1.0.E1)",
                "3. Hệ thống truy xuất các Offer có trạng thái ACCEPTED và TermEnrollment có trạng thái PLACED tương ứng, đồng thời tính động chỉ tiêu đã chốt và chỉ tiêu còn lại của mỗi tin (BR-STU-SRC-002, BR-ADM-REP-001).",
                "4. Hệ thống hiển thị danh sách sinh viên đã xác nhận và số liệu chỉ tiêu từng vị trí. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Track confirmed OJT students", [
                "1. The recruiter requests the list of confirmed students for their organization (optionally filtered by posting or term).",
                "2. The system scopes queries strictly to the logged-in recruiter's Organization_ID (BR-AUTH-004). (see 1.0.E1)",
                "3. The system retrieves ACCEPTED offers and matching PLACED enrollments, dynamically calculating filled and remaining quotas per posting (BR-STU-SRC-002, BR-ADM-REP-001).",
                "4. The system presents the confirmed roster and per-posting quota summary.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Chưa có sinh viên nào xác nhận Offer", [
                "1. Hệ thống trả về danh sách trống kèm số liệu chỉ tiêu còn lại hiện tại của các tin tuyển dụng.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 No confirmed students yet", [
                "1. The system returns an empty list alongside current remaining quota figures.",
            ]),
        ],
        freq_vi="Hàng tuần trong giai đoạn chốt Offer và trước ngày bắt đầu OJT (FLOW-04).",
        freq_en="Weekly during offer confirmation and prior to OJT onboarding (FLOW-04).",
        brs=["BR-AUTH-004", "BR-STU-SRC-002", "BR-ADM-REP-001"],
        assump_vi="Sinh viên đã phản hồi Accept Offer qua UC-09.",
        assump_en="Students have accepted offers via UC-09.",
    ),

    "UC-24": _uc(
        diagram_label="Review JD vs student pool with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-17 giúp Đơn vị tiếp nhận nhờ AI đánh giá mô tả công việc (JD) và danh sách kỹ năng yêu cầu so với mặt bằng hồ sơ/CV sinh viên hiện có trong kỳ OJT để điều chỉnh yêu cầu thực tế hơn trước khi công bố tin.",
        desc_en="Optional extension of UC-17 enabling Recruiters to use AI to benchmark a job description (JD) and required skills against the current student CV pool so requirements can be calibrated prior to publication.",
        trig_vi="Đơn vị tiếp nhận đang soạn thảo hoặc chỉnh sửa tin tuyển dụng (UC-17) và muốn kiểm tra độ phù hợp của JD với nguồn ứng viên.",
        trig_en="A recruiter drafting or editing a posting (UC-17) requests AI benchmarking against the student pool.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER và tin tuyển dụng thuộc tổ chức của mình.",
            "PRE-2. Hệ thống có dữ liệu tổng hợp kỹ năng từ mặt bằng CV sinh viên trong kỳ.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the target posting.",
            "PRE-2. Aggregated skill distribution data from the current student CV pool is available.",
        ],
        post_vi=[
            "POST-1. Kết quả nhận xét và gợi ý điều chỉnh JD được lưu từng mục trong AiAnalysis / AiAnalysisItem (BR-AI-INT-001).",
            "POST-2. Đơn vị tự quyết định áp dụng hay bỏ qua gợi ý; AI không tự động chỉnh sửa tin tuyển dụng (BR-AI-HUM-001).",
        ],
        post_en=[
            "POST-1. Structured JD review findings and calibration suggestions are persisted in AiAnalysis / AiAnalysisItem (BR-AI-INT-001).",
            "POST-2. The recruiter retains full control over edits; AI never modifies the posting automatically (BR-AI-HUM-001).",
        ],
        nf_vi=[
            ("1.0 Đánh giá JD so với mặt bằng sinh viên bằng AI", [
                "1. Đơn vị tiếp nhận yêu cầu đánh giá một bản tin tuyển dụng thuộc tổ chức mình.",
                "2. Hệ thống kiểm tra quyền sở hữu tin tuyển dụng (BR-AUTH-004) và tổng hợp thống kê kỹ năng ẩn danh từ mặt bằng CV sinh viên trong kỳ (không lộ thông tin cá nhân sinh viên).",
                "3. Hệ thống gọi AI-Service qua cổng nội bộ (BR-AUTH-006) để đối chiếu yêu cầu JD với phân bố kỹ năng sinh viên.",
                "4. AI-Service trả về đánh giá độ khắt khe, các kỹ năng hiếm hoặc chưa phù hợp mặt bằng sinh viên OJT và gợi ý điều chỉnh mô tả/kỹ năng ưu tiên. (xem 1.0.E1)",
                "5. Hệ thống lưu từng nhận xét vào AiAnalysis và AiAnalysisItem (BR-AI-INT-001) và hiển thị để đơn vị tham khảo chỉnh sửa (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Review JD against student pool with AI", [
                "1. The recruiter requests an AI review for an owned job posting.",
                "2. The system verifies posting ownership (BR-AUTH-004) and gathers anonymized skill statistics from the term's student CV pool.",
                "3. The system calls AI-Service via the internal gateway (BR-AUTH-006) to benchmark JD requirements against student skill supply.",
                "4. AI-Service returns feasibility feedback, scarce skill warnings, and calibration suggestions. (see 1.0.E1)",
                "5. The system stores line-item findings in AiAnalysis / AiAnalysisItem (BR-AI-INT-001) and presents advisory recommendations to the recruiter (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Dịch vụ AI gián đoạn hoặc quá thời gian", [
                "1. Hệ thống kích hoạt fallback an toàn sau AI_CALL_TIMEOUT_SECONDS, cho phép đơn vị tiếp tục lưu hoặc công bố tin thủ công ở UC-17 (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 AI service timeout or failure", [
                "1. The system triggers safe fallback after AI_CALL_TIMEOUT_SECONDS, letting the recruiter continue editing/publishing manually in UC-17 (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="1–2 lần mỗi tin tuyển dụng mới tạo.",
        freq_en="1–2 times per newly authored job posting.",
        brs=["BR-AUTH-004", "BR-AUTH-006", "BR-AI-INT-001", "BR-AI-HUM-001", "BR-AI-FLB-001"],
        assump_vi="Có đủ dữ liệu kỹ năng sinh viên trong kỳ hoặc dữ liệu tham chiếu kỹ năng chuẩn.",
        assump_en="Sufficient student skill data or standardized skill baseline exists.",
    ),

    "UC-25": _uc(
        diagram_label="Evidence-grounded matching with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-18 giúp Đơn vị tiếp nhận chấm điểm và sắp xếp tham khảo các ứng viên đã nộp đơn vào tin của mình kèm trích dẫn bằng chứng nguyên văn trên CV gốc (số trang, vị trí ký tự để highlight PDF). AI tuyệt đối không tự động loại ứng viên (BR-AI-HUM-001).",
        desc_en="Optional extension of UC-18 enabling Recruiters to score and rank applicants of their posting with verbatim evidence citations mapped to original PDF page/offset coordinates for highlighting. AI never auto-rejects candidates (BR-AI-HUM-001).",
        trig_vi="Đơn vị tiếp nhận đang xem danh sách ứng viên ở UC-18 và yêu cầu AI hỗ trợ đối chiếu hồ sơ.",
        trig_en="A recruiter viewing applicants in UC-18 requests AI evidence-grounded matching.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER và tin tuyển dụng thuộc tổ chức mình (BR-AUTH-004).",
            "PRE-2. Tin tuyển dụng có ít nhất 01 đơn ứng tuyển hợp lệ.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the target posting (BR-AUTH-004).",
            "PRE-2. The posting has at least one submitted application.",
        ],
        post_vi=[
            "POST-1. Kết quả điểm tham khảo và từng bằng chứng trích dẫn (Source_Page_Number, Source_Start_Offset, Source_End_Offset) được lưu vào AiAnalysis và AiAnalysisItem (BR-AI-EVD-001).",
            "POST-2. Đơn vị tiếp nhận vẫn thấy CV PDF gốc và tự thực hiện quyết định Shortlist/Reject ở UC-19 (BR-AI-HUM-001).",
        ],
        post_en=[
            "POST-1. Advisory scores and verbatim evidence items (Source_Page_Number, Source_Start_Offset, Source_End_Offset) are saved in AiAnalysis and AiAnalysisItem (BR-AI-EVD-001).",
            "POST-2. The recruiter retains full access to original PDFs and makes final Shortlist/Reject decisions in UC-19 (BR-AI-HUM-001).",
        ],
        nf_vi=[
            ("1.0 Chấm điểm và trích dẫn bằng chứng CV–JD với AI", [
                "1. Đơn vị tiếp nhận chọn một tin tuyển dụng (hoặc danh sách đơn ứng tuyển thuộc tin của tổ chức mình) để chạy đối chiếu AI.",
                "2. Hệ thống kiểm tra quyền truy cập theo Organization_ID (BR-AUTH-004). (xem 1.0.E1)",
                "3. Hệ thống che toàn bộ thông tin định danh cá nhân trên văn bản CV ứng viên trước khi gửi sang LLM bên ngoài (BR-AI-PII-001, BR-AUTH-006).",
                "4. AI-Service đối chiếu yêu cầu kỹ năng của JD với nội dung CV, tính điểm tham khảo, liệt kê kỹ năng thiếu và trích xuất nguyên văn các đoạn minh chứng kèm tọa độ trang/vị trí trên CV gốc (BR-AI-EVD-001). (xem 1.0.E2)",
                "5. Hệ thống lưu kết quả vào AiAnalysis / AiAnalysisItem và hiển thị bảng xếp hạng tham khảo cùng chức năng tô sáng dẫn chứng trên CV PDF gốc. Mọi trạng thái đơn giữ nguyên để con người xét duyệt (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Run evidence-grounded CV-JD matching", [
                "1. The recruiter selects an owned posting (or specific applications) to run AI matching.",
                "2. The system enforces Organization_ID scoping (BR-AUTH-004). (see 1.0.E1)",
                "3. The system masks PII on candidate CV text before invoking external LLM via AI-Service (BR-AI-PII-001, BR-AUTH-006).",
                "4. AI-Service compares JD criteria against CV text, computes an advisory match score, flags missing skills, and extracts verbatim evidence with PDF page/offset coordinates (BR-AI-EVD-001). (see 1.0.E2)",
                "5. The system stores AiAnalysis / AiAnalysisItem rows and renders advisory rankings with PDF highlight citations; application statuses remain unchanged for human decision (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Truy cập ứng viên không thuộc tổ chức mình", [
                "1. Hệ thống từ chối truy cập chéo tổ chức (BR-AUTH-004).",
            ]),
            ("1.0.E2 Dịch vụ AI quá tải hoặc lỗi", [
                "1. Hệ thống kích hoạt fallback sau AI_CALL_TIMEOUT_SECONDS, hiển thị danh sách ứng viên và CV PDF gốc bình thường để đơn vị tự sàng lọc (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Cross-organization applicant access", [
                "1. The system denies cross-tenant access (BR-AUTH-004).",
            ]),
            ("1.0.E2 AI service timeout or failure", [
                "1. The system falls back safely after AI_CALL_TIMEOUT_SECONDS, keeping candidate lists and original PDFs available for manual screening (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Theo từng đợt nhận hồ sơ ứng viên của tin tuyển dụng (FLOW-03).",
        freq_en="Per batch of applicants received on a posting during FLOW-03.",
        brs=["BR-AUTH-004", "BR-AUTH-006", "BR-AI-PII-001", "BR-AI-EVD-001", "BR-AI-HUM-001", "BR-AI-FLB-001"],
        assump_vi="CV của ứng viên đã được trích xuất văn bản và lưu trữ hợp lệ.",
        assump_en="Applicant CVs have valid extracted text.",
    ),

    "UC-26": _uc(
        diagram_label="Verify GitHub evidence with AI",
        desc_vi="[Phase 2 — Could] Use Case mở rộng tùy chọn của UC-19 cho phép Đơn vị tiếp nhận kích hoạt tác nhân AI quét các repository GitHub công khai do sinh viên tự khai báo trên hồ sơ để đối chiếu công nghệ thực tế với danh sách kỹ năng ghi trên CV.",
        desc_en="[Phase 2 — Could] Optional extension of UC-19 enabling Recruiters to invoke an AI verification agent on public GitHub repositories declared on a student's profile to cross-check real code artifacts against claimed CV skills.",
        trig_vi="Đơn vị tiếp nhận muốn kiểm chứng thêm năng lực lập trình thực tế từ liên kết GitHub công khai của ứng viên.",
        trig_en="A recruiter wishes to verify claimed technical skills against an applicant's public GitHub repositories.",
        pre_vi=[
            "PRE-1. Sinh viên đã chủ động khai báo đường dẫn GitHub công khai trên hồ sơ/CV.",
            "PRE-2. Tính năng Phase 2 được bật; dịch vụ AI và cổng GitHub API khả dụng.",
        ],
        pre_en=[
            "PRE-1. The student has voluntarily provided a public GitHub profile URL.",
            "PRE-2. Phase 2 GitHub verification is enabled and GitHub API / AI-Service are reachable.",
        ],
        post_vi=[
            "POST-1. Kết quả đối chiếu ngôn ngữ lập trình, công nghệ và mức độ đóng góp thực tế được lưu vào AiAnalysis / AiAnalysisItem làm thông tin tham khảo bổ sung (BR-AI-GIT-001, BR-AI-HUM-001).",
        ],
        post_en=[
            "POST-1. Verification findings (detected languages, frameworks, repository evidence) are stored in AiAnalysis / AiAnalysisItem as advisory context only (BR-AI-GIT-001, BR-AI-HUM-001).",
        ],
        nf_vi=[
            ("1.0 Đối chiếu minh chứng GitHub với AI (Phase 2)", [
                "1. Đơn vị tiếp nhận yêu cầu kiểm chứng GitHub cho một đơn ứng tuyển thuộc tổ chức mình.",
                "2. Hệ thống kiểm tra quyền truy cập tổ chức (BR-AUTH-004) và lấy URL GitHub công khai từ hồ sơ ứng viên (BR-AI-GIT-001). (xem 1.0.E1)",
                "3. Hệ thống gọi AI-Service để quét metadata và tệp cấu hình của các repository công khai trong giới hạn thời gian GITHUB_VERIFY_TIMEOUT_SECONDS (BR-AI-GIT-001).",
                "4. AI-Service đối chiếu công nghệ thực tế với kỹ năng khai báo trên CV, ghi nhận bằng chứng cụ thể vào AiAnalysisItem (BR-AI-EVD-001) và hiển thị để đơn vị tham khảo khi xét duyệt (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Verify GitHub evidence with AI (Phase 2)", [
                "1. The recruiter initiates GitHub verification for an owned application.",
                "2. The system enforces organization scoping (BR-AUTH-004) and reads the student's public GitHub URL (BR-AI-GIT-001). (see 1.0.E1)",
                "3. The system calls AI-Service to inspect public repository metadata and manifests within GITHUB_VERIFY_TIMEOUT_SECONDS (BR-AI-GIT-001).",
                "4. AI-Service cross-checks actual technologies against CV skills, persists evidence items (BR-AI-EVD-001), and presents advisory results to the recruiter (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Không có liên kết GitHub công khai hoặc vượt quá GITHUB_VERIFY_TIMEOUT_SECONDS", [
                "1. Hệ thống thông báo không thể kiểm chứng tự động và giữ nguyên luồng xét duyệt thủ công UC-19.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Missing public GitHub URL or timeout", [
                "1. The system informs the recruiter and leaves manual review in UC-19 unaffected.",
            ]),
        ],
        freq_vi="Tùy chọn ở Phase 2 cho các vị trí kỹ thuật phần mềm.",
        freq_en="Optional in Phase 2 for software engineering positions.",
        brs=["BR-AI-GIT-001", "BR-AI-HUM-001", "BR-AI-EVD-001", "BR-AUTH-004"],
        assump_vi="Chỉ truy cập dữ liệu công khai do sinh viên tự cung cấp.",
        assump_en="Only public repositories explicitly linked by the student are inspected.",
    ),

    "UC-27": _uc(
        diagram_label="Check interview conflicts",
        desc_vi="Use Case dùng chung (được UC-20 bao gồm bắt buộc và có thể kiểm tra trước khi đề xuất ca) thực hiện kiểm tra trùng lịch phỏng vấn hai chiều cho khung giờ [Starts_At, Ends_At): kiểm tra đồng thời lịch của sinh viên và lịch của toàn bộ thành viên hội đồng phỏng vấn.",
        desc_en="Included sub-use case (mandatorily invoked by UC-20 and callable as a pre-check) performing two-sided interview conflict detection for [Starts_At, Ends_At): checks both the student's schedule and every assigned interviewer's schedule.",
        trig_vi="Được gọi tự động khi Đơn vị tiếp nhận đề xuất ca phỏng vấn (UC-20) hoặc kiểm tra trước khung giờ dự kiến.",
        trig_en="Automatically invoked when a recruiter proposes an interview slot (UC-20) or pre-checks availability.",
        pre_vi=[
            "PRE-1. Đã xác định khung giờ dự kiến [Starts_At, Ends_At) với Ends_At > Starts_At, Student_Profile_ID và danh sách Organization_Member_ID.",
        ],
        pre_en=[
            "PRE-1. Candidate window [Starts_At, Ends_At) with Ends_At > Starts_At, Student_Profile_ID, and panel Organization_Member_IDs are provided.",
        ],
        post_vi=[
            "POST-1. Trả về kết quả không xung đột (cho phép UC-20 lưu ca mới) hoặc danh sách các ca PROPOSED/CONFIRMED bị giao thoa thời gian.",
        ],
        post_en=[
            "POST-1. Returns conflict-free status (allowing UC-20 to save the slot) or the list of overlapping PROPOSED/CONFIRMED interviews.",
        ],
        nf_vi=[
            ("1.0 Kiểm tra trùng lịch phỏng vấn hai chiều", [
                "1. Hệ thống kiểm tra điều kiện thời gian hợp lệ Starts_At < Ends_At và nằm trong tương lai.",
                "2. Hệ thống truy vấn mọi bản ghi Interview có trạng thái PROPOSED hoặc CONFIRMED giao thoa với khoảng [Starts_At, Ends_At) của cùng Student_Profile_ID (BR-REC-INT-002).",
                "3. Hệ thống truy vấn mọi bản ghi Interview có trạng thái PROPOSED hoặc CONFIRMED giao thoa với khoảng [Starts_At, Ends_At) gắn với bất kỳ thành viên hội đồng phỏng vấn nào qua Interview_OrganizationMember (BR-REC-INT-002).",
                "4. Nếu không có giao thoa ở cả hai phía, hệ thống trả về hợp lệ để UC-20 tiếp tục lưu ca. (xem 1.0.E1) Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Two-sided interview schedule conflict check", [
                "1. The system validates that Starts_At < Ends_At and lies in the future.",
                "2. The system queries all PROPOSED or CONFIRMED Interview records overlapping [Starts_At, Ends_At) for the same Student_Profile_ID (BR-REC-INT-002).",
                "3. The system queries all PROPOSED or CONFIRMED Interview records overlapping [Starts_At, Ends_At) for every assigned interviewer via Interview_OrganizationMember (BR-REC-INT-002).",
                "4. If neither side has an overlap, the system returns conflict-free status so UC-20 can proceed. (see 1.0.E1)",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Phát hiện xung đột lịch ở phía sinh viên hoặc người phỏng vấn", [
                "1. Hệ thống trả về thông báo xung đột kèm chi tiết khung giờ bị trùng để người dùng chọn thời gian khác (BR-REC-INT-002).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Overlap found on student or interviewer side", [
                "1. The system returns conflict status with overlapping slot details so another window can be chosen (BR-REC-INT-002).",
            ]),
        ],
        freq_vi="Mỗi lần đề xuất hoặc kiểm tra khung giờ phỏng vấn (UC-20, UC-14).",
        freq_en="Every time an interview slot is proposed or checked (UC-20, UC-14).",
        brs=["BR-REC-INT-001", "BR-REC-INT-002", "BR-REC-INT-003"],
        assump_vi="Mọi ca phỏng vấn đang hiệu lực được lưu chuẩn theo múi giờ UTC/hệ thống.",
        assump_en="All active interview timestamps are stored in consistent UTC/system time.",
    ),

    "UC-28": _uc(
        diagram_label="Generate interview questions with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-20 giúp Đơn vị tiếp nhận sinh bộ câu hỏi phỏng vấn cá nhân hóa xoáy vào các điểm mờ hoặc kỹ năng chưa rõ trên CV của ứng viên so với yêu cầu JD.",
        desc_en="Optional extension of UC-20 enabling Recruiters to generate tailored interview questions targeting ambiguities or unverified claims on a candidate's CV relative to the job description.",
        trig_vi="Đơn vị tiếp nhận chuẩn bị buổi phỏng vấn cho ứng viên (UC-20) và cần bộ câu hỏi gợi ý.",
        trig_en="A recruiter preparing an interview (UC-20) requests AI-generated probing questions.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER và đơn ứng tuyển thuộc tổ chức mình (BR-AUTH-004).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the application (BR-AUTH-004).",
        ],
        post_vi=[
            "POST-1. Bộ câu hỏi phỏng vấn được lưu từng dòng vào AiAnalysis và AiAnalysisItem (BR-AI-INT-001) để người phỏng vấn tham khảo, chỉnh sửa.",
        ],
        post_en=[
            "POST-1. Generated interview questions are persisted line-by-line in AiAnalysis and AiAnalysisItem (BR-AI-INT-001) for interviewer reference and customization.",
        ],
        nf_vi=[
            ("1.0 Sinh bộ câu hỏi phỏng vấn từ điểm mờ trên CV", [
                "1. Đơn vị tiếp nhận yêu cầu tạo bộ câu hỏi phỏng vấn cho một đơn ứng tuyển thuộc tổ chức mình.",
                "2. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004) và thực hiện che PII trên nội dung CV (BR-AI-PII-001).",
                "3. Hệ thống gửi dữ liệu CV đã che PII và yêu cầu JD tới AI-Service qua cổng nội bộ (BR-AUTH-006).",
                "4. AI-Service phân tích các điểm mờ, dự án thiếu số liệu hoặc kỹ năng chênh lệch và sinh danh sách câu hỏi phỏng vấn kèm mục đích kiểm tra. (xem 1.0.E1)",
                "5. Hệ thống lưu từng câu hỏi thành bản ghi AiAnalysisItem (BR-AI-INT-001) và hiển thị cho đơn vị sử dụng tham khảo (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Generate CV-gap interview questions with AI", [
                "1. The recruiter requests AI interview questions for an owned application.",
                "2. The system verifies organization ownership (BR-AUTH-004) and masks PII in CV content (BR-AI-PII-001).",
                "3. The system sends masked CV text and JD requirements to AI-Service via the internal gateway (BR-AUTH-006).",
                "4. AI-Service identifies ambiguous claims, unquantified projects, or skill gaps and generates targeted questions with evaluation intent. (see 1.0.E1)",
                "5. The system stores each question in AiAnalysisItem (BR-AI-INT-001) and presents them as advisory materials (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Dịch vụ AI gián đoạn", [
                "1. Hệ thống kích hoạt fallback sau AI_CALL_TIMEOUT_SECONDS để đơn vị vẫn tổ chức phỏng vấn bình thường (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 AI service unavailable", [
                "1. The system triggers safe fallback after AI_CALL_TIMEOUT_SECONDS so interviewing proceeds manually (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Trước các buổi phỏng vấn ứng viên được shortlist.",
        freq_en="Prior to scheduled interviews for shortlisted candidates.",
        brs=["BR-AUTH-004", "BR-AUTH-006", "BR-AI-PII-001", "BR-AI-INT-001", "BR-AI-HUM-001", "BR-AI-FLB-001"],
        assump_vi="Hồ sơ ứng viên và tin tuyển dụng có đủ nội dung mô tả.",
        assump_en="Candidate CV and job posting contain sufficient descriptive text.",
    ),

    "UC-29": _uc(
        diagram_label="Draft rubric & reply email with AI",
        desc_vi="Use Case mở rộng tùy chọn của UC-21 giúp Đơn vị tiếp nhận soạn rubric tiêu chí chấm điểm phỏng vấn và bản nháp email phản hồi kết quả (chúc mừng đạt hoặc từ chối lịch sự). Mọi bản nháp email chỉ được gửi sau khi đơn vị rà soát và duyệt (BR-AI-HUM-001, BR-AI-INT-001).",
        desc_en="Optional extension of UC-21 enabling Recruiters to generate an interview scoring rubric and draft a result reply email (offer/pass or polite rejection). Email drafts are never sent until explicitly reviewed and approved by the recruiter (BR-AI-HUM-001, BR-AI-INT-001).",
        trig_vi="Đơn vị tiếp nhận cần rubric đánh giá hoặc muốn soạn nhanh email phản hồi cho ứng viên sau phỏng vấn (UC-21).",
        trig_en="A recruiter needs an interview scoring rubric or wants to draft a candidate feedback email in UC-21.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò RECRUITER và đơn/ca phỏng vấn thuộc tổ chức mình (BR-AUTH-004).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as RECRUITER owning the application/interview (BR-AUTH-004).",
        ],
        post_vi=[
            "POST-1. Rubric chấm điểm và bản nháp email được lưu trong AiAnalysis / AiAnalysisItem với Review_Status = PENDING.",
            "POST-2. Email phản hồi chỉ được gửi qua dịch vụ Email sau khi đơn vị chỉnh sửa và xác nhận duyệt (Review_Status = APPROVED) (BR-AI-HUM-001).",
        ],
        post_en=[
            "POST-1. Scoring rubric and email draft are saved in AiAnalysis / AiAnalysisItem with Review_Status = PENDING.",
            "POST-2. The email is dispatched only after the recruiter edits and explicitly approves it (Review_Status = APPROVED) (BR-AI-HUM-001).",
        ],
        nf_vi=[
            ("1.0 Soạn rubric chấm điểm và email phản hồi với AI", [
                "1. Đơn vị tiếp nhận chọn đơn/ca phỏng vấn và yêu cầu AI tạo rubric đánh giá và bản nháp email phản hồi theo định hướng kết quả.",
                "2. Hệ thống kiểm tra quyền sở hữu tổ chức (BR-AUTH-004) và gọi AI-Service qua cổng nội bộ (BR-AUTH-006).",
                "3. AI-Service tạo bảng tiêu chí chấm điểm (rubric) và nội dung bản nháp email phản hồi chuyên nghiệp. (xem 1.0.E1)",
                "4. Hệ thống lưu từng tiêu chí rubric và bản nháp email vào AiAnalysis / AiAnalysisItem ở trạng thái chưa duyệt (BR-AI-INT-001).",
                "5. Đơn vị xem lại, chỉnh sửa nội dung bản nháp và bấm xác nhận duyệt gửi (Review_Status = APPROVED); khi đó hệ thống mới gửi email qua Gmail SMTP tới ứng viên (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Draft scoring rubric and reply email with AI", [
                "1. The recruiter selects an interview/application and requests an AI-drafted rubric and feedback email.",
                "2. The system verifies organization ownership (BR-AUTH-004) and calls AI-Service via the internal gateway (BR-AUTH-006).",
                "3. AI-Service produces structured rubric criteria and a professional email draft. (see 1.0.E1)",
                "4. The system persists rubric rows and draft text in AiAnalysis / AiAnalysisItem awaiting review (BR-AI-INT-001).",
                "5. The recruiter reviews, edits, and explicitly approves sending (Review_Status = APPROVED), upon which the system dispatches the email via Gmail SMTP (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Dịch vụ AI gián đoạn", [
                "1. Hệ thống kích hoạt fallback sau AI_CALL_TIMEOUT_SECONDS, cho phép đơn vị tự soạn nhận xét và gửi kết quả ở UC-21 (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 AI service unavailable", [
                "1. The system activates fallback after AI_CALL_TIMEOUT_SECONDS so the recruiter can compose feedback manually in UC-21 (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Sau các buổi phỏng vấn ở giai đoạn FLOW-03.",
        freq_en="Following interviews during FLOW-03.",
        brs=["BR-AUTH-004", "BR-AUTH-006", "BR-AI-INT-001", "BR-AI-HUM-001", "BR-AI-FLB-001"],
        assump_vi="Dịch vụ Gmail SMTP hoạt động ổn định khi gửi email đã duyệt.",
        assump_en="Gmail SMTP service is operational for sending approved emails.",
    ),

    # =========================================================================
    # ADMIN USE CASES (UC-30 .. UC-34, UC-40, UC-42, UC-43)
    # =========================================================================
    "UC-30": _uc(
        diagram_label="Approve organization accounts",
        desc_vi="Cho phép Quản trị viên (Phòng QHDN) xem danh sách và phê duyệt, từ chối hoặc đình chỉ tài khoản Đơn vị tiếp nhận mới đăng ký (Organization), đồng thời kiểm duyệt các tin tuyển dụng chờ duyệt (PENDING_APPROVAL) trước khi công bố cho sinh viên.",
        desc_en="Enables Admins (OJT Office) to review and approve, reject, or suspend newly registered host organizations (Organization), and approve or reject job postings awaiting review (PENDING_APPROVAL) prior to student visibility.",
        trig_vi="Có đơn vị tiếp nhận mới đăng ký chờ duyệt hoặc tin tuyển dụng mới chuyển sang PENDING_APPROVAL.",
        trig_en="A new organization registers or a job posting enters PENDING_APPROVAL.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role ADMIN.",
        ],
        post_vi=[
            "POST-1. Khi duyệt đơn vị: Organization chuyển sang APPROVED và Account của chủ đơn vị chuyển sang ACTIVE kèm email thông báo.",
            "POST-2. Khi từ chối hoặc đình chỉ đơn vị: lưu bắt buộc Rejection_Reason và tự động ẩn/đóng các tin tuyển dụng đang mở của đơn vị đó (BR-ADM-ORG-002).",
            "POST-3. Khi duyệt tin: JobPosting chuyển từ PENDING_APPROVAL sang PUBLISHED (hoặc trả về DRAFT kèm lý do nếu từ chối).",
        ],
        post_en=[
            "POST-1. On organization approval: Organization becomes APPROVED and owner Account becomes ACTIVE with email notice.",
            "POST-2. On organization rejection/suspension: Rejection_Reason is persisted and active postings of that organization are automatically closed/hidden (BR-ADM-ORG-002).",
            "POST-3. On posting review: JobPosting moves from PENDING_APPROVAL to PUBLISHED (or back to DRAFT with reason if rejected).",
        ],
        nf_vi=[
            ("1.0 Phê duyệt tài khoản Đơn vị tiếp nhận", [
                "1. Quản trị viên xem danh sách các đơn vị tiếp nhận lọc theo trạng thái (PENDING, APPROVED, REJECTED, SUSPENDED).",
                "2. Quản trị viên kiểm tra thông tin pháp lý, mã số thuế, website của đơn vị và quyết định Phê duyệt (APPROVED) hoặc Từ chối/Đình chỉ (REJECTED / SUSPENDED).",
                "3. Nếu Từ chối hoặc Đình chỉ, hệ thống yêu cầu nhập bắt buộc lý do Rejection_Reason (BR-ADM-ORG-002). (xem 1.0.E1)",
                "4. Hệ thống cập nhật Approval_Status của Organization; nếu APPROVED thì kích hoạt tài khoản Account chủ đơn vị sang ACTIVE (BR-ADM-ORG-001); nếu REJECTED/SUSPENDED thì đóng toàn bộ tin đang mở của đơn vị đó (BR-ADM-ORG-002).",
                "5. Hệ thống gửi thông báo kết quả xét duyệt qua Email cho đại diện đơn vị. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Approve or reject host organization accounts", [
                "1. The Admin browses host organizations filtered by approval status (PENDING, APPROVED, REJECTED, SUSPENDED).",
                "2. The Admin verifies business credentials (tax code, website, contact info) and chooses Approve (APPROVED) or Reject/Suspend (REJECTED / SUSPENDED).",
                "3. When rejecting or suspending, the system requires a non-empty Rejection_Reason (BR-ADM-ORG-002). (see 1.0.E1)",
                "4. The system updates Organization.Approval_Status; APPROVED activates the owner Account to ACTIVE (BR-ADM-ORG-001), whereas REJECTED/SUSPENDED closes all active postings of that organization (BR-ADM-ORG-002).",
                "5. The system notifies the organization representative via email.",
            ]),
        ],
        af_vi=[
            ("1.1 Kiểm duyệt tin tuyển dụng chờ duyệt (PENDING_APPROVAL)", [
                "1. Quản trị viên xem danh sách tin tuyển dụng đang ở trạng thái PENDING_APPROVAL (khi cờ POSTING_REQUIRES_ADMIN_APPROVAL bật, BR-ADM-POS-001).",
                "2. Quản trị viên duyệt sang PUBLISHED để hiển thị cho sinh viên, hoặc từ chối (trả về DRAFT kèm lý do) để đơn vị chỉnh sửa.",
            ]),
        ],
        af_en=[
            ("1.1 Review job postings awaiting approval", [
                "1. The Admin views job postings in PENDING_APPROVAL status (when POSTING_REQUIRES_ADMIN_APPROVAL is enabled, BR-ADM-POS-001).",
                "2. The Admin approves the posting to PUBLISHED or rejects it back to DRAFT with feedback.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Thiếu lý do khi từ chối hoặc đình chỉ đơn vị", [
                "1. Hệ thống từ chối lưu và yêu cầu nhập Rejection_Reason rõ ràng (BR-ADM-ORG-002).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Missing reason on rejection or suspension", [
                "1. The system rejects the action and requires a Rejection_Reason (BR-ADM-ORG-002).",
            ]),
        ],
        freq_vi="Hàng ngày khi có doanh nghiệp đăng ký mới hoặc gửi duyệt tin tuyển dụng.",
        freq_en="Daily whenever new organizations register or postings await approval.",
        brs=["BR-ADM-ORG-001", "BR-ADM-ORG-002", "BR-ADM-POS-001", "BR-ADM-USR-002"],
        assump_vi="Phòng QHDN có quy trình xác minh thông tin doanh nghiệp hợp lệ.",
        assump_en="The OJT Office maintains offline/online verification criteria for host companies.",
    ),

    "UC-31": _uc(
        diagram_label="Manage users",
        desc_vi="Cho phép Quản trị viên tra cứu danh sách tài khoản người dùng toàn hệ thống, khóa/mở khóa tài khoản kèm lý do (thu hồi ngay phiên đăng nhập khi khóa), phân quyền vai trò (tránh khóa/hạ quyền Admin cuối cùng) và đặt lại mật khẩu FEID cho sinh viên.",
        desc_en="Enables Admins to search user accounts across the platform, lock/unlock accounts with mandatory Lock_Reason (immediately revoking sessions on lock), manage roles (protecting the minimum active Admin count), and reset student FEID passwords.",
        trig_vi="Quản trị viên cần kiểm soát tài khoản vi phạm, điều chỉnh quyền hạn hoặc hỗ trợ sinh viên quên mật khẩu FEID.",
        trig_en="An Admin manages user access, enforces lockouts, or resets a student's forgotten FEID password.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role ADMIN.",
        ],
        post_vi=[
            "POST-1. Khi khóa tài khoản: Account_Status = LOCKED, lưu Lock_Reason và toàn bộ Refresh Token của tài khoản bị thu hồi ngay lập tức (BR-ADM-USR-002).",
            "POST-2. Khi đặt lại mật khẩu FEID: mật khẩu ngẫu nhiên mới được gửi tới email trường của sinh viên (không trả về trong giao diện Admin), Is_Password_Change_Required = 1, xóa Failed_Login_Count và Lockout_Ends_At (BR-AUTH-014).",
        ],
        post_en=[
            "POST-1. On lock: Account_Status = LOCKED with Lock_Reason and all active Refresh Tokens are immediately revoked (BR-ADM-USR-002).",
            "POST-2. On FEID password reset: a random password is emailed to the student's university address (never returned in Admin response), Is_Password_Change_Required = 1, and lockout counters are cleared (BR-AUTH-014).",
        ],
        nf_vi=[
            ("1.0 Tra cứu, khóa/mở khóa và phân quyền người dùng", [
                "1. Quản trị viên tìm kiếm và lọc danh sách tài khoản theo vai trò (STUDENT, RECRUITER, ADMIN) hoặc trạng thái (PENDING, ACTIVE, LOCKED).",
                "2. Quản trị viên chọn thao tác khóa (LOCKED), mở khóa (ACTIVE) hoặc thay đổi vai trò của tài khoản mục tiêu.",
                "3. Nếu khóa hoặc hạ quyền một tài khoản ADMIN, hệ thống kiểm tra số lượng tài khoản ADMIN đang ACTIVE còn lại phải >= MIN_ACTIVE_ADMIN_ACCOUNTS (BR-ADM-USR-001). (xem 1.0.E1)",
                "4. Nếu chuyển sang LOCKED, hệ thống bắt buộc nhập Lock_Reason và thu hồi ngay lập tức mọi Refresh Token hiện hành của tài khoản đó (BR-ADM-USR-002, BR-AUTH-002). (xem 1.0.E2)",
                "5. Hệ thống lưu thay đổi và cập nhật danh sách người dùng. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Search, lock/unlock, and manage user roles", [
                "1. The Admin searches and filters accounts by role (STUDENT, RECRUITER, ADMIN) or status (PENDING, ACTIVE, LOCKED).",
                "2. The Admin selects lock (LOCKED), unlock (ACTIVE), or role update for a target account.",
                "3. When locking or demoting an ADMIN, the system ensures remaining active ADMIN accounts >= MIN_ACTIVE_ADMIN_ACCOUNTS (BR-ADM-USR-001). (see 1.0.E1)",
                "4. When locking an account, the system requires Lock_Reason and immediately revokes all active Refresh Tokens (BR-ADM-USR-002, BR-AUTH-002). (see 1.0.E2)",
                "5. The system persists the update and confirms completion.",
            ]),
        ],
        af_vi=[
            ("1.1 Đặt lại mật khẩu FEID cho sinh viên", [
                "1. Quản trị viên chọn chức năng đặt lại mật khẩu cho một tài khoản sinh viên có Login_Provider = FEID.",
                "2. Hệ thống sinh mật khẩu ngẫu nhiên đạt chuẩn BR-AUTH-011, lưu giá trị băm BCrypt, đặt Is_Password_Change_Required = 1, xóa Failed_Login_Count = 0 và Lockout_Ends_At = NULL, đồng thời thu hồi các phiên đăng nhập cũ (BR-AUTH-014).",
                "3. Hệ thống gửi mật khẩu mới trực tiếp tới email trường của sinh viên qua Gmail SMTP và tuyệt đối không hiển thị mật khẩu này trong phản hồi cho Admin (BR-AUTH-014).",
            ]),
        ],
        af_en=[
            ("1.1 Reset student FEID password", [
                "1. The Admin triggers password reset for a student account with Login_Provider = FEID.",
                "2. The system generates a compliant random password (BR-AUTH-011), stores its BCrypt hash, sets Is_Password_Change_Required = 1, resets Failed_Login_Count and Lockout_Ends_At, and revokes active tokens (BR-AUTH-014).",
                "3. The system emails the temporary password directly to the student's university email via Gmail SMTP without returning it in the Admin response (BR-AUTH-014).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Vi phạm số lượng Admin hoạt động tối thiểu", [
                "1. Hệ thống từ chối khóa hoặc hạ quyền tài khoản Admin cuối cùng (BR-ADM-USR-001).",
            ]),
            ("1.0.E2 Thiếu lý do khóa tài khoản", [
                "1. Hệ thống từ chối khóa khi chưa nhập Lock_Reason (BR-ADM-USR-002).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Minimum active Admin count violation", [
                "1. The system blocks locking or demoting the last active Admin account (BR-ADM-USR-001).",
            ]),
            ("1.0.E2 Missing lock reason", [
                "1. The system rejects account locking without a Lock_Reason (BR-ADM-USR-002).",
            ]),
        ],
        freq_vi="Thường xuyên khi hỗ trợ sinh viên hoặc xử lý vi phạm tài khoản.",
        freq_en="As needed for student password support or account moderation.",
        brs=["BR-ADM-USR-001", "BR-ADM-USR-002", "BR-AUTH-002", "BR-AUTH-011", "BR-AUTH-012", "BR-AUTH-013", "BR-AUTH-014"],
        assump_vi="Hệ thống đã có ít nhất một tài khoản Admin được khởi tạo ban đầu.",
        assump_en="At least one initial Admin account has been seeded in the system.",
    ),

    "UC-32": _uc(
        diagram_label="Manage catalog & OJT terms",
        desc_vi="Cho phép Quản trị viên quản lý danh mục dùng chung (ngành học Major, kỹ năng Skill), quản lý các kỳ OJT (OjtTerm) kèm mốc thời gian chính thức (TermMilestone), cấu hình tham số theo kỳ (TermSetting) và cấu hình tham số toàn cục (SystemConfig) mà không phải sửa mã nguồn.",
        desc_en="Enables Admins to manage shared catalogs (Major, Skill), OJT terms (OjtTerm) with official milestones (TermMilestone), term-scoped settings (TermSetting), and global system configuration (SystemConfig) dynamically without code changes.",
        trig_vi="Quản trị viên thiết lập kỳ OJT mới, cập nhật danh mục ngành/kỹ năng hoặc điều chỉnh tham số vận hành.",
        trig_en="An Admin initializes a new OJT term, updates major/skill catalogs, or tunes operational parameters.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role ADMIN.",
        ],
        post_vi=[
            "POST-1. Danh mục, kỳ OJT, mốc thời gian và cấu hình động được lưu trữ nhất quán; mọi thay đổi tham số chỉ áp dụng cho giao dịch mới phát sinh sau thời điểm cập nhật (BR-ADM-CFG-002).",
        ],
        post_en=[
            "POST-1. Catalogs, OJT terms, milestones, and dynamic settings are persisted consistently; configuration changes apply prospectively to new transactions only (BR-ADM-CFG-002).",
        ],
        nf_vi=[
            ("1.0 Quản lý kỳ OJT, mốc thời gian và tham số cấu hình động", [
                "1. Quản trị viên chọn phân hệ cần cấu hình: Danh mục (Major/Skill), Kỳ OJT & Mốc thời gian (OjtTerm/TermMilestone), Tham số theo kỳ (TermSetting) hoặc Tham số toàn cục (SystemConfig).",
                "2. Khi tạo hoặc cập nhật kỳ OJT, hệ thống kiểm tra thời điểm kết thúc lớn hơn bắt đầu (Ends_At > Starts_At) và bảo đảm tối đa 01 kỳ có Is_Current = 1 (BR-ADM-TRM-001). (xem 1.0.E1)",
                "3. Quản trị viên cập nhật các mốc thời gian chính thức của kỳ (Orientation, Mở/Đóng đăng ký, Phỏng vấn, Hạn Offer, Bắt đầu/Kết thúc OJT) vào TermMilestone (BR-ADM-TRM-002, BR-POL-DUR-001).",
                "4. Khi cập nhật giá trị trong TermSetting hoặc SystemConfig (ví dụ MAX_CONCURRENT_APPLICATIONS, OFFER_DEFAULT_TTL_HOURS, POSTING_REQUIRES_ADMIN_APPROVAL), hệ thống kiểm tra kiểu dữ liệu theo Value_Type và giới hạn hợp lệ (BR-ADM-CFG-001). (xem 1.0.E2)",
                "5. Hệ thống lưu thay đổi và ghi nhận người cập nhật (Updated_By_Account_ID); các giao dịch đã tạo trước đó vẫn giữ ảnh chụp tham số cũ (BR-ADM-CFG-002). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Manage OJT terms, milestones, and dynamic settings", [
                "1. The Admin selects the target configuration area: Catalogs (Major/Skill), OJT Terms & Milestones (OjtTerm/TermMilestone), Term Settings (TermSetting), or Global Config (SystemConfig).",
                "2. When creating or updating an OJT term, the system enforces Ends_At > Starts_At and at most one term with Is_Current = 1 (BR-ADM-TRM-001). (see 1.0.E1)",
                "3. The Admin records official term milestones (Orientation, registration open/close, interview window, offer deadline, OJT start/end) in TermMilestone (BR-ADM-TRM-002, BR-POL-DUR-001).",
                "4. When updating TermSetting or SystemConfig values (e.g., MAX_CONCURRENT_APPLICATIONS, OFFER_DEFAULT_TTL_HOURS, POSTING_REQUIRES_ADMIN_APPROVAL), the system validates Value_Type and bounds (BR-ADM-CFG-001). (see 1.0.E2)",
                "5. The system saves changes with audit metadata (Updated_By_Account_ID); existing transactions retain prior parameter snapshots (BR-ADM-CFG-002).",
            ]),
        ],
        af_vi=[
            ("1.1 Quản lý danh mục Ngành học và Kỹ năng", [
                "1. Quản trị viên thêm mới, sửa hoặc vô hiệu hóa mục trong Major hoặc Skill. Hệ thống kiểm tra tính duy nhất của mã và tên chuẩn hóa (BR-ADM-CAT-001). (xem 1.1.E1)",
            ]),
        ],
        af_en=[
            ("1.1 Manage Major and Skill catalogs", [
                "1. The Admin creates, updates, or deactivates Major or Skill items. The system enforces unique codes and standardized names (BR-ADM-CAT-001). (see 1.1.E1)",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Trùng kỳ hiện tại hoặc ngày kết thúc không hợp lệ", [
                "1. Hệ thống từ chối lưu khi đã có kỳ khác đánh dấu Is_Current = 1 hoặc Ends_At <= Starts_At (BR-ADM-TRM-001).",
            ]),
            ("1.0.E2 Giá trị tham số sai kiểu dữ liệu", [
                "1. Hệ thống giữ nguyên cấu hình cũ và báo lỗi định dạng theo Value_Type (BR-ADM-CFG-001).",
            ]),
            ("1.1.E1 Trùng mã hoặc tên danh mục", [
                "1. Hệ thống từ chối tạo/cập nhật mục trùng trong Major hoặc Skill (BR-ADM-CAT-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Current term conflict or invalid date range", [
                "1. The system rejects saving when another term has Is_Current = 1 or Ends_At <= Starts_At (BR-ADM-TRM-001).",
            ]),
            ("1.0.E2 Invalid configuration value type", [
                "1. The system preserves existing settings and reports a Value_Type validation error (BR-ADM-CFG-001).",
            ]),
            ("1.1.E1 Duplicate catalog code or name", [
                "1. The system rejects duplicate Major or Skill entries (BR-ADM-CAT-001).",
            ]),
        ],
        freq_vi="Đầu mỗi kỳ OJT và khi Phòng QHDN cần điều chỉnh quy định vận hành.",
        freq_en="At the start of each OJT term and whenever operational policies are tuned.",
        brs=["BR-ADM-CFG-001", "BR-ADM-CFG-002", "BR-ADM-TRM-001", "BR-ADM-TRM-002", "BR-ADM-CAT-001", "BR-POL-DUR-001", "BR-POL-ELG-001", "BR-POL-COM-001"],
        assump_vi="Quản trị viên nắm rõ lịch học kỳ và quy chế OJT chính thức của nhà trường.",
        assump_en="Admins have the official university OJT calendar and regulations.",
    ),

    "UC-33": _uc(
        diagram_label="View statistics",
        desc_vi="Cho phép Quản trị viên xem bảng điều khiển thống kê tổng quan theo kỳ OJT gồm số lượng đơn ứng tuyển, tỷ lệ sinh viên đã chốt vị trí (PLACED), sinh viên chưa có nơi thực tập, chỉ tiêu tuyển dụng còn thiếu của doanh nghiệp. Có thể mở rộng bởi UC-34 (Skill-gap analytics).",
        desc_en="Enables Admins to view an OJT term overview dashboard with dynamically calculated total applications, student placement rate (PLACED), unplaced students, and unfilled organization quotas. Optionally extended by UC-34 (Skill-gap analytics).",
        trig_vi="Quản trị viên theo dõi tiến độ tuyển dụng và tình hình phân bổ OJT toàn trường.",
        trig_en="An Admin monitors campus-wide OJT application progress and placement rates.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role ADMIN.",
        ],
        post_vi=[
            "POST-1. Các chỉ số thống kê được tính động từ dữ liệu giao dịch thực tế (BR-ADM-REP-001) và hiển thị trên bảng điều khiển.",
        ],
        post_en=[
            "POST-1. Overview KPIs are dynamically aggregated from transactional data (BR-ADM-REP-001) and presented on the dashboard.",
        ],
        nf_vi=[
            ("1.0 Xem thống kê tổng quan kỳ OJT", [
                "1. Quản trị viên chọn kỳ OJT cần xem báo cáo tổng quan (mặc định kỳ hiện tại).",
                "2. Hệ thống tính động từ dữ liệu giao dịch thực tế (không dùng cột đếm tĩnh): tổng sinh viên đủ điều kiện, số sinh viên đã PLACED, số sinh viên chưa có chỗ / đang AWAITING_ASSIGNMENT, tổng tin tuyển dụng, tổng chỉ tiêu còn thiếu và phân bố trạng thái đơn (BR-ADM-REP-001).",
                "3. (Tùy chọn mở rộng UC-34) Quản trị viên có thể chuyển sang phân tích thiếu hụt kỹ năng toàn hệ thống.",
                "4. Hệ thống hiển thị số liệu và biểu đồ tổng quan. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 View OJT term overview statistics", [
                "1. The Admin selects the target OJT term (defaulting to the current term).",
                "2. The system dynamically computes KPIs from live transactional tables (no stale counter columns): eligible students, PLACED students, unplaced / AWAITING_ASSIGNMENT counts, active postings, remaining unfilled quota, and application status breakdown (BR-ADM-REP-001).",
                "3. (Optional extension UC-34) The Admin may drill down into campus-wide skill-gap analytics.",
                "4. The system renders the summary figures and breakdown.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Kỳ OJT chưa có dữ liệu giao dịch", [
                "1. Hệ thống hiển thị các giá trị bằng 0 kèm thông báo kỳ chưa phát sinh dữ liệu.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Selected term has no transactional data", [
                "1. The system renders zeroed metrics with an empty-state indicator.",
            ]),
        ],
        freq_vi="Hàng ngày / hàng tuần trong suốt kỳ đăng ký và phân bổ OJT (FLOW-04).",
        freq_en="Daily/weekly throughout OJT registration and placement tracking (FLOW-04).",
        brs=["BR-ADM-REP-001", "BR-STU-OFR-002"],
        assump_vi="Dữ liệu giao dịch được cập nhật nhất quán theo thời gian thực.",
        assump_en="Transactional tables reflect up-to-date placement activity.",
    ),

    "UC-34": _uc(
        diagram_label="Skill-gap analytics",
        desc_vi="Use Case mở rộng tùy chọn của UC-33 giúp Quản trị viên phân tích khoảng cách kỹ năng (Skill-Gap) bằng cách đối chiếu nhu cầu kỹ năng trong các tin tuyển dụng mở (JobPosting_Skill) với mặt bằng kỹ năng trích xuất từ CV sinh viên đủ điều kiện (CV_Skill), kèm nhận xét tổng hợp từ AI.",
        desc_en="Optional extension of UC-33 enabling Admins to analyze skill gaps by comparing skill demand across open postings (JobPosting_Skill) against skill supply extracted from eligible student CVs (CV_Skill), enriched with AI synthesis.",
        trig_vi="Quản trị viên mở báo cáo thiếu hụt kỹ năng từ bảng điều khiển thống kê (UC-33).",
        trig_en="An Admin opens the skill-gap analytics view from the overview dashboard (UC-33).",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
            "PRE-2. Số lượng mẫu CV/tin tuyển dụng trong kỳ đạt ngưỡng tối thiểu SKILL_GAP_MIN_SAMPLE_SIZE (BR-ADM-REP-002).",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as ADMIN.",
            "PRE-2. The term's CV/posting sample size meets SKILL_GAP_MIN_SAMPLE_SIZE (BR-ADM-REP-002).",
        ],
        post_vi=[
            "POST-1. Báo cáo xếp hạng các kỹ năng thiếu hụt lớn nhất (cầu doanh nghiệp vượt cung sinh viên) và khuyến nghị đào tạo/hội thảo bổ trợ được hiển thị.",
        ],
        post_en=[
            "POST-1. Ranked skill gaps (industry demand minus student CV supply) and advisory curriculum/workshop recommendations are displayed.",
        ],
        nf_vi=[
            ("1.0 Phân tích thiếu hụt kỹ năng (Skill-Gap Analytics)", [
                "1. Quản trị viên chọn kỳ OJT (và bộ lọc ngành học nếu cần) để xem phân tích thiếu hụt kỹ năng.",
                "2. Hệ thống đối chiếu tần suất kỹ năng yêu cầu trong JobPosting_Skill của các tin mở với tập kỹ năng CV_Skill của sinh viên đủ điều kiện trong cùng kỳ (BR-ADM-REP-002). (xem 1.0.E1)",
                "3. Hệ thống gửi dữ liệu thống kê tổng hợp (đã ẩn danh) tới AI-Service qua cổng nội bộ (BR-AUTH-006) để tổng hợp nhận định xu hướng thiếu hụt kỹ năng. (xem 1.0.E2)",
                "4. Hệ thống hiển thị bảng đối chiếu cung–cầu kỹ năng kèm nhận định tham khảo từ AI (BR-AI-HUM-001). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Compute and display Skill-Gap Analytics", [
                "1. The Admin selects an OJT term (and optional major filter) for skill-gap analysis.",
                "2. The system compares required skill frequencies in JobPosting_Skill against extracted CV_Skill supply among eligible students in the same term (BR-ADM-REP-002). (see 1.0.E1)",
                "3. The system sends anonymized aggregate counts to AI-Service via the internal gateway (BR-AUTH-006) to generate trend commentary. (see 1.0.E2)",
                "4. The system presents the supply-demand gap table alongside advisory AI insights (BR-AI-HUM-001).",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Chưa đủ kích thước mẫu tối thiểu", [
                "1. Hệ thống cảnh báo mẫu dữ liệu nhỏ hơn SKILL_GAP_MIN_SAMPLE_SIZE và chỉ hiển thị số liệu thô sơ bộ (BR-ADM-REP-002).",
            ]),
            ("1.0.E2 Dịch vụ AI tạm thời không khả dụng", [
                "1. Hệ thống vẫn hiển thị bảng thống kê cung–cầu kỹ năng tính từ SQL mà không cần phần bình luận của AI (BR-AI-FLB-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Sample size below minimum threshold", [
                "1. The system warns that data volume is below SKILL_GAP_MIN_SAMPLE_SIZE and displays preliminary counts only (BR-ADM-REP-002).",
            ]),
            ("1.0.E2 AI service unavailable", [
                "1. The system falls back to displaying the SQL-computed skill-gap metrics without AI narrative (BR-AI-FLB-001).",
            ]),
        ],
        freq_vi="Giữa kỳ và cuối mỗi kỳ OJT phục vụ báo cáo P. QHDN / Ban đào tạo.",
        freq_en="Mid-term and end-of-term for OJT Office and academic reporting.",
        brs=["BR-ADM-REP-002", "BR-AUTH-006", "BR-AI-HUM-001", "BR-AI-FLB-001"],
        assump_vi="Danh mục kỹ năng Skill đã được chuẩn hóa thống nhất giữa CV và JobPosting.",
        assump_en="The Skill catalog is standardized across both CV extraction and job postings.",
    ),

    "UC-40": _uc(
        diagram_label="Import eligible students & issue FEID accounts",
        desc_vi="Cho phép Quản trị viên nhập danh sách sinh viên đủ điều kiện tham gia kỳ OJT từ FAP (giả lập qua tệp Excel/CSV) vào TermEnrollment, xem danh sách trạng thái điều kiện và tự động cấp tài khoản FEID nội bộ (tên đăng nhập là MSSV, mật khẩu băm BCrypt gửi qua Gmail SMTP, bắt buộc đổi mật khẩu lần đầu).",
        desc_en="Enables Admins to import eligible students for an OJT term from simulated FAP (via Excel/CSV) into TermEnrollment, view term enrollment eligibility statuses, and automatically provision internal FEID accounts (username = student code, BCrypt random password emailed via Gmail SMTP, forced first-login password change).",
        trig_vi="Đầu kỳ OJT hoặc sau khi Phòng Đào tạo cập nhật danh sách xét điều kiện từ FAP.",
        trig_en="At OJT term start or when Academic Affairs updates the eligibility roster from FAP.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
            "PRE-2. Kỳ OJT mục tiêu đã được tạo trong hệ thống và tệp dữ liệu từ FAP giả lập đúng cấu trúc chuẩn.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as ADMIN.",
            "PRE-2. The target OJT term exists and the simulated FAP file follows the required schema.",
        ],
        post_vi=[
            "POST-1. Các bản ghi StudentProfile và TermEnrollment được tạo hoặc cập nhật trạng thái ELIGIBLE/INELIGIBLE kèm Eligibility_Synced_At và Eligibility_Note (BR-ADM-ELG-001).",
            "POST-2. Với mỗi sinh viên ELIGIBLE chưa có tài khoản: tạo Account với Login_Provider = FEID, Feid_Username = MSSV, Is_Password_Change_Required = 1 và gửi mật khẩu khởi tạo tới email trường qua Gmail SMTP (BR-AUTH-010). Mật khẩu KHÔNG trả về cho Admin.",
        ],
        post_en=[
            "POST-1. StudentProfile and TermEnrollment records are created/updated as ELIGIBLE or INELIGIBLE with Eligibility_Synced_At and Eligibility_Note (BR-ADM-ELG-001).",
            "POST-2. For each ELIGIBLE student without an account: an Account is created with Login_Provider = FEID, Feid_Username = Student_Code, Is_Password_Change_Required = 1, and initial password is emailed via Gmail SMTP (BR-AUTH-010), never returned in the Admin response.",
        ],
        nf_vi=[
            ("1.0 Nhập danh sách sinh viên từ FAP giả lập và cấp tài khoản FEID", [
                "1. Quản trị viên chọn kỳ OJT và tải lên tệp danh sách sinh viên đủ điều kiện từ FAP giả lập (hoặc kích hoạt đồng bộ từ cổng FAP giả lập).",
                "2. Hệ thống đọc và kiểm tra định dạng tệp, các cột bắt buộc (MSSV, họ tên, email trường, chuyên ngành, tình trạng tín chỉ/Orientation, trạng thái ELIGIBLE/INELIGIBLE) (BR-SYS-FAP-001, BR-POL-ELG-001). (xem 1.0.E1, 1.0.E2)",
                "3. Với từng sinh viên trong danh sách, hệ thống cập nhật hoặc tạo StudentProfile và đồng bộ bản ghi TermEnrollment kèm dấu thời gian Eligibility_Synced_At và ghi chú Eligibility_Note nếu INELIGIBLE (BR-ADM-ELG-001, BR-STU-ELG-001).",
                "4. Đối với các sinh viên đạt trạng thái ELIGIBLE chưa có Account (và MSSV/email chưa gắn với tài khoản khác theo BR-AUTH-009): hệ thống tạo Account mới với Account_Role = STUDENT, Login_Provider = FEID, Feid_Username = Student_Code, Account_Status = ACTIVE, sinh mật khẩu ngẫu nhiên đạt chuẩn FEID_PASSWORD_MIN_LENGTH, lưu băm BCrypt và đặt Is_Password_Change_Required = 1 (BR-AUTH-010, BR-AUTH-011).",
                "5. Hệ thống gửi mật khẩu khởi tạo tới email trường của từng sinh viên được cấp mới thông qua Gmail SMTP; phản hồi trả về cho Admin chỉ gồm số liệu thống kê (đã nhập, đã cấp FEID, bỏ qua kèm lý do) và tuyệt đối không chứa mật khẩu (BR-AUTH-010). Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Import eligible students from simulated FAP and issue FEID accounts", [
                "1. The Admin selects the target OJT term and uploads the student eligibility file from simulated FAP (or triggers simulated FAP gateway sync).",
                "2. The system validates file format and mandatory columns (student code, full name, university email, major, credit/orientation eligibility, ELIGIBLE/INELIGIBLE status) (BR-SYS-FAP-001, BR-POL-ELG-001). (see 1.0.E1, 1.0.E2)",
                "3. For each student, the system upserts StudentProfile and TermEnrollment with Eligibility_Synced_At and Eligibility_Note when INELIGIBLE (BR-ADM-ELG-001, BR-STU-ELG-001).",
                "4. For ELIGIBLE students without an existing Account (and no conflicting Student_Code/Email per BR-AUTH-009), the system creates Account (STUDENT, Login_Provider = FEID, Feid_Username = Student_Code, ACTIVE), generates a compliant random password (FEID_PASSWORD_MIN_LENGTH), stores its BCrypt hash, and sets Is_Password_Change_Required = 1 (BR-AUTH-010, BR-AUTH-011).",
                "5. The system dispatches each initial password to the student's university email via Gmail SMTP; the Admin response contains only summary counts (imported, issued, skipped with reasons) and never exposes passwords (BR-AUTH-010).",
            ]),
        ],
        af_vi=[
            ("1.1 Xem danh sách sinh viên trong kỳ và điều kiện OJT", [
                "1. Quản trị viên tra cứu danh sách TermEnrollment của kỳ OJT theo trạng thái (ELIGIBLE, INELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT) để kiểm soát tiến độ sinh viên.",
            ]),
        ],
        af_en=[
            ("1.1 List term enrollments and eligibility status", [
                "1. The Admin views TermEnrollment records for a term filtered by status (ELIGIBLE, INELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Tệp dữ liệu FAP sai định dạng hoặc thiếu cột", [
                "1. Hệ thống từ chối xử lý tệp và trả danh sách chi tiết các dòng lỗi để Quản trị viên điều chỉnh (BR-SYS-FAP-001).",
            ]),
            ("1.0.E2 Cổng FAP giả lập không khả dụng", [
                "1. Hệ thống dừng thao tác đồng bộ, bảo toàn dữ liệu hiện có và cho phép thử lại.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Invalid FAP import format or missing columns", [
                "1. The system rejects the file and returns row-level validation errors for correction (BR-SYS-FAP-001).",
            ]),
            ("1.0.E2 Simulated FAP gateway unavailable", [
                "1. The system aborts sync safely without altering existing records and prompts retry.",
            ]),
        ],
        freq_vi="1–3 lần đầu mỗi kỳ OJT (đợt chính và đợt bổ sung).",
        freq_en="1–3 times at the start of each OJT term (main and supplementary rounds).",
        brs=["BR-SYS-FAP-001", "BR-ADM-ELG-001", "BR-STU-ELG-001", "BR-POL-ELG-001", "BR-AUTH-009", "BR-AUTH-010", "BR-AUTH-011", "BR-AUTH-012", "BR-AUTH-014"],
        assump_vi="Danh sách chuyên ngành Major trong tệp FAP khớp với danh mục ngành đã thiết lập ở UC-32.",
        assump_en="Major codes in the FAP roster match active entries in the Major catalog (UC-32).",
    ),

    "UC-42": _uc(
        diagram_label="Answer escalated chatbot questions & manage knowledge base",
        desc_vi="Cho phép Quản trị viên (Phòng QHDN) quản lý kho tri thức RAG cho Chatbot OJT (tải lên, lập chỉ mục vector và vô hiệu hóa KnowledgeDocument) đồng thời xem và trả lời trực tiếp các câu hỏi rủi ro hoặc câu hỏi chưa có câu trả lời được Chatbot chuyển tiếp lên (Is_Escalated = 1), tùy chọn lưu thành tri thức mới.",
        desc_en="Enables Admins (OJT Office) to manage the RAG knowledge base (upload, vector-index, and deactivate KnowledgeDocument records) and answer high-risk or low-confidence student questions escalated from the Chatbot (Is_Escalated = 1), optionally promoting answers into new knowledge base entries.",
        trig_vi="Có câu hỏi Chatbot được chuyển tiếp lên Phòng QHDN hoặc có tài liệu hướng dẫn/FAQ OJT mới cần cập nhật.",
        trig_en="A student query is escalated by the chatbot or new official OJT documentation needs to be published.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated with role ADMIN.",
        ],
        post_vi=[
            "POST-1. Tài liệu tri thức mới được lưu và lập chỉ mục vector (hoặc vô hiệu hóa khỏi Vector DB khi xóa).",
            "POST-2. Câu hỏi chuyển tiếp được phản hồi, lưu câu trả lời chính thức của Phòng QHDN, thông báo tới sinh viên và tùy chọn nạp thành tri thức RAG mới.",
        ],
        post_en=[
            "POST-1. Uploaded knowledge documents are indexed in Vector DB (or deactivated and removed from retrieval on deactivation).",
            "POST-2. Escalated questions receive an official OJT Office response, notify the student, and may be promoted to KnowledgeDocument.",
        ],
        nf_vi=[
            ("1.0 Trả lời câu hỏi Chatbot chuyển tiếp lên Phòng QHDN", [
                "1. Quản trị viên mở danh sách các câu hỏi Chatbot có cờ Is_Escalated = 1 chưa được giải đáp.",
                "2. Quản trị viên xem nội dung câu hỏi của sinh viên, ngữ cảnh phiên chat và lý do chuyển tiếp (câu hỏi rủi ro hoặc nguồn mâu thuẫn theo BR-AI-RAG-002).",
                "3. Quản trị viên nhập câu trả lời chính thức từ Phòng QHDN và chọn tùy chọn có lưu cặp hỏi–đáp này thành tài liệu tri thức mới hay không.",
                "4. Hệ thống lưu phản hồi vào ChatMessage, đánh dấu đã giải quyết chuyển tiếp, gửi thông báo cho sinh viên (SignalR/Email) và nếu được chọn thì nạp bổ sung vào KnowledgeDocument + Vector DB. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Answer escalated chatbot questions", [
                "1. The Admin opens the queue of unresolved Chatbot messages flagged with Is_Escalated = 1.",
                "2. The Admin reviews the student's question, session context, and escalation reason (high-risk policy or conflicting sources per BR-AI-RAG-002).",
                "3. The Admin writes the official OJT Office response and optionally flags it to be saved as a new knowledge entry.",
                "4. The system records the official reply in ChatMessage, resolves the escalation, notifies the student, and indexes the new Q&A into KnowledgeDocument + Vector DB if requested.",
            ]),
        ],
        af_vi=[
            ("1.1 Quản lý tài liệu tri thức RAG (KnowledgeDocument)", [
                "1. Quản trị viên xem danh sách, tải lên tài liệu hướng dẫn/FAQ mới (kèm thời gian hiệu lực Effective_From_At / Effective_To_At và mức độ tin cậy) hoặc vô hiệu hóa tài liệu lỗi thời.",
                "2. Hệ thống gọi AI-Service qua cổng nội bộ (BR-AUTH-006) để phân mảnh và lập chỉ mục vector (khi tải lên) hoặc gỡ vector khỏi chỉ mục truy xuất (khi vô hiệu hóa) bảo đảm Chatbot chỉ trích dẫn tài liệu đang hiệu lực (BR-AI-RAG-001).",
            ]),
        ],
        af_en=[
            ("1.1 Manage RAG Knowledge Documents", [
                "1. The Admin lists, uploads new OJT guidelines/FAQs (with Effective_From_At / Effective_To_At and confidence metadata), or deactivates outdated documents.",
                "2. The system calls AI-Service via the internal gateway (BR-AUTH-006) to chunk and index vectors on upload or remove vectors on deactivation so RAG retrieves only active sources (BR-AI-RAG-001).",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Dịch vụ AI lập chỉ mục gián đoạn khi tải tài liệu", [
                "1. Hệ thống lưu tài liệu ở trạng thái chưa lập chỉ mục hoặc thông báo thử lại mà không làm hỏng dữ liệu hiện hành trên Vector DB.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 AI indexing unavailable during document upload", [
                "1. The system prevents corrupting active Vector DB indices and notifies the Admin to retry indexing.",
            ]),
        ],
        freq_vi="Hàng tuần hoặc khi phát sinh câu hỏi rủi ro từ sinh viên trong kỳ OJT.",
        freq_en="Weekly or whenever high-risk student inquiries are escalated.",
        brs=["BR-AI-RAG-001", "BR-AI-RAG-002", "BR-AUTH-006", "BR-POL-TRK-001"],
        assump_vi="Phòng QHDN rà soát định kỳ tính nhất quán của tài liệu hướng dẫn trước khi nạp.",
        assump_en="The OJT Office verifies official guideline accuracy before ingesting.",
    ),

    "UC-43": _uc(
        diagram_label="Export OJT results to FAP",
        desc_vi="Cho phép Quản trị viên xuất kết quả chốt vị trí OJT cuối đợt của sinh viên trong kỳ (danh sách PLACED kèm đơn vị tiếp nhận/vị trí và danh sách AWAITING_ASSIGNMENT) sang hệ thống FAP giả lập theo định dạng tệp trao đổi chuẩn.",
        desc_en="Enables Admins to export finalized OJT placement results for a term (PLACED students with host organization/position and AWAITING_ASSIGNMENT students) to the simulated FAP system in structured exchange format.",
        trig_vi="Quản trị viên cần đồng bộ kết quả phân bổ OJT về hệ thống đào tạo FAP cuối đợt tuyển dụng.",
        trig_en="An Admin exports finalized OJT placement outcomes back to FAP at the end of the placement cycle.",
        pre_vi=[
            "PRE-1. Người dùng đã đăng nhập với vai trò ADMIN.",
            "PRE-2. Kỳ OJT đã có dữ liệu chốt vị trí (TermEnrollment) và cổng FAP giả lập khả dụng.",
        ],
        pre_en=[
            "PRE-1. The user is authenticated as ADMIN.",
            "PRE-2. The OJT term contains TermEnrollment records and the simulated FAP gateway is reachable.",
        ],
        post_vi=[
            "POST-1. Tệp kết quả OJT chuẩn hóa (Excel/CSV) được tạo và gửi sang FAP giả lập (hoặc tải xuống đối soát) kèm nhật ký kết quả xuất.",
        ],
        post_en=[
            "POST-1. A structured OJT result file (Excel/CSV) is generated and transmitted to simulated FAP (and available for audit) with export summary.",
        ],
        nf_vi=[
            ("1.0 Xuất kết quả chốt vị trí OJT sang FAP", [
                "1. Quản trị viên chọn kỳ OJT cần xuất kết quả sang FAP.",
                "2. Hệ thống truy xuất toàn bộ bản ghi TermEnrollment của kỳ đó cùng thông tin sinh viên, trạng thái chốt chỗ (PLACED / AWAITING_ASSIGNMENT / ELIGIBLE / INELIGIBLE), tên đơn vị tiếp nhận và vị trí thực tập từ Application đã ACCEPTED (BR-ADM-REP-001, BR-SYS-FAP-001).",
                "3. Hệ thống định dạng dữ liệu theo chuẩn trao đổi tệp của FAP giả lập và gửi qua cổng IFapGateway (kèm bản tải về lưu trữ đối soát) (BR-SYS-FAP-001). (xem 1.0.E1)",
                "4. Hệ thống trả về thông báo xuất thành công kèm tổng số bản ghi đã đồng bộ theo từng trạng thái. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Export OJT placement results to FAP", [
                "1. The Admin selects the OJT term to export to FAP.",
                "2. The system queries all TermEnrollment records for the term along with student codes, placement status (PLACED / AWAITING_ASSIGNMENT / ELIGIBLE / INELIGIBLE), host organization, and accepted position details (BR-ADM-REP-001, BR-SYS-FAP-001).",
                "3. The system formats the structured export file and transmits it via the simulated FAP gateway (while providing a downloadable reconciliation copy) (BR-SYS-FAP-001). (see 1.0.E1)",
                "4. The system confirms successful export with per-status record counts.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Cổng FAP giả lập không kết nối được", [
                "1. Hệ thống báo lỗi kết nối FAP, giữ nguyên dữ liệu và cho phép Admin tải bản xuất cục bộ hoặc thử gửi lại sau (BR-SYS-FAP-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Simulated FAP gateway unavailable", [
                "1. The system reports a FAP gateway failure, preserves data integrity, and lets the Admin retry or download locally (BR-SYS-FAP-001).",
            ]),
        ],
        freq_vi="1–2 lần cuối đợt chốt vị trí mỗi kỳ OJT (FLOW-04).",
        freq_en="1–2 times at the close of placement each OJT term (FLOW-04).",
        brs=["BR-SYS-FAP-001", "BR-ADM-REP-001", "BR-STU-OFR-002"],
        assump_vi="Các trường mã sinh viên và mã đơn vị khớp chuẩn định danh của FAP.",
        assump_en="Student codes and organization identifiers conform to FAP exchange conventions.",
    ),

    # =========================================================================
    # SYSTEM / SCHEDULER USE CASES (UC-35 .. UC-37)
    # =========================================================================
    "UC-35": _uc(
        diagram_label="Auto-close expired postings",
        desc_vi="Tác vụ nền định kỳ (Scheduler / HostedService) tự động quét và đóng các tin tuyển dụng đang PUBLISHED đã quá hạn nộp hồ sơ (Deadline_At < Now()) để bảo đảm sinh viên không nộp được đơn vào tin hết hạn.",
        desc_en="Periodic background job (Scheduler / HostedService) that automatically scans and closes PUBLISHED job postings past their deadline (Deadline_At < Now()) to enforce application cutoffs.",
        trig_vi="Bộ lập lịch kích hoạt định kỳ mỗi JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES phút (mặc định 5 phút).",
        trig_en="Time event triggered every JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES minutes (default 5 minutes).",
        pre_vi=[
            "PRE-1. Tác vụ nền HostedService đang chạy và tham số JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES đã cấu hình trong SystemConfig.",
        ],
        pre_en=[
            "PRE-1. Background HostedService is running and JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES is configured in SystemConfig.",
        ],
        post_vi=[
            "POST-1. Tất cả các tin tuyển dụng PUBLISHED có Deadline_At < Now() chuyển sang CLOSED kèm dấu thời gian Closed_At; các đơn đã nộp trước thời điểm đóng không bị ảnh hưởng (BR-REC-POS-004, BR-SYS-JOB-001).",
        ],
        post_en=[
            "POST-1. All PUBLISHED postings with Deadline_At < Now() transition to CLOSED with Closed_At; previously submitted applications remain valid (BR-REC-POS-004, BR-SYS-JOB-001).",
        ],
        nf_vi=[
            ("1.0 Tự động đóng tin tuyển dụng quá hạn", [
                "1. Bộ lập lịch kích hoạt tác vụ kiểm tra theo chu kỳ JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES phút (BR-SYS-JOB-001).",
                "2. Hệ thống truy vấn danh sách JobPosting đang ở trạng thái PUBLISHED có Deadline_At < Now().",
                "3. Với từng tin quá hạn, hệ thống cập nhật Posting_Status = CLOSED và ghi nhận Closed_At = Now() mà không làm hủy các đơn ứng tuyển đã nộp trước đó (BR-REC-POS-004).",
                "4. Hệ thống ghi nhật ký số lượng tin đã tự động đóng. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Automatically close expired postings", [
                "1. The scheduler triggers the job every JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES minutes (BR-SYS-JOB-001).",
                "2. The system queries PUBLISHED JobPosting rows where Deadline_At < Now().",
                "3. For each expired posting, the system sets Posting_Status = CLOSED and records Closed_At = Now() without cancelling prior applications (BR-REC-POS-004).",
                "4. The system logs the number of closed postings.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Lỗi kết nối cơ sở dữ liệu trong lượt quét", [
                "1. Tác vụ ghi log lỗi và tự động thực thi lại ở chu kỳ kế tiếp mà không ảnh hưởng luồng trực tuyến.",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Transient database error during sweep", [
                "1. The job logs the error and retries cleanly on the next scheduled tick without impacting online requests.",
            ]),
        ],
        freq_vi="Tự động mỗi 5 phút (JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES) trong suốt kỳ OJT.",
        freq_en="Automated every 5 minutes (JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES) throughout the term.",
        brs=["BR-SYS-JOB-001", "BR-REC-POS-004"],
        assump_vi="Đồng hồ máy chủ Backend chính xác và nhất quán với múi giờ lưu Deadline_At.",
        assump_en="Server clock is synchronized with Deadline_At timestamps.",
    ),

    "UC-36": _uc(
        diagram_label="Revoke expired offers & restore quota",
        desc_vi="Tác vụ nền định kỳ (Scheduler / HostedService) tự động quét các lời mời thực tập (Offer) ở trạng thái OFFERED đã quá hạn phản hồi (Expires_At < Now()), chuyển sang EXPIRED, cập nhật đơn sang EXPIRED, ghi ApplicationStatusHistory và tự động hoàn trả suất chỉ tiêu cho tin tuyển dụng.",
        desc_en="Periodic background job (Scheduler / HostedService) that automatically revokes OFFERED offers past Expires_At, transitions both Offer and Application to EXPIRED, records ApplicationStatusHistory, and releases held quota slots.",
        trig_vi="Bộ lập lịch kích hoạt định kỳ mỗi JOB_EXPIRE_OFFERS_INTERVAL_MINUTES phút (mặc định 5 phút).",
        trig_en="Time event triggered every JOB_EXPIRE_OFFERS_INTERVAL_MINUTES minutes (default 5 minutes).",
        pre_vi=[
            "PRE-1. Tác vụ nền HostedService đang chạy và tham số JOB_EXPIRE_OFFERS_INTERVAL_MINUTES đã cấu hình trong SystemConfig.",
        ],
        pre_en=[
            "PRE-1. Background HostedService is running and JOB_EXPIRE_OFFERS_INTERVAL_MINUTES is configured in SystemConfig.",
        ],
        post_vi=[
            "POST-1. Offer quá hạn chuyển sang EXPIRED, Application chuyển sang EXPIRED kèm dòng lịch sử bất biến có Changed_By_Account_ID = NULL (BR-SYS-JOB-002, BR-STU-APP-004).",
            "POST-2. Suất chỉ tiêu giữ chỗ trước đó được giải phóng tự động (Remaining_Quota tăng lại tương ứng theo BR-REC-OFR-004) và TermEnrollment trở về ELIGIBLE nếu sinh viên không còn đơn hoạt động.",
        ],
        post_en=[
            "POST-1. Expired Offers and Applications transition to EXPIRED with an immutable ApplicationStatusHistory record where Changed_By_Account_ID = NULL (BR-SYS-JOB-002, BR-STU-APP-004).",
            "POST-2. Held quota is automatically released (Remaining_Quota reflects availability per BR-REC-OFR-004) and TermEnrollment reverts to ELIGIBLE if no active applications remain.",
        ],
        nf_vi=[
            ("1.0 Thu hồi Offer quá hạn và hoàn trả chỉ tiêu", [
                "1. Bộ lập lịch kích hoạt tác vụ theo chu kỳ JOB_EXPIRE_OFFERS_INTERVAL_MINUTES phút (BR-SYS-JOB-002).",
                "2. Hệ thống tìm tất cả Offer đang ở trạng thái OFFERED có Expires_At < Now().",
                "3. Trong transaction riêng cho mỗi Offer quá hạn: hệ thống chuyển Offer sang EXPIRED, chuyển Application tương ứng sang EXPIRED, ghi ApplicationStatusHistory với Changed_By_Account_ID = NULL (BR-STU-APP-004, BR-SYS-JOB-002) và cập nhật TermEnrollment về ELIGIBLE nếu sinh viên hết đơn hoạt động.",
                "4. Việc Offer rời khỏi trạng thái OFFERED tự động giải phóng suất chỉ tiêu trên tin tuyển dụng theo công thức tính động (BR-REC-OFR-004).",
                "5. Hệ thống tạo thông báo hết hạn Offer gửi cho cả sinh viên và đơn vị tiếp nhận. Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Revoke expired offers and release quota", [
                "1. The scheduler triggers the job every JOB_EXPIRE_OFFERS_INTERVAL_MINUTES minutes (BR-SYS-JOB-002).",
                "2. The system queries all OFFERED offers where Expires_At < Now().",
                "3. Within a per-offer transaction: sets Offer to EXPIRED, Application to EXPIRED, inserts ApplicationStatusHistory with Changed_By_Account_ID = NULL (BR-STU-APP-004, BR-SYS-JOB-002), and reverts TermEnrollment to ELIGIBLE if no active applications remain.",
                "4. Leaving OFFERED status automatically restores posting quota availability via dynamic calculation (BR-REC-OFR-004).",
                "5. The system queues expiration notifications for both student and recruiter.",
            ]),
        ],
        af_vi=[],
        af_en=[],
        exc_vi=[
            ("1.0.E1 Sinh viên kịp Accept đúng lúc job đang quét", [
                "1. Khóa transaction và kiểm tra điều kiện OFFERED bảo đảm không ghi đè Offer vừa được Accept hợp lệ (BR-STU-OFR-001).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Concurrent offer acceptance during sweep", [
                "1. Row locking and status predicates ensure a concurrently accepted offer is never overwritten (BR-STU-OFR-001).",
            ]),
        ],
        freq_vi="Tự động mỗi 5 phút (JOB_EXPIRE_OFFERS_INTERVAL_MINUTES) trong giai đoạn FLOW-04.",
        freq_en="Automated every 5 minutes (JOB_EXPIRE_OFFERS_INTERVAL_MINUTES) during FLOW-04.",
        brs=["BR-SYS-JOB-002", "BR-REC-OFR-004", "BR-STU-OFR-001", "BR-STU-APP-004"],
        assump_vi="Đồng hồ máy chủ Backend nhất quán với thời gian lưu Expires_At.",
        assump_en="Backend clock is synchronized with Offer Expires_At timestamps.",
    ),

    "UC-37": _uc(
        diagram_label="Send interview & offer reminders",
        desc_vi="Tác vụ nền định kỳ (Scheduler / HostedService) tự động tạo và phát thông báo nhắc lịch phỏng vấn, nhắc hạn phản hồi Offer trước 2 mốc cấu hình động (REMINDER_FIRST_HOURS = 24h, REMINDER_SECOND_HOURS = 1h), nhắc đơn vị tiếp nhận quá NO_RESPONSE_ESCALATION_DAYS (7 ngày) chưa có kết quả sau phỏng vấn và xử lý gửi/thử lại thông báo qua SignalR và Gmail SMTP với khóa chống gửi trùng Deduplication_Key.",
        desc_en="Periodic background job (Scheduler / HostedService) generating and dispatching interview reminders and offer deadline reminders at two configurable intervals (REMINDER_FIRST_HOURS = 24h, REMINDER_SECOND_HOURS = 1h), escalating overdue post-interview feedback after NO_RESPONSE_ESCALATION_DAYS (7 days), and retrying SignalR/Gmail SMTP delivery idempotently using Deduplication_Key.",
        trig_vi="Bộ lập lịch kích hoạt định kỳ kiểm tra các mốc nhắc hạn phỏng vấn, Offer, quá hạn phản hồi và hàng đợi gửi thông báo.",
        trig_en="Scheduled timer triggers periodic checks for interview/offer reminder windows, overdue feedback escalations, and notification dispatch.",
        pre_vi=[
            "PRE-1. Các tham số REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS, NO_RESPONSE_ESCALATION_DAYS và NOTIFICATION_MAX_RETRY_COUNT đã được cấu hình.",
        ],
        pre_en=[
            "PRE-1. REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS, NO_RESPONSE_ESCALATION_DAYS, and NOTIFICATION_MAX_RETRY_COUNT are configured.",
        ],
        post_vi=[
            "POST-1. Thông báo nhắc hạn và nhắc quá hạn được tạo duy nhất một lần cho mỗi mốc nhờ Deduplication_Key (BR-SYS-NOT-003).",
            "POST-2. Thông báo được đẩy qua SignalR và gửi Email qua Gmail SMTP (thử lại tối đa NOTIFICATION_MAX_RETRY_COUNT lần nếu lỗi tạm thời theo BR-SYS-NOT-004).",
        ],
        post_en=[
            "POST-1. Reminders and escalations are generated idempotently via unique Deduplication_Key (BR-SYS-NOT-003).",
            "POST-2. Notifications are pushed via SignalR and emailed via Gmail SMTP with up to NOTIFICATION_MAX_RETRY_COUNT retries on transient failures (BR-SYS-NOT-004).",
        ],
        nf_vi=[
            ("1.0 Tạo nhắc lịch phỏng vấn, nhắc hạn Offer và gửi thông báo", [
                "1. Bộ lập lịch quét các ca phỏng vấn CONFIRMED sắp diễn ra trong vòng REMINDER_FIRST_HOURS (24h) và REMINDER_SECOND_HOURS (1h) để tạo thông báo nhắc cho sinh viên và thành viên hội đồng (BR-SYS-NOT-001).",
                "2. Bộ lập lịch quét các Offer đang OFFERED sắp hết hạn trong vòng REMINDER_FIRST_HOURS và REMINDER_SECOND_HOURS để tạo thông báo nhắc sinh viên phản hồi (BR-SYS-NOT-002).",
                "3. Với mỗi thông báo tạo mới, hệ thống gắn Deduplication_Key duy nhất theo (Account_ID, Notification_Channel, Deduplication_Key) để bảo đảm không gửi trùng dù tác vụ chạy lặp lại (BR-SYS-NOT-003).",
                "4. Bộ lập lịch gửi thông báo đến hạn qua kênh SignalR (trong ứng dụng) và Gmail SMTP (email). (xem 1.0.E1) Use case kết thúc.",
            ]),
        ],
        nf_en=[
            ("1.0 Generate and dispatch interview & offer reminders", [
                "1. The scheduler scans CONFIRMED interviews starting within REMINDER_FIRST_HOURS (24h) and REMINDER_SECOND_HOURS (1h) and creates reminders for students and interviewers (BR-SYS-NOT-001).",
                "2. The scheduler scans OFFERED offers expiring within REMINDER_FIRST_HOURS and REMINDER_SECOND_HOURS and creates deadline reminders for students (BR-SYS-NOT-002).",
                "3. Each reminder attaches a unique Deduplication_Key per (Account_ID, Notification_Channel, Deduplication_Key) to guarantee idempotency across retries (BR-SYS-NOT-003).",
                "4. The dispatch worker pushes notifications via SignalR and Gmail SMTP. (see 1.0.E1)",
            ]),
        ],
        af_vi=[
            ("1.1 Nhắc đơn vị tiếp nhận quá hạn phản hồi sau phỏng vấn", [
                "1. Bộ lập lịch quét các ca phỏng vấn đã hoàn tất quá NO_RESPONSE_ESCALATION_DAYS ngày (mặc định 7 ngày) nhưng đơn chưa có kết quả/Offer tiếp theo (BR-SYS-ESC-001).",
                "2. Hệ thống tạo thông báo nhắc đơn vị tiếp nhận phản hồi và thông báo hướng dẫn sinh viên liên hệ Phòng QHDN (gắn Deduplication_Key chống trùng theo BR-SYS-NOT-003).",
            ]),
        ],
        af_en=[
            ("1.1 Escalate overdue post-interview feedback", [
                "1. The scheduler detects interviews completed more than NO_RESPONSE_ESCALATION_DAYS days ago (default 7) with no recorded result or follow-up (BR-SYS-ESC-001).",
                "2. The system creates idempotent reminders (BR-SYS-NOT-003) nudging the recruiter and advising the student to contact the OJT Office.",
            ]),
        ],
        exc_vi=[
            ("1.0.E1 Lỗi tạm thời khi gửi Email qua Gmail SMTP", [
                "1. Hệ thống tăng số lần thử lại và tiếp tục thử ở các lượt quét sau tối đa NOTIFICATION_MAX_RETRY_COUNT lần (mặc định 3) trước khi đánh dấu FAILED (BR-SYS-NOT-004).",
            ]),
        ],
        exc_en=[
            ("1.0.E1 Transient Gmail SMTP delivery failure", [
                "1. The dispatcher increments retry count and retries up to NOTIFICATION_MAX_RETRY_COUNT times (default 3) before marking status FAILED (BR-SYS-NOT-004).",
            ]),
        ],
        freq_vi="Tự động định kỳ suốt giai đoạn FLOW-03 và FLOW-04.",
        freq_en="Automated periodically throughout FLOW-03 and FLOW-04.",
        brs=["BR-SYS-NOT-001", "BR-SYS-NOT-002", "BR-SYS-NOT-003", "BR-SYS-NOT-004", "BR-SYS-ESC-001"],
        assump_vi="Dịch vụ Gmail SMTP và SignalR Hub hoạt động bình thường.",
        assump_en="Gmail SMTP and the SignalR Hub are operational.",
    ),
}

