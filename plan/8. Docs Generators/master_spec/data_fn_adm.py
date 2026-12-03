# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module ADM (FN-ADM-01..26). Schema: master_spec/FN_SCHEMA.md."""

TAM = "Nguyễn Văn Minh Tâm"
THU = "Nguyễn Lê Kỳ Thư"
ANH = "Nguyễn Ngọc Anh"
DUONG = "Quách Thế Dương"


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


_AUTH_ADMIN = "PRE-1. Yêu cầu JWT hợp lệ (Authorization: Bearer), tài khoản ở trạng thái ACTIVE và có Account_Role = ADMIN (BR-AUTH-002)."
_AUTH_ALL = "PRE-1. Yêu cầu JWT hợp lệ (Authorization: Bearer), tài khoản ở trạng thái ACTIVE (STUDENT, RECRUITER hoặc ADMIN) (BR-AUTH-002)."
_PAGE = [
    {"name": "page", "in": "query", "type": "integer", "required": False, "rule": ">= 1, mặc định 1", "desc": "Số trang."},
    {"name": "pageSize", "in": "query", "type": "integer", "required": False, "rule": "1..100, mặc định 20", "desc": "Số dòng mỗi trang."},
]
_PAGING_FIELDS = [
    {"name": "page", "type": "integer", "desc": "Trang hiện tại."},
    {"name": "pageSize", "type": "integer", "desc": "Số dòng mỗi trang."},
    {"name": "totalItems", "type": "integer", "desc": "Tổng số bản ghi thỏa bộ lọc."},
    {"name": "totalPages", "type": "integer", "desc": "Tổng số trang."},
]

FN_DETAILS = {
    # ------------------------------------------------------------------ FN-ADM-01
    "FN-ADM-01": {
        "created_by": THU,
        "description_vi": "Quản trị viên Phòng QHDN xem danh sách các đơn vị tiếp nhận thực tập có phân trang, hỗ trợ lọc theo trạng thái duyệt và tìm kiếm theo tên đơn vị để xử lý phê duyệt.",
        "description_en": "An Admin retrieves a paged list of host organizations, with optional filtering by approval status and keyword search on organization name.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "PENDING | APPROVED | REJECTED | SUSPENDED", "desc": "Lọc theo Organization.Approval_Status."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo Organization_Name hoặc Industry_Field."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT, kiểm tra Account_Role = ADMIN và Account_Status = ACTIVE (BR-AUTH-002); sai vai trò trả ERR_FORBIDDEN.",
            "2. Kiểm tra tham số page, pageSize, status (thuộc tập PENDING, APPROVED, REJECTED, SUSPENDED) và keyword; sai trả ERR_VALIDATION.",
            "3. Truy vấn Organization (Deleted_At IS NULL) LEFT JOIN OrganizationMember (Member_Role = 'OWNER', Deleted_At IS NULL) để lấy thông tin người đại diện và đếm số thành viên đang hoạt động (Is_Active = 1).",
            "4. Áp dụng bộ lọc Approval_Status và keyword nếu có; ưu tiên sắp xếp đơn vị PENDING lên đầu hoặc theo Created_At giảm dần (BR-ADM-ORG-001).",
            "5. Phân trang OFFSET/FETCH và trả 200 với {items, page, pageSize, totalItems, totalPages}.",
        ],
        "steps_en": [
            "1. Authenticate JWT and require Account_Role = ADMIN and Account_Status = ACTIVE (BR-AUTH-002); otherwise return ERR_FORBIDDEN.",
            "2. Validate page, pageSize, status (PENDING, APPROVED, REJECTED, SUSPENDED) and keyword; return ERR_VALIDATION on invalid input.",
            "3. Query Organization (Deleted_At IS NULL) LEFT JOIN OrganizationMember (Member_Role = 'OWNER', Deleted_At IS NULL) to include owner details and active member counts (Is_Active = 1).",
            "4. Apply Approval_Status and keyword filters if provided; order with PENDING organizations prioritized or by Created_At descending (BR-ADM-ORG-001).",
            "5. Paginate with OFFSET/FETCH and return 200 with {items, page, pageSize, totalItems, totalPages}.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách đơn vị tiếp nhận thành công.",
            "message_en": "Organizations retrieved successfully.",
            "data_example": {
                "items": [{
                    "organizationId": 14,
                    "organizationName": "Công ty TNHH Công nghệ ABC",
                    "industryField": "Software Engineering",
                    "approvalStatus": "PENDING",
                    "ownerEmail": "hr@abc-tech.vn",
                    "activeMemberCount": 1,
                    "createdAt": "2026-12-01T08:00:00Z",
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].organizationId", "type": "integer", "desc": "Organization.Organization_ID."},
                {"name": "items[].organizationName", "type": "string", "desc": "Organization.Organization_Name."},
                {"name": "items[].industryField", "type": "string | null", "desc": "Organization.Industry_Field."},
                {"name": "items[].approvalStatus", "type": "string", "desc": "PENDING, APPROVED, REJECTED hoặc SUSPENDED."},
                {"name": "items[].ownerEmail", "type": "string | null", "desc": "Email của OrganizationMember có Member_Role = OWNER."},
                {"name": "items[].activeMemberCount", "type": "integer", "desc": "Số thành viên có Is_Active = 1."},
                {"name": "items[].createdAt", "type": "string (ISO 8601)", "desc": "Organization.Created_At."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số phân trang hoặc status không hợp lệ.", "Invalid paging parameters or status."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT Organization (Organization_ID, Organization_Name, Industry_Field, Approval_Status, Created_At, Deleted_At)",
            "LEFT JOIN OrganizationMember (Email, Member_Role, Is_Active, Deleted_At) WHERE Organization_ID",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-02
    "FN-ADM-02": {
        "created_by": THU,
        "description_vi": "Quản trị viên phê duyệt, từ chối hoặc đình chỉ đơn vị tiếp nhận. Khi duyệt sẽ kích hoạt tài khoản đại diện đang PENDING; khi từ chối hoặc đình chỉ bắt buộc ghi lý do và tự động đóng các tin tuyển dụng đang mở của đơn vị.",
        "description_en": "An Admin approves, rejects, or suspends a host organization. Approving activates PENDING member accounts; rejecting or suspending requires a reason and automatically closes open job postings of that organization.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Organization tồn tại và chưa bị xóa mềm (Deleted_At IS NULL).",
        ],
        "postconditions": [
            "POST-1. Organization.Approval_Status, Approved_By_Account_ID, Approved_At và Rejection_Reason (nếu từ chối/đình chỉ) được cập nhật (BR-ADM-ORG-001, BR-ADM-ORG-002).",
            "POST-2. Nếu APPROVED: tài khoản Account liên kết đang PENDING chuyển sang ACTIVE (hoặc từ LOCKED do đình chỉ về ACTIVE).",
            "POST-3. Nếu REJECTED hoặc SUSPENDED: mọi JobPosting của đơn vị ở PENDING_APPROVAL hoặc PUBLISHED chuyển sang CLOSED, Closed_At = SYSDATETIME(); tài khoản liên kết chuyển sang LOCKED và thu hồi phiên Redis; gửi email thông báo qua IEmailSender.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "organizationId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã đơn vị tiếp nhận (Organization.Organization_ID)."},
            ],
            "body": [
                {"name": "status", "in": "body", "type": "string", "required": True, "rule": "APPROVED | REJECTED | SUSPENDED", "desc": "Trạng thái duyệt đích."},
                {"name": "reason", "in": "body", "type": "string", "required": False, "rule": "Bắt buộc (1..500 ký tự) khi status là REJECTED hoặc SUSPENDED", "desc": "Lý do từ chối hoặc đình chỉ (Organization.Rejection_Reason)."},
            ],
            "example": {"status": "APPROVED", "reason": None},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN; kiểm tra organizationId > 0, status thuộc {APPROVED, REJECTED, SUSPENDED}; nếu REJECTED hoặc SUSPENDED mà reason rỗng hoặc > 500 ký tự trả ERR_VALIDATION (BR-ADM-ORG-002).",
            "2. Đọc SystemConfig ORG_REQUIRES_ADMIN_APPROVAL để ghi nhận chính sách duyệt hiện hành.",
            "3. Mở transaction; SELECT Organization WITH (UPDLOCK) theo Organization_ID (Deleted_At IS NULL); không có trả ERR_NOT_FOUND.",
            "4. Kiểm tra chuyển trạng thái hợp lệ: PENDING -> APPROVED/REJECTED; APPROVED -> SUSPENDED; SUSPENDED -> APPROVED. Chuyển không hợp lệ (ví dụ REJECTED -> APPROVED hoặc giữ nguyên trạng thái hiện tại) trả ERR_STATE_INVALID_TRANSITION (BR-ADM-ORG-001).",
            "5. UPDATE Organization SET Approval_Status = @status, Approved_By_Account_ID = @adminAccountId, Approved_At = SYSDATETIME(), Rejection_Reason = (@status = 'APPROVED' ? NULL : @reason), Updated_At = SYSDATETIME().",
            "6. Nếu status = APPROVED: UPDATE Account SET Account_Status = 'ACTIVE', Lock_Reason = NULL, Updated_At = SYSDATETIME() cho các Account gắn qua OrganizationMember (Account_Status IN ('PENDING', 'LOCKED')).",
            "7. Nếu status IN ('REJECTED', 'SUSPENDED'): (a) UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME() WHERE Organization_ID = @orgId AND Posting_Status IN ('PENDING_APPROVAL', 'PUBLISHED') (BR-ADM-ORG-002); (b) UPDATE Account SET Account_Status = 'LOCKED', Lock_Reason = @reason WHERE Account_ID IN (OrganizationMember của đơn vị); (c) xóa khóa Redis auth:refresh:{accountId}:* để thu hồi phiên.",
            "8. Commit transaction; gọi IEmailSender gửi email thông báo kết quả duyệt/từ chối/đình chỉ tới email đại diện đơn vị (Gmail SMTP). Trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT; validate organizationId > 0 and status in {APPROVED, REJECTED, SUSPENDED}; when REJECTED or SUSPENDED require non-empty reason (<= 500 chars), else return ERR_VALIDATION (BR-ADM-ORG-002).",
            "2. Read SystemConfig ORG_REQUIRES_ADMIN_APPROVAL for the active approval policy.",
            "3. Open a transaction; SELECT Organization WITH (UPDLOCK) by Organization_ID (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "4. Enforce valid transitions: PENDING -> APPROVED/REJECTED; APPROVED -> SUSPENDED; SUSPENDED -> APPROVED. Invalid transitions return ERR_STATE_INVALID_TRANSITION (BR-ADM-ORG-001).",
            "5. UPDATE Organization SET Approval_Status = @status, Approved_By_Account_ID = @adminAccountId, Approved_At = SYSDATETIME(), Rejection_Reason = (@status = 'APPROVED' ? NULL : @reason), Updated_At = SYSDATETIME().",
            "6. When APPROVED: UPDATE linked Account rows (via OrganizationMember) from PENDING or LOCKED to ACTIVE and clear Lock_Reason.",
            "7. When REJECTED or SUSPENDED: (a) UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME() for all PENDING_APPROVAL/PUBLISHED postings of the organization (BR-ADM-ORG-002); (b) UPDATE linked Account rows to Account_Status = 'LOCKED' with Lock_Reason = @reason; (c) delete Redis keys auth:refresh:{accountId}:* to revoke active sessions.",
            "8. Commit the transaction; send notification email via IEmailSender (Gmail SMTP) to the organization representative. Return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật trạng thái đơn vị tiếp nhận thành công.",
            "message_en": "Organization status updated successfully.",
            "data_example": {
                "organizationId": 14,
                "approvalStatus": "APPROVED",
                "approvedAt": "2026-12-02T09:00:00Z",
                "closedPostingCount": 0,
            },
            "data_fields": [
                {"name": "organizationId", "type": "integer", "desc": "Organization.Organization_ID."},
                {"name": "approvalStatus", "type": "string", "desc": "Trạng thái duyệt mới."},
                {"name": "approvedAt", "type": "string (ISO 8601)", "desc": "Organization.Approved_At."},
                {"name": "closedPostingCount", "type": "integer", "desc": "Số tin tuyển dụng bị đóng tự động khi từ chối/đình chỉ."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu không hợp lệ hoặc thiếu lý do khi từ chối/đình chỉ.", "Invalid input or missing reason for rejection/suspension."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy đơn vị tiếp nhận.", "Organization not found."),
            _e("ERR_STATE_INVALID_TRANSITION", "Không thể chuyển từ trạng thái duyệt hiện tại sang trạng thái yêu cầu.", "Invalid Approval_Status transition."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'ORG_REQUIRES_ADMIN_APPROVAL'",
            "SELECT Organization (Organization_ID, Approval_Status) WITH (UPDLOCK) WHERE Organization_ID = @orgId AND Deleted_At IS NULL",
            "UPDATE Organization SET Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason, Updated_At",
            "SELECT OrganizationMember (Account_ID, Email) WHERE Organization_ID = @orgId AND Deleted_At IS NULL",
            "UPDATE Account SET Account_Status, Lock_Reason, Updated_At WHERE Account_ID IN (...)",
            "UPDATE JobPosting SET Posting_Status = 'CLOSED', Closed_At = SYSDATETIME(), Updated_At = SYSDATETIME() WHERE Organization_ID = @orgId AND Posting_Status IN ('PENDING_APPROVAL','PUBLISHED')",
            "Redis DEL auth:refresh:{accountId}:* (khi REJECTED/SUSPENDED)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-03
    "FN-ADM-03": {
        "created_by": THU,
        "description_vi": "Quản trị viên xem danh sách tin tuyển dụng cần kiểm duyệt hoặc toàn bộ tin theo trạng thái, đơn vị và kỳ OJT.",
        "description_en": "An Admin retrieves a paged list of job postings (defaulting to PENDING_APPROVAL) filtered by status, organization, or OJT term for moderation.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "DRAFT | PENDING_APPROVAL | PUBLISHED | CLOSED; mặc định PENDING_APPROVAL", "desc": "Lọc theo JobPosting.Posting_Status."},
                {"name": "organizationId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Organization_ID."},
                {"name": "termId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Ojt_Term_ID."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo Posting_Title hoặc Organization_Name."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra các tham số lọc (page, pageSize, status, organizationId, termId); sai trả ERR_VALIDATION.",
            "2. Đọc SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL để đính kèm thông tin chế độ duyệt tin hiện hành (BR-ADM-POS-001).",
            "3. Truy vấn JobPosting JOIN Organization ON JobPosting.Organization_ID = Organization.Organization_ID WHERE JobPosting.Deleted_At IS NULL; áp dụng các bộ lọc status, organizationId, termId, keyword.",
            "4. Sắp xếp theo Updated_At giảm dần, phân trang OFFSET/FETCH và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate filter parameters (page, pageSize, status, organizationId, termId); return ERR_VALIDATION on invalid input.",
            "2. Read SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL to return the active moderation flag (BR-ADM-POS-001).",
            "3. Query JobPosting JOIN Organization WHERE JobPosting.Deleted_At IS NULL applying status, organizationId, termId, and keyword filters.",
            "4. Order by Updated_At descending, paginate with OFFSET/FETCH, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách tin tuyển dụng cần duyệt thành công.",
            "message_en": "Job postings for admin review retrieved successfully.",
            "data_example": {
                "requiresAdminApproval": True,
                "items": [{
                    "postingId": 305,
                    "postingTitle": ".NET Backend Intern",
                    "organizationId": 14,
                    "organizationName": "Công ty TNHH Công nghệ ABC",
                    "organizationApprovalStatus": "APPROVED",
                    "ojtTermId": 3,
                    "quotaCount": 5,
                    "deadlineAt": "2026-12-20T23:59:59Z",
                    "postingStatus": "PENDING_APPROVAL",
                    "updatedAt": "2026-12-02T08:10:00Z",
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "requiresAdminApproval", "type": "boolean", "desc": "Giá trị SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL."},
                {"name": "items[].postingId", "type": "integer", "desc": "JobPosting.Job_Posting_ID."},
                {"name": "items[].postingTitle", "type": "string", "desc": "JobPosting.Posting_Title."},
                {"name": "items[].organizationId", "type": "integer", "desc": "Organization.Organization_ID."},
                {"name": "items[].organizationName", "type": "string", "desc": "Organization.Organization_Name."},
                {"name": "items[].organizationApprovalStatus", "type": "string", "desc": "Organization.Approval_Status."},
                {"name": "items[].ojtTermId", "type": "integer", "desc": "JobPosting.Ojt_Term_ID."},
                {"name": "items[].quotaCount", "type": "integer", "desc": "JobPosting.Quota_Count."},
                {"name": "items[].deadlineAt", "type": "string (ISO 8601)", "desc": "JobPosting.Deadline_At."},
                {"name": "items[].postingStatus", "type": "string", "desc": "JobPosting.Posting_Status."},
                {"name": "items[].updatedAt", "type": "string (ISO 8601)", "desc": "JobPosting.Updated_At."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số truy vấn hoặc status không hợp lệ.", "Invalid query parameters or status."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'POSTING_REQUIRES_ADMIN_APPROVAL'",
            "SELECT JobPosting (Job_Posting_ID, Posting_Title, Ojt_Term_ID, Quota_Count, Deadline_At, Posting_Status, Updated_At) JOIN Organization (Organization_ID, Organization_Name, Approval_Status)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-04
    "FN-ADM-04": {
        "created_by": THU,
        "description_vi": "Quản trị viên phê duyệt tin tuyển dụng từ PENDING_APPROVAL sang PUBLISHED để hiển thị cho sinh viên, hoặc từ chối trả tin về DRAFT kèm lý do để đơn vị chỉnh sửa.",
        "description_en": "An Admin approves a PENDING_APPROVAL job posting to PUBLISHED so students can view it, or rejects it back to DRAFT with a reason for revision.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. JobPosting tồn tại (Deleted_At IS NULL) và đang ở trạng thái PENDING_APPROVAL (BR-ADM-POS-001).",
        ],
        "postconditions": [
            "POST-1. Nếu duyệt: Posting_Status = PUBLISHED, Published_At = SYSDATETIME().",
            "POST-2. Nếu từ chối: Posting_Status = DRAFT để đơn vị chỉnh sửa và gửi duyệt lại.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "postingId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã tin tuyển dụng (JobPosting.Job_Posting_ID)."},
            ],
            "body": [
                {"name": "decision", "type": "string", "required": True, "rule": "APPROVE | REJECT", "desc": "Quyết định kiểm duyệt của Admin."},
                {"name": "reason", "type": "string", "required": False, "rule": "Bắt buộc (1..500 ký tự) khi decision = REJECT", "desc": "Lý do từ chối trả về nháp."},
            ],
            "example": {"decision": "APPROVE", "reason": None},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN; kiểm tra postingId > 0 và decision thuộc {APPROVE, REJECT}; nếu REJECT mà thiếu reason hoặc vượt 500 ký tự trả ERR_VALIDATION.",
            "2. Đọc SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL (BR-ADM-POS-001).",
            "3. Mở transaction; SELECT JobPosting JOIN Organization WITH (UPDLOCK) theo Job_Posting_ID (Deleted_At IS NULL); không có trả ERR_NOT_FOUND.",
            "4. Kiểm tra JobPosting.Posting_Status = PENDING_APPROVAL; nếu khác trả ERR_STATE_INVALID_TRANSITION (BR-ADM-POS-001).",
            "5. Nếu decision = APPROVE: kiểm tra Organization.Approval_Status = APPROVED, Quota_Count > 0 và Deadline_At > SYSDATETIME(); nếu không thỏa trả ERR_CONFLICT. UPDATE JobPosting SET Posting_Status = 'PUBLISHED', Published_At = SYSDATETIME(), Updated_At = SYSDATETIME().",
            "6. Nếu decision = REJECT: UPDATE JobPosting SET Posting_Status = 'DRAFT', Updated_At = SYSDATETIME() (tuân thủ tập giá trị CK_JobPosting_Status: DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED).",
            "7. Commit transaction và trả 200 với trạng thái mới.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT; validate postingId > 0 and decision in {APPROVE, REJECT}; when REJECT require non-empty reason (<= 500 chars), else return ERR_VALIDATION.",
            "2. Read SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL (BR-ADM-POS-001).",
            "3. Open a transaction; SELECT JobPosting JOIN Organization WITH (UPDLOCK) by Job_Posting_ID (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "4. Check Posting_Status = PENDING_APPROVAL; otherwise return ERR_STATE_INVALID_TRANSITION (BR-ADM-POS-001).",
            "5. If APPROVE: confirm Organization.Approval_Status = APPROVED, Quota_Count > 0, and Deadline_At > SYSDATETIME(), else return ERR_CONFLICT. UPDATE JobPosting SET Posting_Status = 'PUBLISHED', Published_At = SYSDATETIME(), Updated_At = SYSDATETIME().",
            "6. If REJECT: UPDATE JobPosting SET Posting_Status = 'DRAFT', Updated_At = SYSDATETIME() (preserving CK_JobPosting_Status: DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED).",
            "7. Commit and return 200 with the updated status.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật trạng thái kiểm duyệt tin thành công.",
            "message_en": "Posting moderation status updated successfully.",
            "data_example": {
                "postingId": 305,
                "postingStatus": "PUBLISHED",
                "publishedAt": "2026-12-02T09:30:00Z",
            },
            "data_fields": [
                {"name": "postingId", "type": "integer", "desc": "JobPosting.Job_Posting_ID."},
                {"name": "postingStatus", "type": "string", "desc": "PUBLISHED nếu duyệt, DRAFT nếu từ chối."},
                {"name": "publishedAt", "type": "string (ISO 8601) | null", "desc": "JobPosting.Published_At."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "decision không hợp lệ hoặc thiếu reason khi từ chối.", "Invalid decision or missing reason on rejection."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tin tuyển dụng.", "Job posting not found."),
            _e("ERR_STATE_INVALID_TRANSITION", "Tin không ở trạng thái PENDING_APPROVAL.", "Posting is not in PENDING_APPROVAL status."),
            _e("ERR_CONFLICT", "Đơn vị chưa APPROVED hoặc tin đã quá hạn nộp khi duyệt.", "Organization is not APPROVED or posting deadline has already passed."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu.", "Database transaction error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'POSTING_REQUIRES_ADMIN_APPROVAL'",
            "SELECT JobPosting (Job_Posting_ID, Posting_Status, Quota_Count, Deadline_At) JOIN Organization (Approval_Status) WITH (UPDLOCK)",
            "UPDATE JobPosting SET Posting_Status, Published_At, Updated_At WHERE Job_Posting_ID = @postingId",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-05
    "FN-ADM-05": {
        "created_by": THU,
        "description_vi": "Quản trị viên xem danh sách người dùng toàn hệ thống kèm vai trò, phương thức đăng nhập (Google/FEID), trạng thái tài khoản và thông tin khóa tạm/khóa thủ công.",
        "description_en": "An Admin lists all user accounts with role, login provider (Google/FEID), account status, and lock/lockout indicators.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu; tuyệt đối không trả Account.Password_Hash.",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "role", "in": "query", "type": "string", "required": False, "rule": "STUDENT | RECRUITER | ADMIN", "desc": "Lọc theo Account.Account_Role."},
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "PENDING | ACTIVE | LOCKED", "desc": "Lọc theo Account.Account_Status."},
                {"name": "loginProvider", "in": "query", "type": "string", "required": False, "rule": "GOOGLE | FEID", "desc": "Lọc theo Account.Login_Provider."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo Email, Display_Name, Feid_Username hoặc Student_Code."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra các tham số lọc (role, status, loginProvider, page, pageSize); sai trả ERR_VALIDATION.",
            "2. Truy vấn Account (Deleted_At IS NULL) LEFT JOIN StudentProfile (Deleted_At IS NULL) LEFT JOIN OrganizationMember (Is_Active = 1 AND Deleted_At IS NULL).",
            "3. Áp dụng bộ lọc role, status (PENDING, ACTIVE, LOCKED theo BR-ADM-USR-002), loginProvider và keyword.",
            "4. Không chọn Password_Hash; trả kèm cờ isTemporarilyLocked = (Lockout_Ends_At > SYSDATETIME()) để phân biệt khóa tạm FEID với trạng thái LOCKED thủ công của Admin.",
            "5. Phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate filter parameters (role, status, loginProvider, page, pageSize); return ERR_VALIDATION on invalid input.",
            "2. Query Account (Deleted_At IS NULL) LEFT JOIN StudentProfile (Deleted_At IS NULL) LEFT JOIN OrganizationMember (Is_Active = 1 AND Deleted_At IS NULL).",
            "3. Apply filters for role, status (PENDING, ACTIVE, LOCKED per BR-ADM-USR-002), loginProvider, and keyword.",
            "4. Never project Password_Hash; include isTemporarilyLocked = (Lockout_Ends_At > SYSDATETIME()) to distinguish temporary FEID lockouts from manual Admin LOCKED status.",
            "5. Paginate and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách người dùng thành công.",
            "message_en": "Users retrieved successfully.",
            "data_example": {
                "items": [{
                    "accountId": 105,
                    "email": "anvnse180001@fpt.edu.vn",
                    "displayName": "Nguyễn Văn An",
                    "loginProvider": "FEID",
                    "feidUsername": "SE180001",
                    "role": "STUDENT",
                    "status": "ACTIVE",
                    "lockReason": None,
                    "isPasswordChangeRequired": True,
                    "failedLoginCount": 0,
                    "lockoutEndsAt": None,
                    "studentCode": "SE180001",
                    "organizationId": None,
                    "lastLoginAt": "2026-12-02T08:15:00Z",
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].accountId", "type": "integer", "desc": "Account.Account_ID."},
                {"name": "items[].email", "type": "string", "desc": "Account.Email."},
                {"name": "items[].displayName", "type": "string", "desc": "Account.Display_Name."},
                {"name": "items[].loginProvider", "type": "string", "desc": "GOOGLE hoặc FEID."},
                {"name": "items[].feidUsername", "type": "string | null", "desc": "Account.Feid_Username."},
                {"name": "items[].role", "type": "string", "desc": "Account.Account_Role."},
                {"name": "items[].status", "type": "string", "desc": "Account.Account_Status (PENDING, ACTIVE, LOCKED)."},
                {"name": "items[].lockReason", "type": "string | null", "desc": "Account.Lock_Reason khi bị khóa thủ công."},
                {"name": "items[].isPasswordChangeRequired", "type": "boolean", "desc": "Account.Is_Password_Change_Required."},
                {"name": "items[].failedLoginCount", "type": "integer", "desc": "Account.Failed_Login_Count."},
                {"name": "items[].lockoutEndsAt", "type": "string (ISO 8601) | null", "desc": "Account.Lockout_Ends_At (khóa tạm FEID)."},
                {"name": "items[].studentCode", "type": "string | null", "desc": "StudentProfile.Student_Code."},
                {"name": "items[].organizationId", "type": "integer | null", "desc": "OrganizationMember.Organization_ID."},
                {"name": "items[].lastLoginAt", "type": "string (ISO 8601) | null", "desc": "Account.Last_Login_At."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số lọc hoặc phân trang không hợp lệ.", "Invalid filter or paging parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT Account (Account_ID, Email, Display_Name, Login_Provider, Feid_Username, Account_Role, Account_Status, Lock_Reason, Is_Password_Change_Required, Failed_Login_Count, Lockout_Ends_At, Last_Login_At)",
            "LEFT JOIN StudentProfile (Student_Code) LEFT JOIN OrganizationMember (Organization_ID)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-06
    "FN-ADM-06": {
        "created_by": TAM,
        "description_vi": "Quản trị viên khóa, mở khóa hoặc đổi vai trò tài khoản người dùng. Bảo vệ tối thiểu MIN_ACTIVE_ADMIN_ACCOUNTS tài khoản Admin hoạt động; khóa thủ công bắt buộc kèm Lock_Reason và thu hồi toàn bộ refresh token trong Redis (không nhầm với khóa tạm Lockout_Ends_At của FEID).",
        "description_en": "An Admin locks, unlocks, or changes the role of a user account. Protects at least MIN_ACTIVE_ADMIN_ACCOUNTS active admin accounts; manual locking requires Lock_Reason and revokes Redis refresh tokens without confusing manual LOCKED status with temporary FEID Lockout_Ends_At.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Tài khoản đích tồn tại và chưa bị xóa mềm (Account.Deleted_At IS NULL).",
        ],
        "postconditions": [
            "POST-1. Account.Account_Status, Account_Role, Lock_Reason được cập nhật hợp lệ (BR-ADM-USR-001, BR-ADM-USR-002).",
            "POST-2. Khi chuyển sang LOCKED hoặc thay đổi vai trò: toàn bộ khóa Redis auth:refresh:{accountId}:* bị xóa để thu hồi phiên ngay lập tức (BR-ADM-USR-002, BR-AUTH-002).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "accountId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã tài khoản cần cập nhật (Account.Account_ID)."},
            ],
            "body": [
                {"name": "status", "in": "body", "type": "string", "required": False, "rule": "ACTIVE | LOCKED", "desc": "Trạng thái đích (khóa hoặc mở khóa thủ công)."},
                {"name": "role", "in": "body", "type": "string", "required": False, "rule": "STUDENT | RECRUITER | ADMIN", "desc": "Vai trò mới (không đổi khỏi STUDENT nếu Login_Provider = FEID)."},
                {"name": "lockReason", "in": "body", "type": "string", "required": False, "rule": "Bắt buộc (1..300 ký tự) khi status = LOCKED", "desc": "Lý do khóa tài khoản (Account.Lock_Reason)."},
            ],
            "example": {"status": "LOCKED", "lockReason": "Vi phạm quy chế đăng tin tuyển dụng"},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN; kiểm tra accountId > 0, phải truyền ít nhất status hoặc role; status chỉ nhận ACTIVE/LOCKED, role chỉ nhận STUDENT/RECRUITER/ADMIN. Nếu status = LOCKED mà lockReason rỗng hoặc > 300 ký tự thì trả ERR_VALIDATION (BR-ADM-USR-002).",
            "2. Đọc SystemConfig MIN_ACTIVE_ADMIN_ACCOUNTS (mặc định 1).",
            "3. Mở transaction; SELECT Account WITH (UPDLOCK) theo Account_ID (Deleted_At IS NULL); không có trả ERR_NOT_FOUND.",
            "4. Kiểm tra ràng buộc CK_Account_Credential: nếu Login_Provider = FEID và role mới khác STUDENT thì trả ERR_CONFLICT (tài khoản FEID chỉ dành cho sinh viên).",
            "5. Kiểm tra bảo vệ Admin cuối cùng (BR-ADM-USR-001): nếu tài khoản đích hiện có Account_Role = ADMIN và Account_Status = ACTIVE, mà thao tác yêu cầu khóa (status = LOCKED) hoặc hạ quyền (role != ADMIN), đếm số tài khoản ADMIN đang ACTIVE (WITH (UPDLOCK)); nếu số lượng sau thao tác < MIN_ACTIVE_ADMIN_ACCOUNTS thì trả ERR_ADM_LAST_ACTIVE_ADMIN (409).",
            "6. Cập nhật Account: nếu status = LOCKED thì đặt Account_Status = 'LOCKED', Lock_Reason = @lockReason; nếu status = ACTIVE thì đặt Account_Status = 'ACTIVE', Lock_Reason = NULL (giữ tách biệt khỏi khóa tạm FEID Lockout_Ends_At do sai mật khẩu; Admin có thể tùy chọn xóa Lockout_Ends_At nếu cần nhưng không đồng nhất hai cơ chế). Cập nhật Account_Role nếu có và Updated_At = SYSDATETIME().",
            "7. Commit transaction. Nếu status chuyển sang LOCKED hoặc Account_Role thay đổi: xóa mọi khóa Redis auth:refresh:{accountId}:* để thu hồi toàn bộ phiên đăng nhập hiện hành (BR-ADM-USR-002, BR-AUTH-002).",
            "8. Trả 200 với thông tin tài khoản sau cập nhật (không trả Password_Hash).",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT; validate accountId > 0 and at least one of status or role; status allows ACTIVE/LOCKED and role allows STUDENT/RECRUITER/ADMIN. When status = LOCKED require non-empty lockReason (<= 300 chars), else return ERR_VALIDATION (BR-ADM-USR-002).",
            "2. Read SystemConfig MIN_ACTIVE_ADMIN_ACCOUNTS (default 1).",
            "3. Open a transaction; SELECT Account WITH (UPDLOCK) by Account_ID (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "4. Enforce CK_Account_Credential: if Login_Provider = FEID and the requested role is not STUDENT, return ERR_CONFLICT.",
            "5. Enforce last active admin protection (BR-ADM-USR-001): if the target account is currently Account_Role = ADMIN and Account_Status = ACTIVE, and the request locks it (status = LOCKED) or demotes it (role != ADMIN), count active ADMIN accounts (WITH (UPDLOCK)); if remaining active admins would fall below MIN_ACTIVE_ADMIN_ACCOUNTS, return ERR_ADM_LAST_ACTIVE_ADMIN (409).",
            "6. Update Account: when LOCKED set Account_Status = 'LOCKED' and Lock_Reason = @lockReason; when ACTIVE set Account_Status = 'ACTIVE' and Lock_Reason = NULL (keeping manual LOCKED distinct from temporary FEID Lockout_Ends_At). Update Account_Role if provided and Updated_At = SYSDATETIME().",
            "7. Commit transaction. If status became LOCKED or role changed, delete all Redis keys auth:refresh:{accountId}:* to revoke active sessions immediately (BR-ADM-USR-002, BR-AUTH-002).",
            "8. Return 200 with updated account fields (never returning Password_Hash).",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật tài khoản người dùng thành công.",
            "message_en": "User account updated successfully.",
            "data_example": {
                "accountId": 88,
                "email": "recruiter@abc.vn",
                "role": "RECRUITER",
                "status": "LOCKED",
                "lockReason": "Vi phạm quy chế đăng tin tuyển dụng",
                "updatedAt": "2026-12-02T10:00:00Z",
            },
            "data_fields": [
                {"name": "accountId", "type": "integer", "desc": "Account.Account_ID."},
                {"name": "email", "type": "string", "desc": "Account.Email."},
                {"name": "role", "type": "string", "desc": "Account.Account_Role."},
                {"name": "status", "type": "string", "desc": "Account.Account_Status."},
                {"name": "lockReason", "type": "string | null", "desc": "Account.Lock_Reason."},
                {"name": "updatedAt", "type": "string (ISO 8601)", "desc": "Account.Updated_At."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu trường cập nhật, giá trị ngoài tập hợp lệ hoặc thiếu lockReason khi khóa.", "Missing update fields, invalid enum value, or missing lockReason when locking."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tài khoản.", "Account not found."),
            _e("ERR_ADM_LAST_ACTIVE_ADMIN", "Không thể khóa hoặc hạ quyền tài khoản Admin hoạt động cuối cùng (vi phạm MIN_ACTIVE_ADMIN_ACCOUNTS).", "Cannot lock or demote the last active admin below MIN_ACTIVE_ADMIN_ACCOUNTS."),
            _e("ERR_CONFLICT", "Không thể đổi vai trò tài khoản FEID sang vai trò khác STUDENT.", "Cannot change a FEID account's role away from STUDENT."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'MIN_ACTIVE_ADMIN_ACCOUNTS'",
            "SELECT Account (Account_ID, Login_Provider, Account_Role, Account_Status) WITH (UPDLOCK) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "SELECT COUNT(*) FROM Account WITH (UPDLOCK) WHERE Account_Role = 'ADMIN' AND Account_Status = 'ACTIVE' AND Deleted_At IS NULL",
            "UPDATE Account SET Account_Status, Account_Role, Lock_Reason, Updated_At WHERE Account_ID = @accountId",
            "Redis DEL auth:refresh:{accountId}:* (khi LOCKED hoặc đổi role)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-07
    "FN-ADM-07": {
        "created_by": TAM,
        "description_vi": "Quản trị viên đặt lại mật khẩu cho tài khoản FEID của sinh viên: sinh mật khẩu ngẫu nhiên đạt chuẩn an ninh, băm BCrypt, đặt cờ bắt buộc đổi mật khẩu ở lần đăng nhập kế tiếp, xóa bộ đếm khóa tạm và gửi mật khẩu mới tới email trường của sinh viên qua Gmail SMTP (tuyệt đối không trả mật khẩu trong API response).",
        "description_en": "An Admin resets a student's FEID password: generates a compliant random password, hashes it with BCrypt, sets Is_Password_Change_Required = 1, clears Failed_Login_Count and Lockout_Ends_At, revokes refresh tokens, and sends the new password to the student's university email via Gmail SMTP without ever returning it in the API response.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Tài khoản đích tồn tại (Deleted_At IS NULL), có Login_Provider = FEID và Account_Role = STUDENT.",
        ],
        "postconditions": [
            "POST-1. Account.Password_Hash là giá trị băm BCrypt mới, Is_Password_Change_Required = 1, Failed_Login_Count = 0, Lockout_Ends_At = NULL (BR-AUTH-014, BR-AUTH-012, BR-AUTH-013).",
            "POST-2. Mọi khóa Redis auth:refresh:{accountId}:* bị xóa để thu hồi các phiên hiện hành (BR-AUTH-014).",
            "POST-3. Mật khẩu mới được gửi tới Account.Email qua Gmail SMTP (IEmailSender) và ghi nhận Notification; không lưu hoặc trả mật khẩu dạng văn bản thuần trong response hay log (BR-AUTH-011, BR-AUTH-014).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "accountId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Mã tài khoản FEID của sinh viên (Account.Account_ID)."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra accountId > 0, sai trả ERR_VALIDATION.",
            "2. Đọc Account LEFT JOIN StudentProfile theo Account_ID (Deleted_At IS NULL); không có trả ERR_NOT_FOUND.",
            "3. Kiểm tra Account.Login_Provider = 'FEID' và Account_Role = 'STUDENT'; nếu là tài khoản Google trả ERR_CONFLICT.",
            "4. Đọc SystemConfig FEID_PASSWORD_MIN_LENGTH (mặc định 8). Sinh mật khẩu ngẫu nhiên an toàn có độ dài >= FEID_PASSWORD_MIN_LENGTH, gồm cả chữ cái và chữ số (BR-AUTH-011).",
            "5. Băm mật khẩu bằng BCrypt; không ghi log mật khẩu gốc (BR-AUTH-011).",
            "6. Mở transaction: UPDATE Account SET Password_Hash = @hash, Is_Password_Change_Required = 1, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At = SYSDATETIME() (BR-AUTH-014, BR-AUTH-012, BR-AUTH-013).",
            "7. INSERT Notification (Account_ID, Notification_Channel = 'EMAIL', Notification_Type = 'FEID_PASSWORD_RESET', Related_Entity_Type = 'ACCOUNT', Related_Entity_ID = @accountId, Deduplication_Key = 'FEID_RESET:' + @accountId + ':' + @timestamp, Scheduled_At = SYSDATETIME(), Delivery_Status = 'PENDING').",
            "8. Commit transaction; xóa toàn bộ khóa Redis auth:refresh:{accountId}:* để thu hồi mọi phiên đăng nhập cũ (BR-AUTH-014).",
            "9. Gọi IEmailSender gửi mật khẩu mới tới email trường Account.Email qua Gmail SMTP (cập nhật Notification Delivery_Status = SENT nếu gửi thành công); tuyệt đối không trả mật khẩu trong JSON response (BR-AUTH-014).",
            "10. Trả 200 chỉ xác nhận đã đặt lại và đã gửi email tới sinh viên.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate accountId > 0, else return ERR_VALIDATION.",
            "2. Load Account LEFT JOIN StudentProfile by Account_ID (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "3. Verify Login_Provider = 'FEID' and Account_Role = 'STUDENT'; return ERR_CONFLICT if the account uses Google login.",
            "4. Read SystemConfig FEID_PASSWORD_MIN_LENGTH (default 8). Generate a cryptographically random password of length >= FEID_PASSWORD_MIN_LENGTH containing both letters and digits (BR-AUTH-011).",
            "5. Hash the password with BCrypt; never log the plaintext password (BR-AUTH-011).",
            "6. Within a transaction: UPDATE Account SET Password_Hash = @hash, Is_Password_Change_Required = 1, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At = SYSDATETIME() (BR-AUTH-014, BR-AUTH-012, BR-AUTH-013).",
            "7. INSERT Notification (Account_ID, Notification_Channel = 'EMAIL', Notification_Type = 'FEID_PASSWORD_RESET', Related_Entity_Type = 'ACCOUNT', Related_Entity_ID = @accountId, Deduplication_Key, Scheduled_At = SYSDATETIME(), Delivery_Status = 'PENDING').",
            "8. Commit transaction and delete all Redis keys auth:refresh:{accountId}:* to revoke existing sessions (BR-AUTH-014).",
            "9. Call IEmailSender to deliver the new password to the student's university email Account.Email via Gmail SMTP; never include the password in the API response (BR-AUTH-014).",
            "10. Return 200 confirming the reset and email dispatch.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Đã đặt lại mật khẩu FEID và gửi tới email trường của sinh viên.",
            "message_en": "FEID password reset and sent to the student's university email.",
            "data_example": {
                "accountId": 105,
                "feidUsername": "SE180001",
                "sentToEmail": "anvnse180001@fpt.edu.vn",
                "isPasswordChangeRequired": True,
                "resetAt": "2026-12-02T10:15:00Z",
            },
            "data_fields": [
                {"name": "accountId", "type": "integer", "desc": "Account.Account_ID."},
                {"name": "feidUsername", "type": "string", "desc": "Account.Feid_Username."},
                {"name": "sentToEmail", "type": "string", "desc": "Email trường đã nhận mật khẩu mới (Account.Email)."},
                {"name": "isPasswordChangeRequired", "type": "boolean", "desc": "Luôn là true."},
                {"name": "resetAt", "type": "string (ISO 8601)", "desc": "Thời điểm đặt lại."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "accountId không hợp lệ.", "Invalid accountId."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tài khoản.", "Account not found."),
            _e("ERR_CONFLICT", "Tài khoản không phải loại FEID.", "Target account is not a FEID account."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu, Redis hoặc dịch vụ gửi email SMTP.", "Database, Redis, or SMTP email error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'FEID_PASSWORD_MIN_LENGTH'",
            "SELECT Account (Account_ID, Email, Login_Provider, Feid_Username, Account_Role) LEFT JOIN StudentProfile (Student_Code, Full_Name)",
            "UPDATE Account SET Password_Hash, Is_Password_Change_Required = 1, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Updated_At = SYSDATETIME()",
            "INSERT Notification (Account_ID, Notification_Channel = 'EMAIL', Notification_Type = 'FEID_PASSWORD_RESET', Related_Entity_Type = 'ACCOUNT', Related_Entity_ID, Title_Text, Body_Text, Deduplication_Key, Scheduled_At, Delivery_Status)",
            "Redis DEL auth:refresh:{accountId}:*",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-08
    "FN-ADM-08": {
        "created_by": ANH,
        "description_vi": "Lấy danh mục dùng chung (ngành học Major hoặc kỹ năng Skill) cho cả sinh viên, nhà tuyển dụng và quản trị viên để chọn thống nhất và phục vụ thống kê thiếu hụt kỹ năng.",
        "description_en": "Retrieves shared catalog items (majors or skills) for students, recruiters, and admins to ensure standardized selection and skill-gap analytics.",
        "preconditions": [
            _AUTH_ALL,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "catalogType", "in": "path", "type": "string", "required": True, "rule": "majors | skills", "desc": "Loại danh mục cần lấy."},
                {"name": "includeInactive", "in": "query", "type": "boolean", "required": False, "rule": "Mặc định false; chỉ ADMIN được truyền true", "desc": "Bao gồm mục đã vô hiệu hóa (Is_Active = 0)."},
                {"name": "category", "in": "query", "type": "string", "required": False, "rule": "Tối đa 30 ký tự (chỉ áp dụng cho skills)", "desc": "Lọc theo Skill.Skill_Category."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo mã hoặc tên mục danh mục."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT (STUDENT, RECRUITER hoặc ADMIN) (BR-AUTH-002).",
            "2. Kiểm tra catalogType thuộc {majors, skills}; sai trả ERR_VALIDATION. Nếu người gọi không phải ADMIN thì ép includeInactive = false.",
            "3. Nếu catalogType = majors: truy vấn Major (Major_ID, Major_Code, Major_Name, Is_Active); lọc Is_Active = 1 nếu includeInactive = false, lọc keyword theo Major_Code/Major_Name (BR-ADM-CAT-001).",
            "4. Nếu catalogType = skills: truy vấn Skill (Skill_ID, Skill_Name, Skill_Category, Is_Active); lọc Is_Active, Skill_Category và keyword.",
            "5. Sắp xếp tăng dần theo tên và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate JWT (STUDENT, RECRUITER, or ADMIN) (BR-AUTH-002).",
            "2. Validate catalogType in {majors, skills}; return ERR_VALIDATION otherwise. Force includeInactive = false for non-ADMIN callers.",
            "3. If catalogType = majors: query Major (Major_ID, Major_Code, Major_Name, Is_Active) filtered by Is_Active and keyword (BR-ADM-CAT-001).",
            "4. If catalogType = skills: query Skill (Skill_ID, Skill_Name, Skill_Category, Is_Active) filtered by Is_Active, Skill_Category, and keyword.",
            "5. Sort ascending by name and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh mục thành công.",
            "message_en": "Catalog items retrieved successfully.",
            "data_example": {
                "catalogType": "skills",
                "items": [
                    {"itemId": 1, "code": None, "name": "C#", "category": "LANGUAGE", "isActive": True},
                    {"itemId": 2, "code": None, "name": "ASP.NET Core", "category": "FRAMEWORK", "isActive": True},
                ],
            },
            "data_fields": [
                {"name": "catalogType", "type": "string", "desc": "majors hoặc skills."},
                {"name": "items[].itemId", "type": "integer", "desc": "Major_ID hoặc Skill_ID."},
                {"name": "items[].code", "type": "string | null", "desc": "Major_Code (null với skills)."},
                {"name": "items[].name", "type": "string", "desc": "Major_Name hoặc Skill_Name."},
                {"name": "items[].category", "type": "string | null", "desc": "Skill_Category (null với majors)."},
                {"name": "items[].isActive", "type": "boolean", "desc": "Trạng thái còn sử dụng (Is_Active)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "catalogType ngoài tập majors | skills hoặc tham số lọc không hợp lệ.", "catalogType not in {majors, skills} or invalid filter."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT Major (Major_ID, Major_Code, Major_Name, Is_Active)",
            "SELECT Skill (Skill_ID, Skill_Name, Skill_Category, Is_Active)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-09
    "FN-ADM-09": {
        "created_by": ANH,
        "description_vi": "Quản trị viên tạo mới một mục danh mục ngành học (Major) hoặc kỹ năng (Skill), bảo đảm mã và tên chuẩn hóa không trùng lặp.",
        "description_en": "An Admin creates a new catalog item (Major or Skill), enforcing uniqueness of normalized code and name.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Tạo mới một dòng Major hoặc Skill trong cơ sở dữ liệu với Is_Active = 1 (BR-ADM-CAT-001).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "catalogType", "in": "path", "type": "string", "required": True, "rule": "majors | skills", "desc": "Loại danh mục cần thêm."},
            ],
            "body": [
                {"name": "code", "in": "body", "type": "string", "required": False, "rule": "Bắt buộc (2..20 ký tự, viết hoa) khi catalogType = majors", "desc": "Mã ngành (Major.Major_Code)."},
                {"name": "name", "in": "body", "type": "string", "required": True, "rule": "2..150 ký tự (majors) hoặc 1..100 ký tự (skills)", "desc": "Tên ngành (Major_Name) hoặc tên kỹ năng (Skill_Name)."},
                {"name": "category", "in": "body", "type": "string", "required": False, "rule": "Tối đa 30 ký tự (chỉ dùng cho skills, ví dụ LANGUAGE, FRAMEWORK, SOFT_SKILL)", "desc": "Nhóm kỹ năng (Skill.Skill_Category)."},
                {"name": "isActive", "in": "body", "type": "boolean", "required": False, "rule": "Mặc định true", "desc": "Trạng thái kích hoạt."},
            ],
            "example": {"code": "SE", "name": "Kỹ thuật phần mềm", "isActive": True},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra catalogType thuộc {majors, skills} và các ràng buộc độ dài/bắt buộc của code, name, category; sai trả ERR_VALIDATION.",
            "2. Chuẩn hóa khoảng trắng cho code (viết hoa với majors) và name.",
            "3. Nếu catalogType = majors: kiểm tra trùng Major_Code (UQ_Major_Code) hoặc Major_Name (UQ_Major_Name); trùng trả ERR_ADM_CATALOG_DUPLICATE (409) (BR-ADM-CAT-001). INSERT Major.",
            "4. Nếu catalogType = skills: kiểm tra trùng Skill_Name (UQ_Skill_Name); trùng trả ERR_ADM_CATALOG_DUPLICATE (409) (BR-ADM-CAT-001). INSERT Skill.",
            "5. Trả 201 với mục danh mục vừa tạo.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate catalogType in {majors, skills} and payload constraints for code, name, and category; return ERR_VALIDATION on failure.",
            "2. Normalize whitespace (and uppercase code for majors).",
            "3. If majors: check uniqueness of Major_Code and Major_Name; duplicates return ERR_ADM_CATALOG_DUPLICATE (409) (BR-ADM-CAT-001). INSERT Major.",
            "4. If skills: check uniqueness of Skill_Name; duplicates return ERR_ADM_CATALOG_DUPLICATE (409) (BR-ADM-CAT-001). INSERT Skill.",
            "5. Return 201 with the created catalog item.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Tạo mục danh mục thành công.",
            "message_en": "Catalog item created successfully.",
            "data_example": {"catalogType": "majors", "itemId": 1, "code": "SE", "name": "Kỹ thuật phần mềm", "category": None, "isActive": True},
            "data_fields": [
                {"name": "catalogType", "type": "string", "desc": "majors hoặc skills."},
                {"name": "itemId", "type": "integer", "desc": "Major_ID hoặc Skill_ID vừa tạo."},
                {"name": "code", "type": "string | null", "desc": "Major_Code."},
                {"name": "name", "type": "string", "desc": "Major_Name hoặc Skill_Name."},
                {"name": "category", "type": "string | null", "desc": "Skill_Category."},
                {"name": "isActive", "type": "boolean", "desc": "Is_Active."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "catalogType hoặc dữ liệu đầu vào không hợp lệ.", "Invalid catalogType or payload."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_ADM_CATALOG_DUPLICATE", "Mã ngành hoặc tên ngành/kỹ năng đã tồn tại.", "Catalog code or name already exists."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu.", "Database error."),
        ],
        "db": [
            "SELECT Major (Major_ID) WHERE Major_Code = @code OR Major_Name = @name",
            "INSERT Major (Major_Code, Major_Name, Is_Active)",
            "SELECT Skill (Skill_ID) WHERE Skill_Name = @name",
            "INSERT Skill (Skill_Name, Skill_Category, Is_Active)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-10
    "FN-ADM-10": {
        "created_by": ANH,
        "description_vi": "Quản trị viên cập nhật tên, nhóm hoặc vô hiệu hóa/kích hoạt lại một mục trong danh mục ngành học (Major) hoặc kỹ năng (Skill).",
        "description_en": "An Admin updates, deactivates, or reactivates a Major or Skill catalog item.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Mục danh mục tương ứng với itemId tồn tại.",
        ],
        "postconditions": [
            "POST-1. Bản ghi Major hoặc Skill được cập nhật; dữ liệu lịch sử (CV_Skill, JobPosting_Skill, StudentProfile) không bị mất tham chiếu khóa ngoại (BR-ADM-CAT-001).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "catalogType", "in": "path", "type": "string", "required": True, "rule": "majors | skills", "desc": "Loại danh mục."},
                {"name": "itemId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "Major_ID hoặc Skill_ID."},
            ],
            "body": [
                {"name": "code", "in": "body", "type": "string", "required": False, "rule": "2..20 ký tự (chỉ dùng cho majors)", "desc": "Mã ngành mới."},
                {"name": "name", "in": "body", "type": "string", "required": True, "rule": "2..150 ký tự (majors) hoặc 1..100 ký tự (skills)", "desc": "Tên mới."},
                {"name": "category", "in": "body", "type": "string", "required": False, "rule": "Tối đa 30 ký tự (chỉ dùng cho skills)", "desc": "Nhóm kỹ năng."},
                {"name": "isActive", "in": "body", "type": "boolean", "required": True, "rule": "true | false", "desc": "Cờ còn sử dụng (false để vô hiệu hóa mềm)."},
            ],
            "example": {"name": "Kỹ thuật phần mềm (SE)", "code": "SE", "isActive": True},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra catalogType, itemId > 0 và body hợp lệ; sai trả ERR_VALIDATION.",
            "2. Tìm bản ghi theo itemId trong Major hoặc Skill; không có trả ERR_NOT_FOUND.",
            "3. Kiểm tra trùng Major_Code/Major_Name hoặc Skill_Name với bản ghi khác itemId; trùng trả ERR_ADM_CATALOG_DUPLICATE (409) (BR-ADM-CAT-001).",
            "4. UPDATE Major (hoặc Skill) SET các trường mới, Is_Active = @isActive, Updated_At = SYSDATETIME(). Không xóa vật lý để giữ toàn vẹn tham chiếu.",
            "5. Trả 200 với bản ghi sau cập nhật.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate catalogType, itemId > 0, and request body; return ERR_VALIDATION on failure.",
            "2. Load the record by itemId from Major or Skill; return ERR_NOT_FOUND if absent.",
            "3. Check duplicate Major_Code/Major_Name or Skill_Name excluding itemId; return ERR_ADM_CATALOG_DUPLICATE (409) on conflict (BR-ADM-CAT-001).",
            "4. UPDATE Major (or Skill) with new values, Is_Active = @isActive, and Updated_At = SYSDATETIME() without hard delete.",
            "5. Return 200 with the updated catalog item.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật mục danh mục thành công.",
            "message_en": "Catalog item updated successfully.",
            "data_example": {"catalogType": "majors", "itemId": 1, "code": "SE", "name": "Kỹ thuật phần mềm (SE)", "category": None, "isActive": True},
            "data_fields": [
                {"name": "catalogType", "type": "string", "desc": "majors hoặc skills."},
                {"name": "itemId", "type": "integer", "desc": "Major_ID hoặc Skill_ID."},
                {"name": "code", "type": "string | null", "desc": "Major_Code."},
                {"name": "name", "type": "string", "desc": "Major_Name hoặc Skill_Name."},
                {"name": "category", "type": "string | null", "desc": "Skill_Category."},
                {"name": "isActive", "type": "boolean", "desc": "Is_Active."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu cập nhật hoặc catalogType không hợp lệ.", "Invalid catalogType or update payload."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy mục danh mục.", "Catalog item not found."),
            _e("ERR_ADM_CATALOG_DUPLICATE", "Mã hoặc tên danh mục trùng với mục khác.", "Catalog code or name duplicates another item."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu.", "Database error."),
        ],
        "db": [
            "SELECT Major/Skill WHERE Major_ID/Skill_ID = @itemId",
            "SELECT Major/Skill WHERE (Code/Name = @val) AND ID <> @itemId",
            "UPDATE Major/Skill SET ..., Is_Active, Updated_At WHERE ID = @itemId",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-11
    "FN-ADM-11": {
        "created_by": ANH,
        "description_vi": "Quản trị viên xem danh sách các kỳ OJT kèm tập mốc thời gian (TermMilestone) và tham số cấu hình riêng của từng kỳ (TermSetting).",
        "description_en": "An Admin retrieves OJT terms along with their TermMilestone schedules and TermSetting overrides.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "isCurrent", "in": "query", "type": "boolean", "required": False, "rule": "true | false", "desc": "Lọc theo OjtTerm.Is_Current."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra page, pageSize, isCurrent; sai trả ERR_VALIDATION.",
            "2. Truy vấn OjtTerm (lọc Is_Current nếu có), sắp xếp Is_Current DESC, Starts_At DESC (BR-ADM-TRM-001).",
            "3. Với các kỳ trong trang hiện tại, đọc TermMilestone (sắp xếp Starts_At ASC) và TermSetting (BR-ADM-TRM-002).",
            "4. Trả 200 với danh sách kỳ phân trang.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate page, pageSize, and isCurrent; return ERR_VALIDATION on failure.",
            "2. Query OjtTerm (filtering Is_Current if provided) ordered by Is_Current DESC, Starts_At DESC (BR-ADM-TRM-001).",
            "3. Load associated TermMilestone rows (ordered by Starts_At ASC) and TermSetting rows for the paged terms (BR-ADM-TRM-002).",
            "4. Return 200 with the paged list.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách kỳ OJT thành công.",
            "message_en": "OJT terms retrieved successfully.",
            "data_example": {
                "items": [{
                    "termId": 3,
                    "termCode": "SP2027",
                    "termName": "Spring 2027",
                    "startsAt": "2027-01-04T00:00:00Z",
                    "endsAt": "2027-04-18T23:59:59Z",
                    "isCurrent": True,
                    "milestones": [{"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-23T23:59:59Z", "descriptionText": "Mở cổng đăng ký đại trà"}],
                    "settings": [{"settingCode": "MAX_CONCURRENT_APPLICATIONS", "settingValue": "1", "valueType": "INT"}],
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "items[].termCode", "type": "string", "desc": "OjtTerm.Term_Code."},
                {"name": "items[].termName", "type": "string", "desc": "OjtTerm.Term_Name."},
                {"name": "items[].startsAt / endsAt", "type": "string (ISO 8601)", "desc": "Khoảng thời gian kỳ OJT."},
                {"name": "items[].isCurrent", "type": "boolean", "desc": "OjtTerm.Is_Current."},
                {"name": "items[].milestones[]", "type": "array", "desc": "Danh sách TermMilestone của kỳ."},
                {"name": "items[].settings[]", "type": "array", "desc": "Danh sách TermSetting của kỳ."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số truy vấn không hợp lệ.", "Invalid query parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID, Term_Code, Term_Name, Starts_At, Ends_At, Is_Current)",
            "SELECT TermMilestone (Term_Milestone_ID, Ojt_Term_ID, Milestone_Type, Starts_At, Ends_At, Description_Text)",
            "SELECT TermSetting (Term_Setting_ID, Ojt_Term_ID, Setting_Code, Setting_Value, Value_Type, Description_Text)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-12
    "FN-ADM-12": {
        "created_by": ANH,
        "description_vi": "Quản trị viên tạo mới một kỳ OJT kèm các mốc thời gian chuẩn (TermMilestone) và khởi tạo bộ tham số theo kỳ (TermSetting) từ giá trị mặc định hoặc giá trị truyền vào.",
        "description_en": "An Admin creates a new OJT term with its structured TermMilestone schedule and initializes TermSetting rows from defaults or supplied values.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Tạo 1 dòng OjtTerm, các dòng TermMilestone và bộ TermSetting trong cùng transaction (BR-ADM-TRM-001, BR-ADM-TRM-002, BR-ADM-CFG-001).",
            "POST-2. Đảm bảo tối đa một kỳ có Is_Current = 1 theo UQ_OjtTerm_Current.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [],
            "body": [
                {"name": "termCode", "in": "body", "type": "string", "required": True, "rule": "2..20 ký tự, duy nhất", "desc": "Mã kỳ OJT (OjtTerm.Term_Code)."},
                {"name": "termName", "in": "body", "type": "string", "required": True, "rule": "2..100 ký tự", "desc": "Tên hiển thị của kỳ."},
                {"name": "startsAt", "in": "body", "type": "string (ISO 8601)", "required": True, "rule": "Thời điểm hợp lệ", "desc": "Ngày bắt đầu kỳ."},
                {"name": "endsAt", "in": "body", "type": "string (ISO 8601)", "required": True, "rule": "Ends_At > Starts_At", "desc": "Ngày kết thúc kỳ."},
                {"name": "isCurrent", "in": "body", "type": "boolean", "required": False, "rule": "Mặc định false", "desc": "Đặt làm kỳ hiện tại."},
                {"name": "milestones", "in": "body", "type": "array<object>", "required": True, "rule": "Mỗi phần tử gồm milestoneType (ORIENTATION, REGISTRATION_OPEN, REGISTRATION_CLOSE, INTERVIEW_PERIOD, OFFER_DEADLINE, OJT_START, OJT_END), startsAt, endsAt (tùy chọn), descriptionText", "desc": "Danh sách mốc thời gian của kỳ."},
                {"name": "settings", "in": "body", "type": "array<object>", "required": False, "rule": "Nếu bỏ trống hệ thống tự khởi tạo từ giá trị mặc định TermSetting", "desc": "Ghi đè ban đầu cho TermSetting."},
            ],
            "example": {
                "termCode": "SP2027",
                "termName": "Spring 2027",
                "startsAt": "2027-01-04T00:00:00Z",
                "endsAt": "2027-04-18T23:59:59Z",
                "isCurrent": False,
                "milestones": [
                    {"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-23T23:59:59Z", "descriptionText": "Mở đăng ký"},
                ],
            },
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termCode, termName, Ends_At > Starts_At (BR-ADM-TRM-001), tính hợp lệ từng mốc trong milestones (Milestone_Type thuộc tập hợp lệ, không trùng loại, Ends_At IS NULL OR Ends_At >= Starts_At theo BR-ADM-TRM-002); sai trả ERR_VALIDATION.",
            "2. Kiểm tra trùng Term_Code trong OjtTerm; trùng trả ERR_CONFLICT.",
            "3. Mở transaction: nếu isCurrent = true, kiểm tra đã có OjtTerm nào có Is_Current = 1 chưa; nếu đã tồn tại thì trả ERR_ADM_TERM_CURRENT_CONFLICT (409) để buộc quản trị viên bỏ cờ kỳ cũ trước hoặc chuyển qua quy trình chuyển kỳ (UQ_OjtTerm_Current, BR-ADM-TRM-001).",
            "4. INSERT OjtTerm (Term_Code, Term_Name, Starts_At, Ends_At, Is_Current).",
            "5. INSERT các dòng TermMilestone cho Ojt_Term_ID mới.",
            "6. Khởi tạo TermSetting cho kỳ mới với các mã mặc định (MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS, MIN_CREDIT_PERCENTAGE, COMBO_JS_REQUIRED_COURSE, COMBO_JSV_DEFAULT_ORG_CODE, STANDARD_OJT_WEEKS, STANDARD_OJT_HOURS, MIN_OJT_WEEKS, NO_RESPONSE_ESCALATION_DAYS, OJT_PASS_MIN_AVG_SCORE, OJT_PASS_MIN_CRITERION_SCORE, AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT) áp dụng ghi đè từ body.settings nếu có (BR-ADM-CFG-001).",
            "7. Commit transaction và trả 201.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termCode, termName, Ends_At > Starts_At (BR-ADM-TRM-001), and milestone types/periods (no duplicate Milestone_Type, Ends_At IS NULL OR >= Starts_At per BR-ADM-TRM-002); return ERR_VALIDATION on failure.",
            "2. Check duplicate Term_Code in OjtTerm; return ERR_CONFLICT if found.",
            "3. Open a transaction: if isCurrent = true, verify no other OjtTerm has Is_Current = 1; otherwise return ERR_ADM_TERM_CURRENT_CONFLICT (409) per UQ_OjtTerm_Current and BR-ADM-TRM-001.",
            "4. INSERT OjtTerm (Term_Code, Term_Name, Starts_At, Ends_At, Is_Current).",
            "5. INSERT TermMilestone rows for the new Ojt_Term_ID.",
            "6. Seed TermSetting rows for the new term (MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS, MIN_CREDIT_PERCENTAGE, COMBO_JS_REQUIRED_COURSE, COMBO_JSV_DEFAULT_ORG_CODE, STANDARD_OJT_WEEKS, STANDARD_OJT_HOURS, MIN_OJT_WEEKS, NO_RESPONSE_ESCALATION_DAYS, OJT_PASS_MIN_AVG_SCORE, OJT_PASS_MIN_CRITERION_SCORE, AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT), applying overrides from body.settings if supplied (BR-ADM-CFG-001).",
            "7. Commit and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Tạo kỳ OJT thành công.",
            "message_en": "OJT term created successfully.",
            "data_example": {"termId": 4, "termCode": "SU2027", "termName": "Summer 2027", "isCurrent": False},
            "data_fields": [
                {"name": "termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID vừa tạo."},
                {"name": "termCode", "type": "string", "desc": "OjtTerm.Term_Code."},
                {"name": "termName", "type": "string", "desc": "OjtTerm.Term_Name."},
                {"name": "isCurrent", "type": "boolean", "desc": "OjtTerm.Is_Current."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thời gian kỳ hoặc mốc không hợp lệ (Ends_At <= Starts_At, trùng loại mốc).", "Invalid term dates or milestone schedule."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_CONFLICT", "Term_Code đã tồn tại.", "Term_Code already exists."),
            _e("ERR_ADM_TERM_CURRENT_CONFLICT", "Đã có một kỳ OJT khác đang được đánh dấu là kỳ hiện tại (Is_Current = 1).", "Another OJT term is already marked as current."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu.", "Database transaction error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID, Term_Code, Is_Current)",
            "INSERT OjtTerm (Term_Code, Term_Name, Starts_At, Ends_At, Is_Current)",
            "INSERT TermMilestone (Ojt_Term_ID, Milestone_Type, Starts_At, Ends_At, Description_Text)",
            "INSERT TermSetting (Ojt_Term_ID, Setting_Code, Setting_Value, Value_Type, Description_Text)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-13
    "FN-ADM-13": {
        "created_by": ANH,
        "description_vi": "Quản trị viên cập nhật thông tin kỳ OJT, các mốc thời gian TermMilestone và cờ kỳ hiện tại (Is_Current), đồng thời xóa cache ngữ cảnh chatbot khi mốc thay đổi.",
        "description_en": "An Admin updates an OJT term, its TermMilestone rows, and its Is_Current flag, invalidating chatbot context cache when milestones change.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Kỳ OJT tồn tại theo termId.",
        ],
        "postconditions": [
            "POST-1. OjtTerm và các TermMilestone được cập nhật nhất quán (BR-ADM-TRM-001, BR-ADM-TRM-002).",
            "POST-2. Cache Redis ai:chat:* được xóa để Chatbot RAG dùng mốc thời gian mới nhất từ TermMilestone.",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "termId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "OjtTerm.Ojt_Term_ID."},
            ],
            "body": [
                {"name": "termName", "in": "body", "type": "string", "required": True, "rule": "2..100 ký tự", "desc": "Tên hiển thị của kỳ."},
                {"name": "startsAt", "in": "body", "type": "string (ISO 8601)", "required": True, "rule": "Thời điểm hợp lệ", "desc": "Ngày bắt đầu kỳ."},
                {"name": "endsAt", "in": "body", "type": "string (ISO 8601)", "required": True, "rule": "Ends_At > Starts_At", "desc": "Ngày kết thúc kỳ."},
                {"name": "isCurrent", "in": "body", "type": "boolean", "required": True, "rule": "true | false", "desc": "Đánh dấu kỳ hiện tại."},
                {"name": "milestones", "in": "body", "type": "array<object>", "required": True, "rule": "Danh sách {milestoneType, startsAt, endsAt, descriptionText}", "desc": "Cập nhật/đồng bộ các mốc TermMilestone."},
            ],
            "example": {
                "termName": "Spring 2027 (Cập nhật)",
                "startsAt": "2027-01-04T00:00:00Z",
                "endsAt": "2027-04-18T23:59:59Z",
                "isCurrent": True,
                "milestones": [{"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-25T23:59:59Z", "descriptionText": "Gia hạn mở cổng"}],
            },
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId > 0, Ends_At > Starts_At và hợp lệ từng mốc TermMilestone; sai trả ERR_VALIDATION.",
            "2. Mở transaction; SELECT OjtTerm WITH (UPDLOCK) theo termId; không có trả ERR_NOT_FOUND.",
            "3. Nếu isCurrent = true: kiểm tra có OjtTerm khác (Ojt_Term_ID <> @termId) đang có Is_Current = 1 hay không; nếu có thì trả ERR_ADM_TERM_CURRENT_CONFLICT (409) để đảm bảo tại một thời điểm tối đa một kỳ hiện tại (UQ_OjtTerm_Current, BR-ADM-TRM-001).",
            "4. UPDATE OjtTerm SET Term_Name, Starts_At, Ends_At, Is_Current, Updated_At = SYSDATETIME().",
            "5. Đồng bộ bảng TermMilestone cho Ojt_Term_ID (cập nhật mốc đã có theo Milestone_Type, thêm mốc mới, xóa mốc loại bỏ) (BR-ADM-TRM-002).",
            "6. Commit transaction; xóa các khóa cache Redis ai:chat:* để Chatbot RAG đọc lại ngày chính thức mới nhất từ TermMilestone.",
            "7. Trả 200 với dữ liệu kỳ đã cập nhật.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termId > 0, Ends_At > Starts_At, and milestone payload; return ERR_VALIDATION on failure.",
            "2. Open a transaction; SELECT OjtTerm WITH (UPDLOCK) by termId; return ERR_NOT_FOUND if absent.",
            "3. If isCurrent = true: check whether another OjtTerm (Ojt_Term_ID <> @termId) has Is_Current = 1; if so return ERR_ADM_TERM_CURRENT_CONFLICT (409) per UQ_OjtTerm_Current and BR-ADM-TRM-001.",
            "4. UPDATE OjtTerm SET Term_Name, Starts_At, Ends_At, Is_Current, Updated_At = SYSDATETIME().",
            "5. Upsert/synchronize TermMilestone rows for Ojt_Term_ID (BR-ADM-TRM-002).",
            "6. Commit and purge Redis keys ai:chat:* so the RAG chatbot reads updated milestone dates.",
            "7. Return 200 with the updated term.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật kỳ OJT và mốc thời gian thành công.",
            "message_en": "OJT term and milestones updated successfully.",
            "data_example": {"termId": 3, "termCode": "SP2027", "isCurrent": True, "milestoneCount": 7},
            "data_fields": [
                {"name": "termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "termCode", "type": "string", "desc": "OjtTerm.Term_Code."},
                {"name": "isCurrent", "type": "boolean", "desc": "OjtTerm.Is_Current."},
                {"name": "milestoneCount", "type": "integer", "desc": "Số mốc TermMilestone hiện có của kỳ."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Khoảng thời gian kỳ hoặc mốc không hợp lệ.", "Invalid term period or milestone schedule."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_ADM_TERM_CURRENT_CONFLICT", "Đã có một kỳ OJT khác đang là kỳ hiện tại (Is_Current = 1).", "Another OJT term is already set as current."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID, Is_Current) WITH (UPDLOCK) WHERE Ojt_Term_ID = @termId",
            "SELECT OjtTerm (Ojt_Term_ID) WHERE Is_Current = 1 AND Ojt_Term_ID <> @termId",
            "UPDATE OjtTerm SET Term_Name, Starts_At, Ends_At, Is_Current, Updated_At",
            "MERGE / UPDATE / INSERT / DELETE TermMilestone WHERE Ojt_Term_ID = @termId",
            "Redis SCAN + DEL ai:chat:*",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-14
    "FN-ADM-14": {
        "created_by": ANH,
        "description_vi": "Quản trị viên cập nhật các tham số cấu hình động theo kỳ OJT (TermSetting) như MAX_CONCURRENT_APPLICATIONS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, ngưỡng tín chỉ và thời lượng OJT. Thay đổi chỉ áp dụng cho giao dịch mới phát sinh sau thời điểm cập nhật.",
        "description_en": "An Admin updates term-scoped dynamic settings (TermSetting) such as MAX_CONCURRENT_APPLICATIONS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, credit thresholds, and OJT duration. Changes affect only newly created transactions.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Kỳ OJT tồn tại theo termId.",
        ],
        "postconditions": [
            "POST-1. Các bản ghi TermSetting được cập nhật theo đúng Value_Type (BR-ADM-CFG-001).",
            "POST-2. Đơn, ca phỏng vấn hoặc Offer tạo trước đó giữ nguyên ảnh chụp tham số cũ (BR-ADM-CFG-002).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "termId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "OjtTerm.Ojt_Term_ID."},
            ],
            "body": [
                {"name": "settings", "in": "body", "type": "array<object>", "required": True, "rule": "Danh sách >= 1 phần tử {settingCode, settingValue, descriptionText}", "desc": "Các tham số TermSetting cần cập nhật."},
            ],
            "example": {
                "settings": [
                    {"settingCode": "MAX_CONCURRENT_APPLICATIONS", "settingValue": "1", "descriptionText": "Số đơn tối đa đồng thời"},
                    {"settingCode": "OFFER_DEFAULT_TTL_HOURS", "settingValue": "72", "descriptionText": "Hạn phản hồi Offer mặc định (giờ)"},
                    {"settingCode": "REMINDER_FIRST_HOURS", "settingValue": "24", "descriptionText": "Mốc nhắc lần 1 (giờ)"},
                ],
            },
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId > 0 và settings không rỗng; sai trả ERR_VALIDATION.",
            "2. Kiểm tra OjtTerm tồn tại theo termId; không có trả ERR_NOT_FOUND.",
            "3. Với từng phần tử trong settings: tra mã Setting_Code trong tập tham số TermSetting chuẩn (MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS, MIN_CREDIT_PERCENTAGE, COMBO_JS_REQUIRED_COURSE, COMBO_JSV_DEFAULT_ORG_CODE, STANDARD_OJT_WEEKS, STANDARD_OJT_HOURS, MIN_OJT_WEEKS, NO_RESPONSE_ESCALATION_DAYS, OJT_PASS_MIN_AVG_SCORE, OJT_PASS_MIN_CRITERION_SCORE, AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT); không tồn tại hoặc giá trị không khớp Value_Type (INT, DECIMAL, TEXT, BOOL) hoặc ngoài khoảng hợp lệ (ví dụ MAX_CONCURRENT_APPLICATIONS < 1, MIN_CREDIT_PERCENTAGE ngoài 0..100, MIN_OJT_WEEKS > STANDARD_OJT_WEEKS, OFFER_DEFAULT_TTL_HOURS < OFFER_MIN_TTL_HOURS) trả ERR_CFG_INVALID_VALUE_TYPE (422) (BR-ADM-CFG-001, BR-POL-DUR-001, BR-POL-ELG-001, BR-POL-COM-001).",
            "4. Mở transaction: UPDATE (hoặc INSERT nếu chưa có) TermSetting cho Ojt_Term_ID, cập nhật Updated_At = SYSDATETIME(). Không hồi tố các đơn hay Offer đã tạo trước đó (BR-ADM-CFG-002).",
            "5. Commit transaction, xóa cache Redis liên quan nếu có và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termId > 0 and non-empty settings list; return ERR_VALIDATION on failure.",
            "2. Verify OjtTerm exists; return ERR_NOT_FOUND if absent.",
            "3. For each item, validate Setting_Code against the supported TermSetting keys and verify Setting_Value matches Value_Type (INT, DECIMAL, TEXT, BOOL) and domain bounds (e.g. MAX_CONCURRENT_APPLICATIONS >= 1, MIN_CREDIT_PERCENTAGE in 0..100, MIN_OJT_WEEKS <= STANDARD_OJT_WEEKS, OFFER_DEFAULT_TTL_HOURS >= OFFER_MIN_TTL_HOURS); violations return ERR_CFG_INVALID_VALUE_TYPE (422) (BR-ADM-CFG-001, BR-POL-DUR-001, BR-POL-ELG-001, BR-POL-COM-001).",
            "4. Within a transaction: upsert TermSetting rows for Ojt_Term_ID; changes apply prospectively only (BR-ADM-CFG-002).",
            "5. Commit, invalidate relevant Redis cache keys, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật tham số kỳ OJT thành công.",
            "message_en": "Term settings updated successfully.",
            "data_example": {
                "termId": 3,
                "updatedSettings": [
                    {"settingCode": "MAX_CONCURRENT_APPLICATIONS", "settingValue": "1", "valueType": "INT"},
                    {"settingCode": "OFFER_DEFAULT_TTL_HOURS", "settingValue": "72", "valueType": "INT"},
                    {"settingCode": "REMINDER_FIRST_HOURS", "settingValue": "24", "valueType": "INT"},
                ],
            },
            "data_fields": [
                {"name": "termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "updatedSettings[]", "type": "array", "desc": "Danh sách TermSetting đã lưu (settingCode, settingValue, valueType)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Dữ liệu đầu vào thiếu hoặc sai cấu trúc.", "Missing or malformed request payload."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_CFG_INVALID_VALUE_TYPE", "Mã tham số không hợp lệ, sai kiểu dữ liệu hoặc vượt khoảng cho phép.", "Invalid setting code, data type, or out-of-range value."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu.", "Database transaction error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID) WHERE Ojt_Term_ID = @termId",
            "SELECT TermSetting (Term_Setting_ID, Setting_Code, Setting_Value, Value_Type) WHERE Ojt_Term_ID = @termId",
            "UPDATE / INSERT TermSetting (Ojt_Term_ID, Setting_Code, Setting_Value, Value_Type, Description_Text, Updated_At)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-15
    "FN-ADM-15": {
        "created_by": TAM,
        "description_vi": "Quản trị viên xem toàn bộ tham số cấu hình vận hành toàn cục từ bảng SystemConfig kèm kiểu giá trị, mô tả và người cập nhật gần nhất.",
        "description_en": "An Admin retrieves all global operational configuration parameters from SystemConfig with value types, descriptions, and the last updater.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 60 ký tự", "desc": "Tìm theo Config_Code hoặc Description_Text."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra keyword nếu có.",
            "2. Truy vấn SystemConfig LEFT JOIN Account ON SystemConfig.Updated_By_Account_ID = Account.Account_ID (lấy Display_Name người cập nhật) (BR-ADM-CFG-001).",
            "3. Lọc theo keyword nếu có, sắp xếp tăng dần theo Config_Code và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate optional keyword.",
            "2. Query SystemConfig LEFT JOIN Account ON SystemConfig.Updated_By_Account_ID = Account.Account_ID (BR-ADM-CFG-001).",
            "3. Filter by keyword if supplied, sort ascending by Config_Code, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách cấu hình hệ thống thành công.",
            "message_en": "System configuration retrieved successfully.",
            "data_example": {
                "items": [
                    {
                        "configCode": "POSTING_REQUIRES_ADMIN_APPROVAL",
                        "configValue": "true",
                        "valueType": "BOOL",
                        "descriptionText": "Bật duyệt tin tuyển dụng của Admin trước khi PUBLISHED",
                        "updatedByDisplayName": "Nguyễn Văn Minh Tâm",
                        "updatedAt": "2026-12-02T08:00:00Z",
                    },
                ],
            },
            "data_fields": [
                {"name": "items[].configCode", "type": "string", "desc": "SystemConfig.Config_Code."},
                {"name": "items[].configValue", "type": "string", "desc": "SystemConfig.Config_Value."},
                {"name": "items[].valueType", "type": "string", "desc": "INT, DECIMAL, TEXT hoặc BOOL."},
                {"name": "items[].descriptionText", "type": "string | null", "desc": "SystemConfig.Description_Text."},
                {"name": "items[].updatedByDisplayName", "type": "string | null", "desc": "Account.Display_Name của Admin cập nhật gần nhất."},
                {"name": "items[].updatedAt", "type": "string (ISO 8601)", "desc": "SystemConfig.Updated_At."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "keyword vượt quá độ dài cho phép.", "keyword exceeds max length."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT SystemConfig (System_Config_ID, Config_Code, Config_Value, Value_Type, Description_Text, Updated_By_Account_ID, Updated_At)",
            "LEFT JOIN Account (Display_Name) ON Updated_By_Account_ID = Account_ID",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-16
    "FN-ADM-16": {
        "created_by": TAM,
        "description_vi": "Quản trị viên cập nhật giá trị của một tham số cấu hình toàn cục (SystemConfig), kiểm tra ép kiểu theo Value_Type và miền giá trị an toàn, lưu dấu vết Admin thực hiện.",
        "description_en": "An Admin updates a global SystemConfig parameter, validating Value_Type and domain bounds and recording Updated_By_Account_ID.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Tham số configCode tồn tại trong bảng SystemConfig.",
        ],
        "postconditions": [
            "POST-1. SystemConfig.Config_Value và Updated_By_Account_ID được cập nhật (BR-ADM-CFG-001).",
            "POST-2. Thay đổi chỉ áp dụng cho giao dịch mới phát sinh sau thời điểm cập nhật (BR-ADM-CFG-002).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "configCode", "in": "path", "type": "string", "required": True, "rule": "1..60 ký tự, tồn tại trong SystemConfig", "desc": "Mã tham số toàn cục (SystemConfig.Config_Code)."},
            ],
            "body": [
                {"name": "configValue", "in": "body", "type": "string", "required": True, "rule": "1..200 ký tự, đúng kiểu Value_Type của tham số", "desc": "Giá trị mới dạng văn bản."},
                {"name": "descriptionText", "in": "body", "type": "string", "required": False, "rule": "Tối đa 300 ký tự", "desc": "Cập nhật mô tả tham số nếu cần."},
            ],
            "example": {"configValue": "15", "descriptionText": "Thời gian khóa tạm FEID sau 5 lần sai (phút)"},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra configCode và configValue không rỗng; sai trả ERR_VALIDATION.",
            "2. Đọc SystemConfig theo Config_Code; không tìm thấy trả ERR_NOT_FOUND.",
            "3. Kiểm tra configValue theo SystemConfig.Value_Type (INT, DECIMAL, TEXT, BOOL) và quy tắc miền riêng của từng khóa (ví dụ MIN_ACTIVE_ADMIN_ACCOUNTS >= 1, FEID_PASSWORD_MIN_LENGTH >= 6, LOGIN_MAX_FAILED_ATTEMPTS >= 1, LOGIN_LOCKOUT_MINUTES >= 1, MAX_CV_FILE_SIZE_MB trong 1..50, RAG_MIN_SIMILARITY_SCORE trong 0..1, AI_CALL_TIMEOUT_SECONDS >= 1); sai kiểu hoặc ngoài khoảng trả ERR_CFG_INVALID_VALUE_TYPE (422) (BR-ADM-CFG-001).",
            "4. UPDATE SystemConfig SET Config_Value = @val, Description_Text = COALESCE(@desc, Description_Text), Updated_By_Account_ID = @adminAccountId, Updated_At = SYSDATETIME(). Thay đổi không làm biến đổi giao dịch cũ (BR-ADM-CFG-002).",
            "5. Xóa cache cấu hình trong Redis (nếu có) và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate configCode and non-empty configValue; return ERR_VALIDATION on failure.",
            "2. Look up SystemConfig by Config_Code; return ERR_NOT_FOUND if absent.",
            "3. Validate configValue against SystemConfig.Value_Type (INT, DECIMAL, TEXT, BOOL) and per-key bounds (e.g., MIN_ACTIVE_ADMIN_ACCOUNTS >= 1, FEID_PASSWORD_MIN_LENGTH >= 6, RAG_MIN_SIMILARITY_SCORE in 0..1, AI_CALL_TIMEOUT_SECONDS >= 1); invalid type or range returns ERR_CFG_INVALID_VALUE_TYPE (422) (BR-ADM-CFG-001).",
            "4. UPDATE SystemConfig SET Config_Value = @val, Description_Text, Updated_By_Account_ID = @adminAccountId, Updated_At = SYSDATETIME(). Changes apply prospectively only (BR-ADM-CFG-002).",
            "5. Invalidate cached config in Redis and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Cập nhật cấu hình hệ thống thành công.",
            "message_en": "System configuration updated successfully.",
            "data_example": {
                "configCode": "LOGIN_LOCKOUT_MINUTES",
                "configValue": "15",
                "valueType": "INT",
                "updatedByAccountId": 1,
                "updatedAt": "2026-12-02T10:30:00Z",
            },
            "data_fields": [
                {"name": "configCode", "type": "string", "desc": "SystemConfig.Config_Code."},
                {"name": "configValue", "type": "string", "desc": "SystemConfig.Config_Value mới."},
                {"name": "valueType", "type": "string", "desc": "SystemConfig.Value_Type."},
                {"name": "updatedByAccountId", "type": "integer", "desc": "SystemConfig.Updated_By_Account_ID."},
                {"name": "updatedAt", "type": "string (ISO 8601)", "desc": "SystemConfig.Updated_At."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu configValue hoặc định dạng tham số không hợp lệ.", "Missing configValue or malformed input."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy Config_Code trong SystemConfig.", "Config_Code not found."),
            _e("ERR_CFG_INVALID_VALUE_TYPE", "Giá trị không khớp Value_Type hoặc vượt ngoài miền giá trị cho phép.", "Value does not match Value_Type or is out of bounds."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT SystemConfig (System_Config_ID, Config_Code, Value_Type) WHERE Config_Code = @configCode",
            "UPDATE SystemConfig SET Config_Value, Description_Text, Updated_By_Account_ID, Updated_At WHERE Config_Code = @configCode",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-17
    "FN-ADM-17": {
        "created_by": TAM,
        "description_vi": "Quản trị viên nhập danh sách sinh viên đủ điều kiện từ FAP giả lập (tệp Excel/CSV hoặc đồng bộ qua IFapGateway) vào kỳ OJT và tự động cấp tài khoản FEID cho sinh viên ELIGIBLE. Mật khẩu khởi tạo ngẫu nhiên được băm BCrypt và gửi thẳng tới email trường của từng sinh viên qua Gmail SMTP, tuyệt đối không trả mật khẩu trong response API.",
        "description_en": "An Admin imports eligible students from simulated FAP (Excel/CSV upload or IFapGateway sync) into an OJT term and issues FEID accounts for ELIGIBLE students. Random initial passwords are BCrypt-hashed and emailed to each student's university address via Gmail SMTP, never returned in the API response.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Kỳ OJT tồn tại theo termId; danh mục Major đã có các mã ngành tương ứng.",
            "PRE-3. Dịch vụ Gmail SMTP (IEmailSender) và IFapGateway khả dụng.",
        ],
        "postconditions": [
            "POST-1. Các bản ghi TermEnrollment (kèm Eligibility_Synced_At, Eligibility_Note) và StudentProfile được tạo/cập nhật theo kết quả từ FAP (BR-ADM-ELG-001, BR-SYS-FAP-001, BR-POL-ELG-001).",
            "POST-2. Sinh viên ELIGIBLE chưa có Account được cấp Account mới với Login_Provider = FEID, Feid_Username = Student_Code, Account_Role = STUDENT, Password_Hash BCrypt, Is_Password_Change_Required = 1; mật khẩu gốc gửi qua Gmail SMTP và không lưu/log/trả về API (BR-AUTH-009, BR-AUTH-010, BR-AUTH-011).",
            "POST-3. Sinh viên chuyển sang INELIGIBLE bị hủy các đơn đang hoạt động (Application_Status = CANCELLED) kèm ApplicationStatusHistory (BR-STU-ELG-001).",
        ],
        "request": {
            "content_type": "multipart/form-data",
            "params": [
                {"name": "termId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "OjtTerm.Ojt_Term_ID."},
            ],
            "body": [
                {"name": "file", "in": "body", "type": "file", "required": False, "rule": "Tệp .xlsx hoặc .csv xuất từ FAP (bắt buộc nếu source = FILE)", "desc": "Danh sách sinh viên gồm cột Student_Code, Full_Name, Email, Major_Code, Eligibility_Status, Eligibility_Note, Has_Attended_Orientation."},
                {"name": "source", "in": "body", "type": "string", "required": False, "rule": "FILE | FAP_GATEWAY, mặc định FILE", "desc": "Đọc từ tệp tải lên hoặc kéo trực tiếp từ IFapGateway."},
                {"name": "issueFeidAccounts", "in": "body", "type": "boolean", "required": False, "rule": "Mặc định true", "desc": "Tự động cấp tài khoản FEID cho sinh viên ELIGIBLE chưa có tài khoản."},
            ],
            "example": {"source": "FILE", "issueFeidAccounts": True},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId > 0 và tham số source; kiểm tra OjtTerm tồn tại (ERR_NOT_FOUND nếu thiếu).",
            "2. Đọc SystemConfig FEID_PASSWORD_MIN_LENGTH (mặc định 8).",
            "3. Gọi IFapGateway đọc tệp Excel/CSV hoặc gọi FAP giả lập; nếu kết nối FAP thất bại trả ERR_FAP_UNAVAILABLE (502); nếu sai định dạng tệp, thiếu cột bắt buộc hoặc không có dòng dữ liệu trả ERR_ADM_IMPORT_FORMAT_INVALID (422) (BR-SYS-FAP-001).",
            "4. Mở transaction theo lô từng sinh viên hợp lệ; kiểm tra từng dòng: tra Major theo Major_Code; nếu thiếu hoặc sai định dạng MSSV/Email thì ghi vào danh sách skippedItems kèm lý do (theo quy tắc ERR_AUTH_FEID_NOT_ELIGIBLE).",
            "5. Kiểm tra xung đột danh tính (BR-AUTH-009, BR-AUTH-010): nếu Email đã thuộc Account khác vai trò (RECRUITER/ADMIN) hoặc Student_Code đã gắn với Email khác thì không cấp FEID, đưa vào skippedItems (lý do trùng/xung đột tài khoản).",
            "6. Nếu dòng là ELIGIBLE (đạt điều kiện tín chỉ theo BR-POL-ELG-001): tạo hoặc cập nhật StudentProfile (Student_Code, Full_Name, Major_ID); nếu chưa có Account và issueFeidAccounts = true thì sinh mật khẩu ngẫu nhiên >= FEID_PASSWORD_MIN_LENGTH gồm chữ cái và chữ số, băm BCrypt (BR-AUTH-011), INSERT Account (Email, Display_Name = Full_Name, Login_Provider = 'FEID', Feid_Username = Student_Code, Password_Hash, Is_Password_Change_Required = 1, Account_Role = 'STUDENT', Account_Status = 'ACTIVE') (BR-AUTH-010); tạo/cập nhật TermEnrollment (Enrollment_Status = 'ELIGIBLE', Has_Attended_Orientation, Eligibility_Note = NULL, Eligibility_Synced_At = SYSDATETIME()) (BR-ADM-ELG-001).",
            "7. Nếu dòng là INELIGIBLE: không cấp tài khoản FEID (BR-AUTH-010); cập nhật/tạo TermEnrollment (Enrollment_Status = 'INELIGIBLE', Eligibility_Note bắt buộc ghi lý do từ FAP, Eligibility_Synced_At = SYSDATETIME()) (BR-ADM-ELG-001); nếu sinh viên đang có đơn hoạt động trong kỳ thì chuyển các đơn đó sang CANCELLED và ghi ApplicationStatusHistory (BR-STU-ELG-001).",
            "8. Commit transaction; với mỗi tài khoản FEID mới cấp, gọi IEmailSender gửi thông tin đăng nhập (Feid_Username và mật khẩu khởi tạo) tới Email trường qua Gmail SMTP (BR-AUTH-010). Tuyệt đối không ghi log và không trả mật khẩu trong API response.",
            "9. Nếu toàn bộ tệp đều không đủ điều kiện cấp khi yêu cầu cấp đơn lẻ hoặc không có dòng hợp lệ nào có thể trả ERR_AUTH_FEID_NOT_ELIGIBLE; ngược lại trả 200 chỉ gồm thống kê importedCount, issuedFeidCount, ineligibleCount, skippedCount và skippedItems.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termId > 0 and source; verify OjtTerm exists (else ERR_NOT_FOUND).",
            "2. Read SystemConfig FEID_PASSWORD_MIN_LENGTH (default 8).",
            "3. Parse the uploaded Excel/CSV or sync from simulated FAP via IFapGateway; connection failure returns ERR_FAP_UNAVAILABLE (502); invalid format or missing columns returns ERR_ADM_IMPORT_FORMAT_INVALID (422) (BR-SYS-FAP-001).",
            "4. Validate each row against Major_Code, Student_Code, and Email; rows failing validation are recorded in skippedItems with reason.",
            "5. Check identity conflicts (BR-AUTH-009, BR-AUTH-010): if Email belongs to a non-STUDENT Account or Student_Code conflicts with another Account, skip issuing FEID and record the reason in skippedItems.",
            "6. For ELIGIBLE rows (meeting credit policy BR-POL-ELG-001): upsert StudentProfile; if no Account exists and issueFeidAccounts = true, generate a random password >= FEID_PASSWORD_MIN_LENGTH with letters and digits, hash with BCrypt (BR-AUTH-011), and INSERT Account (Login_Provider = 'FEID', Feid_Username = Student_Code, Password_Hash, Is_Password_Change_Required = 1, Account_Role = 'STUDENT', Account_Status = 'ACTIVE') (BR-AUTH-010); upsert TermEnrollment with Eligibility_Synced_At = SYSDATETIME() (BR-ADM-ELG-001).",
            "7. For INELIGIBLE rows: do NOT issue a FEID account (BR-AUTH-010); upsert TermEnrollment (Enrollment_Status = 'INELIGIBLE', Eligibility_Note, Eligibility_Synced_At = SYSDATETIME()) (BR-ADM-ELG-001); cancel any active Applications in that term to CANCELLED with ApplicationStatusHistory (BR-STU-ELG-001).",
            "8. Commit and send each newly issued FEID password to the student's university Email via IEmailSender (Gmail SMTP) (BR-AUTH-010). Never log or return passwords in the API response.",
            "9. Return 200 with summary counts only (importedCount, issuedFeidCount, ineligibleCount, skippedCount, skippedItems).",
        ],
        "success": {
            "status": 200,
            "message_vi": "Nhập danh sách sinh viên và cấp tài khoản FEID hoàn tất.",
            "message_en": "Eligible students imported and FEID accounts processed.",
            "data_example": {
                "termId": 3,
                "importedCount": 120,
                "issuedFeidCount": 115,
                "ineligibleCount": 3,
                "skippedCount": 2,
                "skippedItems": [
                    {"rowNumber": 44, "studentCode": "SE180099", "reason": "Email đã gắn với tài khoản khác"},
                ],
            },
            "data_fields": [
                {"name": "termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "importedCount", "type": "integer", "desc": "Tổng số bản ghi TermEnrollment được tạo/cập nhật."},
                {"name": "issuedFeidCount", "type": "integer", "desc": "Số tài khoản FEID mới được cấp và đã gửi email khởi tạo."},
                {"name": "ineligibleCount", "type": "integer", "desc": "Số sinh viên ở trạng thái INELIGIBLE."},
                {"name": "skippedCount", "type": "integer", "desc": "Số dòng bị bỏ qua do xung đột hoặc sai dữ liệu."},
                {"name": "skippedItems[]", "type": "array", "desc": "Chi tiết dòng bỏ qua: rowNumber, studentCode, reason (không chứa mật khẩu)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số termId hoặc source không hợp lệ.", "Invalid termId or source parameter."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_ADM_IMPORT_FORMAT_INVALID", "Tệp Excel/CSV từ FAP sai định dạng hoặc thiếu cột bắt buộc.", "Uploaded FAP file has invalid format or missing columns."),
            _e("ERR_AUTH_FEID_NOT_ELIGIBLE", "Sinh viên không đủ điều kiện hoặc MSSV/Email đã gắn với tài khoản khác.", "Student not eligible or code/email already linked to another account."),
            _e("ERR_FAP_UNAVAILABLE", "Không kết nối được FAP (giả lập).", "Simulated FAP service unavailable."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu hoặc Gmail SMTP.", "Database or SMTP error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID) WHERE Ojt_Term_ID = @termId",
            "SELECT SystemConfig (Config_Value) WHERE Config_Code = 'FEID_PASSWORD_MIN_LENGTH'",
            "SELECT Major (Major_ID, Major_Code)",
            "SELECT Account (Account_ID, Email, Feid_Username) LEFT JOIN StudentProfile (Student_Profile_ID, Student_Code)",
            "INSERT Account (Email, Display_Name, Login_Provider = 'FEID', Feid_Username, Password_Hash, Is_Password_Change_Required = 1, Account_Role = 'STUDENT', Account_Status = 'ACTIVE')",
            "INSERT / UPDATE StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name)",
            "MERGE / INSERT / UPDATE TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)",
            "UPDATE Application SET Application_Status = 'CANCELLED'; INSERT ApplicationStatusHistory (khi chuyển sang INELIGIBLE)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-18
    "FN-ADM-18": {
        "created_by": THU,
        "description_vi": "Quản trị viên xem danh sách sinh viên tham gia một kỳ OJT kèm trạng thái điều kiện (ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE), dấu thời gian đồng bộ FAP và thông tin vị trí đã chốt nếu có.",
        "description_en": "An Admin lists students enrolled in an OJT term with their eligibility/placement status, FAP sync timestamp, and placed posting details.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Kỳ OJT tồn tại theo termId.",
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "termId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "OjtTerm.Ojt_Term_ID."},
            ] + _PAGE + [
                {"name": "status", "in": "query", "type": "string", "required": False, "rule": "ELIGIBLE | ACTIVE | PLACED | AWAITING_ASSIGNMENT | INELIGIBLE", "desc": "Lọc theo TermEnrollment.Enrollment_Status."},
                {"name": "majorId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo StudentProfile.Major_ID."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo Student_Code, Full_Name hoặc Email."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId > 0 và tham số lọc; sai trả ERR_VALIDATION.",
            "2. Kiểm tra OjtTerm tồn tại; không có trả ERR_NOT_FOUND.",
            "3. Truy vấn TermEnrollment JOIN StudentProfile JOIN Account JOIN Major LEFT JOIN Application (Placed_Application_ID) LEFT JOIN JobPosting LEFT JOIN Organization WHERE TermEnrollment.Ojt_Term_ID = @termId.",
            "4. Áp dụng bộ lọc Enrollment_Status (bao gồm AWAITING_ASSIGNMENT theo BR-STU-OFR-003 và INELIGIBLE kèm Eligibility_Note theo BR-ADM-ELG-001), majorId, keyword; phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termId > 0 and query filters; return ERR_VALIDATION on failure.",
            "2. Verify OjtTerm exists; return ERR_NOT_FOUND if absent.",
            "3. Query TermEnrollment JOIN StudentProfile JOIN Account JOIN Major LEFT JOIN Application (Placed_Application_ID) LEFT JOIN JobPosting LEFT JOIN Organization WHERE TermEnrollment.Ojt_Term_ID = @termId.",
            "4. Apply filters for Enrollment_Status (including AWAITING_ASSIGNMENT per BR-STU-OFR-003 and INELIGIBLE with Eligibility_Note per BR-ADM-ELG-001), majorId, and keyword; paginate and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách sinh viên trong kỳ OJT thành công.",
            "message_en": "Term enrollments retrieved successfully.",
            "data_example": {
                "items": [{
                    "termEnrollmentId": 401,
                    "studentProfileId": 901,
                    "studentCode": "SE180001",
                    "fullName": "Nguyễn Văn An",
                    "email": "anvnse180001@fpt.edu.vn",
                    "majorCode": "SE",
                    "enrollmentStatus": "ELIGIBLE",
                    "hasAttendedOrientation": True,
                    "eligibilityNote": None,
                    "eligibilitySyncedAt": "2026-12-01T09:00:00Z",
                    "placedOrganizationName": None,
                    "placedAt": None,
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].termEnrollmentId", "type": "integer", "desc": "TermEnrollment.Term_Enrollment_ID."},
                {"name": "items[].studentProfileId", "type": "integer", "desc": "StudentProfile.Student_Profile_ID."},
                {"name": "items[].studentCode", "type": "string", "desc": "StudentProfile.Student_Code."},
                {"name": "items[].fullName", "type": "string", "desc": "StudentProfile.Full_Name."},
                {"name": "items[].email", "type": "string", "desc": "Account.Email."},
                {"name": "items[].majorCode", "type": "string", "desc": "Major.Major_Code."},
                {"name": "items[].enrollmentStatus", "type": "string", "desc": "TermEnrollment.Enrollment_Status."},
                {"name": "items[].hasAttendedOrientation", "type": "boolean", "desc": "TermEnrollment.Has_Attended_Orientation."},
                {"name": "items[].eligibilityNote", "type": "string | null", "desc": "TermEnrollment.Eligibility_Note."},
                {"name": "items[].eligibilitySyncedAt", "type": "string (ISO 8601) | null", "desc": "TermEnrollment.Eligibility_Synced_At."},
                {"name": "items[].placedOrganizationName", "type": "string | null", "desc": "Tên đơn vị đã chốt (nếu PLACED)."},
                {"name": "items[].placedAt", "type": "string (ISO 8601) | null", "desc": "TermEnrollment.Placed_At."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số truy vấn hoặc status không hợp lệ.", "Invalid query parameters or status."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID) WHERE Ojt_Term_ID = @termId",
            "SELECT TermEnrollment (Term_Enrollment_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At, Placed_At, Placed_Application_ID)",
            "JOIN StudentProfile (Student_Profile_ID, Student_Code, Full_Name) JOIN Account (Email) JOIN Major (Major_Code)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-19
    "FN-ADM-19": {
        "created_by": ANH,
        "description_vi": "Quản trị viên xem bảng số liệu thống kê tổng quan của kỳ OJT (số sinh viên theo trạng thái, tỷ lệ chốt vị trí, tổng đơn ứng tuyển, tổng tin và chỉ tiêu còn lại) được tính động trực tiếp từ dữ liệu giao dịch.",
        "description_en": "An Admin views live OJT term dashboard KPIs (student counts by enrollment status, placement rate, application counts, posting counts, and remaining quota) computed dynamically from transactional tables.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu; mọi số liệu tổng hợp được tính động tại thời điểm truy vấn (BR-ADM-REP-001).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "termId", "in": "query", "type": "integer", "required": False, "rule": "> 0; mặc định kỳ có Is_Current = 1", "desc": "OjtTerm.Ojt_Term_ID cần thống kê."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId nếu truyền (> 0, sai trả ERR_VALIDATION).",
            "2. Xác định OjtTerm: theo termId hoặc kỳ có Is_Current = 1; không có kỳ trả ERR_NOT_FOUND.",
            "3. Tính động trên TermEnrollment theo Ojt_Term_ID: tổng số sinh viên theo từng Enrollment_Status (ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE) và tỷ lệ chốt vị trí (BR-ADM-REP-001).",
            "4. Tính động trên JobPosting và Offer theo Ojt_Term_ID: số tin PUBLISHED, tổng Quota_Count, số Offer đang giữ chỗ (Offer_Status IN ('OFFERED', 'ACCEPTED')), và tổng chỉ tiêu còn lại = SUM(Quota_Count) - COUNT(Offer giữ chỗ) (BR-ADM-REP-001).",
            "5. Tính động số Application theo từng Application_Status thuộc kỳ và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate optional termId > 0, else return ERR_VALIDATION.",
            "2. Resolve OjtTerm by termId or Is_Current = 1; return ERR_NOT_FOUND if missing.",
            "3. Aggregate TermEnrollment counts by Enrollment_Status (ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE) and placement rate dynamically (BR-ADM-REP-001).",
            "4. Aggregate JobPosting and Offer figures: published postings, total Quota_Count, held offers (OFFERED/ACCEPTED), and remaining quota dynamically (BR-ADM-REP-001).",
            "5. Aggregate Application counts by Application_Status for the term and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy thống kê tổng quan thành công.",
            "message_en": "Dashboard statistics retrieved successfully.",
            "data_example": {
                "termId": 3,
                "termCode": "SP2027",
                "enrollments": {"total": 450, "eligible": 120, "active": 180, "placed": 135, "awaitingAssignment": 10, "ineligible": 5, "placementRatePercent": 30.34},
                "postings": {"publishedCount": 42, "totalQuota": 210, "heldOffersCount": 148, "remainingQuota": 62},
                "applications": {"total": 295, "submitted": 40, "underReview": 55, "shortlisted": 35, "interviewScheduled": 20, "offered": 13, "accepted": 135},
            },
            "data_fields": [
                {"name": "termId / termCode", "type": "integer / string", "desc": "Kỳ OJT được thống kê."},
                {"name": "enrollments", "type": "object", "desc": "Phân bổ sinh viên theo Enrollment_Status và tỷ lệ chốt."},
                {"name": "postings", "type": "object", "desc": "Số tin PUBLISHED, tổng Quota_Count, Offer giữ chỗ và chỉ tiêu còn lại."},
                {"name": "applications", "type": "object", "desc": "Số đơn theo từng Application_Status."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "termId không hợp lệ.", "Invalid termId."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT hoặc chưa có kỳ hiện tại.", "OJT term not found or no current term."),
            _e("ERR_INTERNAL", "Lỗi truy vấn thống kê.", "Database aggregation error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID, Term_Code, Is_Current)",
            "SELECT Enrollment_Status, COUNT(*) FROM TermEnrollment WHERE Ojt_Term_ID = @termId GROUP BY Enrollment_Status",
            "SELECT COUNT(*), SUM(Quota_Count) FROM JobPosting WHERE Ojt_Term_ID = @termId AND Deleted_At IS NULL",
            "SELECT Application_Status, COUNT(*) FROM Application JOIN JobPosting WHERE Ojt_Term_ID = @termId GROUP BY Application_Status",
            "SELECT Offer_Status, COUNT(*) FROM Offer JOIN Application JOIN JobPosting WHERE Ojt_Term_ID = @termId GROUP BY Offer_Status",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-20
    "FN-ADM-20": {
        "created_by": TAM,
        "description_vi": "Thống kê thiếu hụt kỹ năng toàn hệ thống bằng cách đối chiếu nhu cầu kỹ năng trong JobPosting_Skill của các tin đang mở với tập kỹ năng trong CV_Skill của sinh viên đủ điều kiện trong kỳ, kèm nhận định tổng hợp từ AI-Service (có fallback giữ nguyên bảng số liệu SQL nếu AI lỗi).",
        "description_en": "Computes system-wide skill-gap analytics by comparing skill demand in published JobPosting_Skill rows against student supply in CV_Skill for eligible students, optionally enriched with an AI summary (falling back safely to SQL metrics when AI is unavailable).",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu giao dịch; kết quả AI chỉ mang tính tham khảo cho công tác đào tạo và kết nối doanh nghiệp (BR-AI-HUM-001).",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "termId", "in": "query", "type": "integer", "required": False, "rule": "> 0; mặc định kỳ hiện tại", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "majorId", "in": "query", "type": "integer", "required": False, "rule": "> 0", "desc": "Lọc theo Major_ID nếu cần."},
                {"name": "includeAiSummary", "in": "query", "type": "boolean", "required": False, "rule": "Mặc định true", "desc": "Có gọi AI-Service sinh khuyến nghị tổng hợp hay không."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId, majorId; sai trả ERR_VALIDATION.",
            "2. Đọc SystemConfig SKILL_GAP_MIN_SAMPLE_SIZE (mặc định 5) và AI_CALL_TIMEOUT_SECONDS (mặc định 15).",
            "3. Truy vấn nhu cầu kỹ năng: đếm số JobPosting (Posting_Status = 'PUBLISHED', Deleted_At IS NULL, thuộc kỳ) theo từng Skill_ID qua JobPosting_Skill JOIN Skill (BR-ADM-REP-002).",
            "4. Truy vấn nguồn cung kỹ năng: đếm số sinh viên có TermEnrollment (Enrollment_Status IN ('ELIGIBLE', 'ACTIVE', 'PLACED')) sở hữu kỹ năng đó trong CV_Skill JOIN CV (Deleted_At IS NULL) (BR-ADM-REP-002).",
            "5. Lọc các kỹ năng có mẫu tối thiểu >= SKILL_GAP_MIN_SAMPLE_SIZE, tính gapCount = demandCount - supplyCount và gapRatio.",
            "6. Nếu includeAiSummary = true: kiểm tra cache Redis ai:skillgap:{termId}:{majorId}; nếu chưa có, gọi IAiClient POST /internal/skill-gap kèm header X-Internal-Key (BR-AUTH-006), chỉ truyền bảng số liệu tổng hợp (không truyền PII sinh viên), timeout AI_CALL_TIMEOUT_SECONDS.",
            "7. AI-Service trả về tóm tắt xu hướng và gợi ý bổ sung kỹ năng mang tính tham khảo (BR-AI-HUM-001); lưu cache Redis.",
            "8. Nếu AI-Service quá hạn/lỗi hoặc circuit breaker mở: kích hoạt chế độ dự phòng (BR-AI-FLB-001) trả nguyên bảng số liệu SQL kèm aiSummary = null và fallbackActive = true (hoặc mã ERR_AI_SERVICE_FALLBACK_ACTIVE / ERR_AI_UNAVAILABLE nếu yêu cầu chế độ AI bắt buộc).",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate optional termId and majorId; return ERR_VALIDATION on failure.",
            "2. Read SystemConfig SKILL_GAP_MIN_SAMPLE_SIZE (default 5) and AI_CALL_TIMEOUT_SECONDS (default 15).",
            "3. Query demand: count distinct PUBLISHED JobPosting rows in the term per Skill_ID via JobPosting_Skill JOIN Skill (BR-ADM-REP-002).",
            "4. Query supply: count distinct eligible/active/placed students in the term holding each Skill_ID via CV_Skill JOIN CV (Deleted_At IS NULL) (BR-ADM-REP-002).",
            "5. Filter skills meeting SKILL_GAP_MIN_SAMPLE_SIZE and compute gapCount and gapRatio.",
            "6. If includeAiSummary = true: check Redis cache ai:skillgap:{termId}:{majorId}; on miss call IAiClient POST /internal/skill-gap with X-Internal-Key (BR-AUTH-006) passing aggregated statistics only (no student PII) within AI_CALL_TIMEOUT_SECONDS.",
            "7. AI-Service returns advisory narrative recommendations (BR-AI-HUM-001); store in Redis cache.",
            "8. On AI timeout/failure or open circuit breaker: activate fallback mode (BR-AI-FLB-001) returning SQL metrics with aiSummary = null and fallbackActive = true (or ERR_AI_SERVICE_FALLBACK_ACTIVE / ERR_AI_UNAVAILABLE if strict AI mode is requested).",
        ],
        "success": {
            "status": 200,
            "message_vi": "Thống kê thiếu hụt kỹ năng thành công.",
            "message_en": "Skill-gap analytics retrieved successfully.",
            "data_example": {
                "termId": 3,
                "minSampleSize": 5,
                "skills": [
                    {"skillId": 12, "skillName": "Docker", "skillCategory": "TOOL", "demandPostingsCount": 24, "supplyStudentsCount": 9, "gapCount": 15},
                ],
                "aiSummary": "Kỹ năng Docker và Kubernetes có độ chênh lệch cung-cầu cao nhất trong kỳ SP2027 (chỉ mang tính tham khảo).",
                "fallbackActive": False,
            },
            "data_fields": [
                {"name": "termId", "type": "integer", "desc": "OjtTerm.Ojt_Term_ID."},
                {"name": "minSampleSize", "type": "integer", "desc": "Ngưỡng SKILL_GAP_MIN_SAMPLE_SIZE đã áp dụng."},
                {"name": "skills[]", "type": "array", "desc": "Danh sách kỹ năng: skillId, skillName, skillCategory, demandPostingsCount, supplyStudentsCount, gapCount."},
                {"name": "aiSummary", "type": "string | null", "desc": "Nhận định tham khảo do AI sinh (null khi fallback)."},
                {"name": "fallbackActive", "type": "boolean", "desc": "true nếu AI-Service không khả dụng và chỉ trả số liệu SQL."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số termId hoặc majorId không hợp lệ.", "Invalid termId or majorId."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_AI_SERVICE_FALLBACK_ACTIVE", "AI-Service quá tải hoặc quá thời gian AI_CALL_TIMEOUT_SECONDS, đang dùng chế độ dự phòng.", "AI service failed or timed out; fallback mode active."),
            _e("ERR_AI_UNAVAILABLE", "AI-Service tạm thời không khả dụng (circuit breaker mở).", "AI service temporarily unavailable."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT SystemConfig (Config_Value) WHERE Config_Code IN ('SKILL_GAP_MIN_SAMPLE_SIZE', 'AI_CALL_TIMEOUT_SECONDS')",
            "SELECT Skill_ID, COUNT(DISTINCT JobPosting.Job_Posting_ID) FROM JobPosting_Skill JOIN JobPosting JOIN Skill WHERE Posting_Status = 'PUBLISHED'",
            "SELECT Skill_ID, COUNT(DISTINCT TermEnrollment.Student_Profile_ID) FROM CV_Skill JOIN CV JOIN StudentProfile JOIN TermEnrollment WHERE CV.Deleted_At IS NULL",
            "Redis GET/SET ai:skillgap:{termId}:{majorId}",
        ],
        "ai_call": {
            "endpoint": "POST /internal/skill-gap",
            "timeout_s": 15,
            "fallback_vi": "Nếu AI-Service lỗi hoặc quá AI_CALL_TIMEOUT_SECONDS, vẫn trả đầy đủ bảng số liệu thiếu hụt kỹ năng tính bằng SQL từ JobPosting_Skill và CV_Skill với aiSummary = null và fallbackActive = true (BR-AI-FLB-001).",
        },
    },

    # ------------------------------------------------------------------ FN-ADM-21
    "FN-ADM-21": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên xem danh sách các tài liệu tri thức nguồn (KnowledgeDocument) dùng cho Chatbot RAG, lọc theo loại tài liệu, kỳ áp dụng và trạng thái hiệu lực.",
        "description_en": "An Admin lists KnowledgeDocument records used by the RAG chatbot, filtered by document type, applicable term, and active flag.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "documentType", "in": "query", "type": "string", "required": False, "rule": "REGULATION | FAQ | ANNOUNCEMENT | ORGANIZATION", "desc": "Lọc theo KnowledgeDocument.Document_Type."},
                {"name": "isActive", "in": "query", "type": "boolean", "required": False, "rule": "true | false", "desc": "Lọc theo KnowledgeDocument.Is_Active."},
                {"name": "applicableTermCode", "in": "query", "type": "string", "required": False, "rule": "Tối đa 20 ký tự", "desc": "Lọc theo Applicable_Term_Code."},
                {"name": "keyword", "in": "query", "type": "string", "required": False, "rule": "Tối đa 100 ký tự", "desc": "Tìm theo Document_Title hoặc Source_Name."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra các tham số lọc (documentType, page, pageSize); sai trả ERR_VALIDATION.",
            "2. Truy vấn KnowledgeDocument WHERE Deleted_At IS NULL, áp dụng bộ lọc Document_Type, Is_Active, Applicable_Term_Code và keyword (BR-AI-RAG-001, BR-POL-TRK-001).",
            "3. Sắp xếp Effective_From_At giảm dần, phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate query parameters (documentType, page, pageSize); return ERR_VALIDATION on failure.",
            "2. Query KnowledgeDocument WHERE Deleted_At IS NULL applying filters for Document_Type, Is_Active, Applicable_Term_Code, and keyword (BR-AI-RAG-001, BR-POL-TRK-001).",
            "3. Order by Effective_From_At descending, paginate, and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách tài liệu tri thức thành công.",
            "message_en": "Knowledge documents retrieved successfully.",
            "data_example": {
                "items": [{
                    "documentId": 12,
                    "documentTitle": "Quy chế OJT Spring 2027",
                    "sourceName": "Phòng Đào tạo FPTU HCM",
                    "documentType": "REGULATION",
                    "applicableTermCode": "SP2027",
                    "effectiveFromAt": "2026-11-01T00:00:00Z",
                    "effectiveToAt": None,
                    "confidenceLevel": "HIGH",
                    "isIndexed": True,
                    "isActive": True,
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].documentId", "type": "integer", "desc": "KnowledgeDocument.Knowledge_Document_ID."},
                {"name": "items[].documentTitle", "type": "string", "desc": "KnowledgeDocument.Document_Title."},
                {"name": "items[].sourceName", "type": "string", "desc": "KnowledgeDocument.Source_Name."},
                {"name": "items[].documentType", "type": "string", "desc": "REGULATION, FAQ, ANNOUNCEMENT hoặc ORGANIZATION."},
                {"name": "items[].applicableTermCode", "type": "string | null", "desc": "KnowledgeDocument.Applicable_Term_Code."},
                {"name": "items[].effectiveFromAt / effectiveToAt", "type": "string (ISO 8601) | null", "desc": "Khoảng thời gian hiệu lực."},
                {"name": "items[].confidenceLevel", "type": "string", "desc": "HIGH, MEDIUM hoặc LOW."},
                {"name": "items[].isIndexed", "type": "boolean", "desc": "true nếu Vector_Point_ID khác NULL."},
                {"name": "items[].isActive", "type": "boolean", "desc": "KnowledgeDocument.Is_Active."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số lọc hoặc phân trang không hợp lệ.", "Invalid filter or paging parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT KnowledgeDocument (Knowledge_Document_ID, Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Effective_To_At, Confidence_Level, Vector_Point_ID, Is_Active, Deleted_At)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-22
    "FN-ADM-22": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên tải lên tài liệu tri thức mới (quy định, FAQ, thông báo), lưu tệp gốc lên Cloudinary (IFileStorage), ghi bản ghi KnowledgeDocument và gọi AI-Service lập chỉ mục vector vào Qdrant để phục vụ Chatbot RAG.",
        "description_en": "An Admin uploads a new knowledge document, stores the original file in Cloudinary via IFileStorage, persists KnowledgeDocument, and invokes the AI-Service to chunk and index vectors into Qdrant for the RAG chatbot.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Cloudinary (IFileStorage) và AI-Service / Qdrant khả dụng.",
        ],
        "postconditions": [
            "POST-1. Tạo mới bản ghi KnowledgeDocument kèm Storage_Path, Vector_Point_ID và Is_Active = 1 (BR-AI-RAG-001).",
            "POST-2. Cache hội thoại ai:chat:* trong Redis bị xóa để chatbot dùng tri thức mới.",
        ],
        "request": {
            "content_type": "multipart/form-data",
            "params": [],
            "body": [
                {"name": "file", "in": "body", "type": "file", "required": True, "rule": "PDF, DOCX, TXT hoặc MD (tối đa 20 MB)", "desc": "Tệp tài liệu tri thức gốc."},
                {"name": "documentTitle", "in": "body", "type": "string", "required": True, "rule": "2..300 ký tự", "desc": "Tiêu đề hiển thị khi trích nguồn."},
                {"name": "sourceName", "in": "body", "type": "string", "required": True, "rule": "2..200 ký tự", "desc": "Nơi ban hành (ví dụ Phòng Đào tạo, P. QHDN)."},
                {"name": "documentType", "in": "body", "type": "string", "required": True, "rule": "REGULATION | FAQ | ANNOUNCEMENT | ORGANIZATION", "desc": "Loại tài liệu."},
                {"name": "applicableTermCode", "in": "body", "type": "string", "required": False, "rule": "Tối đa 20 ký tự; khớp OjtTerm.Term_Code nếu có", "desc": "Mã kỳ áp dụng (null nếu dùng chung)."},
                {"name": "effectiveFromAt", "in": "body", "type": "string (ISO 8601)", "required": True, "rule": "Thời điểm hợp lệ", "desc": "Ngày bắt đầu hiệu lực."},
                {"name": "effectiveToAt", "in": "body", "type": "string (ISO 8601)", "required": False, "rule": "Nếu có phải > effectiveFromAt", "desc": "Ngày hết hiệu lực."},
                {"name": "confidenceLevel", "in": "body", "type": "string", "required": False, "rule": "HIGH | MEDIUM | LOW, mặc định MEDIUM", "desc": "Mức tin cậy của nguồn."},
            ],
            "example": {
                "documentTitle": "Hướng dẫn thực tập OJT Spring 2027",
                "sourceName": "Phòng QHDN",
                "documentType": "REGULATION",
                "applicableTermCode": "SP2027",
                "effectiveFromAt": "2026-11-01T00:00:00Z",
                "confidenceLevel": "HIGH",
            },
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra tệp và toàn bộ trường metadata (Document_Type, Confidence_Level, Effective_To_At IS NULL OR Effective_To_At > Effective_From_At); sai trả ERR_VALIDATION.",
            "2. Nếu có applicableTermCode: kiểm tra tồn tại trong OjtTerm.Term_Code; không khớp trả ERR_VALIDATION.",
            "3. Gọi IFileStorage tải tệp gốc lên Cloudinary; lỗi kho lưu trữ trả ERR_FILE_STORAGE_UNAVAILABLE (502).",
            "4. INSERT KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Effective_To_At, Confidence_Level, Storage_Path, Vector_Point_ID = NULL, Is_Active = 1).",
            "5. Gọi IAiClient POST /internal/knowledge/ingest kèm header X-Internal-Key (BR-AUTH-006) truyền {knowledgeDocumentId, storagePath, documentTitle, sourceName, documentType, applicableTermCode, effectiveFromAt, effectiveToAt, confidenceLevel} với timeout 30s.",
            "6. AI-Service phân đoạn văn bản, tạo embedding bằng Gemini và nạp vào Qdrant kèm metadata; trả vectorPointId. Backend UPDATE KnowledgeDocument SET Vector_Point_ID = @vectorPointId, Updated_At = SYSDATETIME() (BR-AI-RAG-001).",
            "7. Nếu AI-Service lỗi hoặc không khả dụng: đặt KnowledgeDocument.Is_Active = 0 để không phục vụ tài liệu chưa lập chỉ mục và trả ERR_AI_UNAVAILABLE (503).",
            "8. Xóa các khóa cache Redis ai:chat:* và trả 201.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate file and metadata (Document_Type, Confidence_Level, Effective_To_At IS NULL OR > Effective_From_At); return ERR_VALIDATION on failure.",
            "2. If applicableTermCode is supplied, verify it matches OjtTerm.Term_Code; otherwise return ERR_VALIDATION.",
            "3. Upload original file to Cloudinary via IFileStorage; storage error returns ERR_FILE_STORAGE_UNAVAILABLE (502).",
            "4. INSERT KnowledgeDocument (Storage_Path, Vector_Point_ID = NULL, Is_Active = 1).",
            "5. Call IAiClient POST /internal/knowledge/ingest with X-Internal-Key (BR-AUTH-006) passing document metadata and storagePath (timeout 30s).",
            "6. AI-Service chunks text, generates embeddings, upserts into Qdrant, and returns vectorPointId. Backend updates KnowledgeDocument.Vector_Point_ID (BR-AI-RAG-001).",
            "7. If AI-Service fails or is unavailable: set Is_Active = 0 so unindexed documents are not served and return ERR_AI_UNAVAILABLE (503).",
            "8. Purge Redis cache keys ai:chat:* and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Tải lên và lập chỉ mục tài liệu tri thức thành công.",
            "message_en": "Knowledge document uploaded and indexed successfully.",
            "data_example": {
                "documentId": 15,
                "documentTitle": "Hướng dẫn thực tập OJT Spring 2027",
                "vectorPointId": "kb-doc-15",
                "isActive": True,
            },
            "data_fields": [
                {"name": "documentId", "type": "integer", "desc": "KnowledgeDocument.Knowledge_Document_ID."},
                {"name": "documentTitle", "type": "string", "desc": "KnowledgeDocument.Document_Title."},
                {"name": "vectorPointId", "type": "string", "desc": "KnowledgeDocument.Vector_Point_ID trong Qdrant."},
                {"name": "isActive", "type": "boolean", "desc": "KnowledgeDocument.Is_Active."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu tệp hoặc metadata tài liệu không hợp lệ.", "Missing file or invalid document metadata."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_FILE_STORAGE_UNAVAILABLE", "Không lưu được tệp lên Cloudinary.", "File storage is unavailable."),
            _e("ERR_AI_UNAVAILABLE", "AI-Service hoặc Qdrant không khả dụng để lập chỉ mục tài liệu.", "AI-Service or Qdrant unavailable for indexing."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT OjtTerm (Term_Code) WHERE Term_Code = @applicableTermCode",
            "INSERT KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Effective_To_At, Confidence_Level, Storage_Path, Is_Active)",
            "UPDATE KnowledgeDocument SET Vector_Point_ID, Is_Active, Updated_At WHERE Knowledge_Document_ID = @docId",
            "Redis SCAN + DEL ai:chat:*",
        ],
        "ai_call": {
            "endpoint": "POST /internal/knowledge/ingest",
            "timeout_s": 30,
            "fallback_vi": "Nếu AI-Service không lập chỉ mục được vào Qdrant, đặt KnowledgeDocument.Is_Active = 0 để Chatbot không dùng tài liệu chưa có vector và trả ERR_AI_UNAVAILABLE cho Admin thử lập chỉ mục lại.",
        },
    },

    # ------------------------------------------------------------------ FN-ADM-23
    "FN-ADM-23": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên vô hiệu hóa một tài liệu tri thức (đặt Is_Active = 0) và yêu cầu AI-Service xóa các vector tương ứng khỏi Qdrant, đồng thời giữ lại bản ghi để bảo toàn lịch sử trích dẫn của chatbot.",
        "description_en": "An Admin deactivates a knowledge document (Is_Active = 0) and requests the AI-Service to remove its vectors from Qdrant while preserving the SQL row for historical citation integrity.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. KnowledgeDocument tồn tại theo documentId (Deleted_At IS NULL).",
        ],
        "postconditions": [
            "POST-1. KnowledgeDocument.Is_Active = 0; lịch sử ChatMessage_KnowledgeDocument vẫn nguyên vẹn (BR-AI-RAG-001).",
            "POST-2. Vector của tài liệu được xóa khỏi Qdrant và cache ai:chat:* trong Redis bị xóa.",
        ],
        "request": {
            "content_type": None,
            "params": [
                {"name": "documentId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "KnowledgeDocument.Knowledge_Document_ID."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra documentId > 0, sai trả ERR_VALIDATION.",
            "2. Đọc KnowledgeDocument theo Knowledge_Document_ID (Deleted_At IS NULL); không có trả ERR_NOT_FOUND.",
            "3. UPDATE KnowledgeDocument SET Is_Active = 0, Updated_At = SYSDATETIME() (không xóa vật lý để giữ lịch sử trích nguồn trong ChatMessage_KnowledgeDocument) (BR-AI-RAG-001).",
            "4. Gọi IAiClient POST /internal/knowledge/remove kèm X-Internal-Key (BR-AUTH-006) truyền {knowledgeDocumentId, vectorPointId} với timeout AI_CALL_TIMEOUT_SECONDS để xóa vector trên Qdrant.",
            "5. Nếu AI-Service lỗi/timeout: giữ Is_Active = 0 trong SQL (Backend luôn kiểm tra Is_Active = 1 trước khi chấp nhận trích dẫn ở FN-AI-05) và ghi cảnh báo dọn vector sau (BR-AI-FLB-001).",
            "6. Xóa cache Redis ai:chat:* và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate documentId > 0, else return ERR_VALIDATION.",
            "2. Load KnowledgeDocument by Knowledge_Document_ID (Deleted_At IS NULL); return ERR_NOT_FOUND if absent.",
            "3. UPDATE KnowledgeDocument SET Is_Active = 0, Updated_At = SYSDATETIME() (preserving SQL row for historical citations) (BR-AI-RAG-001).",
            "4. Call IAiClient POST /internal/knowledge/remove with X-Internal-Key (BR-AUTH-006) passing {knowledgeDocumentId, vectorPointId} within AI_CALL_TIMEOUT_SECONDS.",
            "5. If AI-Service fails/times out: Is_Active = 0 in SQL already blocks citations in FN-AI-05, and vector cleanup is logged for retry.",
            "6. Purge Redis cache keys ai:chat:* and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Đã vô hiệu hóa tài liệu tri thức.",
            "message_en": "Knowledge document deactivated.",
            "data_example": {"documentId": 15, "isActive": False, "vectorRemoved": True},
            "data_fields": [
                {"name": "documentId", "type": "integer", "desc": "KnowledgeDocument.Knowledge_Document_ID."},
                {"name": "isActive", "type": "boolean", "desc": "Luôn là false."},
                {"name": "vectorRemoved", "type": "boolean", "desc": "true nếu Qdrant đã xóa đồng bộ thành công."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "documentId không hợp lệ.", "Invalid documentId."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy tài liệu tri thức.", "Knowledge document not found."),
            _e("ERR_INTERNAL", "Lỗi cơ sở dữ liệu hoặc Redis.", "Database or Redis error."),
        ],
        "db": [
            "SELECT KnowledgeDocument (Knowledge_Document_ID, Vector_Point_ID, Is_Active, Deleted_At) WHERE Knowledge_Document_ID = @docId",
            "UPDATE KnowledgeDocument SET Is_Active = 0, Updated_At = SYSDATETIME() WHERE Knowledge_Document_ID = @docId",
            "Redis SCAN + DEL ai:chat:*",
        ],
        "ai_call": {
            "endpoint": "POST /internal/knowledge/remove",
            "timeout_s": 15,
            "fallback_vi": "Khi AI-Service/Qdrant không phản hồi kịp, Is_Active = 0 trong SQL đã ngăn Chatbot trả lời hoặc trích dẫn tài liệu này; ghi log để đồng bộ xóa vector trên Qdrant sau.",
        },
    },

    # ------------------------------------------------------------------ FN-ADM-24
    "FN-ADM-24": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên Phòng QHDN xem danh sách các câu hỏi Chatbot đã đánh dấu chuyển tiếp (Is_Escalated = 1) do rủi ro hoặc mâu thuẫn nguồn, ưu tiên các câu PENDING cũ nhất trước.",
        "description_en": "An Admin views escalated chatbot questions (Is_Escalated = 1) flagged due to high-risk topics or conflicting sources, ordered with oldest PENDING items first.",
        "preconditions": [
            _AUTH_ADMIN,
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu (chỉ đọc).",
        ],
        "request": {
            "content_type": None,
            "params": _PAGE + [
                {"name": "handlingStatus", "in": "query", "type": "string", "required": False, "rule": "PENDING | ANSWERED | CLOSED; mặc định PENDING", "desc": "Lọc theo ChatMessage.Handling_Status."},
                {"name": "termCode", "in": "query", "type": "string", "required": False, "rule": "Tối đa 20 ký tự", "desc": "Lọc theo ChatSession.Context_Term_Code."},
            ],
            "body": [],
            "example": None,
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra handlingStatus thuộc {PENDING, ANSWERED, CLOSED}, page, pageSize; sai trả ERR_VALIDATION.",
            "2. Truy vấn ChatMessage JOIN ChatSession JOIN StudentProfile JOIN Account WHERE ChatMessage.Is_Escalated = 1 (BR-AI-RAG-002).",
            "3. Áp dụng bộ lọc Handling_Status và Context_Term_Code; sắp xếp Escalated_At tăng dần cho PENDING (mới nhất trước cho ANSWERED/CLOSED).",
            "4. Phân trang và trả 200.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate handlingStatus in {PENDING, ANSWERED, CLOSED}, page, and pageSize; return ERR_VALIDATION on failure.",
            "2. Query ChatMessage JOIN ChatSession JOIN StudentProfile JOIN Account WHERE ChatMessage.Is_Escalated = 1 (BR-AI-RAG-002).",
            "3. Apply filters for Handling_Status and Context_Term_Code; order by Escalated_At ascending for PENDING.",
            "4. Paginate and return 200.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Lấy danh sách câu hỏi chuyển tiếp thành công.",
            "message_en": "Escalated chatbot questions retrieved successfully.",
            "data_example": {
                "items": [{
                    "messageId": 80045,
                    "sessionId": 5008,
                    "studentCode": "SE180012",
                    "studentName": "Trần Thị B",
                    "contextTermCode": "SP2027",
                    "questionText": "Em muốn xin đổi doanh nghiệp sau khi đã Accept Offer có được không?",
                    "handlingStatus": "PENDING",
                    "escalatedAt": "2026-12-02T09:10:00Z",
                }],
                "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
            },
            "data_fields": [
                {"name": "items[].messageId", "type": "integer", "desc": "ChatMessage.Chat_Message_ID."},
                {"name": "items[].sessionId", "type": "integer", "desc": "ChatSession.Chat_Session_ID."},
                {"name": "items[].studentCode / studentName", "type": "string", "desc": "StudentProfile.Student_Code và Full_Name."},
                {"name": "items[].contextTermCode", "type": "string | null", "desc": "ChatSession.Context_Term_Code."},
                {"name": "items[].questionText", "type": "string", "desc": "ChatMessage.Message_Text."},
                {"name": "items[].handlingStatus", "type": "string", "desc": "PENDING, ANSWERED hoặc CLOSED."},
                {"name": "items[].escalatedAt", "type": "string (ISO 8601)", "desc": "ChatMessage.Escalated_At."},
            ] + _PAGING_FIELDS,
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số handlingStatus hoặc phân trang không hợp lệ.", "Invalid handlingStatus or paging parameters."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_INTERNAL", "Lỗi truy vấn cơ sở dữ liệu.", "Database query error."),
        ],
        "db": [
            "SELECT ChatMessage (Chat_Message_ID, Chat_Session_ID, Message_Text, Is_Escalated, Handling_Status, Escalated_At)",
            "JOIN ChatSession (Context_Term_Code) JOIN StudentProfile (Student_Code, Full_Name) JOIN Account (Email)",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-25
    "FN-ADM-25": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên Phòng QHDN phản hồi trực tiếp câu hỏi được chuyển tiếp trong cùng ChatSession (Sender_Role = ADMIN), cập nhật trạng thái xử lý, gửi thông báo cho sinh viên và tùy chọn lưu câu trả lời thành tài liệu tri thức mới (KnowledgeDocument).",
        "description_en": "An Admin answers an escalated student question in the same ChatSession (Sender_Role = ADMIN), updates Handling_Status, notifies the student, and optionally saves the answer as a draft KnowledgeDocument.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Tin nhắn đích tồn tại và có Is_Escalated = 1.",
        ],
        "postconditions": [
            "POST-1. Tạo 1 dòng ChatMessage (Sender_Role = ADMIN) trong phiên và cập nhật Handling_Status của câu hỏi gốc thành ANSWERED hoặc CLOSED (BR-AI-RAG-002).",
            "POST-2. Tạo Notification IN_APP cho sinh viên sở hữu phiên chat.",
            "POST-3. Nếu saveAsKnowledge = true: tạo bản ghi KnowledgeDocument mới (Is_Active = 0 chờ lập chỉ mục hoặc kích hoạt sau khi ingest qua FN-ADM-22).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "messageId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "ChatMessage.Chat_Message_ID của câu hỏi đã chuyển tiếp."},
            ],
            "body": [
                {"name": "answerText", "in": "body", "type": "string", "required": True, "rule": "1..4000 ký tự", "desc": "Nội dung trả lời của Phòng QHDN."},
                {"name": "handlingStatus", "in": "body", "type": "string", "required": False, "rule": "ANSWERED | CLOSED, mặc định ANSWERED", "desc": "Trạng thái xử lý sau khi trả lời."},
                {"name": "saveAsKnowledge", "in": "body", "type": "boolean", "required": False, "rule": "Mặc định false", "desc": "Lưu cặp hỏi-đáp thành tài liệu KnowledgeDocument mới."},
                {"name": "knowledgeTitle", "in": "body", "type": "string", "required": False, "rule": "Bắt buộc (2..300 ký tự) khi saveAsKnowledge = true", "desc": "Tiêu đề KnowledgeDocument mới."},
            ],
            "example": {
                "answerText": "Sinh viên đã Accept Offer không được tự ý đổi đơn vị; nếu có lý do bất khả kháng vui lòng nộp đơn đề nghị tại văn phòng QHDN.",
                "handlingStatus": "ANSWERED",
                "saveAsKnowledge": True,
                "knowledgeTitle": "FAQ - Đổi doanh nghiệp sau khi Accept Offer",
            },
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra messageId > 0, answerText không rỗng, handlingStatus thuộc {ANSWERED, CLOSED}; nếu saveAsKnowledge = true thì bắt buộc có knowledgeTitle; sai trả ERR_VALIDATION.",
            "2. Mở transaction; đọc ChatMessage WITH (UPDLOCK) JOIN ChatSession JOIN StudentProfile theo Chat_Message_ID; không có trả ERR_NOT_FOUND.",
            "3. Kiểm tra Is_Escalated = 1 và Handling_Status <> 'CLOSED'; vi phạm trả ERR_CONFLICT (BR-AI-RAG-002).",
            "4. INSERT ChatMessage (Chat_Session_ID, Sender_Role = 'ADMIN', Message_Text = @answerText, Is_Escalated = 0, Handling_Status = NULL, Sent_At = SYSDATETIME()) (tuân thủ CK_ChatMessage_Escalation).",
            "5. UPDATE ChatMessage SET Handling_Status = @handlingStatus WHERE Chat_Message_ID = @messageId; UPDATE ChatSession SET Updated_At = SYSDATETIME().",
            "6. INSERT Notification (Account_ID = StudentProfile.Account_ID, Notification_Channel = 'IN_APP', Notification_Type = 'CHAT_ESCALATION_ANSWERED', Related_Entity_Type = 'CHAT_SESSION', Related_Entity_ID = Chat_Session_ID, Deduplication_Key = 'CHAT_ANS:' + @messageId + ':' + @handlingStatus, Scheduled_At = SYSDATETIME(), Delivery_Status = 'PENDING').",
            "7. Nếu saveAsKnowledge = true: INSERT KnowledgeDocument (Document_Title = @knowledgeTitle, Source_Name = 'Phòng QHDN', Document_Type = 'FAQ', Applicable_Term_Code = ChatSession.Context_Term_Code, Effective_From_At = SYSDATETIME(), Confidence_Level = 'HIGH', Is_Active = 0) để quản trị viên rà soát và lập chỉ mục Qdrant qua FN-ADM-22.",
            "8. Commit transaction và trả 201.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate messageId > 0, non-empty answerText, handlingStatus in {ANSWERED, CLOSED}, and knowledgeTitle when saveAsKnowledge = true; return ERR_VALIDATION on failure.",
            "2. Open a transaction; load ChatMessage WITH (UPDLOCK) JOIN ChatSession JOIN StudentProfile by Chat_Message_ID; return ERR_NOT_FOUND if absent.",
            "3. Verify Is_Escalated = 1 and Handling_Status <> 'CLOSED'; otherwise return ERR_CONFLICT (BR-AI-RAG-002).",
            "4. INSERT ChatMessage (Chat_Session_ID, Sender_Role = 'ADMIN', Message_Text = @answerText, Is_Escalated = 0, Handling_Status = NULL, Sent_At = SYSDATETIME()) satisfying CK_ChatMessage_Escalation.",
            "5. UPDATE original ChatMessage SET Handling_Status = @handlingStatus and ChatSession.Updated_At = SYSDATETIME().",
            "6. INSERT IN_APP Notification for StudentProfile.Account_ID with Deduplication_Key.",
            "7. If saveAsKnowledge = true: INSERT KnowledgeDocument (Document_Type = 'FAQ', Source_Name = 'Phòng QHDN', Confidence_Level = 'HIGH', Is_Active = 0) ready for indexing via FN-ADM-22.",
            "8. Commit and return 201.",
        ],
        "success": {
            "status": 201,
            "message_vi": "Đã gửi câu trả lời cho sinh viên.",
            "message_en": "Answer sent to student.",
            "data_example": {
                "answerMessageId": 80046,
                "escalatedMessageId": 80045,
                "handlingStatus": "ANSWERED",
                "createdKnowledgeDocumentId": 16,
            },
            "data_fields": [
                {"name": "answerMessageId", "type": "integer", "desc": "Chat_Message_ID của câu trả lời ADMIN vừa tạo."},
                {"name": "escalatedMessageId", "type": "integer", "desc": "Chat_Message_ID của câu hỏi gốc."},
                {"name": "handlingStatus", "type": "string", "desc": "ANSWERED hoặc CLOSED."},
                {"name": "createdKnowledgeDocumentId", "type": "integer | null", "desc": "Knowledge_Document_ID nếu saveAsKnowledge = true."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu answerText, sai handlingStatus hoặc thiếu knowledgeTitle.", "Missing answerText, invalid handlingStatus, or missing knowledgeTitle."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy câu hỏi chuyển tiếp.", "Escalated message not found."),
            _e("ERR_CONFLICT", "Tin nhắn không phải câu hỏi chuyển tiếp hoặc đã CLOSED.", "Message is not escalated or is already CLOSED."),
            _e("ERR_INTERNAL", "Lỗi giao dịch cơ sở dữ liệu.", "Database transaction error."),
        ],
        "db": [
            "SELECT ChatMessage (Chat_Message_ID, Chat_Session_ID, Is_Escalated, Handling_Status) JOIN ChatSession (Context_Term_Code) JOIN StudentProfile (Account_ID) WITH (UPDLOCK)",
            "INSERT ChatMessage (Chat_Session_ID, Sender_Role = 'ADMIN', Message_Text, Is_Escalated = 0, Sent_At)",
            "UPDATE ChatMessage SET Handling_Status WHERE Chat_Message_ID = @messageId",
            "UPDATE ChatSession SET Updated_At = SYSDATETIME()",
            "INSERT Notification (Account_ID, Notification_Channel = 'IN_APP', Notification_Type = 'CHAT_ESCALATION_ANSWERED', Related_Entity_Type = 'CHAT_SESSION', Related_Entity_ID, Deduplication_Key)",
            "INSERT KnowledgeDocument (Document_Title, Source_Name, Document_Type = 'FAQ', Applicable_Term_Code, Effective_From_At, Confidence_Level, Is_Active = 0) -- khi saveAsKnowledge = true",
        ],
        "ai_call": None,
    },

    # ------------------------------------------------------------------ FN-ADM-26
    "FN-ADM-26": {
        "created_by": DUONG,
        "description_vi": "Quản trị viên xuất danh sách kết quả phân bổ OJT của kỳ (sinh viên PLACED kèm đơn vị tiếp nhận và sinh viên AWAITING_ASSIGNMENT) ra tệp Excel/CSV chuẩn FAP hoặc đẩy sang cổng FAP giả lập thông qua IFapGateway.",
        "description_en": "An Admin exports OJT placement outcomes of a term (PLACED students with host organization details and AWAITING_ASSIGNMENT students) to a FAP-compatible Excel/CSV file or pushes them to simulated FAP via IFapGateway.",
        "preconditions": [
            _AUTH_ADMIN,
            "PRE-2. Kỳ OJT tồn tại theo termId.",
        ],
        "postconditions": [
            "POST-1. Không thay đổi dữ liệu giao dịch; tạo tệp xuất hoặc đồng bộ kết quả sang FAP giả lập (BR-SYS-FAP-001, BR-ADM-REP-001).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [
                {"name": "termId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "OjtTerm.Ojt_Term_ID."},
            ],
            "body": [
                {"name": "mode", "in": "body", "type": "string", "required": False, "rule": "DOWNLOAD_FILE | PUSH_FAP, mặc định DOWNLOAD_FILE", "desc": "Xuất tệp Excel/CSV để tải về hoặc đẩy qua FAP giả lập."},
                {"name": "format", "in": "body", "type": "string", "required": False, "rule": "XLSX | CSV, mặc định XLSX", "desc": "Định dạng tệp xuất."},
                {"name": "includeAwaitingAssignment", "in": "body", "type": "boolean", "required": False, "rule": "Mặc định true", "desc": "Bao gồm sinh viên AWAITING_ASSIGNMENT để P. QHDN xử lý."},
            ],
            "example": {"mode": "DOWNLOAD_FILE", "format": "XLSX", "includeAwaitingAssignment": True},
        },
        "steps_vi": [
            "1. Xác thực JWT vai trò ADMIN (BR-AUTH-002); kiểm tra termId > 0, mode thuộc {DOWNLOAD_FILE, PUSH_FAP}, format thuộc {XLSX, CSV}; sai trả ERR_VALIDATION.",
            "2. Đọc OjtTerm theo termId; không có trả ERR_NOT_FOUND.",
            "3. Truy vấn động TermEnrollment WHERE Ojt_Term_ID = @termId AND Enrollment_Status IN ('PLACED', 'AWAITING_ASSIGNMENT') (lọc theo includeAwaitingAssignment) JOIN StudentProfile LEFT JOIN Application ON TermEnrollment.Placed_Application_ID = Application.Application_ID LEFT JOIN JobPosting ON Application.Job_Posting_ID = JobPosting.Job_Posting_ID LEFT JOIN Organization ON JobPosting.Organization_ID = Organization.Organization_ID (BR-ADM-REP-001, BR-SYS-FAP-001).",
            "4. Kết xuất dữ liệu gồm Student_Code, Full_Name, Term_Code, Enrollment_Status, Organization_Name, Posting_Title, Placed_At thông qua IFapGateway.",
            "5. Nếu mode = PUSH_FAP mà cổng FAP giả lập không kết nối được thì trả ERR_FAP_UNAVAILABLE (502) (BR-SYS-FAP-001).",
            "6. Trả 200 với thống kê số lượng và tệp / đường dẫn tải xuất.",
        ],
        "steps_en": [
            "1. Authenticate ADMIN JWT (BR-AUTH-002); validate termId > 0, mode in {DOWNLOAD_FILE, PUSH_FAP}, and format in {XLSX, CSV}; return ERR_VALIDATION on failure.",
            "2. Load OjtTerm by termId; return ERR_NOT_FOUND if absent.",
            "3. Dynamically query TermEnrollment for @termId where Enrollment_Status IN ('PLACED', 'AWAITING_ASSIGNMENT') (filtered by includeAwaitingAssignment) JOIN StudentProfile LEFT JOIN Application (Placed_Application_ID) LEFT JOIN JobPosting LEFT JOIN Organization (BR-ADM-REP-001, BR-SYS-FAP-001).",
            "4. Format the export dataset (Student_Code, Full_Name, Term_Code, Enrollment_Status, Organization_Name, Posting_Title, Placed_At) via IFapGateway.",
            "5. If mode = PUSH_FAP and simulated FAP is unreachable, return ERR_FAP_UNAVAILABLE (502) (BR-SYS-FAP-001).",
            "6. Return 200 with export counts and file payload/download metadata.",
        ],
        "success": {
            "status": 200,
            "message_vi": "Xuất kết quả OJT sang FAP thành công.",
            "message_en": "OJT results exported for FAP successfully.",
            "data_example": {
                "termId": 3,
                "termCode": "SP2027",
                "mode": "DOWNLOAD_FILE",
                "format": "XLSX",
                "totalRecords": 145,
                "placedCount": 135,
                "awaitingAssignmentCount": 10,
                "fileName": "FAP_OJT_Results_SP2027.xlsx",
            },
            "data_fields": [
                {"name": "termId / termCode", "type": "integer / string", "desc": "Kỳ OJT xuất kết quả."},
                {"name": "mode / format", "type": "string", "desc": "Chế độ và định dạng tệp đã xuất."},
                {"name": "totalRecords", "type": "integer", "desc": "Tổng số sinh viên trong tệp xuất."},
                {"name": "placedCount", "type": "integer", "desc": "Số sinh viên PLACED."},
                {"name": "awaitingAssignmentCount", "type": "integer", "desc": "Số sinh viên AWAITING_ASSIGNMENT."},
                {"name": "fileName", "type": "string", "desc": "Tên tệp xuất chuẩn FAP."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Tham số mode hoặc format không hợp lệ.", "Invalid mode or format parameter."),
            _e("ERR_UNAUTHORIZED", "Chưa đăng nhập hoặc JWT hết hạn.", "Missing or expired JWT."),
            _e("ERR_FORBIDDEN", "Tài khoản không có vai trò ADMIN.", "Caller does not have ADMIN role."),
            _e("ERR_NOT_FOUND", "Không tìm thấy kỳ OJT.", "OJT term not found."),
            _e("ERR_FAP_UNAVAILABLE", "Không kết nối được cổng FAP (giả lập).", "Simulated FAP service unavailable."),
            _e("ERR_INTERNAL", "Lỗi truy vấn hoặc tạo tệp xuất.", "Database or export generation error."),
        ],
        "db": [
            "SELECT OjtTerm (Ojt_Term_ID, Term_Code) WHERE Ojt_Term_ID = @termId",
            "SELECT TermEnrollment (Enrollment_Status, Placed_Application_ID, Placed_At) JOIN StudentProfile (Student_Code, Full_Name)",
            "LEFT JOIN Application (Application_ID, Job_Posting_ID) LEFT JOIN JobPosting (Posting_Title, Organization_ID) LEFT JOIN Organization (Organization_Name)",
        ],
        "ai_call": None,
    },
}
