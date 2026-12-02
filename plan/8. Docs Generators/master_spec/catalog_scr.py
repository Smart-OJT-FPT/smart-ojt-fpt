# -*- coding: utf-8 -*-
"""Catalog man hinh (SCR). route = route React; guard = vai tro duoc vao."""
from .catalog_uc import USE_CASES
from .catalog_fn import FUNCTIONS

_UCP = {u["id"]: u for u in USE_CASES}
_RANK = {"Must": 0, "Should": 1, "Could": 2}
SCREENS = []


def S(n, name_vi, name, route, guard, fns, ucs, note=""):
    prio = min((_UCP[u]["priority"] for u in ucs), key=lambda p: _RANK[p])
    phase = "PHASE2" if all(_UCP[u]["phase"] == "PHASE2" for u in ucs) else "MVP"
    SCREENS.append(dict(id="SCR-%02d" % n, name=name, name_vi=name_vi, feature=name.split("/")[0], route=route,
                        guard=guard, roles=[guard] if guard not in ("PUBLIC", "AUTHENTICATED") else [guard],
                        functions=fns, use_cases=ucs, priority=prio, phase=phase, note=note))


# Auth
S(1, "Đăng nhập", "auth/Login", "/login", "PUBLIC", ["FN-AUTH-01", "FN-AUTH-02", "FN-AUTH-06"], ["UC-01", "UC-38", "UC-39"],
  "Hai tab: Google (Recruiter, Admin, SV) và FEID (MSSV + mật khẩu).")
S(2, "Đổi mật khẩu", "auth/ChangePassword", "/change-password", "AUTHENTICATED", ["FN-AUTH-05"], ["UC-41"],
  "Bắt buộc khi Is_Password_Change_Required = true (guard chuyển hướng).")
# Student
S(3, "Trang chủ sinh viên", "student/Dashboard", "/student", "STUDENT", ["FN-APP-02", "FN-INT-07", "FN-OFR-03", "FN-PROF-01"], ["UC-07", "UC-08", "UC-09"])
S(4, "Hồ sơ cá nhân", "student/Profile", "/student/profile", "STUDENT", ["FN-PROF-01", "FN-PROF-02", "FN-ADM-08"], ["UC-03"])
S(5, "Quản lý CV", "student/CVs", "/student/cvs", "STUDENT", ["FN-PROF-03", "FN-PROF-04", "FN-PROF-05", "FN-PROF-06"], ["UC-02"])
S(6, "Tìm kiếm vị trí", "student/JobSearch", "/student/jobs", "STUDENT", ["FN-POST-01", "FN-ADM-08"], ["UC-04"])
S(7, "Chi tiết vị trí và CV Coach", "student/JobDetail", "/student/jobs/:postingId", "STUDENT",
  ["FN-POST-02", "FN-APP-01", "FN-PROF-04", "FN-AI-01"], ["UC-05", "UC-06", "UC-12", "UC-13"])
S(8, "Đơn ứng tuyển của tôi", "student/Applications", "/student/applications", "STUDENT", ["FN-APP-02"], ["UC-07"])
S(9, "Chi tiết đơn", "student/ApplicationDetail", "/student/applications/:applicationId", "STUDENT",
  ["FN-APP-03", "FN-APP-06", "FN-APP-04"], ["UC-07"])
S(10, "Lịch phỏng vấn và đổi ca với AI", "student/Interviews", "/student/interviews", "STUDENT",
  ["FN-INT-07", "FN-INT-03", "FN-INT-04", "FN-AI-03"], ["UC-08", "UC-14"])
S(11, "Lời mời (Offer)", "student/Offers", "/student/offers", "STUDENT", ["FN-OFR-03", "FN-OFR-04", "FN-OFR-05", "FN-OFR-06"], ["UC-09", "UC-15"])
S(12, "Chatbot OJT", "student/Chatbot", "/student/chatbot", "STUDENT", ["FN-AI-04", "FN-AI-05", "FN-AI-06", "FN-AI-07"], ["UC-11"])
S(13, "Thông báo", "student/Notifications", "/student/notifications", "STUDENT", ["FN-NOTI-01", "FN-NOTI-02", "FN-NOTI-03"], ["UC-10"])
# Recruiter
S(14, "Đăng ký đơn vị", "recruiter/OrgRegister", "/register-organization", "PUBLIC", ["FN-ORG-01"], ["UC-38"],
  "Sau Google OAuth lần đầu, email chưa có tài khoản.")
S(15, "Hồ sơ đơn vị", "recruiter/OrgProfile", "/recruiter/organization", "RECRUITER",
  ["FN-ORG-02", "FN-ORG-03", "FN-ORG-04", "FN-ORG-05", "FN-ORG-06"], ["UC-17", "UC-20"])
S(16, "Tin tuyển dụng của đơn vị", "recruiter/Postings", "/recruiter/postings", "RECRUITER", ["FN-POST-07", "FN-POST-05", "FN-POST-06"], ["UC-17"])
S(17, "Soạn tin và đánh giá JD", "recruiter/PostingEditor", "/recruiter/postings/new", "RECRUITER",
  ["FN-POST-03", "FN-POST-04", "FN-POST-02", "FN-ADM-08", "FN-AI-10"], ["UC-17", "UC-24"],
  "Route sửa: /recruiter/postings/:postingId/edit.")
S(18, "Ứng viên theo tin và Matching", "recruiter/Applicants", "/recruiter/postings/:postingId/applicants", "RECRUITER",
  ["FN-APP-05", "FN-AI-02"], ["UC-18", "UC-25"])
S(19, "Chi tiết ứng viên", "recruiter/ApplicantDetail", "/recruiter/applications/:applicationId", "RECRUITER",
  ["FN-APP-06", "FN-APP-07", "FN-PROF-06", "FN-AI-08", "FN-AI-09", "FN-AI-11"], ["UC-18", "UC-19", "UC-26", "UC-28", "UC-29"],
  "Có PDF viewer highlight trích dẫn; nút GitHub verification ẩn ở MVP (Phase 2).")
S(20, "Lịch phỏng vấn của đơn vị", "recruiter/InterviewSchedule", "/recruiter/interviews", "RECRUITER",
  ["FN-INT-07", "FN-INT-01", "FN-INT-02", "FN-INT-05", "FN-INT-06", "FN-ORG-04"], ["UC-20", "UC-21", "UC-27"])
S(21, "Offer và sinh viên đã xác nhận", "recruiter/Offers", "/recruiter/offers", "RECRUITER",
  ["FN-OFR-01", "FN-OFR-02", "FN-OFR-04", "FN-OFR-07"], ["UC-22", "UC-23"])
# Admin
S(22, "Bảng điều khiển Admin", "admin/Dashboard", "/admin", "ADMIN", ["FN-ADM-19"], ["UC-33"])
S(23, "Duyệt đơn vị", "admin/Organizations", "/admin/organizations", "ADMIN", ["FN-ADM-01", "FN-ADM-02"], ["UC-30"])
S(24, "Duyệt tin tuyển dụng", "admin/PostingApprovals", "/admin/postings", "ADMIN", ["FN-ADM-03", "FN-ADM-04", "FN-POST-02"], ["UC-30"])
S(25, "Quản lý người dùng", "admin/Users", "/admin/users", "ADMIN", ["FN-ADM-05", "FN-ADM-06", "FN-ADM-07"], ["UC-31"])
S(26, "Danh mục ngành và kỹ năng", "admin/Catalogs", "/admin/catalogs", "ADMIN", ["FN-ADM-08", "FN-ADM-09", "FN-ADM-10"], ["UC-32"])
S(27, "Kỳ OJT và tham số kỳ", "admin/Terms", "/admin/terms", "ADMIN", ["FN-ADM-11", "FN-ADM-12", "FN-ADM-13", "FN-ADM-14"], ["UC-32"])
S(28, "Cấu hình hệ thống", "admin/SystemConfig", "/admin/system-config", "ADMIN", ["FN-ADM-15", "FN-ADM-16"], ["UC-32"])
S(29, "Nhập SV đủ điều kiện và cấp FEID", "admin/EligibleImport", "/admin/terms/:termId/eligible-students", "ADMIN",
  ["FN-ADM-17", "FN-ADM-18", "FN-ADM-07", "FN-ADM-11"], ["UC-40"])
S(30, "Tri thức RAG và câu hỏi chuyển lên", "admin/KnowledgeBase", "/admin/knowledge-base", "ADMIN",
  ["FN-ADM-21", "FN-ADM-22", "FN-ADM-23", "FN-ADM-24", "FN-ADM-25"], ["UC-42"])
S(31, "Thiếu hụt kỹ năng", "admin/SkillGap", "/admin/skill-gap", "ADMIN", ["FN-ADM-20"], ["UC-34"])
S(32, "Xuất kết quả sang FAP", "admin/FapExport", "/admin/terms/:termId/fap-export", "ADMIN", ["FN-ADM-26", "FN-ADM-11"], ["UC-43"])
