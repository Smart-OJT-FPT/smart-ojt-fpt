# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module POST (FN-POST-01..07). Schema: master_spec/FN_SCHEMA.md."""

TAM = "Nguyễn Văn Minh Tâm"
THU = "Nguyễn Lê Kỳ Thư"
ANH = "Nguyễn Ngọc Anh"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


_PAGE = [
    {"name": "page", "in": "query", "type": "integer", "required": False, "rule": ">= 1, mặc định 1", "desc": "Số trang."},
    {"name": "pageSize", "in": "query", "type": "integer", "required": False, "rule": "1..100, mặc định 20", "desc": "Số dòng mỗi trang."},
]
_PAGING_FIELDS = [
    {"name": "page", "type": "integer", "desc": "Trang hiện tại."},
    {"name": "pageSize", "type": "integer", "desc": "Số dòng mỗi trang."},
    {"name": "totalItems", "type": "integer", "desc": "Tổng số bản ghi."},
    {"name": "totalPages", "type": "integer", "desc": "Tổng số trang."},
]

FN_DETAILS = {
    "FN-POST-01": {
        "created_by": ANH,
        "description_vi": "Tìm kiếm và lọc danh sách tin tuyển dụng OJT đang PUBLISHED, còn hạn và thuộc đơn vị đã APPROVED theo từ khóa, chuyên ngành, kỹ năng, hình thức làm việc và có trợ cấp.",
        "description_en": "Search and filter PUBLISHED, unexpired job postings from APPROVED organizations by keyword, major, skill, work mode, and allowance availability.",
        "preconditions": [
            "PRE-1. JWT hợp lệ với vai trò STUDENT (BR-AUTH-002).",
        ],
        "postconditions": [
            "POST-1. Chỉ trả về tin thuộc OjtTerm hiện tại (hoặc kỳ chỉ định) có Posting_Status = PUBLISHED, Deadline_At >= SYSDATETIME(), Organization.Approval_Status = APPROVED (BR-STU-SRC-001).",
        ],
        "request": {
            "content_type": "application/json",
            "params": _PAGE + [
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo tiêu đề tin hoặc tên đơn vị."},
                {"name": "majorId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Major_ID."},
                {"name": "skillId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Skill_ID."},
                {"name": "workMode", "in": "query", "type": "string", "required": False, "rule": "ONSITE | HYBRID | ONLINE", "desc": "Hình thức làm việc."},
                {"name": "hasAllowance", "in": "query", "type": "boolean", "required": False, "rule": "true | false", "desc": "Chỉ lọc tin có trợ cấp."},
                {"name": "onlyRemainingQuota", "in": "query", "type": "boolean", "required": False, "rule": "true | false", "desc": "Chỉ hiện tin còn chỉ tiêu > 0."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT với vai trò STUDENT.",
            "2. Kiểm tra tham số truy vấn (page, pageSize, workMode); sai trả ERR_VALIDATION.",
            "3. Truy vấn JobPosting JOIN Organization JOIN OjtTerm WHERE Posting_Status = 'PUBLISHED' AND Organization.Approval_Status = 'APPROVED' AND JobPosting.Deleted_At IS NULL AND Deadline_At >= SYSDATETIME() (BR-STU-SRC-001).",
            "4. Áp dụng bộ lọc keyword, Major_ID (JobPosting_Major), Skill_ID (JobPosting_Skill), Work_Mode, Has_Allowance.",
            "5. Với từng tin, tính remainingQuota = Quota_Count - COUNT(Offer có Offer_Status IN ('OFFERED', 'ACCEPTED') thuộc đơn của tin) (BR-STU-SRC-002).",
            "6. Nếu onlyRemainingQuota = true, lọc remainingQuota > 0; phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT with STUDENT role.",
            "2. Validate query parameters (page, pageSize, workMode); return ERR_VALIDATION if invalid.",
            "3. Query JobPosting joined with Organization and OjtTerm filtering Posting_Status = 'PUBLISHED', Approval_Status = 'APPROVED', Deleted_At IS NULL, and Deadline_At >= SYSDATETIME() (BR-STU-SRC-001).",
            "4. Apply optional keyword, majorId, skillId, workMode, and hasAllowance filters.",
            "5. Compute remainingQuota = Quota_Count - COUNT(held Offer in OFFERED/ACCEPTED) per posting (BR-STU-SRC-002).",
            "6. Apply onlyRemainingQuota if requested, paginate, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Tìm kiếm tin tuyển dụng thành công.",
            "message_en": "Job postings retrieved successfully.",
            "data_example": {
                "items": [
                    {
                        "postingId": 301,
                        "postingTitle": ".NET Backend Intern",
                        "organizationName": "FPT Software HCM",
                        "workMode": "ONSITE",
                        "hasAllowance": True,
                        "allowanceAmount": 3000000,
                        "quotaCount": 5,
                        "remainingQuota": 3,
                        "deadlineAt": "2026-12-20T23:59:59Z",
                    }
                ],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items", "type": "array<object>", "desc": "Danh sách tin tuyển dụng kèm remainingQuota."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số lọc hoặc phân trang không hợp lệ.", "Invalid filter or pagination parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
        ],
        "db": [
            "SELECT JobPosting, Organization, OjtTerm, JobPosting_Skill, Skill, JobPosting_Major, Major",
            "SELECT Offer (Offer_ID, Offer_Status) JOIN Application ON Offer.Application_ID = Application.Application_ID",
        ],
        "ai_call": None,
    },

    "FN-POST-02": {
        "created_by": ANH,
        "description_vi": "Lấy chi tiết đầy đủ một tin tuyển dụng theo postingId, kèm danh sách kỹ năng, ngành, chỉ tiêu còn lại, đếm ngược hạn nộp và trạng thái đã ứng tuyển của sinh viên.",
        "description_en": "Get full details of a job posting including skills, majors, computed remaining quota, deadline countdown, and student's application status.",
        "preconditions": [
            "PRE-1. JWT hợp lệ (STUDENT, RECRUITER sở hữu tin hoặc ADMIN) (BR-AUTH-002).",
        ],
        "postconditions": [
            "POST-1. Trả chi tiết tin và remainingQuota tính trực tiếp tại thời điểm truy vấn (BR-STU-SRC-002).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "postingId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "JobPosting.Job_Posting_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT; kiểm tra postingId > 0, sai trả ERR_VALIDATION.",
            "2. Truy vấn JobPosting JOIN Organization (Deleted_At IS NULL); không tồn tại trả ERR_NOT_FOUND.",
            "3. Kiểm tra quyền xem: nếu vai trò STUDENT chỉ được xem tin PUBLISHED và đơn vị APPROVED (khác trả ERR_NOT_FOUND); nếu RECRUITER chỉ xem tin của đơn vị mình (khác trả ERR_AUTH_CROSS_TENANT_ACCESS, BR-AUTH-004).",
            "4. Tải danh sách JobPosting_Skill + Skill và JobPosting_Major + Major.",
            "5. Tính remainingQuota = Quota_Count - COUNT(Offer IN ('OFFERED', 'ACCEPTED')) và deadlineRemainingSeconds (BR-STU-SRC-002).",
            "6. Nếu là STUDENT, kiểm tra xem sinh viên đã có Application cho tin này trong kỳ hiện tại chưa và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and validate postingId > 0.",
            "2. Load JobPosting with Organization (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "3. Enforce visibility: STUDENT sees PUBLISHED postings of APPROVED orgs; RECRUITER sees only their own org's postings (BR-AUTH-004).",
            "4. Load required/preferred skills and majors.",
            "5. Compute remainingQuota and deadline countdown (BR-STU-SRC-002).",
            "6. For STUDENT callers, include whether an Application already exists, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy chi tiết tin tuyển dụng thành công.",
            "message_en": "Job posting detail retrieved successfully.",
            "data_example": {
                "postingId": 301, "postingTitle": ".NET Backend Intern", "postingStatus": "PUBLISHED",
                "quotaCount": 5, "remainingQuota": 3, "deadlineAt": "2026-12-20T23:59:59Z",
                "workMode": "ONSITE", "weeklyHourCount": 40, "hasAllowance": True, "allowanceAmount": 3000000,
                "skills": [{"skillId": 1, "skillName": "C#", "isRequired": True}],
                "majors": [{"majorId": 1, "majorCode": "SE", "majorName": "Software Engineering"}],
                "hasApplied": False,
            },
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "Mã tin."},
                {"name": "postingTitle", "type": "string", "desc": "Tiêu đề vị trí."},
                {"name": "postingStatus", "type": "string", "desc": "Trạng thái tin."},
                {"name": "quotaCount", "type": "integer", "desc": "Tổng chỉ tiêu."},
                {"name": "remainingQuota", "type": "integer", "desc": "Chỉ tiêu còn lại."},
                {"name": "deadlineAt", "type": "string (ISO 8601)", "desc": "Hạn nộp hồ sơ."},
                {"name": "skills", "type": "array<object>", "desc": "Danh sách kỹ năng yêu cầu/ưu tiên."},
                {"name": "majors", "type": "array<object>", "desc": "Danh sách chuyên ngành phù hợp."},
                {"name": "hasApplied", "type": "boolean", "desc": "Sinh viên đã nộp vào tin này chưa."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "postingId không hợp lệ.", "Invalid postingId."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Recruiter truy cập tin nháp của đơn vị khác.", "Cross-organization access denied."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tin tuyển dụng.", "Job posting not found."),
        ],
        "db": [
            "SELECT JobPosting, Organization WHERE Job_Posting_ID = @postingId AND Deleted_At IS NULL",
            "SELECT JobPosting_Skill, Skill; SELECT JobPosting_Major, Major",
            "SELECT Offer, Application WHERE Job_Posting_ID = @postingId",
        ],
        "ai_call": None,
    },

    "FN-POST-03": {
        "created_by": ANH,
        "description_vi": "Recruiter tạo bản nháp tin tuyển dụng mới cho đơn vị đã được Admin phê duyệt, gắn danh sách chuyên ngành và kỹ năng từ danh mục chuẩn.",
        "description_en": "Create a new DRAFT job posting for an approved organization with standardized majors and skills.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER (BR-AUTH-004).",
            "PRE-2. Organization có Approval_Status = APPROVED (BR-REC-POS-001).",
        ],
        "postconditions": [
            "POST-1. Tạo bản ghi JobPosting với Posting_Status = DRAFT cùng các bản ghi JobPosting_Major, JobPosting_Skill.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "ojtTermId", "type": "integer", "required": True, "rule": "> 0; kỳ OJT đang mở", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "postingTitle", "type": "string", "required": True, "rule": "5..200 ký tự", "desc": "Tiêu đề vị trí."},
                {"name": "jobDescriptionText", "type": "string", "required": True, "rule": "20..5000 ký tự", "desc": "Mô tả công việc."},
                {"name": "requirementText", "type": "string", "required": True, "rule": "10..3000 ký tự", "desc": "Yêu cầu ứng viên."},
                {"name": "benefitText", "type": "string", "required": False, "rule": "Tối đa 2000 ký tự", "desc": "Quyền lợi."},
                {"name": "workMode", "type": "string", "required": True, "rule": "ONSITE | HYBRID | ONLINE", "desc": "Hình thức làm việc."},
                {"name": "workLocationText", "type": "string", "required": True, "rule": "5..300 ký tự", "desc": "Địa điểm làm việc."},
                {"name": "weeklyHourCount", "type": "integer", "required": True, "rule": "20..48", "desc": "Số giờ làm việc mỗi tuần."},
                {"name": "quotaCount", "type": "integer", "required": True, "rule": ">= 1", "desc": "Chỉ tiêu tuyển."},
                {"name": "deadlineAt", "type": "string (ISO 8601)", "required": True, "rule": "Sau thời điểm hiện tại", "desc": "Hạn chót nộp đơn."},
                {"name": "hasAllowance", "type": "boolean", "required": True, "rule": "true | false", "desc": "Có trợ cấp hay không."},
                {"name": "allowanceAmount", "type": "number", "required": False, "rule": ">= 0", "desc": "Mức trợ cấp (VNĐ/tháng)."},
                {"name": "minimumGpa", "type": "number", "required": False, "rule": "0.0..4.0 (thang 4)", "desc": "GPA tối thiểu."},
                {"name": "englishRequirementText", "type": "string", "required": False, "rule": "Tối đa 200 ký tự", "desc": "Yêu cầu ngoại ngữ."},
                {"name": "contactName", "type": "string", "required": True, "rule": "2..100 ký tự", "desc": "Tên người liên hệ."},
                {"name": "contactEmail", "type": "string", "required": True, "rule": "Email hợp lệ", "desc": "Email liên hệ."},
                {"name": "contactPhone", "type": "string", "required": False, "rule": "9..20 ký tự", "desc": "Số điện thoại liên hệ."},
                {"name": "majorIds", "type": "array<integer>", "required": True, "rule": "Ít nhất 1 Major_ID đang hoạt động", "desc": "Danh sách chuyên ngành."},
                {"name": "skills", "type": "array<object>", "required": True, "rule": "Mỗi phần tử {skillId, isRequired}", "desc": "Danh sách kỹ năng."},
            ],
            "example": {
                "ojtTermId": 3, "postingTitle": ".NET Backend Intern", "jobDescriptionText": "Phát triển REST API bằng ASP.NET Core 8...",
                "requirementText": "Nắm vững C#, SQL Server...", "workMode": "ONSITE", "workLocationText": "TP. Thủ Đức",
                "weeklyHourCount": 40, "quotaCount": 5, "deadlineAt": "2026-12-20T23:59:59Z", "hasAllowance": True,
                "allowanceAmount": 3000000, "contactName": "Trần Minh Quân", "contactEmail": "quantm@fpt.com",
                "majorIds": [1], "skills": [{"skillId": 1, "isRequired": True}],
            },
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra vai trò RECRUITER và Organization.Approval_Status = APPROVED (không đạt trả ERR_ORG_NOT_APPROVED, BR-REC-POS-001).",
            "2. Kiểm tra dữ liệu đầu vào: deadlineAt > Now(), quotaCount >= 1, Major_ID và Skill_ID tồn tại và Is_Active = 1 (BR-REC-POS-003, BR-ADM-CAT-001); sai trả ERR_VALIDATION.",
            "3. Mở transaction: INSERT JobPosting (Posting_Status = DRAFT), INSERT các dòng JobPosting_Major và JobPosting_Skill.",
            "4. Commit transaction và trả 201 với postingId và postingStatus = DRAFT.",
        ],
        "steps_en": [
            "1. Authenticate JWT, verify RECRUITER role and Organization.Approval_Status = APPROVED (else ERR_ORG_NOT_APPROVED, BR-REC-POS-001).",
            "2. Validate fields, deadlineAt > Now(), quotaCount >= 1, and active Major/Skill IDs (BR-REC-POS-003, BR-ADM-CAT-001).",
            "3. Within a transaction: INSERT JobPosting (DRAFT), JobPosting_Major, and JobPosting_Skill.",
            "4. Commit and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Tạo bản nháp tin tuyển dụng thành công.",
            "message_en": "Job posting draft created successfully.",
            "data_example": {"postingId": 305, "postingStatus": "DRAFT"},
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "Mã tin tuyển dụng vừa tạo."},
                {"name": "postingStatus", "type": "string", "desc": "Luôn là DRAFT."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu tin hoặc danh mục ngành/kỹ năng không hợp lệ.", "Invalid posting data or inactive catalog IDs."),
            _e("ERR_ORG_NOT_APPROVED", "Đơn vị chưa được phê duyệt nên không thể tạo tin.", "Organization is not approved."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
        ],
        "db": [
            "SELECT Organization (Approval_Status) WHERE Organization_ID = @orgId",
            "SELECT OjtTerm WHERE Ojt_Term_ID = @termId; SELECT Major, Skill WHERE Is_Active = 1",
            "INSERT JobPosting, INSERT JobPosting_Major, INSERT JobPosting_Skill",
        ],
        "ai_call": None,
    },

    "FN-POST-04": {
        "created_by": ANH,
        "description_vi": "Cập nhật nội dung tin tuyển dụng của đơn vị mình. Nếu tin đang PUBLISHED và bật cờ POSTING_REQUIRES_ADMIN_APPROVAL, chỉnh sửa các trường trọng yếu sẽ chuyển về PENDING_APPROVAL.",
        "description_en": "Update a job posting owned by the caller's organization. Modifying key fields on a PUBLISHED posting reverts it to PENDING_APPROVAL when Admin approval is enabled.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Organization có Approval_Status = APPROVED.",
        ],
        "postconditions": [
            "POST-1. Cập nhật JobPosting, đồng bộ lại JobPosting_Major và JobPosting_Skill.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "postingId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "JobPosting.Job_Posting_ID."},
            ],
            "body": [
                {"name": "postingTitle", "type": "string", "required": True, "rule": "5..200 ký tự", "desc": "Tiêu đề vị trí."},
                {"name": "jobDescriptionText", "type": "string", "required": True, "rule": "20..5000 ký tự", "desc": "Mô tả công việc."},
                {"name": "requirementText", "type": "string", "required": True, "rule": "10..3000 ký tự", "desc": "Yêu cầu."},
                {"name": "benefitText", "type": "string", "required": False, "rule": "Tối đa 2000 ký tự", "desc": "Quyền lợi."},
                {"name": "workMode", "type": "string", "required": True, "rule": "ONSITE | HYBRID | ONLINE", "desc": "Hình thức làm việc."},
                {"name": "workLocationText", "type": "string", "required": True, "rule": "5..300 ký tự", "desc": "Địa điểm."},
                {"name": "weeklyHourCount", "type": "integer", "required": True, "rule": "20..48", "desc": "Giờ làm/tuần."},
                {"name": "quotaCount", "type": "integer", "required": True, "rule": ">= số Offer giữ chỗ hiện tại", "desc": "Chỉ tiêu tuyển."},
                {"name": "deadlineAt", "type": "string (ISO 8601)", "required": True, "rule": "Hợp lệ", "desc": "Hạn nộp."},
                {"name": "majorIds", "type": "array<integer>", "required": True, "rule": "Ít nhất 1 Major_ID", "desc": "Danh sách chuyên ngành."},
                {"name": "skills", "type": "array<object>", "required": True, "rule": "{skillId, isRequired}", "desc": "Danh sách kỹ năng."},
            ],
            "example": {"postingTitle": ".NET Backend Intern (Updated)", "quotaCount": 6, "workMode": "HYBRID"},
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra đơn vị đã APPROVED (ERR_ORG_NOT_APPROVED nếu chưa).",
            "2. Đọc JobPosting theo postingId; không có trả ERR_NOT_FOUND; khác Organization_ID trả ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004).",
            "3. Không cho giảm Quota_Count nhỏ hơn số Offer đang OFFERED/ACCEPTED (BR-REC-POS-002); vi phạm trả ERR_CONFLICT.",
            "4. Đọc SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL; nếu tin đang PUBLISHED và bật cờ duyệt khi sửa nội dung chính, chuyển Posting_Status sang PENDING_APPROVAL (BR-ADM-POS-001).",
            "5. Cập nhật JobPosting, xóa và ghi lại JobPosting_Major, JobPosting_Skill trong transaction. Trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and confirm organization is APPROVED (ERR_ORG_NOT_APPROVED otherwise).",
            "2. Load JobPosting; return ERR_NOT_FOUND if absent or ERR_AUTH_CROSS_TENANT_ACCESS if owned by another org (BR-AUTH-004).",
            "3. Ensure Quota_Count >= active held offers (BR-REC-POS-002), else ERR_CONFLICT.",
            "4. Check POSTING_REQUIRES_ADMIN_APPROVAL; transition PUBLISHED to PENDING_APPROVAL if required (BR-ADM-POS-001).",
            "5. Update JobPosting and replace JobPosting_Major/JobPosting_Skill in a transaction. Return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật tin tuyển dụng thành công.",
            "message_en": "Job posting updated successfully.",
            "data_example": {"postingId": 305, "postingStatus": "DRAFT", "updatedAt": "2026-12-02T11:00:00Z"},
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "Mã tin."},
                {"name": "postingStatus", "type": "string", "desc": "Trạng thái tin sau cập nhật."},
                {"name": "updatedAt", "type": "string (ISO 8601)", "desc": "Thời điểm cập nhật."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu cập nhật không hợp lệ.", "Invalid posting payload."),
            _e("ERR_ORG_NOT_APPROVED", "Đơn vị chưa được phê duyệt.", "Organization is not approved."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Tin thuộc đơn vị khác.", "Posting belongs to another organization."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tin tuyển dụng.", "Posting not found."),
            _e("ERR_CONFLICT", "Chỉ tiêu mới nhỏ hơn số Offer đang giữ chỗ.", "New quota is lower than currently held offers."),
        ],
        "db": [
            "SELECT JobPosting WHERE Job_Posting_ID = @postingId AND Deleted_At IS NULL",
            "SELECT COUNT(*) FROM Offer JOIN Application WHERE Job_Posting_ID = @postingId AND Offer_Status IN ('OFFERED', 'ACCEPTED')",
            "UPDATE JobPosting; DELETE/INSERT JobPosting_Major, JobPosting_Skill",
        ],
        "ai_call": None,
    },

    "FN-POST-05": {
        "created_by": ANH,
        "description_vi": "Gửi duyệt hoặc công bố tin tuyển dụng từ trạng thái DRAFT: chuyển sang PENDING_APPROVAL nếu POSTING_REQUIRES_ADMIN_APPROVAL = true, ngược lại chuyển thẳng sang PUBLISHED.",
        "description_en": "Submit for Admin approval or directly publish a DRAFT job posting depending on POSTING_REQUIRES_ADMIN_APPROVAL.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Organization có Approval_Status = APPROVED (BR-ADM-ORG-001).",
            "PRE-3. Tin ở trạng thái DRAFT, có Deadline_At > Now(), Quota_Count >= 1.",
        ],
        "postconditions": [
            "POST-1. Posting_Status chuyển thành PENDING_APPROVAL hoặc PUBLISHED (nếu công bố thẳng thì gán Published_At = SYSDATETIME()).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "postingId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "JobPosting.Job_Posting_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra quyền sở hữu tin (BR-AUTH-004) và Organization.Approval_Status = APPROVED (ERR_ORG_NOT_APPROVED).",
            "2. Kiểm tra Posting_Status = DRAFT; khác DRAFT trả ERR_STATE_INVALID_TRANSITION.",
            "3. Kiểm tra Deadline_At > SYSDATETIME() và Quota_Count >= 1 (BR-REC-POS-002); không đạt trả ERR_POS_EXPIRED_OR_NO_QUOTA.",
            "4. Kiểm tra OjtTerm chưa kết thúc (Ends_At >= SYSDATETIME()) (BR-ADM-TRM-002).",
            "5. Đọc SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL: nếu true đặt Posting_Status = PENDING_APPROVAL; nếu false đặt PUBLISHED và Published_At = SYSDATETIME() (BR-ADM-POS-001).",
            "6. Trả 200 với trạng thái mới.",
        ],
        "steps_en": [
            "1. Authenticate JWT, verify ownership (BR-AUTH-004) and Organization.Approval_Status = APPROVED (else ERR_ORG_NOT_APPROVED).",
            "2. Check Posting_Status = DRAFT; otherwise return ERR_STATE_INVALID_TRANSITION.",
            "3. Verify Deadline_At > SYSDATETIME() and Quota_Count >= 1 (BR-REC-POS-002); else return ERR_POS_EXPIRED_OR_NO_QUOTA.",
            "4. Check term validity per BR-ADM-TRM-002.",
            "5. Read POSTING_REQUIRES_ADMIN_APPROVAL: transition to PENDING_APPROVAL if true, else PUBLISHED with Published_At = SYSDATETIME() (BR-ADM-POS-001).",
            "6. Return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Đã gửi duyệt / công bố tin tuyển dụng.",
            "message_en": "Job posting submitted/published successfully.",
            "data_example": {"postingId": 305, "postingStatus": "PENDING_APPROVAL"},
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "Mã tin."},
                {"name": "postingStatus", "type": "string", "desc": "PENDING_APPROVAL hoặc PUBLISHED."},
            ],
        },
        "errors": [
            _e("ERR_ORG_NOT_APPROVED", "Đơn vị chưa được duyệt.", "Organization is not approved."),
            _e("ERR_STATE_INVALID_TRANSITION", "Tin không ở trạng thái DRAFT.", "Posting is not in DRAFT status."),
            _e("ERR_POS_EXPIRED_OR_NO_QUOTA", "Hạn nộp đã qua hoặc chỉ tiêu không hợp lệ.", "Deadline has passed or quota is invalid."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tin tuyển dụng.", "Posting not found."),
        ],
        "db": [
            "SELECT JobPosting, Organization, OjtTerm WHERE Job_Posting_ID = @postingId AND Deleted_At IS NULL",
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'POSTING_REQUIRES_ADMIN_APPROVAL'",
            "UPDATE JobPosting SET Posting_Status, Published_At, Updated_At WHERE Job_Posting_ID = @postingId",
        ],
        "ai_call": None,
    },

    "FN-POST-06": {
        "created_by": ANH,
        "description_vi": "Recruiter chủ động đóng tin tuyển dụng đang mở (PUBLISHED hoặc PENDING_APPROVAL) để ngừng nhận đơn mới.",
        "description_en": "Manually close an active job posting to stop accepting new student applications.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị sở hữu tin (BR-AUTH-004).",
            "PRE-2. Tin ở trạng thái PUBLISHED hoặc PENDING_APPROVAL.",
        ],
        "postconditions": [
            "POST-1. Posting_Status chuyển thành CLOSED, Closed_At = SYSDATETIME(); các đơn đã nộp trước đó tiếp tục xử lý bình thường (BR-REC-POS-004).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "postingId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "JobPosting.Job_Posting_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT và kiểm tra quyền sở hữu tin (BR-AUTH-004).",
            "2. Đọc JobPosting; không có trả ERR_NOT_FOUND; khác đơn vị trả ERR_AUTH_CROSS_TENANT_ACCESS.",
            "3. Nếu Posting_Status đã là CLOSED hoặc DRAFT không hợp lệ đóng, trả ERR_STATE_INVALID_TRANSITION.",
            "4. UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME() (BR-REC-POS-004).",
            "5. Trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and verify posting ownership (BR-AUTH-004).",
            "2. Load JobPosting; return ERR_NOT_FOUND or ERR_AUTH_CROSS_TENANT_ACCESS if unauthorized.",
            "3. Reject invalid source status with ERR_STATE_INVALID_TRANSITION.",
            "4. UPDATE JobPosting to CLOSED with Closed_At = SYSDATETIME() (BR-REC-POS-004).",
            "5. Return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Đóng tin tuyển dụng thành công.",
            "message_en": "Job posting closed successfully.",
            "data_example": {"postingId": 305, "postingStatus": "CLOSED", "closedAt": "2026-12-02T14:00:00Z"},
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "Mã tin."},
                {"name": "postingStatus", "type": "string", "desc": "CLOSED."},
                {"name": "closedAt", "type": "string (ISO 8601)", "desc": "Thời điểm đóng tin."},
            ],
        },
        "errors": [
            _e("ERR_STATE_INVALID_TRANSITION", "Không thể đóng tin từ trạng thái hiện tại.", "Cannot close posting from current status."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Tin thuộc đơn vị khác.", "Posting belongs to another organization."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tin tuyển dụng.", "Posting not found."),
        ],
        "db": [
            "SELECT JobPosting (Job_Posting_ID, Organization_ID, Posting_Status) WHERE Job_Posting_ID = @postingId AND Deleted_At IS NULL",
            "UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME()",
        ],
        "ai_call": None,
    },

    "FN-POST-07": {
        "created_by": ANH,
        "description_vi": "Lấy danh sách các tin tuyển dụng của đơn vị tiếp nhận hiện tại kèm số lượng ứng viên và chỉ tiêu còn lại.",
        "description_en": "List all job postings belonging to the caller's organization with applicant counts and remaining quota.",
        "preconditions": [
            "PRE-1. JWT hợp lệ, vai trò RECRUITER thuộc đơn vị (BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Trả danh sách tin của đúng đơn vị đó, phân trang.",
        ],
        "request": {
            "content_type": "application/json",
            "params": _PAGE + [
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "DRAFT | PENDING_APPROVAL | PUBLISHED | CLOSED", "desc": "Lọc theo trạng thái."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, lấy Organization_ID từ OrganizationMember của người gọi (BR-AUTH-004).",
            "2. Truy vấn JobPosting WHERE Organization_ID = @orgId AND Deleted_At IS NULL (lọc Posting_Status nếu có).",
            "3. Tính tổng số Application và remainingQuota cho từng tin, sắp xếp Updated_At giảm dần.",
            "4. Phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT and resolve caller Organization_ID (BR-AUTH-004).",
            "2. Query JobPosting for @orgId with Deleted_At IS NULL and optional status filter.",
            "3. Aggregate application counts and remainingQuota per posting ordered by Updated_At DESC.",
            "4. Paginate and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách tin của đơn vị thành công.",
            "message_en": "Organization job postings retrieved successfully.",
            "data_example": {
                "items": [{"postingId": 301, "postingTitle": ".NET Backend Intern", "postingStatus": "PUBLISHED", "quotaCount": 5, "remainingQuota": 3, "applicationCount": 12}],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items", "type": "array<object>", "desc": "Danh sách tin của đơn vị."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số truy vấn không hợp lệ.", "Invalid query parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập.", "Unauthorized."),
        ],
        "db": [
            "SELECT JobPosting WHERE Organization_ID = @orgId AND Deleted_At IS NULL",
            "SELECT Application, Offer WHERE Job_Posting_ID IN (...)",
        ],
        "ai_call": None,
    },
}
