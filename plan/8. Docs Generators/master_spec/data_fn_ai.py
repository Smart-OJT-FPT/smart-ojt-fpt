# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module AI (FN-AI-01..11). Schema: master_spec/FN_SCHEMA.md.
Dinh danh (route, method, roles, tables, brs...) lay tu master_spec.catalog; file nay chi them mo ta, buoc xu ly, loi, db, ai_call.
Quy uoc chung cho moi ham goi AI-service:
  - Backend goi `ai_call` kem header X-Internal-Key (BR-AUTH-006); Frontend khong goi truc tiep AI-Service.
  - Gioi han luot goi: Redis `ratelimit:ai:{accountId}:{yyyyMMdd}` so voi RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).
  - Timeout AI_CALL_TIMEOUT_SECONDS (BR-AI-FLB-001); qua han hoac AI-Service loi -> ERR_AI_SERVICE_FALLBACK_ACTIVE (503), luong cot loi khong bi anh huong.
  - AI-Service che PII (pii_masking.py) truoc khi gui LLM (BR-AI-PII-001); AI chi goi y (BR-AI-HUM-001).
"""

TAM = "Nguyễn Văn Minh Tâm"
THU = "Nguyễn Lê Kỳ Thư"
ANH = "Nguyễn Ngọc Anh"
DUONG = "Quách Thế Dương"

# --- khoi dung chung -------------------------------------------------------------------------------------------
_QUOTA_STEP_VI = "Kiểm tra giới hạn lượt gọi AI: INCR khóa Redis `ratelimit:ai:{accountId}:{yyyyMMdd}`, nếu vượt RATE_LIMIT_AI_PER_DAY thì trả ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED (BR-AUTH-008)."
_QUOTA_STEP_EN = "Check the AI usage limit: INCR the Redis key `ratelimit:ai:{accountId}:{yyyyMMdd}`; if it exceeds RATE_LIMIT_AI_PER_DAY return ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED (BR-AUTH-008)."
_FALLBACK_VI = ("Hết AI_CALL_TIMEOUT_SECONDS hoặc AI-Service lỗi: không ghi AiAnalysis, trả ERR_AI_SERVICE_FALLBACK_ACTIVE (503) kèm "
                "details[].fallback; giao diện chuyển sang thao tác thủ công, mọi luồng giao dịch cốt lõi (nộp đơn, đặt lịch, Offer) không bị gián đoạn (BR-AI-FLB-001).")

_ERR_RATE = {"code": "ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED", "when_vi": "Người dùng đã dùng hết RATE_LIMIT_AI_PER_DAY lượt gọi AI trong ngày.",
             "when_en": "The user has used all RATE_LIMIT_AI_PER_DAY AI calls for the day."}
_ERR_FB = {"code": "ERR_AI_SERVICE_FALLBACK_ACTIVE", "when_vi": "AI-Service quá tải, lỗi hoặc vượt AI_CALL_TIMEOUT_SECONDS; hệ thống dùng chế độ dự phòng.",
           "when_en": "The AI service is overloaded, failed or exceeded AI_CALL_TIMEOUT_SECONDS; fallback mode is active."}
_ERR_AIUNAV = {"code": "ERR_AI_UNAVAILABLE", "when_vi": "Tính năng AI bị tắt hoặc bộ ngắt mạch (circuit breaker) đang mở do AI-Service lỗi liên tục.",
               "when_en": "The AI feature is disabled or the circuit breaker is open because the AI service keeps failing."}
_ERR_VAL = {"code": "ERR_VALIDATION", "when_vi": "Thiếu hoặc sai định dạng tham số bắt buộc.", "when_en": "A required parameter is missing or malformed."}
_ERR_NF = {"code": "ERR_NOT_FOUND", "when_vi": "Không tìm thấy đối tượng theo mã đã gửi hoặc đã bị xóa mềm.", "when_en": "The referenced object was not found or is soft-deleted."}
_ERR_TENANT = {"code": "ERR_AUTH_CROSS_TENANT_ACCESS", "when_vi": "Đối tượng không thuộc sinh viên hoặc đơn vị của người gọi.",
               "when_en": "The object does not belong to the caller's student account or organization."}

_PII_VI = "AI-Service che PII (họ tên, SĐT, email cá nhân, địa chỉ, ảnh, SĐT người thân) trong `pii_masking.py` trước khi gọi LLM (BR-AI-PII-001)."
_PII_EN = "The AI service masks PII (name, phone, personal email, address, photo, relatives' phone) in `pii_masking.py` before calling the LLM (BR-AI-PII-001)."


def _ai(endpoint, timeout, fallback_vi):
    return {"endpoint": endpoint, "timeout_s": timeout, "fallback_vi": fallback_vi}


FN_DETAILS = {}

# ======================================================================================== FN-AI-01
FN_DETAILS["FN-AI-01"] = {
    "created_by": TAM,
    "description_vi": "Sinh viên chọn một CV của mình và một tin tuyển dụng đã công bố; hệ thống soát CV so với JD, trả điểm khớp 0-100, dẫn chứng trích từ CV (trang, vị trí ký tự), kỹ năng còn thiếu và gợi ý viết lại theo mẫu STAR. Kết quả chỉ mang tính tham khảo, không ảnh hưởng đơn ứng tuyển (BR-08).",
    "description_en": "A student selects one of their CVs and a published posting; the system reviews the CV against the JD and returns a 0-100 match score, evidence quoted from the CV (page, character offsets), missing skills and STAR-style rewrite tips. The result is advisory only and never affects the application (BR-08).",
    "preconditions": [
        "PRE-1. Người gọi đã đăng nhập với vai trò STUDENT và đã đổi mật khẩu nếu là tài khoản FEID.",
        "PRE-2. Sinh viên có TermEnrollment của kỳ hiện tại ở trạng thái ELIGIBLE hoặc ACTIVE (BR-STU-ELG-001).",
        "PRE-3. CV thuộc chính sinh viên, chưa bị xóa mềm (CV.Deleted_At IS NULL).",
        "PRE-4. Tin tuyển dụng có Posting_Status = PUBLISHED.",
    ],
    "postconditions": [
        "POST-1. Một bản ghi AiAnalysis (Analysis_Type = CV_COACH, CV_ID = cvId, Job_Posting_ID = NULL, Review_Status = DRAFT) cùng các dòng AiAnalysisItem được lưu; kết quả được cache trong Redis.",
        "POST-2. Không có thay đổi nào trên Application, CV hay JobPosting (BR-AI-HUM-001).",
    ],
    "request": {
        "content_type": "application/json",
        "params": [],
        "body": [
            {"name": "cvId", "type": "integer", "required": True, "rule": "> 0; CV của chính sinh viên, chưa xóa mềm", "desc": "Mã CV cần soát."},
            {"name": "postingId", "type": "integer", "required": True, "rule": "> 0; Posting_Status = PUBLISHED", "desc": "Mã tin tuyển dụng đối chiếu."},
            {"name": "refresh", "type": "boolean", "required": False, "rule": "mặc định false", "desc": "true: bỏ qua cache và chạy lại phân tích (vẫn tính vào RATE_LIMIT_AI_PER_DAY)."},
        ],
        "example": {"cvId": 118, "postingId": 45, "refresh": False},
    },
    "steps_vi": [
        "1. Xác thực JWT, lấy accountId và Student_Profile_ID; kiểm tra TermEnrollment kỳ hiện tại ELIGIBLE/ACTIVE, nếu không trả ERR_STU_NOT_ELIGIBLE_OJT (BR-STU-ELG-001, BR-ADM-ELG-001).",
        "2. Đọc CV (CV_ID, Student_Profile_ID, Storage_Path, Deleted_At); khác chủ sở hữu trả ERR_AUTH_CROSS_TENANT_ACCESS, đã xóa trả ERR_NOT_FOUND (BR-AUTH-003).",
        "3. Đọc JobPosting (Posting_Title, Job_Description_Text, Requirement_Text, Posting_Status) và JobPosting_Skill (Skill_ID, Is_Required) JOIN Skill (Skill_Name); không phải PUBLISHED trả ERR_NOT_FOUND.",
        "4. Tra cache Redis khóa `ai:cvcoach:{cvId}:{postingId}:{promptVersion}`. Có và refresh = false: trả kết quả cache (fromCache = true), không tính lượt AI.",
        _QUOTA_STEP_VI,
        "6. Tạo signed URL của CV (tuổi thọ SIGNED_URL_TTL_SECONDS, BR-AUTH-005) và gọi `POST /internal/cv-coach` (header X-Internal-Key, BR-AUTH-006) với {cvSignedUrl, posting{title, description, requirements, skills[]}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. AI-Service (modules/cv_coach): pdf_parser đọc CV giữ tọa độ, " + _PII_VI + " Mô hình trả điểm, dẫn chứng nguyên văn kèm trang và offset, kỹ năng thiếu, gợi ý STAR; không suy diễn kỹ năng không có trong CV (BR-AI-EVD-001).",
        "8. Backend kiểm tra mỗi dẫn chứng có Source_Page_Number >= 1 và Source_End_Offset > Source_Start_Offset; loại bỏ dòng không hợp lệ.",
        "9. Trong một transaction: INSERT AiAnalysis (Analysis_Type = CV_COACH, CV_ID, Job_Posting_ID = NULL do ràng buộc CK_AiAnalysis_OneTarget, Score_Value, Summary_Text có dòng đầu `POSTING:{postingId}` rồi tóm tắt, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem theo thứ tự Item_Order (EVIDENCE_HIGHLIGHT kèm Source_Page_Number/Source_Start_Offset/Source_End_Offset; MISSING_SKILL; REWRITE_TIP).",
        "10. SET cache Redis `ai:cvcoach:{cvId}:{postingId}:{promptVersion}` (TTL theo cấu hình hạ tầng appsettings). Khóa bị xóa khi sinh viên tải CV mới (CV_ID mới nên khóa mới) hoặc khi FN-POST-04 sửa nội dung trọng yếu của tin.",
        "11. Trả 200 kèm kết quả. Nếu AI lỗi: " + _FALLBACK_VI + " Dữ liệu dự phòng là danh sách kỹ năng bắt buộc của tin chưa có trong CV_Skill, tính bằng truy vấn SQL.",
    ],
    "steps_en": [
        "1. Authenticate the JWT, resolve accountId and Student_Profile_ID; require a TermEnrollment for the current term in ELIGIBLE/ACTIVE, otherwise ERR_STU_NOT_ELIGIBLE_OJT (BR-STU-ELG-001, BR-ADM-ELG-001).",
        "2. Load the CV (CV_ID, Student_Profile_ID, Storage_Path, Deleted_At); another owner returns ERR_AUTH_CROSS_TENANT_ACCESS, soft-deleted returns ERR_NOT_FOUND (BR-AUTH-003).",
        "3. Load JobPosting (Posting_Title, Job_Description_Text, Requirement_Text, Posting_Status) and JobPosting_Skill (Skill_ID, Is_Required) JOIN Skill (Skill_Name); a non-PUBLISHED posting returns ERR_NOT_FOUND.",
        "4. Look up the Redis key `ai:cvcoach:{cvId}:{postingId}:{promptVersion}`. On a hit with refresh = false return the cached result (fromCache = true) without consuming an AI call.",
        _QUOTA_STEP_EN,
        "6. Create a signed CV URL (lifetime SIGNED_URL_TTL_SECONDS, BR-AUTH-005) and call `POST /internal/cv-coach` (header X-Internal-Key, BR-AUTH-006) with {cvSignedUrl, posting{title, description, requirements, skills[]}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. The AI service (modules/cv_coach): pdf_parser reads the CV keeping coordinates; " + _PII_EN + " The model returns a score, verbatim evidence with page and offsets, missing skills and STAR tips; it must not infer skills absent from the CV (BR-AI-EVD-001).",
        "8. The backend verifies each evidence has Source_Page_Number >= 1 and Source_End_Offset > Source_Start_Offset and drops invalid lines.",
        "9. In one transaction: INSERT AiAnalysis (Analysis_Type = CV_COACH, CV_ID, Job_Posting_ID = NULL because of CK_AiAnalysis_OneTarget, Score_Value, Summary_Text starting with `POSTING:{postingId}` then the summary, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem rows in Item_Order (EVIDENCE_HIGHLIGHT with Source_Page_Number/Source_Start_Offset/Source_End_Offset; MISSING_SKILL; REWRITE_TIP).",
        "10. SET the Redis cache `ai:cvcoach:{cvId}:{postingId}:{promptVersion}` (TTL from infrastructure appsettings). The key is dropped when FN-POST-04 changes the posting's material content; a newly uploaded CV has a new CV_ID so a new key.",
        "11. Return 200 with the result. On AI failure: the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE without writing AiAnalysis and the UI falls back to manual review; core flows are unaffected (BR-AI-FLB-001). Fallback data is the list of required posting skills missing from CV_Skill, computed by SQL.",
    ],
    "success": {
        "status": 200, "message_vi": "Soát CV thành công.", "message_en": "CV review completed.",
        "data_example": {"analysisId": 9021, "cvId": 118, "postingId": 45, "score": 72.5, "summary": "CV khớp phần lớn yêu cầu về Java; thiếu bằng chứng về Docker.",
                         "evidences": [{"itemOrder": 1, "quote": "Xây dựng REST API bằng Spring Boot", "page": 1, "startOffset": 312, "endOffset": 349}],
                         "missingSkills": [{"skillName": "Docker"}], "rewriteTips": [{"itemOrder": 1, "text": "Bổ sung kết quả định lượng cho dự án đồ án."}],
                         "modelVersion": "gemini-2.0-flash", "promptVersion": "cv-coach-v1", "reviewStatus": "DRAFT", "fromCache": False},
        "data_fields": [
            {"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."},
            {"name": "score", "type": "number", "desc": "Điểm khớp 0-100 (AiAnalysis.Score_Value)."},
            {"name": "summary", "type": "string", "desc": "Tóm tắt (Summary_Text, đã bỏ dòng POSTING)."},
            {"name": "evidences[]", "type": "array", "desc": "Dòng EVIDENCE_HIGHLIGHT: quote, page, startOffset, endOffset."},
            {"name": "missingSkills[]", "type": "array", "desc": "Dòng MISSING_SKILL."},
            {"name": "rewriteTips[]", "type": "array", "desc": "Dòng REWRITE_TIP (gợi ý STAR)."},
            {"name": "modelVersion / promptVersion", "type": "string", "desc": "Phiên bản mô hình và prompt đã lưu để truy vết."},
            {"name": "reviewStatus", "type": "string", "desc": "Luôn DRAFT; chỉ mang tính tham khảo."},
            {"name": "fromCache", "type": "boolean", "desc": "true nếu lấy từ Redis."},
        ],
    },
    "errors": [
        _ERR_VAL, _ERR_NF, _ERR_TENANT,
        {"code": "ERR_STU_NOT_ELIGIBLE_OJT", "when_vi": "Sinh viên chưa có TermEnrollment ELIGIBLE/ACTIVE trong kỳ hiện tại.", "when_en": "The student has no ELIGIBLE/ACTIVE TermEnrollment in the current term."},
        _ERR_RATE, _ERR_FB, _ERR_AIUNAV,
    ],
    "db": [
        "SELECT TermEnrollment (Enrollment_Status, Ojt_Term_ID) JOIN OjtTerm (Is_Current)",
        "SELECT CV (CV_ID, Student_Profile_ID, Storage_Path, Deleted_At)",
        "SELECT JobPosting (Job_Posting_ID, Posting_Title, Job_Description_Text, Requirement_Text, Posting_Status)",
        "SELECT JobPosting_Skill (Skill_ID, Is_Required) JOIN Skill (Skill_Name)",
        "SELECT CV_Skill (CV_ID, Skill_ID) -- dữ liệu dự phòng",
        "INSERT AiAnalysis (Analysis_Type, CV_ID, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)",
        "REDIS GET/SET ai:cvcoach:{cvId}:{postingId}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/cv-coach", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE; hiển thị kỹ năng bắt buộc còn thiếu tính bằng SQL (JobPosting_Skill trừ CV_Skill) và cho phép nộp đơn bình thường."),
}

# ======================================================================================== FN-AI-02
FN_DETAILS["FN-AI-02"] = {
    "created_by": TAM,
    "description_vi": "Nhà tuyển dụng yêu cầu AI chấm độ khớp giữa CV và tin của một đơn ứng tuyển. Điểm luôn đi kèm dẫn chứng nguyên văn từ CV (trang, vị trí ký tự) để giao diện highlight trên PDF; AI không tự loại ứng viên.",
    "description_en": "A recruiter asks the AI to score the fit between the CV and the posting of an application. The score always carries verbatim CV evidence (page, character offsets) so the UI can highlight the PDF; the AI never rejects a candidate by itself.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò RECRUITER, là thành viên đang hoạt động (OrganizationMember.Is_Active = 1) của đơn vị đã APPROVED sở hữu tin.",
        "PRE-2. Đơn ứng tuyển tồn tại và thuộc tin của đơn vị người gọi.",
    ],
    "postconditions": [
        "POST-1. Một bản ghi AiAnalysis (Analysis_Type = EVIDENCE_MATCH, Application_ID = applicationId, Review_Status = DRAFT) và các AiAnalysisItem được lưu, đồng thời cache Redis.",
        "POST-2. Application_Status không đổi (BR-AI-HUM-001, BR-REC-SCR-001).",
    ],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [
            {"name": "applicationId", "type": "integer", "required": True, "rule": "> 0; đơn thuộc tin của đơn vị người gọi", "desc": "Mã đơn ứng tuyển cần matching."},
            {"name": "refresh", "type": "boolean", "required": False, "rule": "mặc định false", "desc": "true: bỏ qua cache và chạy lại."},
        ],
        "example": {"applicationId": 3307, "refresh": False},
    },
    "steps_vi": [
        "1. Xác thực JWT; JOIN Application, JobPosting, OrganizationMember theo Account_ID để xác định đơn vị của người gọi; không khớp Organization_ID trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004).",
        "2. Đọc Application (CV_ID, Job_Posting_ID, Application_Status), CV (Storage_Path, Deleted_At) và JobPosting (mô tả, yêu cầu) cùng JobPosting_Skill; thiếu bản ghi trả ERR_NOT_FOUND.",
        "3. Tra cache Redis `ai:match:{applicationId}:{promptVersion}`; có và refresh = false thì trả ngay.",
        _QUOTA_STEP_VI,
        "5. Tạo signed URL CV (SIGNED_URL_TTL_SECONDS) và gọi `POST /internal/matching` (X-Internal-Key, BR-AUTH-006), timeout AI_CALL_TIMEOUT_SECONDS.",
        "6. AI-Service (modules/evidence_matching): " + _PII_VI + " Mỗi nhận định phải có trích dẫn nguyên văn với trang và offset; kỹ năng không tìm thấy bằng chứng được liệt kê là thiếu (BR-AI-EVD-001).",
        "7. Transaction: INSERT AiAnalysis (Analysis_Type = EVIDENCE_MATCH, Application_ID, Job_Posting_ID = NULL, CV_ID = NULL theo CK_AiAnalysis_OneTarget, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem (EVIDENCE_HIGHLIGHT kèm nguồn, MISSING_SKILL).",
        "8. SET cache Redis `ai:match:{applicationId}:{promptVersion}`; không UPDATE Application (AI chỉ gợi ý, BR-AI-HUM-001).",
        "9. Trả 200 kèm điểm, dẫn chứng và kỹ năng thiếu. AI lỗi: " + _FALLBACK_VI,
    ],
    "steps_en": [
        "1. Authenticate the JWT; JOIN Application, JobPosting, OrganizationMember by Account_ID to resolve the caller's organization; a mismatching Organization_ID returns ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004).",
        "2. Load Application (CV_ID, Job_Posting_ID, Application_Status), CV (Storage_Path, Deleted_At), JobPosting (description, requirements) and JobPosting_Skill; a missing row returns ERR_NOT_FOUND.",
        "3. Look up Redis `ai:match:{applicationId}:{promptVersion}`; on a hit with refresh = false return immediately.",
        _QUOTA_STEP_EN,
        "5. Create a signed CV URL (SIGNED_URL_TTL_SECONDS) and call `POST /internal/matching` (X-Internal-Key, BR-AUTH-006), timeout AI_CALL_TIMEOUT_SECONDS.",
        "6. The AI service (modules/evidence_matching): " + _PII_EN + " Every claim must have a verbatim quote with page and offsets; skills without evidence are listed as missing (BR-AI-EVD-001).",
        "7. Transaction: INSERT AiAnalysis (Analysis_Type = EVIDENCE_MATCH, Application_ID, Job_Posting_ID = NULL, CV_ID = NULL per CK_AiAnalysis_OneTarget, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem (EVIDENCE_HIGHLIGHT with source, MISSING_SKILL).",
        "8. SET Redis cache `ai:match:{applicationId}:{promptVersion}`; Application is never updated (AI only suggests, BR-AI-HUM-001).",
        "9. Return 200 with score, evidence and missing skills. On AI failure the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE and the recruiter reviews the CV manually; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 200, "message_vi": "Matching thành công.", "message_en": "Matching completed.",
        "data_example": {"analysisId": 9044, "applicationId": 3307, "score": 81.0, "summary": "Ứng viên có kinh nghiệm Spring Boot phù hợp vị trí Backend Intern.",
                         "evidences": [{"itemOrder": 1, "quote": "Triển khai dịch vụ Spring Boot trên Docker", "page": 2, "startOffset": 120, "endOffset": 163}],
                         "missingSkills": [{"skillName": "Kafka"}], "modelVersion": "gemini-2.0-flash", "promptVersion": "matching-v1", "reviewStatus": "DRAFT", "fromCache": False},
        "data_fields": [
            {"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."},
            {"name": "score", "type": "number", "desc": "Điểm 0-100, chỉ để tham khảo."},
            {"name": "evidences[]", "type": "array", "desc": "quote, page, startOffset, endOffset để highlight PDF."},
            {"name": "missingSkills[]", "type": "array", "desc": "Kỹ năng yêu cầu chưa có dẫn chứng."},
            {"name": "fromCache", "type": "boolean", "desc": "true nếu lấy từ Redis."},
        ],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT, _ERR_RATE, _ERR_FB, _ERR_AIUNAV],
    "db": [
        "SELECT Application (Application_ID, CV_ID, Job_Posting_ID, Application_Status)",
        "SELECT JobPosting (Organization_ID, Posting_Title, Job_Description_Text, Requirement_Text) JOIN OrganizationMember (Account_ID, Organization_ID, Is_Active)",
        "SELECT CV (CV_ID, Storage_Path, Deleted_At)",
        "INSERT AiAnalysis (Analysis_Type, Application_ID, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)",
        "REDIS GET/SET ai:match:{applicationId}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/matching", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE; nhà tuyển dụng xem CV thủ công, lọc đơn bằng FN-APP-06/FN-APP-07 như bình thường."),
}

# ======================================================================================== FN-AI-03
FN_DETAILS["FN-AI-03"] = {
    "created_by": ANH,
    "description_vi": "Sinh viên mô tả bằng tiếng Việt tự nhiên khi nào bận hoặc rảnh (ví dụ \"thứ Tư chiều bận, sáng thứ Năm rảnh\"); hệ thống gợi ý tối đa NL_RESCHEDULE_TOP_K ca phỏng vấn thay thế đã được Backend kiểm tra không trùng lịch hai chiều. Sinh viên chọn ca và gửi yêu cầu đổi ca qua FN-INT-04.",
    "description_en": "The student describes in natural language when they are busy or free; the system suggests at most NL_RESCHEDULE_TOP_K alternative interview slots already verified by the backend as free of two-way conflicts. The student picks one and submits the request through FN-INT-04.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò STUDENT và là chủ của đơn gắn với ca phỏng vấn.",
        "PRE-2. Interview_Status ở PROPOSED hoặc CONFIRMED (còn có thể đổi).",
        "PRE-3. Còn trước giờ phỏng vấn ít nhất RESCHEDULE_MIN_HOURS_BEFORE giờ và số lần đổi ca của đơn chưa chạm MAX_RESCHEDULE_PER_APPLICATION.",
    ],
    "postconditions": [
        "POST-1. Một AiAnalysis (Analysis_Type = RESCHEDULE_SUGGEST, Application_ID của ca, Review_Status = DRAFT) cùng các AiAnalysisItem loại SUGGESTED_SLOT được lưu.",
        "POST-2. Interview không thay đổi; việc đổi ca chỉ xảy ra khi sinh viên xác nhận (BR-AI-HUM-001).",
    ],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [
            {"name": "interviewId", "type": "integer", "required": True, "rule": "> 0; ca thuộc đơn của sinh viên", "desc": "Mã ca phỏng vấn muốn đổi."},
            {"name": "availabilityText", "type": "string", "required": True, "rule": "1-500 ký tự", "desc": "Mô tả tự do khung giờ bận/rảnh của sinh viên."},
        ],
        "example": {"interviewId": 712, "availabilityText": "Chiều thứ Tư tuần sau em bận thi, sáng thứ Năm và cả ngày thứ Sáu thì rảnh."},
    },
    "steps_vi": [
        "1. Xác thực JWT; JOIN Interview, Application, TermEnrollment, StudentProfile để xác nhận chủ sở hữu; sai chủ trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-006 áp dụng cho cổng nội bộ, BR-AUTH-003 cho quyền dữ liệu).",
        "2. Kiểm tra chính sách: Interview_Status thuộc {PROPOSED, CONFIRMED}, Starts_At - Now() >= RESCHEDULE_MIN_HOURS_BEFORE giờ và số ca RESCHEDULE_REQUESTED/CANCELLED của đơn < MAX_RESCHEDULE_PER_APPLICATION; vi phạm trả ERR_INT_RESCHEDULE_POLICY_VIOLATION (BR-STU-INT-001).",
        _QUOTA_STEP_VI,
        "4. Tra cache `ai:nlresched:{interviewId}:{sha256(availabilityText)}:{promptVersion}`; có thì dùng lại danh sách ứng viên đã chấm (vẫn chạy bước kiểm tra trùng lịch ở bước 7).",
        "5. Backend lập tập ca ứng viên: các khoảng thời gian trống của hội đồng phỏng vấn (Interview_OrganizationMember -> Interview của từng thành viên, loại Interview_Status = CANCELLED) trong giai đoạn INTERVIEW_PERIOD của kỳ (TermMilestone), cùng thời lượng ca hiện tại (Ends_At - Starts_At).",
        "6. Gọi `POST /internal/nl-reschedule` (X-Internal-Key) với {availabilityText, candidateSlots[], timezone, promptVersion}. AI-Service (modules/nl_reschedule) hiểu khung bận/rảnh và chỉ xếp hạng trong candidateSlots, không tạo khung giờ mới; " + _PII_VI,
        "7. Backend kiểm tra lại từng slot AI trả về theo quy tắc chống trùng lịch hai chiều (sinh viên và mọi thành viên hội đồng; BR-REC-INT-002, BR-STU-INT-002), loại slot trùng, giữ tối đa NL_RESCHEDULE_TOP_K slot (BR-AI-NLR-001). Không còn slot trả danh sách rỗng (không lỗi).",
        "8. Transaction: INSERT AiAnalysis (Analysis_Type = RESCHEDULE_SUGGEST, Application_ID = Application_ID của ca, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem (Item_Type = SUGGESTED_SLOT, Item_Order, Content_Text dạng `2026-12-10T09:00+07:00/2026-12-10T10:00+07:00 | lý do`).",
        "9. Trả 200 danh sách slot. AI lỗi: " + _FALLBACK_VI + " Dữ liệu dự phòng là danh sách ca trống do Backend lập ở bước 5 để sinh viên chọn thủ công.",
    ],
    "steps_en": [
        "1. Authenticate the JWT; JOIN Interview, Application, TermEnrollment, StudentProfile to confirm ownership; a wrong owner returns ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003 data access; BR-AUTH-006 protects the internal gateway).",
        "2. Check policy: Interview_Status in {PROPOSED, CONFIRMED}, Starts_At - Now() >= RESCHEDULE_MIN_HOURS_BEFORE hours and the number of RESCHEDULE_REQUESTED/CANCELLED interviews of the application < MAX_RESCHEDULE_PER_APPLICATION; a violation returns ERR_INT_RESCHEDULE_POLICY_VIOLATION (BR-STU-INT-001).",
        _QUOTA_STEP_EN,
        "4. Look up the cache `ai:nlresched:{interviewId}:{sha256(availabilityText)}:{promptVersion}`; on a hit reuse the ranked candidates (the conflict check of step 7 still runs).",
        "5. The backend builds the candidate slot set: free windows of the interview panel (Interview_OrganizationMember -> each member's Interview rows, excluding Interview_Status = CANCELLED) inside the term's INTERVIEW_PERIOD (TermMilestone), using the current duration (Ends_At - Starts_At).",
        "6. Call `POST /internal/nl-reschedule` (X-Internal-Key) with {availabilityText, candidateSlots[], timezone, promptVersion}. The AI service (modules/nl_reschedule) understands busy/free windows and only ranks within candidateSlots, never inventing new slots; " + _PII_EN,
        "7. The backend re-verifies every returned slot against the two-way conflict rule (student and every panel member; BR-REC-INT-002, BR-STU-INT-002), drops conflicting slots and keeps at most NL_RESCHEDULE_TOP_K (BR-AI-NLR-001). No slot left returns an empty list (not an error).",
        "8. Transaction: INSERT AiAnalysis (Analysis_Type = RESCHEDULE_SUGGEST, Application_ID of the interview, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem (Item_Type = SUGGESTED_SLOT, Item_Order, Content_Text as `2026-12-10T09:00+07:00/2026-12-10T10:00+07:00 | reason`).",
        "9. Return 200 with the slots. On AI failure the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE; fallback data is the free-slot list from step 5 for manual selection; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 200, "message_vi": "Đã gợi ý ca phỏng vấn thay thế.", "message_en": "Alternative interview slots suggested.",
        "data_example": {"analysisId": 9102, "interviewId": 712, "suggestions": [
            {"itemOrder": 1, "startsAt": "2026-12-10T09:00:00+07:00", "endsAt": "2026-12-10T10:00:00+07:00", "reason": "Sáng thứ Năm, bạn đã báo rảnh."},
            {"itemOrder": 2, "startsAt": "2026-12-11T14:00:00+07:00", "endsAt": "2026-12-11T15:00:00+07:00", "reason": "Cả ngày thứ Sáu rảnh."}],
            "topK": 3, "modelVersion": "gemini-2.0-flash", "promptVersion": "nl-reschedule-v1", "reviewStatus": "DRAFT"},
        "data_fields": [
            {"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."},
            {"name": "suggestions[]", "type": "array", "desc": "Tối đa NL_RESCHEDULE_TOP_K ca: itemOrder, startsAt, endsAt, reason."},
            {"name": "topK", "type": "integer", "desc": "Giá trị NL_RESCHEDULE_TOP_K đã áp dụng."},
        ],
    },
    "errors": [
        _ERR_VAL, _ERR_NF, _ERR_TENANT,
        {"code": "ERR_INT_RESCHEDULE_POLICY_VIOLATION", "when_vi": "Quá muộn so với RESCHEDULE_MIN_HOURS_BEFORE hoặc đã đạt MAX_RESCHEDULE_PER_APPLICATION.", "when_en": "Too late versus RESCHEDULE_MIN_HOURS_BEFORE or MAX_RESCHEDULE_PER_APPLICATION reached."},
        _ERR_RATE, _ERR_FB, _ERR_AIUNAV,
    ],
    "db": [
        "SELECT Interview (Interview_ID, Application_ID, Interview_Status, Starts_At, Ends_At) JOIN Application JOIN TermEnrollment (Student_Profile_ID) JOIN StudentProfile (Account_ID)",
        "SELECT Interview_OrganizationMember (Interview_ID, Organization_Member_ID) JOIN Interview (Starts_At, Ends_At, Interview_Status) -- ca bận của hội đồng",
        "SELECT TermMilestone (Milestone_Type = 'INTERVIEW_PERIOD', Starts_At, Ends_At)",
        "INSERT AiAnalysis (Analysis_Type, Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text)",
        "REDIS GET/SET ai:nlresched:{interviewId}:{sha256(availabilityText)}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/nl-reschedule", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE kèm danh sách ca trống do Backend lập sẵn để sinh viên chọn thủ công, rồi gửi yêu cầu đổi ca qua FN-INT-04."),
}

# ======================================================================================== FN-AI-04
FN_DETAILS["FN-AI-04"] = {
    "created_by": ANH,
    "description_vi": "Tạo một phiên hội thoại mới giữa sinh viên và chatbot OJT. Phiên lưu mã kỳ hiện tại làm ngữ cảnh trả lời.",
    "description_en": "Creates a new conversation session between the student and the OJT chatbot. The session stores the current term code as answering context.",
    "preconditions": ["PRE-1. Người gọi đăng nhập với vai trò STUDENT và có StudentProfile."],
    "postconditions": ["POST-1. Một ChatSession mới (Is_Closed = 0) được tạo cho sinh viên; chưa có ChatMessage nào."],
    "request": None,
    "steps_vi": [
        "1. Xác thực JWT, lấy Student_Profile_ID từ Account_ID; thiếu hồ sơ trả ERR_NOT_FOUND.",
        "2. Đọc OjtTerm có Is_Current = 1 lấy Term_Code làm Context_Term_Code (ảnh chụp tại thời điểm mở phiên); không có kỳ hiện tại thì để NULL.",
        "3. INSERT ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed = 0). Hàm không gọi AI-Service nên không tính vào RATE_LIMIT_AI_PER_DAY.",
        "4. Trả 201 kèm sessionId.",
    ],
    "steps_en": [
        "1. Authenticate the JWT and resolve Student_Profile_ID from Account_ID; a missing profile returns ERR_NOT_FOUND.",
        "2. Read the OjtTerm with Is_Current = 1 and use its Term_Code as Context_Term_Code (snapshot at session creation); NULL when no current term exists.",
        "3. INSERT ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed = 0). The function does not call the AI service so it does not count toward RATE_LIMIT_AI_PER_DAY.",
        "4. Return 201 with the sessionId.",
    ],
    "success": {
        "status": 201, "message_vi": "Đã tạo phiên chat.", "message_en": "Chat session created.",
        "data_example": {"sessionId": 5001, "contextTermCode": "FA26", "isClosed": False, "createdAt": "2026-12-02T08:30:00+07:00"},
        "data_fields": [
            {"name": "sessionId", "type": "integer", "desc": "ChatSession.Chat_Session_ID."},
            {"name": "contextTermCode", "type": "string|null", "desc": "Context_Term_Code."},
            {"name": "isClosed", "type": "boolean", "desc": "Is_Closed."},
            {"name": "createdAt", "type": "string", "desc": "Created_At (ISO 8601)."},
        ],
    },
    "errors": [_ERR_NF],
    "db": [
        "SELECT StudentProfile (Student_Profile_ID, Account_ID)",
        "SELECT OjtTerm (Term_Code, Is_Current)",
        "INSERT ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)",
    ],
    "ai_call": None,
}

# ======================================================================================== FN-AI-05
FN_DETAILS["FN-AI-05"] = {
    "created_by": DUONG,
    "description_vi": "Sinh viên đặt câu hỏi về quy trình OJT; chatbot RAG chỉ trả lời dựa trên tài liệu tri thức đã kiểm duyệt, bắt buộc kèm trích nguồn. Câu hỏi rủi ro, mâu thuẫn nguồn hoặc không đủ độ tương đồng được chuyển cho Phòng QHDN thay vì để chatbot tự khẳng định.",
    "description_en": "A student asks an OJT process question; the RAG chatbot answers only from approved knowledge documents and must cite sources. Risky questions, conflicting sources or low-similarity matches are escalated to the Business Relations office instead of letting the bot assert an answer.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò STUDENT và là chủ của phiên chat.",
        "PRE-2. ChatSession.Is_Closed = 0.",
    ],
    "postconditions": [
        "POST-1. Một ChatMessage của STUDENT và một ChatMessage của BOT được lưu; câu trả lời có ít nhất một dòng ChatMessage_KnowledgeDocument khi không chuyển tiếp.",
        "POST-2. Nếu chuyển tiếp: câu hỏi của sinh viên có Is_Escalated = 1, Handling_Status = PENDING, Escalated_At được đặt, hiển thị ở FN-ADM-24.",
    ],
    "request": {
        "content_type": "application/json",
        "params": [{"name": "sessionId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã phiên chat."}],
        "body": [{"name": "message", "type": "string", "required": True, "rule": "1-1000 ký tự, không chỉ gồm khoảng trắng", "desc": "Nội dung câu hỏi."}],
        "example": {"message": "Em cần bao nhiêu phần trăm tín chỉ để được đăng ký OJT kỳ này?"},
    },
    "steps_vi": [
        "1. Xác thực JWT, JOIN ChatSession với StudentProfile theo Account_ID; sai chủ trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003); phiên đã đóng (Is_Closed = 1) trả ERR_CONFLICT.",
        _QUOTA_STEP_VI,
        "3. INSERT ChatMessage (Sender_Role = STUDENT, Message_Text, Is_Escalated = 0) và commit ngay để không mất câu hỏi nếu AI lỗi.",
        "4. Backend gom dữ kiện có cấu trúc: các mốc TermMilestone của kỳ Context_Term_Code và tham số TermSetting liên quan (MIN_CREDIT_PERCENTAGE, COMBO_JS_REQUIRED_COURSE, STANDARD_OJT_WEEKS, MIN_OJT_WEEKS, OJT_PASS_MIN_AVG_SCORE) để AI trích đúng số liệu, cấm LLM tự bịa (BR-AI-RAG-001, BR-POL-ELG-001, BR-POL-DUR-001, BR-POL-COM-001, BR-POL-EVL-001).",
        "5. Với câu hỏi đơn lượt (phiên chưa có lượt BOT trước), tra cache `ai:chat:{contextTermCode}:{sha256(normalizedQuestion)}:{promptVersion}`; khóa bị xóa theo mẫu `ai:chat:*` khi FN-ADM-22/FN-ADM-23 đổi tài liệu hoặc FN-ADM-13 đổi mốc. Câu hỏi nhiều lượt không dùng cache.",
        "6. Gọi `POST /internal/chat` (X-Internal-Key) với {question, history (các lượt gần nhất), contextTermCode, structuredFacts, minSimilarity = RAG_MIN_SIMILARITY_SCORE, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. AI-Service (modules/rag_chat): " + _PII_VI + " Truy xuất Qdrant chỉ trên tài liệu Is_Active = 1 còn hiệu lực, trả {answer, citations[{knowledgeDocumentId, relevanceScore}], isRisky, hasConflict}. Câu hỏi rủi ro gồm xin đặc cách tín chỉ, hoãn OJT, đổi doanh nghiệp sau chốt, tranh chấp lương (BR-AI-RAG-002).",
        "8. Backend xác minh từng citation: KnowledgeDocument tồn tại, Is_Active = 1, Effective_From_At <= Now() và (Effective_To_At IS NULL hoặc > Now()); loại citation không hợp lệ.",
        "9. Quyết định chuyển tiếp: nếu isRisky, hasConflict, hoặc không còn citation có relevanceScore >= RAG_MIN_SIMILARITY_SCORE thì chuyển tiếp (BR-AI-RAG-001, BR-AI-RAG-002).",
        "10. Transaction: INSERT ChatMessage (Sender_Role = BOT, Message_Text = câu trả lời kèm nguồn, hoặc thông báo đã chuyển cho Phòng QHDN); INSERT ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score) cho từng nguồn; nếu chuyển tiếp thì UPDATE ChatMessage của STUDENT đặt Is_Escalated = 1, Handling_Status = PENDING, Escalated_At = Now() (thỏa CK_ChatMessage_Escalation); UPDATE ChatSession.Updated_At.",
        "11. Trả 201 kèm câu trả lời, nguồn và cờ chuyển tiếp. Chat không dùng bảng AiAnalysis (lịch sử nằm ở ChatMessage). AI lỗi: câu hỏi vẫn được lưu và " + _FALLBACK_VI,
    ],
    "steps_en": [
        "1. Authenticate the JWT, JOIN ChatSession with StudentProfile by Account_ID; a wrong owner returns ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003); a closed session (Is_Closed = 1) returns ERR_CONFLICT.",
        _QUOTA_STEP_EN,
        "3. INSERT ChatMessage (Sender_Role = STUDENT, Message_Text, Is_Escalated = 0) and commit immediately so the question survives an AI failure.",
        "4. The backend collects structured facts: TermMilestone rows of the Context_Term_Code term and relevant TermSetting values (MIN_CREDIT_PERCENTAGE, COMBO_JS_REQUIRED_COURSE, STANDARD_OJT_WEEKS, MIN_OJT_WEEKS, OJT_PASS_MIN_AVG_SCORE) so the AI quotes exact figures and never invents them (BR-AI-RAG-001, BR-POL-ELG-001, BR-POL-DUR-001, BR-POL-COM-001, BR-POL-EVL-001).",
        "5. For a single-turn question (no earlier BOT turn in the session) look up the cache `ai:chat:{contextTermCode}:{sha256(normalizedQuestion)}:{promptVersion}`; keys are purged by pattern `ai:chat:*` when FN-ADM-22/FN-ADM-23 change documents or FN-ADM-13 changes milestones. Multi-turn questions bypass the cache.",
        "6. Call `POST /internal/chat` (X-Internal-Key) with {question, history (recent turns), contextTermCode, structuredFacts, minSimilarity = RAG_MIN_SIMILARITY_SCORE, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. The AI service (modules/rag_chat): " + _PII_EN + " It retrieves from Qdrant only over documents with Is_Active = 1 that are in force and returns {answer, citations[{knowledgeDocumentId, relevanceScore}], isRisky, hasConflict}. Risky questions include credit exemptions, OJT deferral, changing company after placement and salary disputes (BR-AI-RAG-002).",
        "8. The backend verifies each citation: KnowledgeDocument exists, Is_Active = 1, Effective_From_At <= Now() and (Effective_To_At IS NULL or > Now()); invalid citations are dropped.",
        "9. Escalation decision: escalate if isRisky, hasConflict, or no citation remains with relevanceScore >= RAG_MIN_SIMILARITY_SCORE (BR-AI-RAG-001, BR-AI-RAG-002).",
        "10. Transaction: INSERT ChatMessage (Sender_Role = BOT, Message_Text = the answer with sources, or a notice that it was forwarded to the office); INSERT ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score) per source; when escalating, UPDATE the STUDENT ChatMessage setting Is_Escalated = 1, Handling_Status = PENDING, Escalated_At = Now() (satisfies CK_ChatMessage_Escalation); UPDATE ChatSession.Updated_At.",
        "11. Return 201 with the answer, sources and the escalation flag. Chat does not use AiAnalysis (history lives in ChatMessage). On AI failure the question stays stored and the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE; the UI suggests contacting the office; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 201, "message_vi": "Chatbot đã trả lời.", "message_en": "The chatbot has answered.",
        "data_example": {"questionMessageId": 80011, "answerMessageId": 80012, "answer": "Theo quy chế, sinh viên cần tích lũy tối thiểu 90% số tín chỉ chương trình (xem nguồn).",
                         "citations": [{"citationOrder": 1, "knowledgeDocumentId": 12, "documentTitle": "Quy chế OJT Fall 2026", "sourceName": "Phòng Đào tạo", "relevanceScore": 0.8123}],
                         "isEscalated": False, "handlingStatus": None, "fromCache": False},
        "data_fields": [
            {"name": "questionMessageId / answerMessageId", "type": "integer", "desc": "ChatMessage_ID của câu hỏi và câu trả lời."},
            {"name": "answer", "type": "string", "desc": "Message_Text của lượt BOT."},
            {"name": "citations[]", "type": "array", "desc": "Nguồn đã trích: citationOrder, knowledgeDocumentId, documentTitle, sourceName, relevanceScore."},
            {"name": "isEscalated", "type": "boolean", "desc": "true khi đã chuyển Phòng QHDN."},
            {"name": "handlingStatus", "type": "string|null", "desc": "PENDING khi chuyển tiếp, ngược lại null."},
        ],
    },
    "errors": [
        _ERR_VAL, _ERR_NF, _ERR_TENANT,
        {"code": "ERR_CONFLICT", "when_vi": "Phiên chat đã đóng.", "when_en": "The chat session is closed."},
        _ERR_RATE, _ERR_FB, _ERR_AIUNAV,
    ],
    "db": [
        "SELECT ChatSession (Chat_Session_ID, Student_Profile_ID, Context_Term_Code, Is_Closed) JOIN StudentProfile (Account_ID)",
        "SELECT TermMilestone (Milestone_Type, Starts_At, Ends_At) JOIN OjtTerm (Term_Code); SELECT TermSetting (Setting_Code, Setting_Value, Value_Type)",
        "INSERT ChatMessage (Chat_Session_ID, Sender_Role = 'STUDENT', Message_Text, Is_Escalated, Sent_At)",
        "SELECT KnowledgeDocument (Knowledge_Document_ID, Document_Title, Source_Name, Is_Active, Effective_From_At, Effective_To_At)",
        "INSERT ChatMessage (Sender_Role = 'BOT', Message_Text)",
        "INSERT ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)",
        "UPDATE ChatMessage SET Is_Escalated = 1, Handling_Status = 'PENDING', Escalated_At = SYSDATETIME() -- khi chuyển tiếp",
        "UPDATE ChatSession SET Updated_At",
        "REDIS GET/SET ai:chat:{contextTermCode}:{sha256(normalizedQuestion)}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/chat", 15, "Câu hỏi đã được lưu; trả ERR_AI_SERVICE_FALLBACK_ACTIVE, giao diện gợi ý xem FAQ tĩnh hoặc liên hệ Phòng QHDN. Không tự chuyển tiếp vì chưa phân loại được rủi ro."),
}

# ======================================================================================== FN-AI-06
FN_DETAILS["FN-AI-06"] = {
    "created_by": DUONG,
    "description_vi": "Trả lịch sử tin nhắn của một phiên chat thuộc sinh viên, kèm nguồn đã trích, đánh giá và trạng thái chuyển tiếp của từng câu.",
    "description_en": "Returns the message history of one of the student's chat sessions with cited sources, feedback and escalation status of each message.",
    "preconditions": ["PRE-1. Người gọi có vai trò STUDENT và là chủ của phiên chat."],
    "postconditions": ["POST-1. Không thay đổi dữ liệu."],
    "request": {
        "content_type": "application/json",
        "params": [
            {"name": "sessionId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã phiên chat."},
            {"name": "page", "in": "query", "type": "integer", "required": False, "rule": ">= 1, mặc định 1", "desc": "Trang."},
            {"name": "pageSize", "in": "query", "type": "integer", "required": False, "rule": "1-100, mặc định 50", "desc": "Số tin nhắn mỗi trang."},
        ],
        "body": [], "example": None,
    },
    "steps_vi": [
        "1. Xác thực JWT; JOIN ChatSession với StudentProfile theo Account_ID; sai chủ trả ERR_AUTH_CROSS_TENANT_ACCESS, không có phiên trả ERR_NOT_FOUND (BR-AUTH-003).",
        "2. SELECT ChatMessage theo Chat_Session_ID, sắp xếp Sent_At tăng dần, phân trang.",
        "3. Với các tin BOT, LEFT JOIN ChatMessage_KnowledgeDocument và KnowledgeDocument để lấy Citation_Order, Relevance_Score, Document_Title, Source_Name (sắp xếp theo Citation_Order). Tài liệu đã vô hiệu hóa (Is_Active = 0) vẫn hiển thị tiêu đề để giữ lịch sử.",
        "4. Trả envelope phân trang {items, page, pageSize, totalItems, totalPages}.",
    ],
    "steps_en": [
        "1. Authenticate the JWT; JOIN ChatSession with StudentProfile by Account_ID; a wrong owner returns ERR_AUTH_CROSS_TENANT_ACCESS, no session returns ERR_NOT_FOUND (BR-AUTH-003).",
        "2. SELECT ChatMessage by Chat_Session_ID ordered by Sent_At ascending, paged.",
        "3. For BOT messages LEFT JOIN ChatMessage_KnowledgeDocument and KnowledgeDocument to get Citation_Order, Relevance_Score, Document_Title, Source_Name (ordered by Citation_Order). Deactivated documents (Is_Active = 0) still show their title to preserve history.",
        "4. Return the paged envelope {items, page, pageSize, totalItems, totalPages}.",
    ],
    "success": {
        "status": 200, "message_vi": "Lấy lịch sử chat thành công.", "message_en": "Chat history retrieved.",
        "data_example": {"items": [
            {"messageId": 80011, "senderRole": "STUDENT", "messageText": "Em cần bao nhiêu phần trăm tín chỉ?", "sentAt": "2026-12-02T08:31:00+07:00", "citations": [], "feedbackRating": None, "isEscalated": False, "handlingStatus": None},
            {"messageId": 80012, "senderRole": "BOT", "messageText": "Tối thiểu 90% số tín chỉ chương trình.", "sentAt": "2026-12-02T08:31:04+07:00",
             "citations": [{"citationOrder": 1, "knowledgeDocumentId": 12, "documentTitle": "Quy chế OJT Fall 2026", "sourceName": "Phòng Đào tạo", "relevanceScore": 0.8123}],
             "feedbackRating": "HELPFUL", "isEscalated": False, "handlingStatus": None}],
            "page": 1, "pageSize": 50, "totalItems": 2, "totalPages": 1},
        "data_fields": [
            {"name": "items[].senderRole", "type": "string", "desc": "STUDENT, BOT hoặc ADMIN."},
            {"name": "items[].citations[]", "type": "array", "desc": "Nguồn trích của tin BOT."},
            {"name": "items[].feedbackRating", "type": "string|null", "desc": "HELPFUL, NOT_CORRECT hoặc null."},
            {"name": "items[].isEscalated / handlingStatus", "type": "boolean / string|null", "desc": "Trạng thái chuyển Phòng QHDN (PENDING, ANSWERED, CLOSED)."},
        ],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT],
    "db": [
        "SELECT ChatSession (Chat_Session_ID, Student_Profile_ID) JOIN StudentProfile (Account_ID)",
        "SELECT ChatMessage (Chat_Message_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Sent_At) ORDER BY Sent_At",
        "SELECT ChatMessage_KnowledgeDocument (Citation_Order, Relevance_Score) JOIN KnowledgeDocument (Knowledge_Document_ID, Document_Title, Source_Name)",
    ],
    "ai_call": None,
}

# ======================================================================================== FN-AI-07
FN_DETAILS["FN-AI-07"] = {
    "created_by": THU,
    "description_vi": "Sinh viên đánh giá câu trả lời của chatbot là hữu ích (HELPFUL) hoặc chưa đúng (NOT_CORRECT) hoặc xóa đánh giá; dữ liệu dùng để đo chất lượng tri thức, không tự kích hoạt chuyển tiếp.",
    "description_en": "The student rates a chatbot answer as helpful (HELPFUL) or incorrect (NOT_CORRECT), or clears the rating; the data measures knowledge quality and does not trigger escalation by itself.",
    "preconditions": ["PRE-1. Người gọi có vai trò STUDENT và là chủ của phiên chứa tin nhắn.", "PRE-2. Tin nhắn có Sender_Role = BOT hoặc ADMIN."],
    "postconditions": ["POST-1. ChatMessage.Feedback_Rating được đặt hoặc xóa (NULL); thao tác lặp lại cho cùng giá trị là idempotent."],
    "request": {
        "content_type": "application/json",
        "params": [{"name": "messageId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã tin nhắn được đánh giá."}],
        "body": [{"name": "rating", "type": "string|null", "required": True, "rule": "HELPFUL | NOT_CORRECT | null", "desc": "Đánh giá; null để xóa đánh giá."}],
        "example": {"rating": "NOT_CORRECT"},
    },
    "steps_vi": [
        "1. Xác thực JWT; JOIN ChatMessage -> ChatSession -> StudentProfile theo Account_ID; sai chủ trả ERR_AUTH_CROSS_TENANT_ACCESS, không có tin trả ERR_NOT_FOUND (BR-AUTH-003).",
        "2. Kiểm tra rating thuộc {HELPFUL, NOT_CORRECT, null} (CHECK CK Feedback_Rating) và Sender_Role khác STUDENT; sai trả ERR_VALIDATION.",
        "3. UPDATE ChatMessage SET Feedback_Rating = @rating WHERE Chat_Message_ID = @messageId.",
        "4. Trả 200 kèm giá trị hiện tại.",
    ],
    "steps_en": [
        "1. Authenticate the JWT; JOIN ChatMessage -> ChatSession -> StudentProfile by Account_ID; a wrong owner returns ERR_AUTH_CROSS_TENANT_ACCESS, no message returns ERR_NOT_FOUND (BR-AUTH-003).",
        "2. Validate rating is in {HELPFUL, NOT_CORRECT, null} (matches the Feedback_Rating check) and Sender_Role is not STUDENT; otherwise ERR_VALIDATION.",
        "3. UPDATE ChatMessage SET Feedback_Rating = @rating WHERE Chat_Message_ID = @messageId.",
        "4. Return 200 with the current value.",
    ],
    "success": {
        "status": 200, "message_vi": "Đã ghi nhận đánh giá.", "message_en": "Feedback recorded.",
        "data_example": {"messageId": 80012, "feedbackRating": "NOT_CORRECT"},
        "data_fields": [{"name": "messageId", "type": "integer", "desc": "ChatMessage.Chat_Message_ID."}, {"name": "feedbackRating", "type": "string|null", "desc": "Giá trị sau cập nhật."}],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT],
    "db": [
        "SELECT ChatMessage (Chat_Message_ID, Chat_Session_ID, Sender_Role) JOIN ChatSession (Student_Profile_ID) JOIN StudentProfile (Account_ID)",
        "UPDATE ChatMessage SET Feedback_Rating",
    ],
    "ai_call": None,
}

# ======================================================================================== FN-AI-08
FN_DETAILS["FN-AI-08"] = {
    "created_by": THU,
    "description_vi": "Nhà tuyển dụng nhận bộ câu hỏi phỏng vấn do AI sinh, tập trung vào các điểm mờ trong CV (mô tả mơ hồ, thiếu số liệu, thiếu bằng chứng cho kỹ năng JD yêu cầu). Bộ câu hỏi chỉ là bản nháp để tham khảo.",
    "description_en": "The recruiter gets an AI-generated interview question set that probes vague points in the CV (ambiguous descriptions, missing figures, skills required by the JD without evidence). The set is a draft for reference only.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò RECRUITER, thuộc đơn vị sở hữu tin của đơn ứng tuyển.",
        "PRE-2. Đơn ứng tuyển tồn tại; CV của đơn chưa bị xóa.",
    ],
    "postconditions": ["POST-1. Một AiAnalysis (Analysis_Type = INTERVIEW_GUIDE, Application_ID, Review_Status = DRAFT) và các AiAnalysisItem loại QUESTION được lưu; không đổi Application hay Interview."],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [
            {"name": "applicationId", "type": "integer", "required": True, "rule": "> 0; thuộc tin của đơn vị người gọi", "desc": "Mã đơn ứng tuyển."},
            {"name": "refresh", "type": "boolean", "required": False, "rule": "mặc định false", "desc": "true: bỏ qua cache."},
        ],
        "example": {"applicationId": 3307},
    },
    "steps_vi": [
        "1. Xác thực JWT; xác định đơn vị qua OrganizationMember; so với JobPosting.Organization_ID của đơn, sai trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004).",
        "2. Đọc Application, CV (Storage_Path, Deleted_At), JobPosting và JobPosting_Skill; thiếu trả ERR_NOT_FOUND.",
        "3. Tra cache Redis `ai:intq:{applicationId}:{promptVersion}`; có và refresh = false thì trả ngay.",
        _QUOTA_STEP_VI,
        "5. Gọi `POST /internal/interview-questions` (X-Internal-Key) với {cvSignedUrl, posting{...}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "6. AI-Service (modules/interview_assistant): " + _PII_VI + " Mỗi câu hỏi gắn với một đoạn CV gây nghi vấn (trang, offset) hoặc một kỹ năng JD thiếu bằng chứng (BR-AI-INT-001).",
        "7. Transaction: INSERT AiAnalysis (Analysis_Type = INTERVIEW_GUIDE, Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT từng câu hỏi thành một dòng AiAnalysisItem (Item_Type = QUESTION, Item_Order, Content_Text, Source_Page_Number/Source_Start_Offset/Source_End_Offset khi có) theo chuẩn 1NF, không lưu JSON (BR-AI-INT-001).",
        "8. SET cache Redis `ai:intq:{applicationId}:{promptVersion}`, trả 200 kèm danh sách câu hỏi. AI lỗi: " + _FALLBACK_VI,
    ],
    "steps_en": [
        "1. Authenticate the JWT; resolve the organization through OrganizationMember and compare with the application's JobPosting.Organization_ID; a mismatch returns ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004).",
        "2. Load Application, CV (Storage_Path, Deleted_At), JobPosting and JobPosting_Skill; missing rows return ERR_NOT_FOUND.",
        "3. Look up Redis `ai:intq:{applicationId}:{promptVersion}`; on a hit with refresh = false return immediately.",
        _QUOTA_STEP_EN,
        "5. Call `POST /internal/interview-questions` (X-Internal-Key) with {cvSignedUrl, posting{...}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "6. The AI service (modules/interview_assistant): " + _PII_EN + " Every question is tied to a doubtful CV passage (page, offsets) or a JD skill lacking evidence (BR-AI-INT-001).",
        "7. Transaction: INSERT AiAnalysis (Analysis_Type = INTERVIEW_GUIDE, Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT each question as one AiAnalysisItem row (Item_Type = QUESTION, Item_Order, Content_Text, Source_Page_Number/Source_Start_Offset/Source_End_Offset when present) in 1NF, never as JSON (BR-AI-INT-001).",
        "8. SET Redis `ai:intq:{applicationId}:{promptVersion}` and return 200 with the questions. On AI failure the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE and the recruiter prepares questions manually; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 200, "message_vi": "Đã sinh câu hỏi phỏng vấn.", "message_en": "Interview questions generated.",
        "data_example": {"analysisId": 9150, "applicationId": 3307, "questions": [
            {"itemOrder": 1, "question": "Bạn đã tối ưu truy vấn như thế nào trong dự án quản lý kho? Cho con số trước và sau.", "page": 1, "startOffset": 410, "endOffset": 470}],
            "modelVersion": "gemini-2.0-flash", "promptVersion": "interview-questions-v1", "reviewStatus": "DRAFT", "fromCache": False},
        "data_fields": [
            {"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."},
            {"name": "questions[]", "type": "array", "desc": "Dòng QUESTION: itemOrder, question, page, startOffset, endOffset (có thể null)."},
            {"name": "reviewStatus", "type": "string", "desc": "Luôn DRAFT."},
        ],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT, _ERR_RATE, _ERR_FB, _ERR_AIUNAV],
    "db": [
        "SELECT Application (Application_ID, CV_ID, Job_Posting_ID) JOIN JobPosting (Organization_ID, Job_Description_Text, Requirement_Text) JOIN OrganizationMember (Account_ID, Organization_ID, Is_Active)",
        "SELECT CV (Storage_Path, Deleted_At); SELECT JobPosting_Skill (Skill_ID, Is_Required)",
        "INSERT AiAnalysis (Analysis_Type, Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type = 'QUESTION', Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)",
        "REDIS GET/SET ai:intq:{applicationId}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/interview-questions", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE; nhà tuyển dụng tự soạn câu hỏi, không chặn việc đặt lịch (FN-INT-01)."),
}

# ======================================================================================== FN-AI-09
FN_DETAILS["FN-AI-09"] = {
    "created_by": DUONG,
    "description_vi": "AI soạn bản nháp rubric chấm điểm cho một ca phỏng vấn và bản nháp email phản hồi gửi sinh viên. Hàm chỉ soạn nháp: email chỉ được gửi sau khi đơn vị chỉnh sửa và duyệt (Review_Status = APPROVED).",
    "description_en": "The AI drafts a scoring rubric for an interview and a feedback email draft for the student. The function only drafts: the email may be sent only after the organization edits and approves it (Review_Status = APPROVED).",
    "preconditions": [
        "PRE-1. Người gọi có vai trò RECRUITER, thuộc đơn vị sở hữu tin của đơn gắn với ca phỏng vấn.",
        "PRE-2. Ca phỏng vấn tồn tại, Interview_Status khác CANCELLED.",
    ],
    "postconditions": [
        "POST-1. Hai AiAnalysis được lưu với Review_Status = DRAFT: INTERVIEW_GUIDE (các dòng RUBRIC_CRITERION) và FEEDBACK_EMAIL (Summary_Text là nội dung nháp email).",
        "POST-2. Không có email nào được gửi và không có Notification nào được tạo (BR-AI-HUM-001).",
    ],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [
            {"name": "interviewId", "type": "integer", "required": True, "rule": "> 0; ca thuộc đơn của đơn vị người gọi", "desc": "Mã ca phỏng vấn."},
            {"name": "replyIntent", "type": "string", "required": True, "rule": "NEXT_STEP | NOT_SELECTED | REQUEST_MORE_INFO", "desc": "Mục đích email phản hồi do nhà tuyển dụng chọn; AI không tự quyết kết quả."},
            {"name": "locale", "type": "string", "required": False, "rule": "vi | en, mặc định vi", "desc": "Ngôn ngữ nháp."},
        ],
        "example": {"interviewId": 712, "replyIntent": "NEXT_STEP", "locale": "vi"},
    },
    "steps_vi": [
        "1. Xác thực JWT; JOIN Interview -> Application -> JobPosting -> OrganizationMember; sai đơn vị trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004); không có ca trả ERR_NOT_FOUND.",
        "2. Đọc Interview (Round_Number, Interview_Format, Result_Note nếu có), Application, JobPosting và JobPosting_Skill để làm ngữ cảnh.",
        _QUOTA_STEP_VI,
        "4. Gọi `POST /internal/rubric-email` (X-Internal-Key) với {posting{...}, round, interviewFormat, replyIntent, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS. " + _PII_VI,
        "5. AI-Service (modules/interview_assistant) trả {rubricCriteria[{name, description, maxScore}], emailSubject, emailBody}. Email không chứa điểm số hay quyết định đã chốt, chỉ là ngôn ngữ gợi ý.",
        "6. Transaction: INSERT AiAnalysis (Analysis_Type = INTERVIEW_GUIDE, Application_ID, Review_Status = DRAFT) và mỗi tiêu chí là một AiAnalysisItem (Item_Type = RUBRIC_CRITERION, Item_Order, Content_Text); INSERT AiAnalysis thứ hai (Analysis_Type = FEEDBACK_EMAIL, Application_ID, Summary_Text = tiêu đề và nội dung nháp, Review_Status = DRAFT). Cả hai lưu Model_Version, Prompt_Version, Requested_By_Account_ID (BR-AI-INT-001).",
        "7. Hàm không gọi IEmailSender. Việc duyệt (Review_Status = APPROVED, Reviewed_At) và gửi email thuộc thao tác xác nhận riêng của nhà tuyển dụng (BR-AI-HUM-001, BR-AI-INT-001); chưa có FN tương ứng trong catalog (xem Open Issues).",
        "8. Trả 200 kèm rubric và nháp email. AI lỗi: " + _FALLBACK_VI,
    ],
    "steps_en": [
        "1. Authenticate the JWT; JOIN Interview -> Application -> JobPosting -> OrganizationMember; a different organization returns ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004); no interview returns ERR_NOT_FOUND.",
        "2. Read Interview (Round_Number, Interview_Format, Result_Note if any), Application, JobPosting and JobPosting_Skill as context.",
        _QUOTA_STEP_EN,
        "4. Call `POST /internal/rubric-email` (X-Internal-Key) with {posting{...}, round, interviewFormat, replyIntent, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS. " + _PII_EN,
        "5. The AI service (modules/interview_assistant) returns {rubricCriteria[{name, description, maxScore}], emailSubject, emailBody}. The email carries no scores or final decisions, only suggested wording.",
        "6. Transaction: INSERT AiAnalysis (Analysis_Type = INTERVIEW_GUIDE, Application_ID, Review_Status = DRAFT) with one AiAnalysisItem per criterion (Item_Type = RUBRIC_CRITERION, Item_Order, Content_Text); INSERT a second AiAnalysis (Analysis_Type = FEEDBACK_EMAIL, Application_ID, Summary_Text = subject and body draft, Review_Status = DRAFT). Both store Model_Version, Prompt_Version, Requested_By_Account_ID (BR-AI-INT-001).",
        "7. The function never calls IEmailSender. Approval (Review_Status = APPROVED, Reviewed_At) and sending belong to a separate confirmation action by the recruiter (BR-AI-HUM-001, BR-AI-INT-001); the catalog has no matching FN yet (see Open Issues).",
        "8. Return 200 with the rubric and email draft. On AI failure the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE and the recruiter writes manually; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 201, "message_vi": "Đã soạn nháp rubric và email.", "message_en": "Rubric and email drafts created.",
        "data_example": {"rubricAnalysisId": 9201, "emailAnalysisId": 9202, "rubric": [{"itemOrder": 1, "criterion": "Kiến thức nền tảng Java", "maxScore": 10}],
                         "emailSubject": "Kết quả vòng phỏng vấn thực tập", "emailBody": "Chào bạn, cảm ơn bạn đã tham gia phỏng vấn...",
                         "reviewStatus": "DRAFT", "modelVersion": "gemini-2.0-flash", "promptVersion": "rubric-email-v1"},
        "data_fields": [
            {"name": "rubricAnalysisId / emailAnalysisId", "type": "integer", "desc": "Hai Ai_Analysis_ID đã tạo."},
            {"name": "rubric[]", "type": "array", "desc": "Dòng RUBRIC_CRITERION: itemOrder, criterion, maxScore (nằm trong Content_Text)."},
            {"name": "emailSubject / emailBody", "type": "string", "desc": "Nháp email chờ duyệt."},
            {"name": "reviewStatus", "type": "string", "desc": "Luôn DRAFT."},
        ],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT, _ERR_RATE, _ERR_FB, _ERR_AIUNAV],
    "db": [
        "SELECT Interview (Interview_ID, Application_ID, Round_Number, Interview_Format, Interview_Status, Result_Note)",
        "SELECT Application (Application_ID, Job_Posting_ID) JOIN JobPosting (Organization_ID) JOIN OrganizationMember (Account_ID, Organization_ID, Is_Active)",
        "INSERT AiAnalysis (Analysis_Type = 'INTERVIEW_GUIDE', Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type = 'RUBRIC_CRITERION', Item_Order, Content_Text)",
        "INSERT AiAnalysis (Analysis_Type = 'FEEDBACK_EMAIL', Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "REDIS INCR ratelimit:ai:{accountId}:{yyyyMMdd} (không cache vì mỗi lần là một bản nháp mới)",
    ],
    "ai_call": _ai("POST /internal/rubric-email", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE; nhà tuyển dụng tự soạn rubric và email. Không gửi email tự động."),
}

# ======================================================================================== FN-AI-10
FN_DETAILS["FN-AI-10"] = {
    "created_by": ANH,
    "description_vi": "AI đánh giá một tin tuyển dụng (JD) so với mặt bằng kỹ năng của sinh viên đủ điều kiện trong kỳ: nêu các yêu cầu khó đáp ứng, kỹ năng hiếm và gợi ý viết lại JD. Chỉ dùng số liệu tổng hợp, không đưa dữ liệu cá nhân của sinh viên cho đơn vị hay LLM.",
    "description_en": "The AI reviews a job description against the skill profile of eligible students of the term: hard-to-meet requirements, scarce skills and rewrite suggestions. Only aggregated figures are used; no individual student data goes to the organization or the LLM.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò RECRUITER, thuộc đơn vị sở hữu tin.",
        "PRE-2. Tin tuyển dụng chưa bị xóa mềm (mọi Posting_Status trừ đã xóa đều được đánh giá).",
    ],
    "postconditions": ["POST-1. Một AiAnalysis (Analysis_Type = JD_REVIEW, Job_Posting_ID, Review_Status = DRAFT) và các AiAnalysisItem (MISSING_SKILL, REWRITE_TIP) được lưu; tin không bị sửa."],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [
            {"name": "postingId", "type": "integer", "required": True, "rule": "> 0; tin thuộc đơn vị người gọi", "desc": "Mã tin tuyển dụng cần đánh giá."},
            {"name": "refresh", "type": "boolean", "required": False, "rule": "mặc định false", "desc": "true: bỏ qua cache."},
        ],
        "example": {"postingId": 45},
    },
    "steps_vi": [
        "1. Xác thực JWT; so JobPosting.Organization_ID với đơn vị người gọi (OrganizationMember); sai trả ERR_AUTH_CROSS_TENANT_ACCESS; không có tin trả ERR_NOT_FOUND.",
        "2. Đọc JobPosting (Posting_Title, Job_Description_Text, Requirement_Text, Minimum_Gpa, English_Requirement_Text, Quota_Count, Ojt_Term_ID) và JobPosting_Skill JOIN Skill.",
        "3. Backend tính mặt bằng ứng viên bằng truy vấn: số sinh viên TermEnrollment (Enrollment_Status IN ELIGIBLE, ACTIVE) của kỳ Ojt_Term_ID; với mỗi kỹ năng của tin, số sinh viên có CV (Deleted_At IS NULL) chứa kỹ năng đó trong CV_Skill; số sinh viên có Gpa_Value >= Minimum_Gpa. Chỉ gửi số liệu tổng hợp.",
        "4. Tra cache Redis `ai:jdreview:{postingId}:{postingUpdatedAtTicks}:{promptVersion}` (đổi nội dung tin tạo khóa mới); có và refresh = false thì trả ngay.",
        _QUOTA_STEP_VI,
        "6. Gọi `POST /internal/jd-review` (X-Internal-Key) với {posting{...}, poolStats{totalStudents, skills[{skillName, studentCount}], gpaQualifiedCount}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. AI-Service (modules/jd_review) trả nhận định và gợi ý viết lại JD (BR-AI-INT-001).",
        "8. Transaction: INSERT AiAnalysis (Analysis_Type = JD_REVIEW, Job_Posting_ID, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT AiAnalysisItem một dòng mỗi gợi ý (Item_Type = MISSING_SKILL cho kỹ năng khan hiếm, REWRITE_TIP cho gợi ý chỉnh JD, Item_Order, Content_Text).",
        "9. SET cache, trả 200. AI lỗi: " + _FALLBACK_VI + " Dữ liệu dự phòng là bảng số liệu mặt bằng ở bước 3.",
    ],
    "steps_en": [
        "1. Authenticate the JWT; compare JobPosting.Organization_ID with the caller's organization (OrganizationMember); a mismatch returns ERR_AUTH_CROSS_TENANT_ACCESS; no posting returns ERR_NOT_FOUND.",
        "2. Load JobPosting (Posting_Title, Job_Description_Text, Requirement_Text, Minimum_Gpa, English_Requirement_Text, Quota_Count, Ojt_Term_ID) and JobPosting_Skill JOIN Skill.",
        "3. The backend computes the candidate pool by query: count of TermEnrollment students (Enrollment_Status IN ELIGIBLE, ACTIVE) in the term Ojt_Term_ID; per posting skill, the students with a non-deleted CV (Deleted_At IS NULL) holding that skill in CV_Skill; students with Gpa_Value >= Minimum_Gpa. Only aggregates are sent.",
        "4. Look up Redis `ai:jdreview:{postingId}:{postingUpdatedAtTicks}:{promptVersion}` (editing the posting yields a new key); on a hit with refresh = false return immediately.",
        _QUOTA_STEP_EN,
        "6. Call `POST /internal/jd-review` (X-Internal-Key) with {posting{...}, poolStats{totalStudents, skills[{skillName, studentCount}], gpaQualifiedCount}, locale, promptVersion}, timeout AI_CALL_TIMEOUT_SECONDS.",
        "7. The AI service (modules/jd_review) returns findings and JD rewrite suggestions (BR-AI-INT-001).",
        "8. Transaction: INSERT AiAnalysis (Analysis_Type = JD_REVIEW, Job_Posting_ID, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status = DRAFT); INSERT one AiAnalysisItem per suggestion (Item_Type = MISSING_SKILL for scarce skills, REWRITE_TIP for JD edits, Item_Order, Content_Text).",
        "9. SET the cache and return 200. On AI failure the call returns ERR_AI_SERVICE_FALLBACK_ACTIVE; fallback data is the pool statistics table of step 3; core flows are unaffected (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 200, "message_vi": "Đã đánh giá JD.", "message_en": "Job description reviewed.",
        "data_example": {"analysisId": 9260, "postingId": 45, "score": 64.0, "summary": "Yêu cầu Kubernetes ít sinh viên đáp ứng; cân nhắc chuyển thành ưu tiên.",
                         "poolStats": {"totalStudents": 420, "gpaQualifiedCount": 310, "skills": [{"skillName": "Java", "studentCount": 190}, {"skillName": "Kubernetes", "studentCount": 12}]},
                         "scarceSkills": [{"skillName": "Kubernetes"}], "rewriteTips": [{"itemOrder": 1, "text": "Tách yêu cầu bắt buộc và ưu tiên."}],
                         "modelVersion": "gemini-2.0-flash", "promptVersion": "jd-review-v1", "reviewStatus": "DRAFT", "fromCache": False},
        "data_fields": [
            {"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."},
            {"name": "poolStats", "type": "object", "desc": "Số liệu tổng hợp mặt bằng ứng viên, không có dữ liệu cá nhân."},
            {"name": "scarceSkills[]", "type": "array", "desc": "Dòng MISSING_SKILL."},
            {"name": "rewriteTips[]", "type": "array", "desc": "Dòng REWRITE_TIP."},
        ],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT, _ERR_RATE, _ERR_FB, _ERR_AIUNAV],
    "db": [
        "SELECT JobPosting (Job_Posting_ID, Organization_ID, Posting_Title, Job_Description_Text, Requirement_Text, Minimum_Gpa, English_Requirement_Text, Quota_Count, Ojt_Term_ID, Updated_At)",
        "SELECT JobPosting_Skill (Skill_ID, Is_Required) JOIN Skill (Skill_Name)",
        "SELECT COUNT TermEnrollment (Enrollment_Status, Ojt_Term_ID) JOIN StudentProfile (Gpa_Value) -- số liệu tổng hợp",
        "SELECT COUNT CV_Skill (Skill_ID) JOIN CV (Deleted_At) JOIN TermEnrollment -- theo kỹ năng",
        "INSERT AiAnalysis (Analysis_Type, Job_Posting_ID, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text)",
        "REDIS GET/SET ai:jdreview:{postingId}:{postingUpdatedAtTicks}:{promptVersion}; INCR ratelimit:ai:{accountId}:{yyyyMMdd}",
    ],
    "ai_call": _ai("POST /internal/jd-review", 15, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE kèm bảng số liệu mặt bằng ứng viên tính bằng SQL; đơn vị vẫn đăng tin bình thường."),
}

# ======================================================================================== FN-AI-11 (PHASE2)
FN_DETAILS["FN-AI-11"] = {
    "created_by": THU,
    "description_vi": "Phase 2: đối chiếu công nghệ ghi trong CV với repository GitHub công khai của sinh viên để làm thông tin tham khảo bổ sung cho đơn vị; không dùng để loại ứng viên.",
    "description_en": "Phase 2: cross-checks technologies stated in the CV against the student's public GitHub repositories as supplementary reference for the organization; never used to reject candidates.",
    "preconditions": [
        "PRE-1. Người gọi có vai trò RECRUITER, thuộc đơn vị sở hữu tin của đơn.",
        "PRE-2. CV hoặc hồ sơ của đơn chứa đường dẫn repository GitHub công khai do sinh viên tự cung cấp (BR-AI-GIT-001).",
    ],
    "postconditions": ["POST-1. Một AiAnalysis (Analysis_Type = GITHUB_VERIFY, Application_ID, Review_Status = DRAFT) với các AiAnalysisItem (EVIDENCE_HIGHLIGHT) được lưu; không đổi đơn."],
    "request": {
        "content_type": "application/json", "params": [],
        "body": [{"name": "applicationId", "type": "integer", "required": True, "rule": "> 0; thuộc tin của đơn vị người gọi", "desc": "Mã đơn ứng tuyển cần đối chiếu."}],
        "example": {"applicationId": 3307},
    },
    "steps_vi": [
        "1. Xác thực JWT, kiểm tra đơn thuộc đơn vị người gọi (ERR_AUTH_CROSS_TENANT_ACCESS, ERR_NOT_FOUND) và giới hạn RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
        "2. Gọi `POST /internal/github-verify` (X-Internal-Key) với {cvSignedUrl, claimedSkills[]}, timeout GITHUB_VERIFY_TIMEOUT_SECONDS; AI-Service chỉ quét repository công khai và che PII (BR-AI-GIT-001, BR-AI-PII-001).",
        "3. INSERT AiAnalysis (Analysis_Type = GITHUB_VERIFY, Application_ID, Review_Status = DRAFT) và AiAnalysisItem (Item_Type = EVIDENCE_HIGHLIGHT, Content_Text nêu công nghệ và repository xác nhận hoặc không thấy bằng chứng; BR-AI-EVD-001). Không cache lâu vì repository thay đổi: khóa `ai:github:{applicationId}:{promptVersion}`.",
        "4. Trả 200. Quá thời gian hoặc GitHub giới hạn gọi: ERR_AI_SERVICE_FALLBACK_ACTIVE, không ảnh hưởng luồng cốt lõi (BR-AI-FLB-001).",
    ],
    "steps_en": [
        "1. Authenticate the JWT, check the application belongs to the caller's organization (ERR_AUTH_CROSS_TENANT_ACCESS, ERR_NOT_FOUND) and enforce RATE_LIMIT_AI_PER_DAY (BR-AUTH-008).",
        "2. Call `POST /internal/github-verify` (X-Internal-Key) with {cvSignedUrl, claimedSkills[]}, timeout GITHUB_VERIFY_TIMEOUT_SECONDS; the AI service scans public repositories only and masks PII (BR-AI-GIT-001, BR-AI-PII-001).",
        "3. INSERT AiAnalysis (Analysis_Type = GITHUB_VERIFY, Application_ID, Review_Status = DRAFT) and AiAnalysisItem (Item_Type = EVIDENCE_HIGHLIGHT, Content_Text stating the technology and the confirming repository or no evidence found; BR-AI-EVD-001). Short-lived cache only because repositories change: key `ai:github:{applicationId}:{promptVersion}`.",
        "4. Return 200. Timeout or GitHub rate limit: ERR_AI_SERVICE_FALLBACK_ACTIVE without affecting core flows (BR-AI-FLB-001).",
    ],
    "success": {
        "status": 200, "message_vi": "Đã đối chiếu GitHub.", "message_en": "GitHub cross-check completed.",
        "data_example": {"analysisId": 9300, "applicationId": 3307, "findings": [{"itemOrder": 1, "text": "Spring Boot: xác nhận trong repo public demo-shop."}], "reviewStatus": "DRAFT"},
        "data_fields": [{"name": "analysisId", "type": "integer", "desc": "AiAnalysis.Ai_Analysis_ID."}, {"name": "findings[]", "type": "array", "desc": "Dòng EVIDENCE_HIGHLIGHT."}],
    },
    "errors": [_ERR_VAL, _ERR_NF, _ERR_TENANT, _ERR_RATE, _ERR_FB, _ERR_AIUNAV],
    "db": [
        "SELECT Application (Application_ID, CV_ID, Job_Posting_ID) JOIN CV (Storage_Path)",
        "INSERT AiAnalysis (Analysis_Type = 'GITHUB_VERIFY', Application_ID, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status)",
        "INSERT AiAnalysisItem (Ai_Analysis_ID, Item_Type = 'EVIDENCE_HIGHLIGHT', Item_Order, Content_Text)",
    ],
    "ai_call": _ai("POST /internal/github-verify", 30, "Trả ERR_AI_SERVICE_FALLBACK_ACTIVE; nhà tuyển dụng xem GitHub thủ công."),
}
