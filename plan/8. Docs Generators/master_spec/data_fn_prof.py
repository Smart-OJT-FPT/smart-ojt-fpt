# -*- coding: utf-8 -*-
"""Du lieu chi tiet ham backend module PROF (FN-PROF-01..06). Dinh danh lay tu master_spec.catalog."""

TAM = "Nguyễn Văn Minh Tâm"
ANH = "Nguyễn Ngọc Anh"
DUONG = "Quách Thế Dương"

AUTH_HDR = {"name": "Authorization", "in": "header", "type": "string", "required": True, "rule": "Bearer <accessToken>", "desc": "Access token hợp lệ của sinh viên."}


def _e(code, vi, en):
    return {"code": code, "when_vi": vi, "when_en": en}


_PROFILE_FIELDS = [
    {"name": "studentProfileId", "type": "integer", "desc": "StudentProfile.Student_Profile_ID."},
    {"name": "studentCode", "type": "string", "desc": "Mã số sinh viên (Student_Code), chỉ đọc."},
    {"name": "fullName", "type": "string", "desc": "Họ và tên (Full_Name), chỉ đọc."},
    {"name": "email", "type": "string", "desc": "Email tài khoản (Account.Email)."},
    {"name": "major", "type": "object", "desc": "majorId, majorCode, majorName."},
    {"name": "gpaValue", "type": "number", "desc": "Gpa_Value thang 4, có thể null."},
    {"name": "languageProficiencyText", "type": "string", "desc": "Trình độ ngoại ngữ (Language_Proficiency_Text)."},
    {"name": "phoneNumber", "type": "string", "desc": "Số điện thoại (Phone_Number)."},
    {"name": "summaryText", "type": "string", "desc": "Giới thiệu bản thân (Summary_Text)."},
]
_PROFILE_EX = {"studentProfileId": 5, "studentCode": "SE170001", "fullName": "Nguyễn Văn Minh Tâm", "email": "tamnvm@fpt.edu.vn",
               "major": {"majorId": 3, "majorCode": "SE", "majorName": "Kỹ thuật phần mềm"}, "gpaValue": 3.2,
               "languageProficiencyText": "TOEIC 750", "phoneNumber": "0901234567", "summaryText": "Quan tâm backend .NET."}

FN_DETAILS = {
    "FN-PROF-01": {
        "created_by": ANH,
        "description_vi": "Sinh viên xem hồ sơ của mình kèm điều kiện ứng tuyển trong kỳ OJT hiện tại (trạng thái TermEnrollment, đã dự Orientation).",
        "description_en": "A student views their own profile together with application eligibility in the current OJT term (TermEnrollment status, orientation attendance).",
        "preconditions": [
            "PRE-1. Người gọi đã đăng nhập với vai trò STUDENT và đã đổi mật khẩu bắt buộc (nếu là FEID).",
            "PRE-2. Tồn tại StudentProfile gắn với Account của người gọi.",
        ],
        "postconditions": ["POST-1. Không thay đổi dữ liệu (chỉ đọc)."],
        "request": {"content_type": "application/json", "params": [AUTH_HDR], "body": [], "example": None},
        "steps_vi": [
            "1. Lấy accountId từ JWT; SELECT StudentProfile theo Account_ID và Deleted_At IS NULL (BR-AUTH-003: chỉ đọc hồ sơ của chính mình). Không có hồ sơ: ERR_NOT_FOUND.",
            "2. JOIN Major theo Major_ID để lấy Major_Code, Major_Name; lấy Account.Email.",
            "3. SELECT OjtTerm WHERE Is_Current = 1; SELECT TermEnrollment theo (Student_Profile_ID, Ojt_Term_ID) để lấy Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At (BR-ADM-ELG-001).",
            "4. Tính canApply = Enrollment_Status IN ('ELIGIBLE','ACTIVE') (BR-STU-ELG-001); INELIGIBLE hoặc PLACED thì canApply = false, kèm Eligibility_Note làm lý do.",
            "5. Nếu không có TermEnrollment trong kỳ hiện tại: enrollment = null và canApply = false.",
            "6. Trả 200 với hồ sơ và khối enrollment.",
        ],
        "steps_en": [
            "1. Take accountId from the JWT; SELECT StudentProfile by Account_ID with Deleted_At IS NULL (BR-AUTH-003: only one's own profile). Missing: ERR_NOT_FOUND.",
            "2. JOIN Major on Major_ID for Major_Code and Major_Name; read Account.Email.",
            "3. SELECT OjtTerm WHERE Is_Current = 1; SELECT TermEnrollment by (Student_Profile_ID, Ojt_Term_ID) for Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At (BR-ADM-ELG-001).",
            "4. Compute canApply = Enrollment_Status IN ('ELIGIBLE','ACTIVE') (BR-STU-ELG-001); for INELIGIBLE or PLACED canApply = false with Eligibility_Note as the reason.",
            "5. If there is no TermEnrollment in the current term: enrollment = null and canApply = false.",
            "6. Return 200 with the profile and the enrollment block.",
        ],
        "success": {
            "status": 200, "message_vi": "Lấy hồ sơ sinh viên thành công.", "message_en": "Student profile retrieved.",
            "data_example": dict(_PROFILE_EX, enrollment={"ojtTermId": 2, "termName": "Fall 2026", "enrollmentStatus": "ELIGIBLE",
                                                       "hasAttendedOrientation": True, "eligibilityNote": None, "canApply": True}),
            "data_fields": _PROFILE_FIELDS + [
                {"name": "enrollment", "type": "object", "desc": "ojtTermId, termName, enrollmentStatus, hasAttendedOrientation, eligibilityNote, eligibilitySyncedAt, canApply; null nếu chưa có TermEnrollment kỳ hiện tại."},
            ],
        },
        "errors": [
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT.", "The role is not STUDENT."),
            _e("ERR_NOT_FOUND", "Không có StudentProfile cho tài khoản.", "No StudentProfile for the account."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT StudentProfile (Student_Profile_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text, Major_ID) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "SELECT Major (Major_Code, Major_Name) WHERE Major_ID = @majorId",
            "SELECT OjtTerm (Ojt_Term_ID, Term_Name) WHERE Is_Current = 1",
            "SELECT TermEnrollment (Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At) WHERE Student_Profile_ID = @id AND Ojt_Term_ID = @termId",
        ],
        "ai_call": None,
    },

    "FN-PROF-02": {
        "created_by": ANH,
        "description_vi": "Sinh viên cập nhật các trường được phép sửa của hồ sơ (ngành, GPA, ngoại ngữ, điện thoại, giới thiệu). MSSV và họ tên không thay đổi qua API này.",
        "description_en": "A student updates the editable profile fields (major, GPA, language, phone, summary). Student code and full name cannot be changed here.",
        "preconditions": [
            "PRE-1. Người gọi là STUDENT đã đăng nhập, có StudentProfile.",
            "PRE-2. Major được chọn tồn tại và Is_Active = 1.",
        ],
        "postconditions": ["POST-1. StudentProfile được cập nhật và Updated_At đổi thành thời điểm hiện tại."],
        "request": {
            "content_type": "application/json",
            "params": [AUTH_HDR],
            "body": [
                {"name": "majorId", "type": "integer", "required": True, "rule": "> 0, Major.Is_Active = 1", "desc": "Ngành học."},
                {"name": "gpaValue", "type": "number", "required": False, "rule": "0 <= giá trị <= 4, tối đa 2 chữ số thập phân", "desc": "GPA thang 4."},
                {"name": "languageProficiencyText", "type": "string", "required": False, "rule": "Tối đa 200 ký tự", "desc": "Trình độ ngoại ngữ."},
                {"name": "phoneNumber", "type": "string", "required": False, "rule": "Tối đa 20 ký tự, chỉ chữ số, dấu + và khoảng trắng", "desc": "Số điện thoại."},
                {"name": "summaryText", "type": "string", "required": False, "rule": "Tối đa 1000 ký tự", "desc": "Giới thiệu bản thân."},
            ],
            "example": {"majorId": 3, "gpaValue": 3.2, "languageProficiencyText": "TOEIC 750", "phoneNumber": "0901234567", "summaryText": "Quan tâm backend .NET."},
        },
        "steps_vi": [
            "1. Lấy accountId từ JWT; SELECT StudentProfile theo Account_ID (BR-AUTH-003). Không có thì ERR_NOT_FOUND. Không cho truyền Student_Profile_ID trong body.",
            "2. Kiểm tra từng trường theo bảng rule (độ dài, khoảng GPA khớp CHECK Gpa_Value BETWEEN 0 AND 4); sai thì ERR_VALIDATION kèm details[].",
            "3. SELECT Major WHERE Major_ID = @majorId AND Is_Active = 1 (BR-ADM-CAT-001); không tồn tại thì ERR_VALIDATION.",
            "4. UPDATE StudentProfile SET Major_ID, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text, Updated_At.",
            "5. Student_Code và Full_Name không nằm trong DTO; nếu client gửi sẽ bị bỏ qua.",
            "6. Trả 200 với hồ sơ sau cập nhật.",
        ],
        "steps_en": [
            "1. Take accountId from the JWT; SELECT StudentProfile by Account_ID (BR-AUTH-003). Missing: ERR_NOT_FOUND. A Student_Profile_ID in the body is never accepted.",
            "2. Validate each field per the rule table (length, GPA range matching CHECK Gpa_Value BETWEEN 0 AND 4); otherwise ERR_VALIDATION with details[].",
            "3. SELECT Major WHERE Major_ID = @majorId AND Is_Active = 1 (BR-ADM-CAT-001); not found: ERR_VALIDATION.",
            "4. UPDATE StudentProfile SET Major_ID, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text, Updated_At.",
            "5. Student_Code and Full_Name are not part of the DTO; if sent they are ignored.",
            "6. Return 200 with the updated profile.",
        ],
        "success": {"status": 200, "message_vi": "Cập nhật hồ sơ thành công.", "message_en": "Profile updated.",
                    "data_example": _PROFILE_EX, "data_fields": _PROFILE_FIELDS},
        "errors": [
            _e("ERR_VALIDATION", "Trường sai định dạng/độ dài, GPA ngoài 0..4, Major không hợp lệ.", "A field has an invalid format/length, GPA outside 0..4, or an invalid Major."),
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT.", "The role is not STUDENT."),
            _e("ERR_NOT_FOUND", "Không có StudentProfile cho tài khoản.", "No StudentProfile for the account."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT StudentProfile (Student_Profile_ID) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "SELECT Major (Major_ID, Is_Active) WHERE Major_ID = @majorId",
            "UPDATE StudentProfile SET Major_ID, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text, Updated_At",
        ],
        "ai_call": None,
    },

    "FN-PROF-03": {
        "created_by": TAM,
        "description_vi": "Sinh viên tải CV PDF lên. Backend kiểm tra loại tệp, dung lượng và quy ước tên tệp, lưu vào Cloudinary chế độ riêng tư, ghi bản ghi CV và nhờ AI-Service lập chỉ mục vector, trích kỹ năng.",
        "description_en": "A student uploads a PDF CV. The backend validates file type, size and file-name convention, stores it in private Cloudinary storage, creates the CV record, and asks the AI-Service to index the vector and extract skills.",
        "preconditions": [
            "PRE-1. Người gọi là STUDENT đã đăng nhập, có StudentProfile (Student_Code dùng đối chiếu tên tệp).",
            "PRE-2. Cloudinary (IFileStorage) truy cập được.",
        ],
        "postconditions": [
            "POST-1. Tệp PDF nằm ở Cloudinary chế độ private; CV có Storage_Path, File_Size_Byte, Content_Type = application/pdf.",
            "POST-2. AI-Service phản hồi đúng hạn: CV.Vector_Point_ID được ghi và CV_Skill có các dòng Extraction_Method = AI_EXTRACTED.",
            "POST-3. AI-Service lỗi hoặc quá hạn: CV vẫn được lưu, Vector_Point_ID = NULL, cờ indexStatus = PENDING trong phản hồi (BR-AI-FLB-001).",
        ],
        "request": {
            "content_type": "multipart/form-data",
            "params": [AUTH_HDR],
            "body": [
                {"name": "file", "type": "file", "required": True, "rule": "application/pdf thuộc ALLOWED_CV_MIME_TYPES; 0 < dung lượng <= MAX_CV_FILE_SIZE_MB MB (mặc định 10); tên tệp khớp CV_FILENAME_PATTERN", "desc": "Tệp CV PDF, tên dạng MSSV_HỌ VÀ TÊN.pdf."},
            ],
            "example": {"file": "SE170001_NGUYEN VAN MINH TAM.pdf"},
        },
        "steps_vi": [
            "1. Lấy accountId từ JWT; SELECT StudentProfile (Student_Profile_ID, Student_Code) theo Account_ID (BR-AUTH-003).",
            "2. Kiểm tra có đúng một phần file; thiếu thì ERR_VALIDATION.",
            "3. Kiểm tra Content-Type thuộc ALLOWED_CV_MIME_TYPES (application/pdf), kiểm tra magic bytes %PDF, dung lượng > 0 và <= MAX_CV_FILE_SIZE_MB (mặc định 10 MB); vi phạm thì ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-001).",
            "4. Kiểm tra tên tệp (bỏ đuôi .pdf) khớp CV_FILENAME_PATTERN (MSSV_HỌ VÀ TÊN, viết hoa, chỉ chữ cái, dấu gạch dưới và khoảng trắng) và phần MSSV bằng Student_Code của sinh viên; vi phạm thì ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-002).",
            "5. Gọi IFileStorage.Upload lên Cloudinary với chế độ private/authenticated, đường dẫn smartojt/cv/{studentProfileId}/{guid}.pdf; lỗi thì ERR_FILE_STORAGE_UNAVAILABLE (BR-AUTH-005).",
            "6. INSERT CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type = 'application/pdf', Vector_Point_ID = NULL). Nếu bước sau lỗi, tệp đã tải vẫn giữ để thử lại lập chỉ mục.",
            "7. Gọi IAiClient POST /internal/cv-index kèm X-Internal-Key (BR-AUTH-006) với cvId, Storage_Path; AI-Service che PII trước khi tạo embedding (BR-AI-PII-001). Timeout AI_CALL_TIMEOUT_SECONDS.",
            "8. Thành công: UPDATE CV SET Vector_Point_ID; với mỗi kỹ năng trích được khớp bảng Skill (Is_Active = 1) INSERT CV_Skill (CV_ID, Skill_ID, Extraction_Method = 'AI_EXTRACTED'); kỹ năng không khớp danh mục thì bỏ qua.",
            "9. Lỗi/timeout AI: không rollback CV, ghi cảnh báo, trả indexStatus = PENDING (BR-AI-FLB-001).",
            "10. Trả 201 với thông tin CV, danh sách kỹ năng trích được và indexStatus.",
        ],
        "steps_en": [
            "1. Take accountId from the JWT; SELECT StudentProfile (Student_Profile_ID, Student_Code) by Account_ID (BR-AUTH-003).",
            "2. Check that exactly one file part exists; otherwise ERR_VALIDATION.",
            "3. Check Content-Type is in ALLOWED_CV_MIME_TYPES (application/pdf), check %PDF magic bytes, size > 0 and <= MAX_CV_FILE_SIZE_MB (default 10 MB); violation: ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-001).",
            "4. Check the file name (without .pdf) matches CV_FILENAME_PATTERN (MSSV_HỌ VÀ TÊN, upper case, letters, underscore and spaces only) and the MSSV part equals the student's Student_Code; violation: ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-002).",
            "5. Call IFileStorage.Upload to Cloudinary in private/authenticated mode at smartojt/cv/{studentProfileId}/{guid}.pdf; failure: ERR_FILE_STORAGE_UNAVAILABLE (BR-AUTH-005).",
            "6. INSERT CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type = 'application/pdf', Vector_Point_ID = NULL). If a later step fails the uploaded file is kept so indexing can be retried.",
            "7. Call IAiClient POST /internal/cv-index with X-Internal-Key (BR-AUTH-006), sending cvId and Storage_Path; the AI-Service masks PII before embedding (BR-AI-PII-001). Timeout AI_CALL_TIMEOUT_SECONDS.",
            "8. On success: UPDATE CV SET Vector_Point_ID; for each extracted skill matching Skill (Is_Active = 1) INSERT CV_Skill (CV_ID, Skill_ID, Extraction_Method = 'AI_EXTRACTED'); skills outside the catalog are skipped.",
            "9. On AI error/timeout: do not roll back the CV, log a warning, return indexStatus = PENDING (BR-AI-FLB-001).",
            "10. Return 201 with the CV data, extracted skills and indexStatus.",
        ],
        "success": {
            "status": 201, "message_vi": "Tải lên CV thành công.", "message_en": "CV uploaded.",
            "data_example": {"cvId": 21, "originalFileName": "SE170001_NGUYEN VAN MINH TAM.pdf", "fileSizeByte": 482113,
                             "contentType": "application/pdf", "indexStatus": "INDEXED",
                             "skills": [{"skillId": 7, "skillName": "C#", "extractionMethod": "AI_EXTRACTED"}],
                             "createdAt": "2026-12-02T09:30:00Z"},
            "data_fields": [
                {"name": "cvId", "type": "integer", "desc": "CV.CV_ID."},
                {"name": "originalFileName", "type": "string", "desc": "Original_File_Name."},
                {"name": "fileSizeByte", "type": "integer", "desc": "File_Size_Byte."},
                {"name": "contentType", "type": "string", "desc": "Luôn là application/pdf."},
                {"name": "indexStatus", "type": "string", "desc": "INDEXED khi có Vector_Point_ID, PENDING khi AI-Service lỗi/quá hạn."},
                {"name": "skills", "type": "array", "desc": "Kỹ năng trích được: skillId, skillName, extractionMethod."},
                {"name": "createdAt", "type": "string", "desc": "Thời điểm tạo (ISO 8601 UTC)."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "Thiếu phần file hoặc form không hợp lệ.", "The file part is missing or the form is invalid."),
            _e("ERR_CV_INVALID_FILE_OR_NAME", "Không phải PDF, rỗng/quá MAX_CV_FILE_SIZE_MB, hoặc tên tệp sai quy ước hay MSSV không khớp.", "Not a PDF, empty/over MAX_CV_FILE_SIZE_MB, or the name violates the convention or the MSSV mismatches."),
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT.", "The role is not STUDENT."),
            _e("ERR_NOT_FOUND", "Không có StudentProfile cho tài khoản.", "No StudentProfile for the account."),
            _e("ERR_FILE_STORAGE_UNAVAILABLE", "Cloudinary không lưu được tệp.", "Cloudinary could not store the file."),
            _e("ERR_RATE_LIMITED", "Tải lên quá nhanh (RATE_LIMIT_API_PER_MINUTE).", "Uploading too fast (RATE_LIMIT_API_PER_MINUTE)."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT StudentProfile (Student_Profile_ID, Student_Code) WHERE Account_ID = @accountId",
            "INSERT CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID = NULL)",
            "UPDATE CV SET Vector_Point_ID, Updated_At (khi AI-Service lập chỉ mục thành công)",
            "SELECT Skill (Skill_ID, Skill_Name) WHERE Is_Active = 1 AND Skill_Name IN (@extracted)",
            "INSERT CV_Skill (CV_ID, Skill_ID, Extraction_Method = 'AI_EXTRACTED')",
        ],
        "ai_call": {"endpoint": "POST /internal/cv-index", "timeout_s": 30,
                    "fallback_vi": "Giữ CV đã lưu với Vector_Point_ID = NULL và trả indexStatus = PENDING; sinh viên vẫn dùng CV để nộp đơn thủ công, chỉ mục sẽ lập lại sau."},
    },

    "FN-PROF-04": {
        "created_by": DUONG,
        "description_vi": "Liệt kê các CV chưa bị xóa mềm của sinh viên hiện tại, kèm kỹ năng đã trích/khai báo.",
        "description_en": "List the current student's CVs that are not soft-deleted, with their extracted/declared skills.",
        "preconditions": ["PRE-1. Người gọi là STUDENT đã đăng nhập, có StudentProfile."],
        "postconditions": ["POST-1. Không thay đổi dữ liệu (chỉ đọc)."],
        "request": {
            "content_type": "application/json",
            "params": [AUTH_HDR,
                       {"name": "page", "in": "query", "type": "integer", "required": False, "rule": ">= 1, mặc định 1", "desc": "Trang."},
                       {"name": "pageSize", "in": "query", "type": "integer", "required": False, "rule": "1..50, mặc định 20", "desc": "Số dòng mỗi trang."}],
            "body": [], "example": None,
        },
        "steps_vi": [
            "1. Lấy accountId từ JWT; xác định Student_Profile_ID của chính người gọi (BR-AUTH-003). Không nhận Student_Profile_ID từ client.",
            "2. SELECT CV WHERE Student_Profile_ID = @id AND Deleted_At IS NULL ORDER BY Created_At DESC, phân trang theo page/pageSize.",
            "3. Với mỗi CV, JOIN CV_Skill và Skill để lấy Skill_ID, Skill_Name, Extraction_Method.",
            "4. Trả 200 với data {items, page, pageSize, totalItems, totalPages}; indexStatus = INDEXED nếu Vector_Point_ID khác NULL, ngược lại PENDING.",
        ],
        "steps_en": [
            "1. Take accountId from the JWT and resolve the caller's own Student_Profile_ID (BR-AUTH-003). A Student_Profile_ID from the client is never accepted.",
            "2. SELECT CV WHERE Student_Profile_ID = @id AND Deleted_At IS NULL ORDER BY Created_At DESC, paginated by page/pageSize.",
            "3. For each CV, JOIN CV_Skill and Skill for Skill_ID, Skill_Name, Extraction_Method.",
            "4. Return 200 with data {items, page, pageSize, totalItems, totalPages}; indexStatus = INDEXED when Vector_Point_ID is not NULL, otherwise PENDING.",
        ],
        "success": {
            "status": 200, "message_vi": "Lấy danh sách CV thành công.", "message_en": "CV list retrieved.",
            "data_example": {"items": [{"cvId": 21, "originalFileName": "SE170001_NGUYEN VAN MINH TAM.pdf", "fileSizeByte": 482113,
                                        "indexStatus": "INDEXED", "createdAt": "2026-12-02T09:30:00Z",
                                        "skills": [{"skillId": 7, "skillName": "C#", "extractionMethod": "AI_EXTRACTED"}]}],
                             "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1},
            "data_fields": [
                {"name": "items", "type": "array", "desc": "CV: cvId, originalFileName, fileSizeByte, indexStatus, createdAt, skills[]."},
                {"name": "page", "type": "integer", "desc": "Trang hiện tại."},
                {"name": "pageSize", "type": "integer", "desc": "Số dòng mỗi trang."},
                {"name": "totalItems", "type": "integer", "desc": "Tổng số CV chưa xóa."},
                {"name": "totalPages", "type": "integer", "desc": "Tổng số trang."},
            ],
        },
        "errors": [
            _e("ERR_VALIDATION", "page hoặc pageSize ngoài khoảng cho phép.", "page or pageSize out of range."),
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT.", "The role is not STUDENT."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "Cố truy cập CV của sinh viên khác (không xảy ra với luồng chuẩn vì truy vấn khóa theo chính chủ).", "Attempt to access another student's CVs (cannot happen in the standard flow as the query is scoped to the owner)."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT StudentProfile (Student_Profile_ID) WHERE Account_ID = @accountId",
            "SELECT CV (CV_ID, Original_File_Name, File_Size_Byte, Vector_Point_ID, Created_At) WHERE Student_Profile_ID = @id AND Deleted_At IS NULL",
            "SELECT CV_Skill JOIN Skill (Skill_ID, Skill_Name, Extraction_Method) WHERE CV_ID IN (@cvIds)",
        ],
        "ai_call": None,
    },

    "FN-PROF-05": {
        "created_by": DUONG,
        "description_vi": "Xóa mềm CV của sinh viên (đặt Deleted_At). CV đã đính kèm vào đơn ứng tuyển vẫn nguyên vẹn để nhà tuyển dụng xem.",
        "description_en": "Soft-delete a student's CV (set Deleted_At). A CV already attached to an application stays intact for the recruiter.",
        "preconditions": [
            "PRE-1. Người gọi là STUDENT đã đăng nhập.",
            "PRE-2. CV tồn tại, thuộc chính sinh viên, chưa bị xóa mềm.",
        ],
        "postconditions": [
            "POST-1. CV.Deleted_At được đặt; CV không còn xuất hiện ở FN-PROF-04 và không chọn được cho đơn mới.",
            "POST-2. Các Application đã tham chiếu CV_ID giữ nguyên, tệp trong Cloudinary không bị xóa (BR-STU-CV-003).",
        ],
        "request": {
            "content_type": "application/json",
            "params": [AUTH_HDR, {"name": "cvId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "CV cần xóa."}],
            "body": [], "example": None,
        },
        "steps_vi": [
            "1. Kiểm tra cvId > 0; sai thì ERR_VALIDATION.",
            "2. SELECT CV WHERE CV_ID = @cvId; không tồn tại hoặc Deleted_At khác NULL thì ERR_NOT_FOUND.",
            "3. So sánh CV.Student_Profile_ID với hồ sơ của người gọi; khác thì ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003).",
            "4. UPDATE CV SET Deleted_At = Now(), Updated_At = Now(). Không xóa dòng, không xóa CV_Skill và không xóa tệp Cloudinary vì Application.CV_ID có thể còn tham chiếu (BR-STU-CV-003).",
            "5. Việc xóa CV không đổi Application_Status của các đơn đã nộp; ghi nhận số đơn đang tham chiếu (SELECT COUNT Application WHERE CV_ID = @cvId) để trả referencedByApplications.",
            "6. Trả 200 với cvId và số đơn đang tham chiếu.",
        ],
        "steps_en": [
            "1. Check cvId > 0; otherwise ERR_VALIDATION.",
            "2. SELECT CV WHERE CV_ID = @cvId; not found or Deleted_At not NULL: ERR_NOT_FOUND.",
            "3. Compare CV.Student_Profile_ID with the caller's profile; mismatch: ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003).",
            "4. UPDATE CV SET Deleted_At = Now(), Updated_At = Now(). The row, CV_Skill rows and the Cloudinary file are kept because Application.CV_ID may still reference them (BR-STU-CV-003).",
            "5. Deleting a CV never changes Application_Status of submitted applications; count referencing applications (SELECT COUNT Application WHERE CV_ID = @cvId) to return referencedByApplications.",
            "6. Return 200 with cvId and the number of referencing applications.",
        ],
        "success": {"status": 200, "message_vi": "Đã xóa CV.", "message_en": "CV deleted.",
                    "data_example": {"cvId": 21, "referencedByApplications": 2},
                    "data_fields": [{"name": "cvId", "type": "integer", "desc": "CV đã xóa mềm."},
                                    {"name": "referencedByApplications", "type": "integer", "desc": "Số đơn ứng tuyển vẫn giữ tham chiếu tới CV."}]},
        "errors": [
            _e("ERR_VALIDATION", "cvId không hợp lệ.", "cvId is invalid."),
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT.", "The role is not STUDENT."),
            _e("ERR_NOT_FOUND", "CV không tồn tại hoặc đã xóa.", "The CV does not exist or is already deleted."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "CV thuộc sinh viên khác.", "The CV belongs to another student."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT CV (CV_ID, Student_Profile_ID, Deleted_At) WHERE CV_ID = @cvId",
            "UPDATE CV SET Deleted_At = SYSDATETIME(), Updated_At = SYSDATETIME()",
            "SELECT COUNT(*) FROM Application WHERE CV_ID = @cvId",
        ],
        "ai_call": None,
    },

    "FN-PROF-06": {
        "created_by": TAM,
        "description_vi": "Cấp URL ký tạm thời để xem CV PDF gốc trên Cloudinary. Sinh viên chỉ xem CV của mình; nhà tuyển dụng chỉ xem CV đính kèm đơn nộp vào tin của đơn vị mình.",
        "description_en": "Issue a short-lived signed URL to view the original CV PDF on Cloudinary. A student can view only their own CV; a recruiter only a CV attached to an application for a posting of their organization.",
        "preconditions": [
            "PRE-1. Người gọi là STUDENT hoặc RECRUITER đã đăng nhập.",
            "PRE-2. Với RECRUITER: thành viên đang hoạt động trong đơn vị sở hữu tin mà đơn tham chiếu CV.",
        ],
        "postconditions": ["POST-1. Không thay đổi dữ liệu; URL hết hiệu lực sau SIGNED_URL_TTL_SECONDS giây."],
        "request": {
            "content_type": "application/json",
            "params": [AUTH_HDR, {"name": "cvId", "in": "path", "type": "integer", "required": True, "rule": "> 0", "desc": "CV cần xem."}],
            "body": [], "example": None,
        },
        "steps_vi": [
            "1. Kiểm tra cvId > 0; SELECT CV (Storage_Path, Student_Profile_ID, Deleted_At). Không tồn tại thì ERR_NOT_FOUND.",
            "2. Nếu vai trò STUDENT: yêu cầu CV.Student_Profile_ID bằng hồ sơ của người gọi và Deleted_At IS NULL; sai thì ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003).",
            "3. Nếu vai trò RECRUITER: lấy Organization_ID từ OrganizationMember đang hoạt động; yêu cầu tồn tại Application WHERE CV_ID = @cvId JOIN JobPosting có Organization_ID trùng; không thì ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004). CV đã xóa mềm vẫn xem được nếu còn đơn tham chiếu (BR-STU-CV-003).",
            "4. Gọi IFileStorage.CreateSignedUrl(Storage_Path, ttl = SIGNED_URL_TTL_SECONDS, mặc định 300 giây) để tạo URL ký tạm trên kho private (BR-AUTH-005); lỗi thì ERR_FILE_STORAGE_UNAVAILABLE.",
            "5. Không lưu URL; trả 200 với url, expiresAt, expiresInSeconds.",
        ],
        "steps_en": [
            "1. Check cvId > 0; SELECT CV (Storage_Path, Student_Profile_ID, Deleted_At). Missing: ERR_NOT_FOUND.",
            "2. For STUDENT: require CV.Student_Profile_ID to equal the caller's profile and Deleted_At IS NULL; otherwise ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-003).",
            "3. For RECRUITER: take Organization_ID from the active OrganizationMember; require an Application WHERE CV_ID = @cvId whose JobPosting has the same Organization_ID; otherwise ERR_AUTH_CROSS_TENANT_ACCESS (BR-AUTH-004). A soft-deleted CV remains viewable while an application references it (BR-STU-CV-003).",
            "4. Call IFileStorage.CreateSignedUrl(Storage_Path, ttl = SIGNED_URL_TTL_SECONDS, default 300 s) to build a time-limited URL on the private store (BR-AUTH-005); failure: ERR_FILE_STORAGE_UNAVAILABLE.",
            "5. Do not persist the URL; return 200 with url, expiresAt, expiresInSeconds.",
        ],
        "success": {
            "status": 200, "message_vi": "Tạo URL xem CV thành công.", "message_en": "Signed URL created.",
            "data_example": {"cvId": 21, "url": "https://res.cloudinary.com/.../authenticated/s--sig--/v1/smartojt/cv/5/ab12.pdf",
                             "expiresInSeconds": 300, "expiresAt": "2026-12-02T09:35:00Z"},
            "data_fields": [{"name": "cvId", "type": "integer", "desc": "CV được xem."},
                            {"name": "url", "type": "string", "desc": "URL ký tạm thời."},
                            {"name": "expiresInSeconds", "type": "integer", "desc": "Bằng SIGNED_URL_TTL_SECONDS."},
                            {"name": "expiresAt", "type": "string", "desc": "Thời điểm hết hiệu lực (ISO 8601 UTC)."}],
        },
        "errors": [
            _e("ERR_VALIDATION", "cvId không hợp lệ.", "cvId is invalid."),
            _e("ERR_UNAUTHORIZED", "Thiếu hoặc sai access token.", "Missing or invalid access token."),
            _e("ERR_FORBIDDEN", "Vai trò không phải STUDENT hoặc RECRUITER.", "The role is neither STUDENT nor RECRUITER."),
            _e("ERR_NOT_FOUND", "CV không tồn tại.", "The CV does not exist."),
            _e("ERR_AUTH_CROSS_TENANT_ACCESS", "CV của sinh viên khác, hoặc đơn vị không có đơn tham chiếu CV.", "Another student's CV, or no application of the organization references the CV."),
            _e("ERR_FILE_STORAGE_UNAVAILABLE", "Cloudinary không tạo được URL ký.", "Cloudinary could not create the signed URL."),
            _e("ERR_INTERNAL", "Lỗi hệ thống không mong đợi.", "Unexpected system error."),
        ],
        "db": [
            "SELECT CV (CV_ID, Student_Profile_ID, Storage_Path, Deleted_At) WHERE CV_ID = @cvId",
            "SELECT OrganizationMember (Organization_ID) WHERE Account_ID = @accountId AND Is_Active = 1 AND Deleted_At IS NULL",
            "SELECT 1 FROM Application a JOIN JobPosting p ON p.Job_Posting_ID = a.Job_Posting_ID WHERE a.CV_ID = @cvId AND p.Organization_ID = @orgId",
        ],
        "ai_call": None,
    },
}
