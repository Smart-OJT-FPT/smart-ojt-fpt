# -*- coding: utf-8 -*-
"""Catalog Module + Function (FN-<MODULE>-NN). Tien to route /api/v1; id nguyen (integer) dang {xxxId}.
Truong `shell=True`: ham do app shell goi (interceptor, logout, chuong thong bao), khong gan rieng vao man hinh nao.
Truong `integrations`: interface BLL/Integrations (plan/6). `config_keys`: khoa SystemConfig/TermSetting (Phu luc A cua 01).
"""
from .catalog_uc import USE_CASES

P = "/api/v1"

MODULES = [
    dict(id="AUTH", name_en="Authentication", name_vi="Xác thực", controller="AuthController",
         desc="Google OAuth, FEID nội bộ, refresh, logout, đổi mật khẩu, me."),
    dict(id="PROF", name_en="Student Profile & CV", name_vi="Hồ sơ và CV sinh viên", controller="StudentsController",
         desc="Hồ sơ SV, CV (Cloudinary, signed URL, xóa mềm)."),
    dict(id="ORG", name_en="Organization", name_vi="Đơn vị tiếp nhận", controller="OrganizationsController",
         desc="Đăng ký đơn vị (chờ duyệt), hồ sơ đơn vị, thành viên / người phỏng vấn."),
    dict(id="POST", name_en="Job Posting", name_vi="Tin tuyển dụng", controller="PostingsController",
         desc="Tìm/lọc, chi tiết (chỉ tiêu còn lại), tạo nháp, sửa, gửi duyệt/công bố, đóng."),
    dict(id="APP", name_en="Application", name_vi="Đơn ứng tuyển", controller="ApplicationsController",
         desc="Nộp đơn, đơn của tôi, dòng thời gian, rút đơn, ứng viên theo tin, shortlist/reject."),
    dict(id="INT", name_en="Interview", name_vi="Phỏng vấn", controller="InterviewsController",
         desc="Đề xuất ca (trùng lịch hai chiều), SV xác nhận, xin đổi ca, hủy, ghi kết quả, lịch."),
    dict(id="OFR", name_en="Offer", name_vi="Lời mời (Offer)", controller="OffersController",
         desc="Gửi/thu hồi Offer, xem, Accept (khóa vị trí), Decline, danh sách đã xác nhận."),
    dict(id="AI", name_en="AI Assistants", name_vi="Trợ lý AI", controller="AiController",
         desc="CV Coach, Matching, NL Reschedule, Chat RAG, Interview Assistant, JD review, GitHub (Phase 2)."),
    dict(id="NOTI", name_en="Notification", name_vi="Thông báo", controller="NotificationsController",
         desc="Danh sách, đánh dấu đã đọc, SignalR hub."),
    dict(id="ADM", name_en="Administration", name_vi="Quản trị", controller="AdminController",
         desc="Duyệt đơn vị/tin, người dùng, danh mục, kỳ OJT, cấu hình, nhập SV + cấp FEID, thống kê, tri thức RAG, xuất FAP."),
    dict(id="SYS", name_en="Background Jobs", name_vi="Tác vụ nền", controller="BackgroundJobs",
         desc="HostedService: tự đóng tin, hết hạn Offer, nhắc 24h/1h, nhắc DN quá 7 ngày, gửi thông báo."),
]

_UC = {u["id"]: u for u in USE_CASES}
_RANK = {"Must": 0, "Should": 1, "Could": 2}
FUNCTIONS = []


def F(id, en, vi, method, route, roles, ctrl, svc, ucs, biz=(), brs=(), tables=(), ai=None, shell=False,
      integ=(), cfg=(), note=""):
    ucs = list(ucs)
    prio = min((_UC[u]["priority"] for u in ucs), key=lambda p: _RANK[p])
    phase = "PHASE2" if all(_UC[u]["phase"] == "PHASE2" for u in ucs) else "MVP"
    FUNCTIONS.append(dict(
        id=id, name_en=en, name_vi=vi, module=id.split("-")[1], http_method=method,
        route=(route if method == "JOB" else P + route), roles=list(roles), controller=ctrl, service=svc,
        use_cases=ucs, biz_codes=list(biz), brs=list(brs), tables=list(tables), priority=prio, phase=phase,
        ai_service_endpoint=ai, shell=shell, integrations=list(integ), config_keys=list(cfg), note=note))


S, R, A, ALL = ["STUDENT"], ["RECRUITER"], ["ADMIN"], ["STUDENT", "RECRUITER", "ADMIN"]
PUB = ["PUBLIC"]

# ---------------------------------------------------------------- AUTH
F("FN-AUTH-01", "Log in with Google", "Đăng nhập bằng Google", "POST", "/auth/google", PUB, "AuthController", "IAuthService",
  ["UC-01", "UC-38"], ["DN-01"], ["BR-07"], ["Account", "StudentProfile", "OrganizationMember"],
  integ=["IGoogleAuthVerifier"], cfg=["ALLOWED_STUDENT_EMAIL_DOMAINS", "JWT_ACCESS_EXPIRY_MINUTES", "JWT_REFRESH_EXPIRY_DAYS"],
  note="Recruiter/Admin chỉ đăng nhập Google. Email chưa có tài khoản: trả về cờ cần đăng ký đơn vị (FN-ORG-01).")
F("FN-AUTH-02", "Log in with FEID", "Đăng nhập bằng FEID (MSSV + mật khẩu nội bộ)", "POST", "/auth/feid/login", PUB, "AuthController", "IAuthService",
  ["UC-39"], [], [], ["Account"],
  cfg=["JWT_ACCESS_EXPIRY_MINUTES", "JWT_REFRESH_EXPIRY_DAYS", "LOGIN_MAX_FAILED_ATTEMPTS", "LOGIN_LOCKOUT_MINUTES"],
  note="Tra Account theo Feid_Username (không JOIN StudentProfile). Sai mật khẩu tăng Failed_Login_Count, khóa tạm bằng Lockout_Ends_At.")
F("FN-AUTH-03", "Refresh access token", "Làm mới access token", "POST", "/auth/refresh", PUB, "AuthController", "IAuthService",
  ["UC-01"], [], [], ["Account"], shell=True, cfg=["JWT_ACCESS_EXPIRY_MINUTES", "JWT_REFRESH_EXPIRY_DAYS"])
F("FN-AUTH-04", "Log out", "Đăng xuất", "POST", "/auth/logout", ALL, "AuthController", "IAuthService",
  ["UC-01"], [], [], ["Account"], shell=True)
F("FN-AUTH-05", "Change password", "Đổi mật khẩu", "POST", "/auth/change-password", S, "AuthController", "IAuthService",
  ["UC-41"], [], [], ["Account"], cfg=["FEID_PASSWORD_MIN_LENGTH"],
  note="Chỉ tài khoản Login_Provider = FEID. Xóa Is_Password_Change_Required sau khi đổi thành công.")
F("FN-AUTH-06", "Get current user", "Lấy thông tin người dùng hiện tại", "GET", "/auth/me", ALL, "AuthController", "IAuthService",
  ["UC-01"], [], [], ["Account", "StudentProfile", "OrganizationMember"], shell=True)

# ---------------------------------------------------------------- PROF
F("FN-PROF-01", "Get my student profile", "Xem hồ sơ sinh viên của tôi", "GET", "/students/me/profile", S, "StudentsController", "IProfileService",
  ["UC-03"], ["SV-02"], ["BR-10"], ["StudentProfile", "Major", "TermEnrollment", "OjtTerm"],
  note="Kèm điều kiện ứng tuyển (tín chỉ, đã dự Orientation) từ TermEnrollment.")
F("FN-PROF-02", "Update my student profile", "Cập nhật hồ sơ sinh viên", "PUT", "/students/me/profile", S, "StudentsController", "IProfileService",
  ["UC-03"], ["SV-02"], [], ["StudentProfile", "Major"])
F("FN-PROF-03", "Upload CV", "Tải lên CV (PDF)", "POST", "/students/me/cvs", S, "StudentsController", "IProfileService",
  ["UC-02"], ["SV-01"], [], ["CV", "CV_Skill", "Skill", "StudentProfile"], ai="POST /internal/cv-index",
  integ=["IFileStorage", "IAiClient"], cfg=["MAX_CV_FILE_SIZE_MB", "ALLOWED_CV_MIME_TYPES", "CV_FILENAME_PATTERN"],
  note="multipart/form-data. Lưu Cloudinary, ghi Storage_Path; AI-Service lập chỉ mục vector (Vector_Point_ID) và trích kỹ năng.")
F("FN-PROF-04", "List my CVs", "Danh sách CV của tôi", "GET", "/students/me/cvs", S, "StudentsController", "IProfileService",
  ["UC-02"], ["SV-01"], [], ["CV", "CV_Skill", "Skill"])
F("FN-PROF-05", "Delete CV (soft delete)", "Xóa CV (xóa mềm)", "DELETE", "/students/me/cvs/{cvId}", S, "StudentsController", "IProfileService",
  ["UC-02"], ["SV-01"], [], ["CV", "Application"], note="CV đã đính kèm đơn không bị ảnh hưởng (Deleted_At).")
F("FN-PROF-06", "Get CV signed URL", "Lấy URL ký tạm để xem CV gốc", "GET", "/cvs/{cvId}/signed-url", ["STUDENT", "RECRUITER"], "StudentsController", "IProfileService",
  ["UC-02", "UC-18"], ["SV-01", "DN-04"], ["BR-06", "BR-08"], ["CV", "Application", "JobPosting", "OrganizationMember"],
  integ=["IFileStorage"], cfg=["SIGNED_URL_TTL_SECONDS"],
  note="SV chỉ xem CV của mình; Recruiter chỉ xem CV đính kèm đơn thuộc tin của đơn vị mình.")

# ---------------------------------------------------------------- ORG
F("FN-ORG-01", "Register organization", "Đăng ký đơn vị tiếp nhận (chờ duyệt)", "POST", "/organizations/registrations", PUB, "OrganizationsController", "IOrganizationService",
  ["UC-38"], ["DN-01"], ["BR-07"], ["Organization", "OrganizationMember", "Account"], integ=["IGoogleAuthVerifier"],
  cfg=["ORG_REQUIRES_ADMIN_APPROVAL"],
  note="Body mang Google ID token. Tạo Account PENDING + Organization PENDING + OrganizationMember (OWNER).")
F("FN-ORG-02", "Get my organization profile", "Xem hồ sơ đơn vị của tôi", "GET", "/organizations/me", R, "OrganizationsController", "IOrganizationService",
  ["UC-17"], ["DN-01"], ["BR-07"], ["Organization", "OrganizationMember"])
F("FN-ORG-03", "Update my organization profile", "Cập nhật hồ sơ đơn vị", "PUT", "/organizations/me", R, "OrganizationsController", "IOrganizationService",
  ["UC-17"], ["DN-01"], [], ["Organization"])
F("FN-ORG-04", "List organization members", "Danh sách thành viên / người phỏng vấn", "GET", "/organizations/me/members", R, "OrganizationsController", "IOrganizationService",
  ["UC-20"], ["DN-06"], ["BR-06"], ["OrganizationMember"])
F("FN-ORG-05", "Add organization member", "Thêm thành viên / người phỏng vấn", "POST", "/organizations/me/members", R, "OrganizationsController", "IOrganizationService",
  ["UC-20"], ["DN-06"], [], ["OrganizationMember", "Account"])
F("FN-ORG-06", "Update organization member", "Cập nhật / vô hiệu hóa thành viên", "PUT", "/organizations/me/members/{memberId}", R, "OrganizationsController", "IOrganizationService",
  ["UC-20"], ["DN-06"], [], ["OrganizationMember"])

# ---------------------------------------------------------------- POST
F("FN-POST-01", "Search job postings", "Tìm kiếm và lọc tin tuyển dụng", "GET", "/job-postings", S, "PostingsController", "IPostingService",
  ["UC-04"], ["SV-03"], ["BR-03"], ["JobPosting", "Organization", "JobPosting_Skill", "JobPosting_Major", "Skill", "Major", "OjtTerm", "Offer", "Application"])
F("FN-POST-02", "Get job posting detail", "Xem chi tiết tin tuyển dụng", "GET", "/job-postings/{postingId}", ALL, "PostingsController", "IPostingService",
  ["UC-05"], ["SV-04"], ["BR-03", "BR-06"], ["JobPosting", "Organization", "JobPosting_Skill", "JobPosting_Major", "Skill", "Major", "Offer", "Application"],
  note="Trả remainingQuota = Quota_Count - COUNT(Offer OFFERED/ACCEPTED) và đếm ngược Deadline_At.")
F("FN-POST-03", "Create job posting draft", "Tạo tin tuyển dụng (nháp)", "POST", "/job-postings", R, "PostingsController", "IPostingService",
  ["UC-17"], ["DN-02"], ["BR-07"], ["JobPosting", "JobPosting_Skill", "JobPosting_Major", "Skill", "Major", "OjtTerm", "Organization"])
F("FN-POST-04", "Update job posting", "Sửa tin tuyển dụng", "PUT", "/job-postings/{postingId}", R, "PostingsController", "IPostingService",
  ["UC-17"], ["DN-02"], ["BR-07"], ["JobPosting", "JobPosting_Skill", "JobPosting_Major"], cfg=["POSTING_REQUIRES_ADMIN_APPROVAL"])
F("FN-POST-05", "Submit or publish job posting", "Gửi duyệt / công bố tin tuyển dụng", "POST", "/job-postings/{postingId}/publish", R, "PostingsController", "IPostingService",
  ["UC-17"], ["DN-02"], ["BR-07"], ["JobPosting", "Organization"], cfg=["POSTING_REQUIRES_ADMIN_APPROVAL"],
  note="DRAFT -> PENDING_APPROVAL khi cờ bật, ngược lại DRAFT -> PUBLISHED.")
F("FN-POST-06", "Close job posting", "Đóng tin tuyển dụng", "POST", "/job-postings/{postingId}/close", R, "PostingsController", "IPostingService",
  ["UC-17"], ["DN-02"], ["BR-03"], ["JobPosting"])
F("FN-POST-07", "List my organization's postings", "Danh sách tin của đơn vị tôi", "GET", "/organizations/me/job-postings", R, "PostingsController", "IPostingService",
  ["UC-17"], ["DN-02"], ["BR-06"], ["JobPosting", "Application"])

# ---------------------------------------------------------------- APP
F("FN-APP-01", "Submit application", "Nộp đơn ứng tuyển", "POST", "/job-postings/{postingId}/applications", S, "ApplicationsController", "IApplicationService",
  ["UC-06", "UC-12"], ["SV-05"], ["BR-01", "BR-02", "BR-03", "BR-10"],
  ["Application", "ApplicationStatusHistory", "TermEnrollment", "JobPosting", "CV", "Offer", "TermSetting", "TermMilestone"],
  cfg=["MAX_CONCURRENT_APPLICATIONS"], note="Kiểm tra hạn, chỉ tiêu, đủ điều kiện, số đơn đồng thời trong một transaction.")
F("FN-APP-02", "List my applications", "Danh sách đơn của tôi", "GET", "/students/me/applications", S, "ApplicationsController", "IApplicationService",
  ["UC-07"], ["SV-06"], [], ["Application", "JobPosting", "Organization", "TermEnrollment"])
F("FN-APP-03", "Get application timeline", "Xem dòng thời gian trạng thái đơn", "GET", "/applications/{applicationId}/timeline", ["STUDENT", "RECRUITER"], "ApplicationsController", "IApplicationService",
  ["UC-07"], ["SV-06"], ["BR-06"], ["Application", "ApplicationStatusHistory", "Interview", "Offer"])
F("FN-APP-04", "Withdraw application", "Rút đơn ứng tuyển", "POST", "/applications/{applicationId}/withdraw", S, "ApplicationsController", "IApplicationService",
  ["UC-07"], ["SV-06"], [], ["Application", "ApplicationStatusHistory", "TermEnrollment"],
  note="Ngoài danh mục UC của plan/9 (UC-07 là UC gần nhất); chờ nhóm xác nhận.")
F("FN-APP-05", "List applicants of a posting", "Danh sách ứng viên của tin", "GET", "/job-postings/{postingId}/applications", R, "ApplicationsController", "IApplicationService",
  ["UC-18"], ["DN-04"], ["BR-06"], ["Application", "JobPosting", "CV", "StudentProfile", "TermEnrollment"])
F("FN-APP-06", "Get application detail (reviewer)", "Xem chi tiết đơn / hồ sơ ứng viên", "GET", "/applications/{applicationId}", ["STUDENT", "RECRUITER"], "ApplicationsController", "IApplicationService",
  ["UC-18"], ["DN-04"], ["BR-06", "BR-08"], ["Application", "ApplicationStatusHistory", "CV", "CV_Skill", "Skill", "StudentProfile", "AiAnalysis", "AiAnalysisItem"],
  note="Recruiter mở lần đầu: SUBMITTED -> UNDER_REVIEW.")
F("FN-APP-07", "Shortlist or reject application", "Shortlist hoặc từ chối đơn", "PATCH", "/applications/{applicationId}/status", R, "ApplicationsController", "IApplicationService",
  ["UC-19"], ["DN-05"], ["BR-06", "BR-08"], ["Application", "ApplicationStatusHistory"])

# ---------------------------------------------------------------- INT
F("FN-INT-01", "Propose interview slot", "Đề xuất ca phỏng vấn", "POST", "/applications/{applicationId}/interviews", R, "InterviewsController", "IInterviewService",
  ["UC-20", "UC-27"], ["DN-06"], ["BR-05"], ["Interview", "Interview_OrganizationMember", "OrganizationMember", "Application", "ApplicationStatusHistory"],
  note="Kiểm tra trùng hai chiều (cùng SV, cùng người phỏng vấn) trước khi lưu.")
F("FN-INT-02", "Check interview conflicts", "Kiểm tra trùng lịch phỏng vấn", "POST", "/interviews/conflict-checks", R, "InterviewsController", "IInterviewService",
  ["UC-27"], ["DN-06"], ["BR-05"], ["Interview", "Interview_OrganizationMember", "Application"])
F("FN-INT-03", "Confirm interview", "Sinh viên xác nhận ca phỏng vấn", "POST", "/interviews/{interviewId}/confirm", S, "InterviewsController", "IInterviewService",
  ["UC-08"], ["SV-07", "SV-08"], ["BR-05"], ["Interview", "Application", "ApplicationStatusHistory"],
  note="PROPOSED -> CONFIRMED; đơn SHORTLISTED -> INTERVIEW_SCHEDULED.")
F("FN-INT-04", "Request interview reschedule", "Xin đổi ca phỏng vấn", "POST", "/interviews/{interviewId}/reschedule-requests", S, "InterviewsController", "IInterviewService",
  ["UC-08"], ["SV-08"], ["BR-05"], ["Interview"], cfg=["RESCHEDULE_MIN_HOURS_BEFORE", "MAX_RESCHEDULE_PER_APPLICATION"])
F("FN-INT-05", "Cancel interview", "Hủy ca phỏng vấn", "POST", "/interviews/{interviewId}/cancel", R, "InterviewsController", "IInterviewService",
  ["UC-20"], ["DN-06"], [], ["Interview", "Application", "ApplicationStatusHistory"])
F("FN-INT-06", "Record interview result", "Ghi kết quả phỏng vấn", "POST", "/interviews/{interviewId}/result", R, "InterviewsController", "IInterviewService",
  ["UC-21"], ["DN-07"], ["BR-08"], ["Interview", "Application", "ApplicationStatusHistory"])
F("FN-INT-07", "List interviews", "Lịch phỏng vấn (theo vai trò)", "GET", "/interviews", ["STUDENT", "RECRUITER"], "InterviewsController", "IInterviewService",
  ["UC-08", "UC-20"], ["SV-07", "DN-06"], ["BR-06"], ["Interview", "Application", "JobPosting", "Interview_OrganizationMember"])

# ---------------------------------------------------------------- OFR
F("FN-OFR-01", "Send offer", "Gửi lời mời (Offer)", "POST", "/applications/{applicationId}/offers", R, "OffersController", "IOfferService",
  ["UC-22"], ["DN-08"], ["BR-04"], ["Offer", "Application", "ApplicationStatusHistory", "JobPosting", "TermSetting"],
  cfg=["OFFER_MIN_TTL_HOURS", "OFFER_DEFAULT_TTL_HOURS"], note="Chỉ cho đơn INTERVIEWED_PASSED và còn chỉ tiêu.")
F("FN-OFR-02", "Withdraw offer", "Thu hồi lời mời", "POST", "/offers/{offerId}/withdraw", R, "OffersController", "IOfferService",
  ["UC-22"], ["DN-08"], ["BR-04"], ["Offer", "Application", "ApplicationStatusHistory"])
F("FN-OFR-03", "List my offers", "Danh sách Offer của tôi", "GET", "/students/me/offers", S, "OffersController", "IOfferService",
  ["UC-09"], ["SV-09"], ["BR-04"], ["Offer", "Application", "JobPosting", "Organization"])
F("FN-OFR-04", "Get offer detail", "Xem chi tiết Offer (đếm ngược TTL)", "GET", "/offers/{offerId}", ["STUDENT", "RECRUITER"], "OffersController", "IOfferService",
  ["UC-09"], ["SV-09"], ["BR-04", "BR-06"], ["Offer", "Application", "JobPosting", "Organization"])
F("FN-OFR-05", "Accept offer", "Chấp nhận Offer (chốt vị trí)", "POST", "/offers/{offerId}/accept", S, "OffersController", "IOfferService",
  ["UC-09", "UC-15"], ["SV-10"], ["BR-01", "BR-04"], ["Offer", "Application", "ApplicationStatusHistory", "TermEnrollment", "JobPosting"],
  note="Một transaction: ACCEPTED, VOID các đơn/Offer còn lại, TermEnrollment PLACED.")
F("FN-OFR-06", "Decline offer", "Từ chối Offer", "POST", "/offers/{offerId}/decline", S, "OffersController", "IOfferService",
  ["UC-09"], ["SV-10"], ["BR-04"], ["Offer", "Application", "ApplicationStatusHistory"])
F("FN-OFR-07", "List confirmed students", "Danh sách SV đã xác nhận của đơn vị", "GET", "/organizations/me/confirmed-students", R, "OffersController", "IOfferService",
  ["UC-23"], ["DN-09"], ["BR-06"], ["Offer", "Application", "JobPosting", "StudentProfile", "TermEnrollment"])

# ---------------------------------------------------------------- AI
_AI = ["IAiClient"]
F("FN-AI-01", "CV Coach analysis", "Soát CV so với JD (CV Coach)", "POST", "/ai/cv-coach", S, "AiController", "IAiService",
  ["UC-13"], ["SV-AI1"], ["BR-08"], ["AiAnalysis", "AiAnalysisItem", "CV", "CV_Skill", "JobPosting", "JobPosting_Skill"],
  ai="POST /internal/cv-coach", integ=_AI, cfg=["AI_CALL_TIMEOUT_SECONDS", "RATE_LIMIT_AI_PER_DAY"],
  note="Cần cả CV và vị trí; AiAnalysis chỉ ràng buộc một đích (xem C-06/plan/8 mục 8.6).")
F("FN-AI-02", "Evidence-grounded matching", "Matching có dẫn chứng cho ứng viên", "POST", "/ai/matching", R, "AiController", "IAiService",
  ["UC-25"], ["DN-AI1"], ["BR-06", "BR-08"], ["AiAnalysis", "AiAnalysisItem", "Application", "CV", "JobPosting"],
  ai="POST /internal/matching", integ=_AI, cfg=["AI_CALL_TIMEOUT_SECONDS"],
  note="Không tự loại ứng viên; trả điểm + trích dẫn (trang, offset) để highlight PDF.")
F("FN-AI-03", "Suggest interview reschedule from natural language", "Gợi ý ca thay thế từ ngôn ngữ tự nhiên", "POST", "/ai/reschedule-suggestions", S, "AiController", "IAiService",
  ["UC-14"], ["SV-AI2"], ["BR-05", "BR-08"], ["Interview", "Interview_OrganizationMember", "AiAnalysis"],
  ai="POST /internal/nl-reschedule", integ=_AI, cfg=["NL_RESCHEDULE_TOP_K", "AI_CALL_TIMEOUT_SECONDS"])
F("FN-AI-04", "Create chat session", "Tạo phiên chat OJT", "POST", "/chat/sessions", S, "AiController", "IAiService",
  ["UC-11"], ["SV-AI3"], [], ["ChatSession", "StudentProfile", "OjtTerm"])
F("FN-AI-05", "Ask OJT chatbot", "Hỏi chatbot OJT (RAG, có trích nguồn)", "POST", "/chat/sessions/{sessionId}/messages", S, "AiController", "IAiService",
  ["UC-11"], ["SV-AI3"], ["BR-08"], ["ChatSession", "ChatMessage", "ChatMessage_KnowledgeDocument", "KnowledgeDocument"],
  ai="POST /internal/chat", integ=_AI, cfg=["RAG_MIN_SIMILARITY_SCORE", "AI_CALL_TIMEOUT_SECONDS", "RATE_LIMIT_AI_PER_DAY"],
  note="Câu rủi ro hoặc dưới ngưỡng tương đồng: Is_Escalated = 1, chuyển P. QHDN (FN-ADM-24).")
F("FN-AI-06", "Get chat history", "Xem lịch sử phiên chat", "GET", "/chat/sessions/{sessionId}/messages", S, "AiController", "IAiService",
  ["UC-11"], ["SV-AI3"], [], ["ChatSession", "ChatMessage", "ChatMessage_KnowledgeDocument", "KnowledgeDocument"])
F("FN-AI-07", "Rate chatbot answer", "Đánh giá câu trả lời chatbot", "PUT", "/chat/messages/{messageId}/feedback", S, "AiController", "IAiService",
  ["UC-11"], ["SV-AI3"], [], ["ChatMessage"])
F("FN-AI-08", "Generate interview questions", "Sinh câu hỏi phỏng vấn xoáy điểm mờ trong CV", "POST", "/ai/interview-questions", R, "AiController", "IAiService",
  ["UC-28"], ["DN-AI4"], ["BR-06", "BR-08"], ["AiAnalysis", "AiAnalysisItem", "Application", "CV", "JobPosting"],
  ai="POST /internal/interview-questions", integ=_AI, cfg=["AI_CALL_TIMEOUT_SECONDS"])
F("FN-AI-09", "Draft rubric and reply email", "Soạn rubric chấm điểm và email phản hồi", "POST", "/ai/rubric-email-drafts", R, "AiController", "IAiService",
  ["UC-29"], ["DN-AI5"], ["BR-06", "BR-08"], ["AiAnalysis", "AiAnalysisItem", "Interview", "Application"],
  ai="POST /internal/rubric-email", integ=_AI + ["IEmailSender"], cfg=["AI_CALL_TIMEOUT_SECONDS"],
  note="Chỉ soạn nháp; Đơn vị duyệt rồi mới gửi (Review_Status).")
F("FN-AI-10", "Review job description vs student pool", "Đánh giá JD so với mặt bằng ứng viên", "POST", "/ai/jd-reviews", R, "AiController", "IAiService",
  ["UC-24"], ["DN-AI2"], ["BR-08"], ["AiAnalysis", "AiAnalysisItem", "JobPosting", "JobPosting_Skill", "CV_Skill", "Skill"],
  ai="POST /internal/jd-review", integ=_AI, cfg=["AI_CALL_TIMEOUT_SECONDS"])
F("FN-AI-11", "Verify GitHub evidence", "Đối chiếu công nghệ trên CV với GitHub (Phase 2)", "POST", "/ai/github-verifications", R, "AiController", "IAiService",
  ["UC-26"], ["DN-AI3"], ["BR-08"], ["AiAnalysis", "AiAnalysisItem", "Application", "CV"],
  ai="POST /internal/github-verify", integ=_AI, cfg=["GITHUB_VERIFY_TIMEOUT_SECONDS"])

# ---------------------------------------------------------------- NOTI
F("FN-NOTI-01", "List my notifications", "Danh sách thông báo của tôi", "GET", "/notifications", ALL, "NotificationsController", "INotificationService",
  ["UC-10"], ["SV-11"], [], ["Notification"], shell=True)
F("FN-NOTI-02", "Mark notification as read", "Đánh dấu thông báo đã đọc", "PATCH", "/notifications/{notificationId}/read", ALL, "NotificationsController", "INotificationService",
  ["UC-10"], ["SV-11"], [], ["Notification"], shell=True)
F("FN-NOTI-03", "Notification SignalR hub", "Kênh SignalR đẩy thông báo thời gian thực", "WS", "/hubs/notifications", ALL, "NotificationHub", "INotificationService",
  ["UC-10"], ["SV-11"], [], ["Notification"], shell=True, note="Hub không nằm trong OpenAPI; ghi ở mục Realtime của 05/07.")

# ---------------------------------------------------------------- ADM
F("FN-ADM-01", "List organizations", "Danh sách đơn vị (lọc theo trạng thái duyệt)", "GET", "/admin/organizations", A, "AdminController", "IOrganizationService",
  ["UC-30"], ["AD-01"], ["BR-07"], ["Organization", "OrganizationMember"])
F("FN-ADM-02", "Approve, reject or suspend organization", "Duyệt, từ chối hoặc đình chỉ đơn vị", "PATCH", "/admin/organizations/{organizationId}/status", A, "AdminController", "IOrganizationService",
  ["UC-30"], ["AD-01"], ["BR-07"], ["Organization", "Account", "JobPosting"], integ=["IEmailSender"], cfg=["ORG_REQUIRES_ADMIN_APPROVAL"])
F("FN-ADM-03", "List postings pending approval", "Danh sách tin chờ duyệt", "GET", "/admin/job-postings", A, "AdminController", "IPostingService",
  ["UC-30"], ["AD-01"], ["BR-07"], ["JobPosting", "Organization"], cfg=["POSTING_REQUIRES_ADMIN_APPROVAL"])
F("FN-ADM-04", "Approve or reject posting", "Duyệt hoặc từ chối tin tuyển dụng", "PATCH", "/admin/job-postings/{postingId}/status", A, "AdminController", "IPostingService",
  ["UC-30"], ["AD-01"], ["BR-07"], ["JobPosting"], cfg=["POSTING_REQUIRES_ADMIN_APPROVAL"])
F("FN-ADM-05", "List users", "Danh sách người dùng", "GET", "/admin/users", A, "AdminController", "IAuthService",
  ["UC-31"], ["AD-02"], [], ["Account", "StudentProfile", "OrganizationMember"])
F("FN-ADM-06", "Lock, unlock or change role of user", "Khóa, mở khóa hoặc đổi vai trò người dùng", "PATCH", "/admin/users/{accountId}", A, "AdminController", "IAuthService",
  ["UC-31"], ["AD-02"], [], ["Account"], cfg=["MIN_ACTIVE_ADMIN_ACCOUNTS"], note="Khóa phải kèm Lock_Reason; thu hồi phiên đăng nhập.")
F("FN-ADM-07", "Reset FEID password", "Đặt lại mật khẩu FEID cho sinh viên", "POST", "/admin/users/{accountId}/reset-feid-password", A, "AdminController", "IAuthService",
  ["UC-31", "UC-40"], ["AD-02"], [], ["Account", "StudentProfile", "Notification"], integ=["IEmailSender"], cfg=["FEID_PASSWORD_MIN_LENGTH"],
  note="Sinh mật khẩu ngẫu nhiên gửi tới email trường của SV qua Gmail SMTP (BR-AUTH-014), không trả về trong response; BCrypt, Is_Password_Change_Required = 1, xóa Failed_Login_Count và Lockout_Ends_At, thu hồi refresh token.")
F("FN-ADM-08", "List catalog items", "Danh sách danh mục (ngành, kỹ năng)", "GET", "/catalogs/{catalogType}", ALL, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["Major", "Skill"], note="catalogType: majors | skills.")
F("FN-ADM-09", "Create catalog item", "Tạo mục danh mục", "POST", "/admin/catalogs/{catalogType}", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["Major", "Skill"])
F("FN-ADM-10", "Update catalog item", "Sửa / vô hiệu hóa mục danh mục", "PUT", "/admin/catalogs/{catalogType}/{itemId}", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["Major", "Skill"])
F("FN-ADM-11", "List OJT terms", "Danh sách kỳ OJT", "GET", "/admin/terms", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["OjtTerm", "TermMilestone", "TermSetting"])
F("FN-ADM-12", "Create OJT term", "Tạo kỳ OJT (kèm mốc thời gian)", "POST", "/admin/terms", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["OjtTerm", "TermMilestone", "TermSetting"])
F("FN-ADM-13", "Update OJT term", "Sửa kỳ OJT, mốc, đặt kỳ hiện tại", "PUT", "/admin/terms/{termId}", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["OjtTerm", "TermMilestone"])
F("FN-ADM-14", "Update term settings", "Cập nhật tham số theo kỳ (TermSetting)", "PUT", "/admin/terms/{termId}/settings", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["TermSetting", "OjtTerm"], cfg=["MAX_CONCURRENT_APPLICATIONS", "OFFER_DEFAULT_TTL_HOURS", "REMINDER_FIRST_HOURS"])
F("FN-ADM-15", "Get system config", "Xem tham số hệ thống (SystemConfig)", "GET", "/admin/system-config", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["SystemConfig"])
F("FN-ADM-16", "Update system config", "Cập nhật tham số hệ thống", "PUT", "/admin/system-config/{configCode}", A, "AdminController", "ITermService",
  ["UC-32"], ["AD-03"], ["BR-09"], ["SystemConfig"])
F("FN-ADM-17", "Import eligible students and issue FEID accounts", "Nhập SV đủ điều kiện từ FAP và cấp tài khoản FEID", "POST", "/admin/terms/{termId}/eligible-students/import", A, "AdminController", "ITermService",
  ["UC-40"], ["AD-03"], ["BR-10"], ["TermEnrollment", "StudentProfile", "Account", "Major", "OjtTerm"], integ=["IFapGateway", "IEmailSender"],
  cfg=["FEID_PASSWORD_MIN_LENGTH"],
  note="Tạo Account (Login_Provider = FEID, Feid_Username = MSSV, BCrypt, Is_Password_Change_Required = 1). Mật khẩu khởi tạo gửi tới email trường của từng SV qua Gmail SMTP (BR-AUTH-010), KHÔNG trả về cho Admin. Response chỉ gồm số lượng: imported, issued, skipped kèm lý do.")
F("FN-ADM-18", "List term enrollments", "Danh sách SV trong kỳ và trạng thái điều kiện", "GET", "/admin/terms/{termId}/enrollments", A, "AdminController", "ITermService",
  ["UC-40"], ["AD-03", "AD-04"], ["BR-10"], ["TermEnrollment", "StudentProfile", "Account"])
F("FN-ADM-19", "Get dashboard statistics", "Thống kê tổng quan", "GET", "/admin/statistics/overview", A, "AdminController", "IReportService",
  ["UC-33"], ["AD-04"], ["BR-01"], ["Application", "TermEnrollment", "JobPosting", "Offer"])
F("FN-ADM-20", "Get skill-gap analytics", "Thống kê thiếu hụt kỹ năng", "GET", "/admin/statistics/skill-gap", A, "AdminController", "IReportService",
  ["UC-34"], ["AD-05"], ["BR-08"], ["JobPosting_Skill", "CV_Skill", "Skill", "JobPosting"], ai="POST /internal/skill-gap", integ=_AI,
  cfg=["SKILL_GAP_MIN_SAMPLE_SIZE"])
F("FN-ADM-21", "List knowledge documents", "Danh sách tài liệu tri thức RAG", "GET", "/admin/knowledge-documents", A, "AdminController", "IKnowledgeService",
  ["UC-42"], ["SV-AI3"], ["BR-09"], ["KnowledgeDocument"])
F("FN-ADM-22", "Upload knowledge document", "Tải lên và lập chỉ mục tài liệu tri thức", "POST", "/admin/knowledge-documents", A, "AdminController", "IKnowledgeService",
  ["UC-42"], ["SV-AI3"], ["BR-09"], ["KnowledgeDocument"], ai="POST /internal/knowledge/ingest", integ=["IFileStorage", "IAiClient"])
F("FN-ADM-23", "Deactivate knowledge document", "Vô hiệu hóa tài liệu tri thức", "DELETE", "/admin/knowledge-documents/{documentId}", A, "AdminController", "IKnowledgeService",
  ["UC-42"], ["SV-AI3"], [], ["KnowledgeDocument"], ai="POST /internal/knowledge/remove", integ=_AI)
F("FN-ADM-24", "List escalated chatbot questions", "Danh sách câu hỏi chatbot chuyển lên QHDN", "GET", "/admin/chat-escalations", A, "AdminController", "IKnowledgeService",
  ["UC-42"], ["SV-AI3"], [], ["ChatMessage", "ChatSession"])
F("FN-ADM-25", "Answer escalated question", "Trả lời câu hỏi được chuyển lên", "POST", "/admin/chat-escalations/{messageId}/answer", A, "AdminController", "IKnowledgeService",
  ["UC-42"], ["SV-AI3"], [], ["ChatMessage", "ChatSession", "Notification"], note="Có thể kèm cờ lưu thành tri thức mới (KnowledgeDocument).")
F("FN-ADM-26", "Export OJT results to FAP", "Xuất kết quả OJT sang FAP", "POST", "/admin/terms/{termId}/fap-exports", A, "AdminController", "IReportService",
  ["UC-43"], ["AD-04"], ["BR-01"], ["TermEnrollment", "Application", "StudentProfile", "JobPosting", "Organization"], integ=["IFapGateway"])

# ---------------------------------------------------------------- SYS (HostedService; method JOB, route = ten job)
F("FN-SYS-01", "Auto-close expired postings", "Tự đóng tin hết hạn hoặc đủ chỉ tiêu", "JOB", "ExpirePostingsJob", ["SYSTEM"], "BackgroundJobs", "IPostingService",
  ["UC-35"], ["DN-03", "SYS-04"], ["BR-03"], ["JobPosting", "Offer"], cfg=["JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES"])
F("FN-SYS-02", "Revoke expired offers and restore quota", "Thu hồi Offer quá hạn và hoàn chỉ tiêu", "JOB", "ExpireOffersJob", ["SYSTEM"], "BackgroundJobs", "IOfferService",
  ["UC-36"], ["DN-10", "SYS-05"], ["BR-04"], ["Offer", "Application", "ApplicationStatusHistory", "Notification"], cfg=["JOB_EXPIRE_OFFERS_INTERVAL_MINUTES"])
F("FN-SYS-03", "Send interview and offer reminders", "Nhắc lịch phỏng vấn và hạn Offer (24h, 1h)", "JOB", "ReminderJob", ["SYSTEM"], "BackgroundJobs", "INotificationService",
  ["UC-37"], ["SYS-01", "SYS-02", "SYS-03"], [], ["Interview", "Offer", "Notification"], cfg=["REMINDER_FIRST_HOURS", "REMINDER_SECOND_HOURS"],
  note="Chống gửi trùng bằng Deduplication_Key.")
F("FN-SYS-04", "Remind organizations after no response", "Nhắc đơn vị chưa phản hồi sau phỏng vấn quá 7 ngày", "JOB", "NoResponseEscalationJob", ["SYSTEM"], "BackgroundJobs", "INotificationService",
  ["UC-37"], ["SYS-03"], [], ["Interview", "Application", "Notification"], cfg=["NO_RESPONSE_ESCALATION_DAYS"],
  note="Ngoài danh mục UC của plan/9; chờ C-11 (plan/8 mục 8.2).")
F("FN-SYS-05", "Dispatch pending notifications", "Gửi thông báo đến hạn (SignalR, email) và thử lại", "JOB", "NotificationDispatchJob", ["SYSTEM"], "BackgroundJobs", "INotificationService",
  ["UC-37", "UC-10"], ["SYS-03", "SV-11"], [], ["Notification"], integ=["IEmailSender"], cfg=["NOTIFICATION_MAX_RETRY_COUNT"])


# ---------------------------------------------------------------- BR chi tiet cua 01 (BR-XXX-NNN) ma moi FN thuc thi
BRS_DETAILED = {
    "FN-AUTH-01": ["BR-AUTH-001", "BR-AUTH-002", "BR-AUTH-009", "BR-AUTH-007"],
    "FN-AUTH-02": ["BR-AUTH-009", "BR-AUTH-012", "BR-AUTH-013", "BR-AUTH-002"],
    "FN-AUTH-03": ["BR-AUTH-002"],
    "FN-AUTH-04": ["BR-AUTH-002"],
    "FN-AUTH-05": ["BR-AUTH-011", "BR-AUTH-012"],
    "FN-AUTH-06": ["BR-AUTH-002"],
    "FN-PROF-01": ["BR-AUTH-003", "BR-ADM-ELG-001", "BR-STU-ELG-001"],
    "FN-PROF-02": ["BR-AUTH-003"],
    "FN-PROF-03": ["BR-STU-CV-001", "BR-STU-CV-002", "BR-AUTH-003", "BR-AI-PII-001"],
    "FN-PROF-04": ["BR-AUTH-003"],
    "FN-PROF-05": ["BR-STU-CV-003", "BR-AUTH-003"],
    "FN-PROF-06": ["BR-AUTH-005", "BR-AUTH-003", "BR-AUTH-004"],
    "FN-ORG-01": ["BR-ADM-ORG-001", "BR-AUTH-009"],
    "FN-ORG-02": ["BR-ADM-ORG-001", "BR-AUTH-004"],
    "FN-ORG-03": ["BR-AUTH-004"],
    "FN-ORG-04": ["BR-AUTH-004", "BR-REC-INT-002"],
    "FN-ORG-05": ["BR-AUTH-004", "BR-REC-POS-001"],
    "FN-ORG-06": ["BR-AUTH-004"],
    "FN-POST-01": ["BR-STU-SRC-001", "BR-STU-SRC-002"],
    "FN-POST-02": ["BR-STU-SRC-001", "BR-STU-SRC-002"],
    "FN-POST-03": ["BR-REC-POS-001", "BR-REC-POS-003", "BR-ADM-CAT-001"],
    "FN-POST-04": ["BR-REC-POS-002", "BR-REC-POS-003", "BR-ADM-POS-001", "BR-AUTH-004"],
    "FN-POST-05": ["BR-REC-POS-001", "BR-REC-POS-002", "BR-ADM-POS-001", "BR-ADM-ORG-001", "BR-ADM-TRM-002"],
    "FN-POST-06": ["BR-REC-POS-004", "BR-AUTH-004"],
    "FN-POST-07": ["BR-AUTH-004"],
    "FN-APP-01": ["BR-STU-ELG-001", "BR-STU-APP-001", "BR-STU-APP-002", "BR-STU-APP-003", "BR-STU-APP-004", "BR-STU-OFR-002", "BR-ADM-TRM-002", "BR-POL-TRK-001", "BR-ADM-CFG-002"],
    "FN-APP-02": ["BR-AUTH-003"],
    "FN-APP-03": ["BR-STU-APP-004", "BR-AUTH-003", "BR-AUTH-004"],
    "FN-APP-04": ["BR-STU-APP-005", "BR-STU-APP-004"],
    "FN-APP-05": ["BR-AUTH-004", "BR-AI-HUM-001"],
    "FN-APP-06": ["BR-AUTH-003", "BR-AUTH-004", "BR-REC-SCR-001", "BR-STU-APP-004", "BR-AI-HUM-001"],
    "FN-APP-07": ["BR-REC-SCR-001", "BR-STU-APP-004", "BR-STU-OFR-003", "BR-AI-HUM-001"],
    "FN-INT-01": ["BR-REC-INT-001", "BR-REC-INT-002", "BR-REC-INT-003"],
    "FN-INT-02": ["BR-REC-INT-002"],
    "FN-INT-03": ["BR-STU-INT-002", "BR-REC-INT-002", "BR-STU-APP-004"],
    "FN-INT-04": ["BR-STU-INT-001", "BR-REC-INT-003"],
    "FN-INT-05": ["BR-REC-INT-003", "BR-STU-APP-004"],
    "FN-INT-06": ["BR-REC-INT-004", "BR-STU-APP-004", "BR-AI-HUM-001"],
    "FN-INT-07": ["BR-AUTH-003", "BR-AUTH-004"],
    "FN-OFR-01": ["BR-REC-OFR-001", "BR-REC-OFR-002", "BR-REC-OFR-003", "BR-REC-OFR-004", "BR-STU-APP-004"],
    "FN-OFR-02": ["BR-REC-OFR-004", "BR-STU-APP-004"],
    "FN-OFR-03": ["BR-STU-OFR-001", "BR-AUTH-003"],
    "FN-OFR-04": ["BR-STU-OFR-001", "BR-AUTH-003", "BR-AUTH-004"],
    "FN-OFR-05": ["BR-STU-OFR-001", "BR-STU-OFR-002", "BR-REC-OFR-004", "BR-STU-APP-004"],
    "FN-OFR-06": ["BR-STU-OFR-001", "BR-REC-OFR-004", "BR-STU-OFR-003", "BR-STU-APP-004"],
    "FN-OFR-07": ["BR-AUTH-004", "BR-STU-SRC-002"],
    "FN-AI-01": ["BR-AI-PII-001", "BR-AI-EVD-001", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-006", "BR-AUTH-008"],
    "FN-AI-02": ["BR-AI-PII-001", "BR-AI-EVD-001", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-004", "BR-AUTH-006"],
    "FN-AI-03": ["BR-AI-NLR-001", "BR-REC-INT-002", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-006"],
    "FN-AI-04": ["BR-AUTH-003"],
    "FN-AI-05": ["BR-AI-RAG-001", "BR-AI-RAG-002", "BR-AI-FLB-001", "BR-AUTH-003", "BR-AUTH-006", "BR-AUTH-008", "BR-POL-ELG-001", "BR-POL-DUR-001", "BR-POL-COM-001", "BR-POL-EVL-001"],
    "FN-AI-06": ["BR-AUTH-003"],
    "FN-AI-07": ["BR-AUTH-003"],
    "FN-AI-08": ["BR-AI-INT-001", "BR-AI-PII-001", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-004"],
    "FN-AI-09": ["BR-AI-INT-001", "BR-AI-HUM-001", "BR-AI-FLB-001", "BR-AUTH-004"],
    "FN-AI-10": ["BR-AI-INT-001", "BR-AI-HUM-001", "BR-AI-FLB-001"],
    "FN-AI-11": ["BR-AI-GIT-001", "BR-AI-HUM-001", "BR-AI-EVD-001"],
    "FN-NOTI-01": ["BR-AUTH-003", "BR-AUTH-004"],
    "FN-NOTI-02": ["BR-AUTH-003", "BR-AUTH-004"],
    "FN-NOTI-03": ["BR-AUTH-002"],
    "FN-ADM-01": ["BR-ADM-ORG-001"],
    "FN-ADM-02": ["BR-ADM-ORG-001", "BR-ADM-ORG-002"],
    "FN-ADM-03": ["BR-ADM-POS-001"],
    "FN-ADM-04": ["BR-ADM-POS-001"],
    "FN-ADM-05": ["BR-ADM-USR-002"],
    "FN-ADM-06": ["BR-ADM-USR-001", "BR-ADM-USR-002", "BR-AUTH-002"],
    "FN-ADM-07": ["BR-AUTH-014", "BR-AUTH-011", "BR-AUTH-012", "BR-AUTH-013"],
    "FN-ADM-08": ["BR-ADM-CAT-001"],
    "FN-ADM-09": ["BR-ADM-CAT-001"],
    "FN-ADM-10": ["BR-ADM-CAT-001"],
    "FN-ADM-11": ["BR-ADM-TRM-001", "BR-ADM-TRM-002"],
    "FN-ADM-12": ["BR-ADM-TRM-001", "BR-ADM-TRM-002", "BR-ADM-CFG-001"],
    "FN-ADM-13": ["BR-ADM-TRM-001", "BR-ADM-TRM-002"],
    "FN-ADM-14": ["BR-ADM-CFG-001", "BR-ADM-CFG-002", "BR-POL-DUR-001", "BR-POL-ELG-001", "BR-POL-COM-001"],
    "FN-ADM-15": ["BR-ADM-CFG-001"],
    "FN-ADM-16": ["BR-ADM-CFG-001", "BR-ADM-CFG-002"],
    "FN-ADM-17": ["BR-AUTH-009", "BR-AUTH-010", "BR-AUTH-011", "BR-ADM-ELG-001", "BR-SYS-FAP-001", "BR-STU-ELG-001", "BR-POL-ELG-001"],
    "FN-ADM-18": ["BR-ADM-ELG-001", "BR-STU-OFR-003"],
    "FN-ADM-19": ["BR-ADM-REP-001"],
    "FN-ADM-20": ["BR-ADM-REP-002", "BR-AI-HUM-001", "BR-AI-FLB-001"],
    "FN-ADM-21": ["BR-AI-RAG-001", "BR-POL-TRK-001"],
    "FN-ADM-22": ["BR-AI-RAG-001", "BR-AUTH-006"],
    "FN-ADM-23": ["BR-AI-RAG-001"],
    "FN-ADM-24": ["BR-AI-RAG-002"],
    "FN-ADM-25": ["BR-AI-RAG-002"],
    "FN-ADM-26": ["BR-SYS-FAP-001", "BR-ADM-REP-001"],
    "FN-SYS-01": ["BR-SYS-JOB-001", "BR-REC-POS-004"],
    "FN-SYS-02": ["BR-SYS-JOB-002", "BR-REC-OFR-004", "BR-STU-APP-004"],
    "FN-SYS-03": ["BR-SYS-NOT-001", "BR-SYS-NOT-002", "BR-SYS-NOT-003"],
    "FN-SYS-04": ["BR-SYS-ESC-001", "BR-SYS-NOT-003"],
    "FN-SYS-05": ["BR-SYS-NOT-003", "BR-SYS-NOT-004"],
}
for _f in FUNCTIONS:
    _f["brs_detailed"] = BRS_DETAILED[_f["id"]]
