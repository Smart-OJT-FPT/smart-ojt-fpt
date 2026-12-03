# -*- coding: utf-8 -*-
"""Du lieu chi tiet man hinh cho docs/9. UI Screen Specification.docx.
Tran ten truong form la goi y theo model_data (ref 'Bang.Cot' duoc generator kiem tra ton tai va suy kieu/do dai).
Khi master_spec/data_fn_*.py co FN_DETAILS cho mot FN, generator dung request cua FN do thay cho cac dong ben duoi."""

# ---- Ngay (D1/D2) va task FE trong plan/7 tasks.csv. inferred=True: khong co task goi dung ten man hinh.
SPRINT = {}
def _sp(task, day, scrs, inferred=False):
    for s in scrs:
        SPRINT[s] = (day, task, inferred)
_sp("T-038", "D1", [1, 2])
_sp("T-040", "D2", [4, 5, 6, 7])
_sp("T-041", "D2", [8, 9, 10, 11])
_sp("T-041", "D2", [3], True)
_sp("T-042", "D2", [16, 17, 18, 19])
_sp("T-042", "D2", [15], True)
_sp("T-043", "D2", [20, 21])
_sp("T-044", "D2", [22, 23, 24, 25, 26])
_sp("T-044", "D2", [27, 28, 29, 30, 31, 32], True)
_sp("T-045", "D2", [13, 14])
_sp("T-046", "D2", [12])

# F(name, fn, ref=None, type=None, req=None, val="", note="")
def F(name, fn, ref=None, type=None, req=None, val="", note=""):
    return dict(name=name, fn=fn, ref=ref, type=type, req=req, val=val, note=note)

CV_VAL = ("PDF (`ALLOWED_CV_MIME_TYPES`), 1 byte đến `MAX_CV_FILE_SIZE_MB` (mặc định 10 MB), "
          "tên tệp theo `CV_FILENAME_PATTERN` (mặc định MSSV_HỌ VÀ TÊN, viết hoa)")
PW_VAL = ("≥ `FEID_PASSWORD_MIN_LENGTH` (mặc định 8) ký tự, gồm chữ cái và chữ số, khác mật khẩu hiện tại "
          "(BR-AUTH-011, BR-AUTH-012)")
PAGE = [F("page", None, type="integer", req=False, val="≥ 1, mặc định 1", note="Phân trang"),
        F("pageSize", None, type="integer", req=False, val="≥ 1", note="Phân trang")]

def pg(fn):
    return [dict(p, fn=fn) for p in PAGE]

SCR = {}

SCR[1] = dict(
    purpose="Đăng nhập bằng Google (mọi vai trò) hoặc FEID (MSSV và mật khẩu nội bộ, chỉ sinh viên).",
    trig={"FN-AUTH-01": "Nhấn Đăng nhập với Google", "FN-AUTH-02": "Gửi form tab FEID",
          "FN-AUTH-06": "Sau khi đăng nhập, nạp thông tin người dùng để điều hướng theo vai trò"},
    fields=[F("idToken", "FN-AUTH-01", type="string", req=True,
              val="ID Token Google hợp lệ; email sinh viên thuộc `ALLOWED_STUDENT_EMAIL_DOMAINS` (mặc định @fpt.edu.vn)"),
            F("feidUsername", "FN-AUTH-02", "Account.Feid_Username", req=True, val="MSSV; không để trống"),
            F("password", "FN-AUTH-02", type="string", req=True, val="Không để trống")],
    shows=["Account.Account_ID", "Account.Email", "Account.Display_Name", "Account.Account_Role",
           "Account.Is_Password_Change_Required"],
    state="Sai FEID quá `LOGIN_MAX_FAILED_ATTEMPTS` (mặc định 5) lần: khóa nút gửi và hiện thông báo khóa tạm `LOGIN_LOCKOUT_MINUTES` (mặc định 15) phút. Email Google chưa có tài khoản: điều hướng tới `/register-organization` (SCR-14).")

SCR[2] = dict(
    purpose="Đổi mật khẩu FEID; bắt buộc ở lần đăng nhập đầu hoặc sau khi Admin đặt lại mật khẩu.",
    trig={"FN-AUTH-05": "Gửi form đổi mật khẩu"},
    fields=[F("currentPassword", "FN-AUTH-05", type="string", req=True, val="Không để trống"),
            F("newPassword", "FN-AUTH-05", type="string", req=True, val=PW_VAL),
            F("confirmPassword", "FN-AUTH-05", type="string", req=True, val="Trùng `newPassword` (chỉ kiểm tra ở client)",
              note="Không gửi lên server")],
    shows=[], state="Thành công: toast, đăng nhập lại hoặc chuyển về trang chủ theo vai trò; cờ `Is_Password_Change_Required` được xóa.")

SCR[3] = dict(
    purpose="Tổng quan của sinh viên: đơn gần đây, ca phỏng vấn sắp tới, Offer đang chờ phản hồi và điều kiện ứng tuyển.",
    trig={"FN-APP-02": "Mở màn hình: thẻ Đơn của tôi", "FN-INT-07": "Mở màn hình: thẻ Ca phỏng vấn sắp tới",
          "FN-OFR-03": "Mở màn hình: thẻ Offer (đếm ngược hạn phản hồi)", "FN-PROF-01": "Mở màn hình: thẻ Điều kiện ứng tuyển"},
    fields=[], shows=["Application.Application_ID", "Application.Application_Status", "Interview.Starts_At",
                      "Interview.Interview_Status", "Offer.Offer_Status", "Offer.Expires_At",
                      "TermEnrollment.Enrollment_Status", "TermEnrollment.Has_Attended_Orientation"],
    state="Mỗi thẻ độc lập: rỗng hiện lời hướng dẫn (ví dụ chưa có đơn thì dẫn tới SCR-06).")

SCR[4] = dict(
    purpose="Xem và cập nhật hồ sơ sinh viên; hiển thị điều kiện tham gia OJT của kỳ hiện tại.",
    trig={"FN-PROF-01": "Mở màn hình", "FN-PROF-02": "Nhấn Lưu hồ sơ", "FN-ADM-08": "Mở màn hình: nạp danh mục ngành cho ô chọn"},
    fields=[F("majorId", "FN-PROF-02", "StudentProfile.Major_ID", req=True, val="Chọn từ danh mục ngành đang hoạt động"),
            F("fullName", "FN-PROF-02", "StudentProfile.Full_Name", req=True),
            F("gpaValue", "FN-PROF-02", "StudentProfile.Gpa_Value", req=False, val="0 đến 4 (thang 4)"),
            F("languageProficiencyText", "FN-PROF-02", "StudentProfile.Language_Proficiency_Text", req=False),
            F("phoneNumber", "FN-PROF-02", "StudentProfile.Phone_Number", req=False),
            F("summaryText", "FN-PROF-02", "StudentProfile.Summary_Text", req=False)],
    shows=["StudentProfile.Student_Code", "StudentProfile.Full_Name", "StudentProfile.Major_ID", "StudentProfile.Gpa_Value",
           "TermEnrollment.Enrollment_Status", "TermEnrollment.Has_Attended_Orientation", "TermEnrollment.Eligibility_Note"],
    state="`Student_Code` chỉ đọc. Khi `Enrollment_Status = INELIGIBLE` hiển thị `Eligibility_Note` (BR-ADM-ELG-001).")

SCR[5] = dict(
    purpose="Quản lý CV PDF: tải lên, xem danh sách, xem bản gốc qua URL ký tạm, xóa mềm.",
    trig={"FN-PROF-03": "Chọn tệp và nhấn Tải lên", "FN-PROF-04": "Mở màn hình", "FN-PROF-05": "Nhấn Xóa trên một CV (xác nhận)",
          "FN-PROF-06": "Nhấn Xem CV: mở URL ký tạm trong PdfViewer"},
    fields=[F("file", "FN-PROF-03", type="binary", req=True, val=CV_VAL, note="multipart/form-data"),
            F("cvId", "FN-PROF-05", "CV.CV_ID", req=True, val="Path; > 0, CV của chính sinh viên")],
    shows=["CV.CV_ID", "CV.Original_File_Name", "CV.File_Size_Byte", "CV.Created_At", "Skill.Skill_Name"],
    state="Kiểm tra định dạng, dung lượng và tên tệp ngay tại ô chọn tệp trước khi gửi. URL ký tạm hết hạn sau `SIGNED_URL_TTL_SECONDS` (mặc định 300 giây): lấy lại khi mở lần nữa.")

SCR[6] = dict(
    purpose="Tìm kiếm và lọc tin tuyển dụng PUBLISHED của kỳ hiện tại (BR-STU-SRC-001).",
    trig={"FN-POST-01": "Mở màn hình và mỗi khi đổi bộ lọc hoặc trang", "FN-ADM-08": "Mở màn hình: nạp danh mục ngành và kỹ năng cho bộ lọc"},
    fields=[F("keyword", "FN-POST-01", type="string", req=False, val="≤ 200 ký tự"),
            F("majorId", "FN-POST-01", "JobPosting_Major.Major_ID", req=False),
            F("organizationId", "FN-POST-01", "JobPosting.Organization_ID", req=False),
            F("workMode", "FN-POST-01", "JobPosting.Work_Mode", req=False),
            F("hasAllowance", "FN-POST-01", "JobPosting.Has_Allowance", req=False),
            F("deadlineBefore", "FN-POST-01", "JobPosting.Deadline_At", req=False, note="Lọc theo hạn nộp")] + pg("FN-POST-01"),
    shows=["JobPosting.Job_Posting_ID", "JobPosting.Posting_Title", "JobPosting.Organization_ID", "JobPosting.Work_Mode",
           "JobPosting.Has_Allowance", "JobPosting.Allowance_Amount", "JobPosting.Deadline_At", "remainingQuota"],
    state="Rỗng: \"Không có vị trí phù hợp\" kèm nút xóa bộ lọc. `remainingQuota` tính theo BR-STU-SRC-002.")

SCR[7] = dict(
    purpose="Xem chi tiết vị trí (chỉ tiêu còn lại, hạn nộp), soát CV bằng CV Coach và nộp đơn.",
    trig={"FN-POST-02": "Mở màn hình", "FN-PROF-04": "Mở hộp thoại Nộp đơn: nạp danh sách CV",
          "FN-APP-01": "Nhấn Nộp đơn (xác nhận)", "FN-AI-01": "Nhấn Soát CV với JD"},
    fields=[F("cvId", "FN-APP-01", "Application.CV_ID", req=True, val="CV của chính sinh viên, chưa xóa"),
            F("postingId", "FN-APP-01", "Application.Job_Posting_ID", req=True, val="Path; > 0"),
            F("cvId", "FN-AI-01", "Application.CV_ID", req=True, val="CV của chính sinh viên, chưa xóa"),
            F("postingId", "FN-AI-01", "Application.Job_Posting_ID", req=True, val="> 0")],
    shows=["JobPosting.Posting_Title", "JobPosting.Job_Description_Text", "JobPosting.Requirement_Text", "JobPosting.Benefit_Text",
           "JobPosting.Quota_Count", "remainingQuota", "JobPosting.Deadline_At", "JobPosting.Work_Mode", "JobPosting.Work_Location_Text",
           "AiAnalysis.Score_Value", "AiAnalysis.Summary_Text", "AiAnalysisItem.Item_Type", "AiAnalysisItem.Content_Text"],
    state="Vô hiệu nút Nộp đơn khi quá `Deadline_At` hoặc `remainingQuota = 0`. Kết quả CV Coach luôn kèm dòng \"AI chỉ gợi ý\" (BR-08); lỗi AI không chặn nộp đơn thủ công.")

SCR[8] = dict(
    purpose="Danh sách đơn ứng tuyển của sinh viên trong kỳ.",
    trig={"FN-APP-02": "Mở màn hình và khi đổi bộ lọc"},
    fields=[F("applicationStatus", "FN-APP-02", "Application.Application_Status", req=False)] + pg("FN-APP-02"),
    shows=["Application.Application_ID", "Application.Job_Posting_ID", "Application.Application_Status", "Application.Submitted_At"],
    state="Rỗng: dẫn tới SCR-06. Trạng thái hiển thị bằng StatusBadge theo Phụ lục B của tài liệu 01.")

SCR[9] = dict(
    purpose="Chi tiết đơn, dòng thời gian trạng thái và rút đơn.",
    trig={"FN-APP-03": "Mở màn hình: dòng thời gian", "FN-APP-06": "Mở màn hình: chi tiết đơn", "FN-APP-04": "Nhấn Rút đơn (xác nhận)"},
    fields=[F("applicationId", "FN-APP-04", "Application.Application_ID", req=True, val="Path; > 0")],
    shows=["Application.Application_Status", "Application.Submitted_At", "ApplicationStatusHistory.From_Status",
           "ApplicationStatusHistory.To_Status", "ApplicationStatusHistory.Changed_At", "ApplicationStatusHistory.Change_Reason"],
    state="Nút Rút đơn chỉ hiện khi đơn còn ở trạng thái cho phép (BR-STU-APP-005); lỗi chuyển trạng thái hiển thị bằng hộp thoại và tải lại đơn.")

SCR[10] = dict(
    purpose="Xem lịch phỏng vấn, xác nhận ca, xin đổi ca và nhập yêu cầu đổi ca bằng ngôn ngữ tự nhiên (AI gợi ý).",
    trig={"FN-INT-07": "Mở màn hình", "FN-INT-03": "Nhấn Xác nhận ca", "FN-INT-04": "Gửi form Xin đổi ca",
          "FN-AI-03": "Gửi câu mô tả mong muốn đổi ca"},
    fields=[F("interviewId", "FN-INT-03", "Interview.Interview_ID", req=True, val="Path; > 0"),
            F("rescheduleReason", "FN-INT-04", "Interview.Reschedule_Reason", req=False,
              val="Chỉ gửi khi còn ≥ `RESCHEDULE_MIN_HOURS_BEFORE` (mặc định 12) giờ trước giờ bắt đầu và chưa quá `MAX_RESCHEDULE_PER_APPLICATION` (mặc định 2) lần"),
            F("messageText", "FN-AI-03", type="string", req=True, val="Không để trống", note="Câu mô tả bằng ngôn ngữ tự nhiên"),
            F("interviewId", "FN-AI-03", "Interview.Interview_ID", req=True, val="> 0")],
    shows=["Interview.Interview_ID", "Interview.Round_Number", "Interview.Starts_At", "Interview.Ends_At", "Interview.Interview_Format",
           "Interview.Location_Text", "Interview.Meeting_Url", "Interview.Interview_Status", "AiAnalysisItem.Content_Text"],
    state="Gợi ý AI tối đa `NL_RESCHEDULE_TOP_K` (mặc định 3) ca thay thế; sinh viên phải chọn thủ công, AI chỉ gợi ý (BR-08).")

SCR[11] = dict(
    purpose="Xem Offer, đếm ngược hạn phản hồi, chấp nhận hoặc từ chối.",
    trig={"FN-OFR-03": "Mở màn hình", "FN-OFR-04": "Mở chi tiết Offer", "FN-OFR-05": "Nhấn Chấp nhận (hộp thoại xác nhận BR-01)",
          "FN-OFR-06": "Nhấn Từ chối (xác nhận)"},
    fields=[F("offerId", "FN-OFR-05", "Offer.Offer_ID", req=True, val="Path; > 0"),
            F("offerId", "FN-OFR-06", "Offer.Offer_ID", req=True, val="Path; > 0")],
    shows=["Offer.Offer_ID", "Offer.Offer_Condition_Text", "Offer.Sent_At", "Offer.Expires_At", "Offer.Offer_Status"],
    state="Hộp thoại Chấp nhận nêu rõ chỉ chốt một vị trí và các Offer/đơn khác sẽ bị vô hiệu (BR-STU-OFR-002). CountdownTimer theo `Expires_At`; hết hạn thì vô hiệu nút.")

SCR[12] = dict(
    purpose="Chatbot RAG về quy chế OJT: hỏi đáp có trích nguồn, xem lịch sử, đánh giá câu trả lời.",
    trig={"FN-AI-04": "Nhấn Cuộc trò chuyện mới", "FN-AI-05": "Gửi câu hỏi", "FN-AI-06": "Mở phiên: nạp lịch sử",
          "FN-AI-07": "Nhấn Hữu ích hoặc Không đúng"},
    fields=[F("contextTermCode", "FN-AI-04", "ChatSession.Context_Term_Code", req=False),
            F("messageText", "FN-AI-05", "ChatMessage.Message_Text", req=True, val="Không để trống"),
            F("feedbackRating", "FN-AI-07", "ChatMessage.Feedback_Rating", req=True)],
    shows=["ChatMessage.Sender_Role", "ChatMessage.Message_Text", "ChatMessage.Sent_At", "ChatMessage.Is_Escalated",
           "ChatMessage.Handling_Status", "KnowledgeDocument.Document_Title", "ChatMessage_KnowledgeDocument.Citation_Order"],
    state="Mỗi câu trả lời hiện nguồn trích dẫn; câu hỏi dưới ngưỡng `RAG_MIN_SIMILARITY_SCORE` (mặc định 0.65) được báo \"đã chuyển QHDN\" (SCR-30). Nhãn \"AI chỉ gợi ý\" luôn hiển thị.")

SCR[13] = dict(
    purpose="Danh sách thông báo trong ứng dụng; nhận thông báo mới theo thời gian thực qua SignalR.",
    trig={"FN-NOTI-01": "Mở màn hình", "FN-NOTI-02": "Nhấn vào một thông báo", "FN-NOTI-03": "Kết nối SignalR khi vào ứng dụng (chuông ở app shell)"},
    fields=[F("notificationId", "FN-NOTI-02", "Notification.Notification_ID", req=True, val="Path; > 0")] + pg("FN-NOTI-01"),
    shows=["Notification.Notification_ID", "Notification.Notification_Type", "Notification.Title_Text", "Notification.Body_Text",
           "Notification.Related_Entity_Type", "Notification.Related_Entity_ID", "Notification.Sent_At", "Notification.Read_At"],
    state="Thông báo mới từ SignalR cập nhật chuông và danh sách không cần tải lại; mất kết nối thì thử nối lại.")

SCR[14] = dict(
    purpose="Đăng ký đơn vị tiếp nhận sau lần đăng nhập Google đầu tiên; đơn vị ở trạng thái PENDING cho tới khi Admin duyệt.",
    trig={"FN-ORG-01": "Gửi form đăng ký"},
    fields=[F("organizationName", "FN-ORG-01", "Organization.Organization_Name", req=True),
            F("industryField", "FN-ORG-01", "Organization.Industry_Field", req=False),
            F("addressText", "FN-ORG-01", "Organization.Address_Text", req=False),
            F("websiteUrl", "FN-ORG-01", "Organization.Website_Url", req=False, val="URL hợp lệ"),
            F("introductionText", "FN-ORG-01", "Organization.Introduction_Text", req=False),
            F("fullName", "FN-ORG-01", "OrganizationMember.Full_Name", req=True, note="Người đại diện"),
            F("jobTitle", "FN-ORG-01", "OrganizationMember.Job_Title", req=False),
            F("email", "FN-ORG-01", "Account.Email", req=True, val="Lấy từ tài khoản Google, chỉ đọc")],
    shows=[], state="Thành công: trang xác nhận \"Đơn vị đang chờ Quản trị viên duyệt\" (BR-ADM-ORG-001); chưa cho đăng tin.")

SCR[15] = dict(
    purpose="Xem và cập nhật hồ sơ đơn vị, quản lý thành viên và người phỏng vấn.",
    trig={"FN-ORG-02": "Mở màn hình", "FN-ORG-03": "Nhấn Lưu hồ sơ đơn vị", "FN-ORG-04": "Mở tab Thành viên",
          "FN-ORG-05": "Gửi form Thêm thành viên", "FN-ORG-06": "Sửa hoặc vô hiệu hóa thành viên"},
    fields=[F("organizationName", "FN-ORG-03", "Organization.Organization_Name", req=True),
            F("industryField", "FN-ORG-03", "Organization.Industry_Field", req=False),
            F("addressText", "FN-ORG-03", "Organization.Address_Text", req=False),
            F("websiteUrl", "FN-ORG-03", "Organization.Website_Url", req=False, val="URL hợp lệ"),
            F("introductionText", "FN-ORG-03", "Organization.Introduction_Text", req=False),
            F("fullName", "FN-ORG-05", "OrganizationMember.Full_Name", req=True),
            F("email", "FN-ORG-05", "OrganizationMember.Email", req=True, val="Định dạng email"),
            F("jobTitle", "FN-ORG-05", "OrganizationMember.Job_Title", req=False),
            F("memberRole", "FN-ORG-05", "OrganizationMember.Member_Role", req=True),
            F("memberRole", "FN-ORG-06", "OrganizationMember.Member_Role", req=False),
            F("isActive", "FN-ORG-06", "OrganizationMember.Is_Active", req=False, note="false: vô hiệu hóa thành viên")],
    shows=["Organization.Organization_Name", "Organization.Approval_Status", "Organization.Rejection_Reason",
           "OrganizationMember.Full_Name", "OrganizationMember.Email", "OrganizationMember.Member_Role", "OrganizationMember.Is_Active"],
    state="Đơn vị chưa APPROVED: banner nhắc và vô hiệu các thao tác đăng tin (BR-REC-POS-001).")

SCR[16] = dict(
    purpose="Danh sách tin tuyển dụng của đơn vị; gửi duyệt hoặc công bố và đóng tin.",
    trig={"FN-POST-07": "Mở màn hình", "FN-POST-05": "Nhấn Gửi duyệt/Công bố", "FN-POST-06": "Nhấn Đóng tin (xác nhận)"},
    fields=[F("postingStatus", "FN-POST-07", "JobPosting.Posting_Status", req=False),
            F("postingId", "FN-POST-05", "JobPosting.Job_Posting_ID", req=True, val="Path; > 0"),
            F("postingId", "FN-POST-06", "JobPosting.Job_Posting_ID", req=True, val="Path; > 0")] + pg("FN-POST-07"),
    shows=["JobPosting.Job_Posting_ID", "JobPosting.Posting_Title", "JobPosting.Posting_Status", "JobPosting.Quota_Count",
           "JobPosting.Deadline_At", "remainingQuota"],
    state="Tin PENDING_APPROVAL hiển thị \"Chờ Quản trị viên duyệt\" khi `POSTING_REQUIRES_ADMIN_APPROVAL` bật (BR-ADM-POS-001).")

SCR[17] = dict(
    purpose="Soạn, sửa tin tuyển dụng (chỉ tiêu, hạn nộp, kỹ năng, ngành) và nhờ AI đánh giá JD.",
    trig={"FN-POST-03": "Nhấn Lưu nháp (route tạo mới)", "FN-POST-04": "Nhấn Lưu (route sửa)", "FN-POST-02": "Mở route sửa: nạp tin hiện có",
          "FN-ADM-08": "Mở màn hình: nạp danh mục ngành và kỹ năng", "FN-AI-10": "Nhấn Đánh giá JD"},
    fields=[F("postingTitle", fn, "JobPosting.Posting_Title", req=True) for fn in ("FN-POST-03", "FN-POST-04")] +
           [F("jobDescriptionText", "FN-POST-03", "JobPosting.Job_Description_Text", req=True),
            F("requirementText", "FN-POST-03", "JobPosting.Requirement_Text", req=False),
            F("benefitText", "FN-POST-03", "JobPosting.Benefit_Text", req=False),
            F("quotaCount", "FN-POST-03", "JobPosting.Quota_Count", req=True, val="> 0 (CK_JobPosting_Quota)"),
            F("deadlineAt", "FN-POST-03", "JobPosting.Deadline_At", req=True, val="Khi công bố: sau thời điểm hiện tại và không vượt mốc kết thúc tiếp nhận của kỳ (BR-REC-POS-002)"),
            F("workMode", "FN-POST-03", "JobPosting.Work_Mode", req=True),
            F("workLocationText", "FN-POST-03", "JobPosting.Work_Location_Text", req=False),
            F("hasAllowance", "FN-POST-03", "JobPosting.Has_Allowance", req=True),
            F("allowanceAmount", "FN-POST-03", "JobPosting.Allowance_Amount", req=False, val="Chỉ nhập khi `hasAllowance = true`; nếu nhập thì > 0 (BR-REC-POS-003)"),
            F("englishRequirementText", "FN-POST-03", "JobPosting.English_Requirement_Text", req=False),
            F("minimumGpa", "FN-POST-03", "JobPosting.Minimum_Gpa", req=False, val="0 đến 4"),
            F("weeklyHourCount", "FN-POST-03", "JobPosting.Weekly_Hour_Count", req=False, val="> 0"),
            F("contactName", "FN-POST-03", "JobPosting.Contact_Name", req=False),
            F("contactEmail", "FN-POST-03", "JobPosting.Contact_Email", req=False, val="Định dạng email"),
            F("contactPhone", "FN-POST-03", "JobPosting.Contact_Phone", req=False),
            F("majorIds", "FN-POST-03", type="integer[]", req=True, val="Ít nhất 1 ngành khi công bố (BR-REC-POS-002)", note="JobPosting_Major"),
            F("skills", "FN-POST-03", type="object[]", req=False, val="`skillId` + `isRequired`", note="JobPosting_Skill"),
            F("postingId", "FN-AI-10", "JobPosting.Job_Posting_ID", req=True, val="> 0")],
    shows=["JobPosting.Posting_Status", "AiAnalysis.Summary_Text", "AiAnalysisItem.Item_Type", "AiAnalysisItem.Content_Text"],
    state="Cùng một form dùng cho tạo mới và sửa (FN-POST-04 dùng các trường như FN-POST-03). Kết quả đánh giá JD kèm \"AI chỉ gợi ý\".")

SCR[18] = dict(
    purpose="Danh sách ứng viên của một tin, kèm điểm Matching có dẫn chứng.",
    trig={"FN-APP-05": "Mở màn hình và khi đổi bộ lọc", "FN-AI-02": "Nhấn Matching cho một ứng viên"},
    fields=[F("applicationStatus", "FN-APP-05", "Application.Application_Status", req=False),
            F("postingId", "FN-APP-05", "JobPosting.Job_Posting_ID", req=True, val="Path; > 0"),
            F("applicationId", "FN-AI-02", "Application.Application_ID", req=True, val="> 0")] + pg("FN-APP-05"),
    shows=["Application.Application_ID", "StudentProfile.Full_Name", "StudentProfile.Student_Code", "Application.Application_Status",
           "AiAnalysis.Score_Value", "AiAnalysisItem.Content_Text"],
    state="Điểm Matching chỉ là gợi ý, không tự loại ứng viên (BR-08).")

SCR[19] = dict(
    purpose="Xem hồ sơ ứng viên, CV gốc có highlight dẫn chứng, shortlist/từ chối và dùng trợ lý AI phỏng vấn.",
    trig={"FN-APP-06": "Mở màn hình", "FN-APP-07": "Nhấn Shortlist hoặc Từ chối", "FN-PROF-06": "Mở CV gốc trong PdfViewer",
          "FN-AI-08": "Nhấn Sinh câu hỏi phỏng vấn", "FN-AI-09": "Nhấn Soạn rubric và email phản hồi",
          "FN-AI-11": "Nút ẩn ở MVP (Phase 2)"},
    fields=[F("targetStatus", "FN-APP-07", "Application.Application_Status", req=True, val="SHORTLISTED hoặc REJECTED"),
            F("changeReason", "FN-APP-07", "ApplicationStatusHistory.Change_Reason", req=False),
            F("cvId", "FN-PROF-06", "CV.CV_ID", req=True, val="Path; > 0"),
            F("applicationId", "FN-AI-08", "Application.Application_ID", req=True, val="> 0"),
            F("applicationId", "FN-AI-09", "Application.Application_ID", req=True, val="> 0")],
    shows=["StudentProfile.Full_Name", "StudentProfile.Student_Code", "StudentProfile.Gpa_Value", "Application.Application_Status",
           "AiAnalysisItem.Item_Type", "AiAnalysisItem.Content_Text", "AiAnalysisItem.Source_Page_Number"],
    state="Dẫn chứng AI trỏ tới trang và vị trí trong CV (`Source_Page_Number`, `Source_Start_Offset`, `Source_End_Offset`). Email phản hồi là bản nháp, người dùng duyệt trước khi gửi.")

SCR[20] = dict(
    purpose="Lịch phỏng vấn của đơn vị: đề xuất ca (kiểm tra trùng lịch hai chiều), hủy ca, ghi kết quả.",
    trig={"FN-INT-07": "Mở màn hình", "FN-INT-01": "Gửi form Đề xuất ca", "FN-INT-02": "Kiểm tra trùng lịch khi đổi giờ hoặc người phỏng vấn",
          "FN-INT-05": "Nhấn Hủy ca (xác nhận)", "FN-INT-06": "Gửi form Ghi kết quả", "FN-ORG-04": "Mở form: nạp người phỏng vấn"},
    fields=[F("applicationId", "FN-INT-01", "Interview.Application_ID", req=True, val="Path; đơn đang SHORTLISTED (BR-REC-INT-001)"),
            F("roundNumber", "FN-INT-01", "Interview.Round_Number", req=True, val="≥ 1"),
            F("startsAt", "FN-INT-01", "Interview.Starts_At", req=True),
            F("endsAt", "FN-INT-01", "Interview.Ends_At", req=True, val="Sau `startsAt`"),
            F("interviewFormat", "FN-INT-01", "Interview.Interview_Format", req=True),
            F("locationText", "FN-INT-01", "Interview.Location_Text", req=False, val="Bắt buộc khi ONSITE"),
            F("meetingUrl", "FN-INT-01", "Interview.Meeting_Url", req=False, val="Bắt buộc khi ONLINE; URL hợp lệ"),
            F("interviewers", "FN-INT-01", type="object[]", req=True, val="`organizationMemberId` + `panelRole` (LEAD hoặc MEMBER)", note="Interview_OrganizationMember"),
            F("startsAt", "FN-INT-02", "Interview.Starts_At", req=True),
            F("endsAt", "FN-INT-02", "Interview.Ends_At", req=True, val="Sau `startsAt`"),
            F("interviewId", "FN-INT-05", "Interview.Interview_ID", req=True, val="Path; > 0"),
            F("interviewId", "FN-INT-06", "Interview.Interview_ID", req=True, val="Path; ca CONFIRMED hoặc COMPLETED (BR-REC-INT-004)"),
            F("interviewResult", "FN-INT-06", "Interview.Interview_Result", req=True),
            F("scoreValue", "FN-INT-06", "Interview.Score_Value", req=False),
            F("resultNote", "FN-INT-06", "Interview.Result_Note", req=False)],
    shows=["Interview.Interview_ID", "Interview.Application_ID", "Interview.Starts_At", "Interview.Ends_At", "Interview.Interview_Status",
           "Interview.Interview_Result", "OrganizationMember.Full_Name"],
    state="Lỗi trùng lịch hiện ngay tại ô giờ và gợi ý chọn giờ khác; dữ liệu đã nhập được giữ nguyên (BR-REC-INT-002).")

SCR[21] = dict(
    purpose="Gửi, thu hồi và theo dõi Offer; xem danh sách sinh viên đã xác nhận vị trí.",
    trig={"FN-OFR-01": "Gửi form Gửi Offer", "FN-OFR-02": "Nhấn Thu hồi (xác nhận)", "FN-OFR-04": "Mở chi tiết Offer",
          "FN-OFR-07": "Mở tab Sinh viên đã xác nhận"},
    fields=[F("applicationId", "FN-OFR-01", "Offer.Application_ID", req=True, val="Path; đơn INTERVIEWED_PASSED và còn chỉ tiêu (BR-REC-OFR-001)"),
            F("offerConditionText", "FN-OFR-01", "Offer.Offer_Condition_Text", req=True),
            F("expiresAt", "FN-OFR-01", "Offer.Expires_At", req=True,
              val="Hiệu lực ≥ `OFFER_MIN_TTL_HOURS` (mặc định 24 giờ) kể từ lúc gửi; mặc định gợi ý `OFFER_DEFAULT_TTL_HOURS` (72 giờ) (BR-REC-OFR-002)"),
            F("offerId", "FN-OFR-02", "Offer.Offer_ID", req=True, val="Path; > 0")],
    shows=["Offer.Offer_ID", "Offer.Offer_Status", "Offer.Sent_At", "Offer.Expires_At", "Offer.Responded_At",
           "StudentProfile.Full_Name", "StudentProfile.Student_Code"],
    state="Mỗi đơn chỉ một Offer hiệu lực (BR-REC-OFR-003); Offer gửi đi giữ một suất chỉ tiêu (BR-REC-OFR-004).")

SCR[22] = dict(
    purpose="Bảng điều khiển thống kê tổng quan: đơn, tỷ lệ chốt, vị trí còn thiếu, sinh viên chưa có chỗ.",
    trig={"FN-ADM-19": "Mở màn hình"}, fields=[],
    shows=["totalApplications", "placementRate", "openPostings", "unplacedStudents"],
    state="Tên chỉ số hiển thị là tên gợi ý; đồng bộ lại khi có data_fn của FN-ADM-19.")

SCR[23] = dict(
    purpose="Duyệt, từ chối hoặc đình chỉ đơn vị tiếp nhận.",
    trig={"FN-ADM-01": "Mở màn hình và khi đổi bộ lọc", "FN-ADM-02": "Nhấn Duyệt, Từ chối hoặc Đình chỉ"},
    fields=[F("approvalStatus", "FN-ADM-01", "Organization.Approval_Status", req=False),
            F("approvalStatus", "FN-ADM-02", "Organization.Approval_Status", req=True, val="APPROVED, REJECTED hoặc SUSPENDED"),
            F("rejectionReason", "FN-ADM-02", "Organization.Rejection_Reason", req=False, val="Bắt buộc khi REJECTED hoặc SUSPENDED (BR-ADM-ORG-002)")] + pg("FN-ADM-01"),
    shows=["Organization.Organization_ID", "Organization.Organization_Name", "Organization.Approval_Status", "Organization.Created_At"],
    state="Từ chối hoặc đình chỉ: hộp thoại bắt nhập lý do; các tin đang mở của đơn vị tự đóng (BR-ADM-ORG-002).")

SCR[24] = dict(
    purpose="Duyệt hoặc từ chối tin tuyển dụng chờ duyệt.",
    trig={"FN-ADM-03": "Mở màn hình", "FN-ADM-04": "Nhấn Duyệt hoặc Từ chối", "FN-POST-02": "Mở chi tiết tin"},
    fields=[F("postingStatus", "FN-ADM-03", "JobPosting.Posting_Status", req=False, val="Mặc định PENDING_APPROVAL"),
            F("postingStatus", "FN-ADM-04", "JobPosting.Posting_Status", req=True, val="PUBLISHED (duyệt) hoặc từ chối"),
            F("reason", "FN-ADM-04", type="string", req=False, note="Ghi chú khi từ chối; đồng bộ lại khi có data_fn")] + pg("FN-ADM-03"),
    shows=["JobPosting.Job_Posting_ID", "JobPosting.Posting_Title", "JobPosting.Organization_ID", "JobPosting.Posting_Status", "JobPosting.Created_At"],
    state="Chỉ duyệt được tin ở trạng thái PENDING_APPROVAL; chuyển trạng thái sai báo bằng hộp thoại.")

SCR[25] = dict(
    purpose="Quản lý người dùng: khóa, mở khóa, đổi vai trò và đặt lại mật khẩu FEID.",
    trig={"FN-ADM-05": "Mở màn hình và khi đổi bộ lọc", "FN-ADM-06": "Nhấn Khóa, Mở khóa hoặc Đổi vai trò (xác nhận)",
          "FN-ADM-07": "Nhấn Đặt lại mật khẩu FEID (xác nhận)"},
    fields=[F("accountRole", "FN-ADM-05", "Account.Account_Role", req=False),
            F("accountStatus", "FN-ADM-05", "Account.Account_Status", req=False),
            F("keyword", "FN-ADM-05", type="string", req=False, val="≤ 200 ký tự"),
            F("accountStatus", "FN-ADM-06", "Account.Account_Status", req=False, val="ACTIVE hoặc LOCKED"),
            F("accountRole", "FN-ADM-06", "Account.Account_Role", req=False),
            F("lockReason", "FN-ADM-06", "Account.Lock_Reason", req=False, val="Nên nhập khi khóa"),
            F("accountId", "FN-ADM-07", "Account.Account_ID", req=True, val="Path; tài khoản FEID của sinh viên")] + pg("FN-ADM-05"),
    shows=["Account.Account_ID", "Account.Email", "Account.Display_Name", "Account.Account_Role", "Account.Account_Status",
           "Account.Login_Provider", "Account.Last_Login_At"],
    state="Khóa hoặc hạ quyền Admin cuối cùng bị chặn (BR-ADM-USR-001). Cách đặt mật khẩu mới (Admin nhập hay hệ thống sinh) chưa chốt, xem Phụ lục.")

SCR[26] = dict(
    purpose="Quản lý danh mục ngành học và kỹ năng.",
    trig={"FN-ADM-08": "Mở màn hình", "FN-ADM-09": "Gửi form Thêm mục", "FN-ADM-10": "Sửa hoặc vô hiệu hóa mục"},
    fields=[F("majorCode", "FN-ADM-09", "Major.Major_Code", req=True, val="Duy nhất; dùng khi danh mục là ngành"),
            F("majorName", "FN-ADM-09", "Major.Major_Name", req=True, val="Duy nhất; dùng khi danh mục là ngành"),
            F("skillName", "FN-ADM-09", "Skill.Skill_Name", req=True, val="Duy nhất; dùng khi danh mục là kỹ năng"),
            F("skillCategory", "FN-ADM-09", "Skill.Skill_Category", req=False),
            F("isActive", "FN-ADM-10", "Major.Is_Active", req=False, note="false: vô hiệu hóa")],
    shows=["Major.Major_ID", "Major.Major_Code", "Major.Major_Name", "Skill.Skill_ID", "Skill.Skill_Name", "Skill.Skill_Category", "Major.Is_Active"],
    state="Trùng mã hoặc tên báo `ERR_ADM_CATALOG_DUPLICATE` ngay tại trường tương ứng.")

SCR[27] = dict(
    purpose="Quản lý kỳ OJT, mốc thời gian và tham số theo kỳ (TermSetting).",
    cfg="TermSetting",
    trig={"FN-ADM-11": "Mở màn hình", "FN-ADM-12": "Gửi form Tạo kỳ", "FN-ADM-13": "Sửa kỳ, mốc hoặc đặt kỳ hiện tại",
          "FN-ADM-14": "Nhấn Lưu tham số kỳ"},
    fields=[F("termCode", "FN-ADM-12", "OjtTerm.Term_Code", req=True, val="Duy nhất"),
            F("termName", "FN-ADM-12", "OjtTerm.Term_Name", req=True),
            F("startsAt", "FN-ADM-12", "OjtTerm.Starts_At", req=True),
            F("endsAt", "FN-ADM-12", "OjtTerm.Ends_At", req=True, val="Sau `startsAt` (BR-ADM-TRM-001)"),
            F("milestones", "FN-ADM-12", type="object[]", req=False,
              val="`milestoneType` thuộc ORIENTATION, REGISTRATION_OPEN, REGISTRATION_CLOSE, INTERVIEW_PERIOD, OFFER_DEADLINE, OJT_START, OJT_END; `endsAt` ≥ `startsAt`; mỗi loại một mốc",
              note="TermMilestone"),
            F("isCurrent", "FN-ADM-13", "OjtTerm.Is_Current", req=False, val="Tối đa một kỳ hiện tại"),
            F("settings", "FN-ADM-14", type="object[]", req=True,
              val="`settingCode` thuộc tham số kỳ bên dưới; `settingValue` đúng `Value_Type` (INT, DECIMAL, TEXT, BOOL)", note="TermSetting")],
    shows=["OjtTerm.Ojt_Term_ID", "OjtTerm.Term_Code", "OjtTerm.Term_Name", "OjtTerm.Starts_At", "OjtTerm.Ends_At", "OjtTerm.Is_Current",
           "TermMilestone.Milestone_Type", "TermSetting.Setting_Code", "TermSetting.Setting_Value"],
    state="Thay đổi tham số chỉ áp dụng cho giao dịch mới (BR-ADM-CFG-002); giá trị sai kiểu báo `ERR_CFG_INVALID_VALUE_TYPE` tại ô tương ứng.")

SCR[28] = dict(
    purpose="Xem và cập nhật tham số hệ thống (SystemConfig).",
    cfg="SystemConfig",
    trig={"FN-ADM-15": "Mở màn hình", "FN-ADM-16": "Nhấn Lưu trên một tham số"},
    fields=[F("configCode", "FN-ADM-16", "SystemConfig.Config_Code", req=True, val="Path; thuộc danh sách tham số bên dưới"),
            F("configValue", "FN-ADM-16", "SystemConfig.Config_Value", req=True, val="Đúng `Value_Type` của tham số (INT, DECIMAL, TEXT, BOOL)")],
    shows=["SystemConfig.Config_Code", "SystemConfig.Config_Value", "SystemConfig.Value_Type", "SystemConfig.Description_Text"],
    state="Kiểu giá trị lấy từ `Value_Type`; ô nhập đổi theo kiểu (số, văn bản, công tắc).")

SCR[29] = dict(
    purpose="Nhập danh sách sinh viên đủ điều kiện từ FAP giả lập và cấp tài khoản FEID cho kỳ.",
    trig={"FN-ADM-17": "Chọn tệp và nhấn Nhập và cấp tài khoản", "FN-ADM-18": "Mở màn hình và khi đổi bộ lọc",
          "FN-ADM-07": "Nhấn Đặt lại mật khẩu cho một sinh viên", "FN-ADM-11": "Mở màn hình: chọn kỳ"},
    fields=[F("termId", "FN-ADM-17", "OjtTerm.Ojt_Term_ID", req=True, val="Path; > 0"),
            F("file", "FN-ADM-17", type="binary", req=True, val="Đúng định dạng tệp danh sách sinh viên (`ERR_ADM_IMPORT_FORMAT_INVALID`)", note="multipart/form-data"),
            F("enrollmentStatus", "FN-ADM-18", "TermEnrollment.Enrollment_Status", req=False)] + pg("FN-ADM-18"),
    shows=["StudentProfile.Student_Code", "StudentProfile.Full_Name", "TermEnrollment.Enrollment_Status",
           "TermEnrollment.Has_Attended_Orientation", "TermEnrollment.Eligibility_Note", "TermEnrollment.Eligibility_Synced_At"],
    state="Kết quả nhập hiển thị số tài khoản cấp thành công và danh sách dòng lỗi (`ERR_AUTH_FEID_NOT_ELIGIBLE`); mật khẩu khởi tạo gửi qua email, không hiển thị trên màn hình (BR-AUTH-010).")

SCR[30] = dict(
    purpose="Quản lý tài liệu tri thức cho chatbot RAG và trả lời các câu hỏi chatbot chuyển lên QHDN.",
    trig={"FN-ADM-21": "Mở tab Tài liệu", "FN-ADM-22": "Gửi form Tải lên tài liệu", "FN-ADM-23": "Nhấn Vô hiệu hóa (xác nhận)",
          "FN-ADM-24": "Mở tab Câu hỏi chuyển lên", "FN-ADM-25": "Gửi câu trả lời"},
    fields=[F("file", "FN-ADM-22", type="binary", req=True, val="Tệp tài liệu; định dạng chốt ở data_fn", note="multipart/form-data"),
            F("documentTitle", "FN-ADM-22", "KnowledgeDocument.Document_Title", req=True),
            F("sourceName", "FN-ADM-22", "KnowledgeDocument.Source_Name", req=True),
            F("documentType", "FN-ADM-22", "KnowledgeDocument.Document_Type", req=True),
            F("applicableTermCode", "FN-ADM-22", "KnowledgeDocument.Applicable_Term_Code", req=False),
            F("effectiveFromAt", "FN-ADM-22", "KnowledgeDocument.Effective_From_At", req=False),
            F("effectiveToAt", "FN-ADM-22", "KnowledgeDocument.Effective_To_At", req=False, val="Không trước `effectiveFromAt`"),
            F("confidenceLevel", "FN-ADM-22", "KnowledgeDocument.Confidence_Level", req=False),
            F("documentId", "FN-ADM-23", "KnowledgeDocument.Knowledge_Document_ID", req=True, val="Path; > 0"),
            F("handlingStatus", "FN-ADM-24", "ChatMessage.Handling_Status", req=False),
            F("messageId", "FN-ADM-25", "ChatMessage.Chat_Message_ID", req=True, val="Path; > 0"),
            F("answerText", "FN-ADM-25", "ChatMessage.Message_Text", req=True, val="Không để trống")],
    shows=["KnowledgeDocument.Document_Title", "KnowledgeDocument.Document_Type", "KnowledgeDocument.Confidence_Level",
           "KnowledgeDocument.Is_Active", "ChatMessage.Message_Text", "ChatMessage.Handling_Status", "ChatMessage.Escalated_At"],
    state="Lỗi lập chỉ mục (AI hoặc lưu trữ tệp) báo bằng banner và cho tải lại.")

SCR[31] = dict(
    purpose="Thống kê thiếu hụt kỹ năng giữa nhu cầu tin tuyển dụng và CV sinh viên.",
    trig={"FN-ADM-20": "Mở màn hình và khi đổi bộ lọc"},
    fields=[F("ojtTermId", "FN-ADM-20", "OjtTerm.Ojt_Term_ID", req=False, note="Mặc định kỳ hiện tại"),
            F("majorId", "FN-ADM-20", "Major.Major_ID", req=False)],
    shows=["Skill.Skill_Name", "Skill.Skill_Category", "demandCount", "supplyCount", "gapCount"],
    state="Dưới `SKILL_GAP_MIN_SAMPLE_SIZE` mẫu: hiện \"Chưa đủ dữ liệu\". Tên chỉ số `demandCount`, `supplyCount`, `gapCount` là tên gợi ý, đồng bộ lại khi có data_fn.")

SCR[32] = dict(
    purpose="Xuất kết quả OJT của kỳ sang FAP giả lập.",
    trig={"FN-ADM-26": "Nhấn Xuất sang FAP (xác nhận)", "FN-ADM-11": "Mở màn hình: thông tin kỳ"},
    fields=[F("termId", "FN-ADM-26", "OjtTerm.Ojt_Term_ID", req=True, val="Path; > 0")],
    shows=["OjtTerm.Term_Code", "OjtTerm.Term_Name", "exportedCount", "exportedAt"],
    state="Lỗi `ERR_FAP_UNAVAILABLE` giữ nguyên màn hình và cho thử lại; `exportedCount`, `exportedAt` là tên gợi ý, đồng bộ lại khi có data_fn.")
