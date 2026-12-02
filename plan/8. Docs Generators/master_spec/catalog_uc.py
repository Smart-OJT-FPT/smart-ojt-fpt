# -*- coding: utf-8 -*-
"""Catalog Actor + Use Case (giu so UC cua plan/9; UC-16 vang; UC-40..43 them theo DOC-03/README 5.1)."""

ACTORS = [
    # id, name_en, name_vi, kind, note
    dict(id="User", name_en="User", name_vi="Người dùng", kind="abstract",
         note="Actor trừu tượng, cha của Student/Recruiter/Admin; giữ UC dùng chung (đăng nhập)."),
    dict(id="Student", name_en="Student", name_vi="Sinh viên", kind="primary",
         note="Sinh viên FPTU học kỳ OJT."),
    dict(id="Recruiter", name_en="Recruiter", name_vi="Đơn vị tiếp nhận", kind="primary",
         note="Đơn vị tiếp nhận / người làm tuyển dụng."),
    dict(id="Admin", name_en="Admin", name_vi="Quản trị viên", kind="primary",
         note="P. Quan hệ doanh nghiệp (QHDN)."),
    dict(id="Google", name_en="Google OAuth 2.0", name_vi="Google OAuth 2.0", kind="secondary",
         note="Identity Provider cho đăng nhập Google."),
    dict(id="AI", name_en="AI Service", name_vi="Dịch vụ AI", kind="secondary",
         note="FastAPI + Gemini 3.8 Flash + Qdrant; chỉ Backend gọi (X-Internal-Api-Key)."),
    dict(id="Scheduler", name_en="Scheduler", name_vi="Bộ lập lịch", kind="secondary",
         note="HostedService trong Backend, kích hoạt tác vụ theo thời gian."),
    dict(id="Email", name_en="Email Service (Gmail SMTP)", name_vi="Dịch vụ email (Gmail SMTP)", kind="secondary",
         note="DOC-02: thay Resend/FCM; thông báo in-app qua SignalR."),
    dict(id="FAP", name_en="FAP (simulated)", name_vi="FAP (giả lập)", kind="secondary",
         note="Nhập danh sách SV đủ điều kiện, nhận file kết quả OJT. FEID không còn là actor (DOC-03)."),
]

_AIS = ["AI"]


def _uc(id, en, vi, actor, sec, biz, prio, inc=(), ext=(), parent=None, flows=(), group="", phase="MVP"):
    return dict(id=id, name_en=en, name_vi=vi, actor_primary=actor, actors_secondary=list(sec),
                biz_codes=list(biz), priority=prio, phase=phase, includes=list(inc), extends=list(ext),
                parent=parent, flows=list(flows), group=group)


USE_CASES = [
    # --- Common
    _uc("UC-01", "Log in", "Đăng nhập (UC cha)", "User", [], [], "Must", flows=["FLOW-01"], group="Common"),
    _uc("UC-38", "Log in with Google", "Đăng nhập bằng Google (gồm đăng ký đơn vị lần đầu)", "User", ["Google"], ["DN-01", "BR-07"], "Must",
        parent="UC-01", flows=["FLOW-01"], group="Common"),
    _uc("UC-39", "Log in with FEID", "Đăng nhập bằng FEID (mật khẩu nội bộ do Admin cấp)", "User", [], [], "Must",
        parent="UC-01", flows=["FLOW-01"], group="Common"),
    _uc("UC-41", "Change password", "Đổi mật khẩu (bắt buộc lần đầu với FEID)", "User", [], [], "Must",
        flows=["FLOW-01"], group="Common"),
    # --- Student
    _uc("UC-02", "Manage CV", "Quản lý CV", "Student", [], ["SV-01"], "Must", flows=["FLOW-01"], group="Student"),
    _uc("UC-03", "Manage profile", "Quản lý hồ sơ cá nhân", "Student", [], ["SV-02"], "Should", flows=["FLOW-01"], group="Student"),
    _uc("UC-04", "Search & filter positions", "Tìm kiếm và lọc vị trí", "Student", [], ["SV-03"], "Must", flows=["FLOW-02"], group="Student"),
    _uc("UC-05", "View position details", "Xem chi tiết vị trí", "Student", [], ["SV-04"], "Must", flows=["FLOW-02"], group="Student"),
    _uc("UC-06", "Apply to position", "Nộp đơn vào vị trí", "Student", [], ["SV-05", "BR-02", "BR-10"], "Must",
        inc=["UC-12"], flows=["FLOW-02"], group="Student"),
    _uc("UC-07", "Track application status", "Theo dõi trạng thái đơn", "Student", [], ["SV-06"], "Must",
        flows=["FLOW-02", "FLOW-03", "FLOW-04"], group="Student"),
    _uc("UC-08", "Confirm or reschedule interview", "Xác nhận hoặc đổi ca phỏng vấn", "Student", [], ["SV-07", "SV-08", "BR-05"], "Must",
        flows=["FLOW-03"], group="Student"),
    _uc("UC-09", "Respond to offer", "Phản hồi lời mời (Accept / Decline)", "Student", [], ["SV-09", "SV-10", "BR-01", "BR-04"], "Must",
        inc=["UC-15"], flows=["FLOW-04"], group="Student"),
    _uc("UC-10", "View notifications", "Xem thông báo", "Student", ["Email"], ["SV-11"], "Should",
        flows=["FLOW-03", "FLOW-04"], group="Student"),
    _uc("UC-11", "Ask OJT chatbot", "Hỏi chatbot OJT (RAG)", "Student", ["AI"], ["SV-AI3", "BR-08"], "Should",
        flows=["FLOW-02"], group="Student"),
    _uc("UC-12", "Validate deadline & quota", "Kiểm tra hạn nộp và chỉ tiêu", "Student", [], ["SV-05", "BR-03"], "Must",
        flows=["FLOW-02"], group="Student"),
    _uc("UC-13", "Pre-Apply CV Coach with AI", "Soát CV trước khi nộp với AI (CV Coach)", "Student", ["AI"], ["SV-AI1", "BR-08"], "Must",
        ext=["UC-06"], flows=["FLOW-02"], group="Student"),
    _uc("UC-14", "Reschedule by natural language with AI", "Đổi lịch bằng ngôn ngữ tự nhiên với AI", "Student", ["AI"], ["SV-AI2", "BR-08"], "Must",
        ext=["UC-08"], flows=["FLOW-03"], group="Student"),
    _uc("UC-15", "Lock single placement", "Chốt một vị trí duy nhất (vô hiệu các đơn/Offer còn lại)", "Student", [], ["BR-01"], "Must",
        flows=["FLOW-04"], group="Student"),
    # --- Recruiter
    _uc("UC-17", "Manage job postings", "Quản lý tin tuyển dụng", "Recruiter", [], ["DN-02", "BR-07"], "Must", flows=["FLOW-01", "FLOW-02"], group="Recruiter"),
    _uc("UC-18", "View applicants", "Xem danh sách ứng viên", "Recruiter", [], ["DN-04", "BR-06"], "Must", flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-19", "Review application", "Xét duyệt đơn (Shortlisted / Rejected)", "Recruiter", [], ["DN-05"], "Must", flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-20", "Schedule interview", "Đặt lịch phỏng vấn", "Recruiter", [], ["DN-06", "BR-05"], "Must", inc=["UC-27"], flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-21", "Record interview result", "Ghi kết quả phỏng vấn (PASSED / FAILED)", "Recruiter", [], ["DN-07"], "Must", flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-22", "Send offer", "Gửi lời mời (Offer)", "Recruiter", [], ["DN-08", "BR-04"], "Must", flows=["FLOW-04"], group="Recruiter"),
    _uc("UC-23", "Track confirmed students", "Theo dõi sinh viên đã xác nhận", "Recruiter", [], ["DN-09"], "Must", flows=["FLOW-04"], group="Recruiter"),
    _uc("UC-24", "Review JD vs student pool with AI", "Đánh giá JD so với mặt bằng sinh viên với AI", "Recruiter", ["AI"], ["DN-AI2", "BR-08"], "Should", ext=["UC-17"], flows=["FLOW-02"], group="Recruiter"),
    _uc("UC-25", "Evidence-grounded matching with AI", "Matching có dẫn chứng với AI", "Recruiter", ["AI"], ["DN-AI1", "BR-08"], "Must", ext=["UC-18"], flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-26", "Verify GitHub evidence with AI", "Đối chiếu GitHub với AI", "Recruiter", ["AI"], ["DN-AI3", "BR-08"], "Could", ext=["UC-19"], flows=["FLOW-03"], group="Recruiter", phase="PHASE2"),
    _uc("UC-27", "Check interview conflicts", "Kiểm tra trùng lịch phỏng vấn (hai chiều)", "Recruiter", [], ["DN-06", "BR-05"], "Must", flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-28", "Generate interview questions with AI", "Sinh câu hỏi phỏng vấn với AI", "Recruiter", ["AI"], ["DN-AI4", "BR-08"], "Should", ext=["UC-20"], flows=["FLOW-03"], group="Recruiter"),
    _uc("UC-29", "Draft rubric & reply email with AI", "Soạn rubric và email phản hồi với AI", "Recruiter", ["AI"], ["DN-AI5", "BR-08"], "Should", ext=["UC-21"], flows=["FLOW-03"], group="Recruiter"),
    # --- Admin
    _uc("UC-30", "Approve organization accounts", "Phê duyệt tài khoản đơn vị và tin tuyển dụng", "Admin", [], ["AD-01", "BR-07"], "Must", flows=["FLOW-01", "FLOW-02"], group="Admin"),
    _uc("UC-31", "Manage users", "Quản lý người dùng", "Admin", [], ["AD-02"], "Must", flows=["FLOW-01"], group="Admin"),
    _uc("UC-32", "Manage catalog & OJT terms", "Quản lý danh mục, kỳ OJT và cấu hình", "Admin", [], ["AD-03", "BR-09"], "Must", flows=["FLOW-01"], group="Admin"),
    _uc("UC-33", "View statistics", "Xem thống kê tổng quan", "Admin", [], ["AD-04"], "Must", flows=["FLOW-04"], group="Admin"),
    _uc("UC-34", "Skill-gap analytics", "Thống kê thiếu hụt kỹ năng", "Admin", ["AI"], ["AD-05"], "Should", ext=["UC-33"], flows=["FLOW-04"], group="Admin"),
    _uc("UC-40", "Import eligible students & issue FEID accounts", "Nhập SV đủ điều kiện từ FAP và cấp tài khoản FEID", "Admin", ["FAP", "Email"], ["AD-03", "BR-10"], "Must", flows=["FLOW-01"], group="Admin"),
    _uc("UC-42", "Answer escalated chatbot questions & manage knowledge base", "Trả lời câu hỏi chatbot chuyển lên QHDN và quản lý tri thức RAG", "Admin", ["AI"], ["SV-AI3"], "Should", flows=["FLOW-02"], group="Admin"),
    _uc("UC-43", "Export OJT results to FAP", "Xuất kết quả OJT sang FAP", "Admin", ["FAP"], ["AD-04"], "Must", flows=["FLOW-04"], group="Admin"),
    # --- System (Scheduler)
    _uc("UC-35", "Auto-close expired postings", "Tự đóng tin hết hạn", "Scheduler", [], ["DN-03", "SYS-04", "BR-03"], "Must", flows=["FLOW-02"], group="System"),
    _uc("UC-36", "Revoke expired offers & restore quota", "Thu hồi Offer quá hạn và hoàn chỉ tiêu", "Scheduler", [], ["DN-10", "SYS-05", "BR-04"], "Must", flows=["FLOW-04"], group="System"),
    _uc("UC-37", "Send interview & offer reminders", "Gửi nhắc lịch phỏng vấn và hạn Offer", "Scheduler", ["Email"], ["SYS-01", "SYS-02", "SYS-03"], "Should", flows=["FLOW-03", "FLOW-04"], group="System"),
]
USE_CASES.sort(key=lambda u: int(u["id"][3:]))
