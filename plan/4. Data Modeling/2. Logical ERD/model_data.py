# -*- coding: utf-8 -*-
"""
model_data.py - NGUỒN DỮ LIỆU DUY NHẤT của Logical Data Model SmartOJT (28 bảng, 3NF).

Ba tệp đầu ra (.drawio, .svg, .docx) và README đều sinh từ module này, nên tên bảng,
tên cột, khóa và quan hệ không thể lệch nhau.

Quy ước:
  - Cột Keys chỉ nhận: "PK", "FK", "PK, FK" hoặc "" (cấm badge UK; tính duy nhất ghi ở UNIQUE CONSTRAINT).
  - Thứ tự hiển thị mỗi bảng: PK -> mọi FK -> cột thường -> bộ audit (Created_At, Updated_At, Deleted_At).
  - Quan hệ Logical suy ra từ EDGES của Conceptual (bản chụp CONCEPTUAL_EDGES bên dưới;
    verify_logical.py so lại với tệp Conceptual thật): M:N được thay bằng bảng trung gian.
"""

SQL_RESERVED = {
    "USER", "ORDER", "GROUP", "TABLE", "TIMESTAMP", "KEY", "SELECT", "INDEX", "VIEW", "COLUMN",
    "CHECK", "DEFAULT", "FROM", "WHERE", "PRIMARY", "FOREIGN", "REFERENCES", "CONSTRAINT",
    "ROLE", "TYPE", "VALUE", "NAME", "STATUS", "DATE", "TIME", "RESULT", "POSITION", "LEVEL",
    "COUNT", "TOP", "PERCENT", "PLAN", "RANK", "SCHEMA", "SESSION", "SOURCE", "TEXT", "TRIGGER",
}
BRAND_WORDS = ("Qdrant", "Google", "Azure", "OpenAI", "GitHub", "Redis", "Pinecone", "Gemini",
               "Firebase", "Vercel", "Postgres", "Mongo", "Claude", "Zalo", "Facebook")
BOOL_PREFIX = ("Is_", "Has_", "Can_", "Requires_")

# ----------------------------------------------------------------------------- Conceptual (bản chụp)
CONCEPTUAL_ENTITIES = [
    "Account", "StudentProfile", "Organization", "OrganizationMember", "Major", "Skill",
    "OjtTerm", "TermMilestone", "TermSetting", "TermEnrollment", "SystemConfig",
    "JobPosting", "CV", "Application", "ApplicationStatusHistory",
    "Interview", "Offer",
    "AiAnalysis", "AiAnalysisItem", "KnowledgeDocument", "ChatSession", "ChatMessage",
    "Notification",
]
CONCEPTUAL_EDGES = [
    ("Account", "StudentProfile", "has", "1", "0..1"),
    ("StudentProfile", "TermEnrollment", "enrolls in", "1", "0..N"),
    ("OjtTerm", "TermEnrollment", "includes", "1", "0..N"),
    ("OjtTerm", "TermMilestone", "schedules", "1", "0..N"),
    ("OjtTerm", "TermSetting", "configures", "1", "0..N"),
    ("Organization", "OrganizationMember", "employs", "1", "1..N"),
    ("Account", "OrganizationMember", "acts as", "0..1", "0..N"),
    ("Organization", "JobPosting", "posts", "1", "0..N"),
    ("OjtTerm", "JobPosting", "opens", "1", "0..N"),
    ("JobPosting", "Skill", "requires", "0..N", "0..N"),
    ("JobPosting", "Major", "suits", "0..N", "0..N"),
    ("Major", "StudentProfile", "majors in", "1", "0..N"),
    ("StudentProfile", "CV", "owns", "1", "0..N"),
    ("CV", "Skill", "lists", "0..N", "0..N"),
    ("TermEnrollment", "Application", "submits", "1", "0..N"),
    ("JobPosting", "Application", "receives", "1", "0..N"),
    ("CV", "Application", "attached to", "1", "0..N"),
    ("Application", "ApplicationStatusHistory", "logs", "1", "1..N"),
    ("Application", "Interview", "schedules", "1", "0..N"),
    ("Interview", "OrganizationMember", "conducted by", "0..N", "1..N"),
    ("Application", "Offer", "results in", "1", "0..N"),
    ("Application", "AiAnalysis", "evaluated by", "0..1", "0..N"),
    ("JobPosting", "AiAnalysis", "reviewed by", "0..1", "0..N"),
    ("CV", "AiAnalysis", "scored by", "0..1", "0..N"),
    ("AiAnalysis", "AiAnalysisItem", "contains", "1", "0..N"),
    ("StudentProfile", "ChatSession", "opens", "1", "0..N"),
    ("ChatSession", "ChatMessage", "contains", "1", "1..N"),
    ("ChatMessage", "KnowledgeDocument", "cites", "0..N", "0..N"),
    ("Account", "Notification", "receives", "1", "0..N"),
    ("Application", "TermEnrollment", "confirms", "0..1", "0..1"),
    ("Account", "SystemConfig", "updates", "0..1", "0..N"),
]

# 5 quan hệ M:N -> bảng trung gian: (A, B) -> (tên bảng, nhãn phía B)
JUNCTIONS = {
    ("JobPosting", "Skill"): ("JobPosting_Skill", "is required by"),
    ("JobPosting", "Major"): ("JobPosting_Major", "is suited by"),
    ("CV", "Skill"): ("CV_Skill", "is listed in"),
    ("Interview", "OrganizationMember"): ("Interview_OrganizationMember", "conducts"),
    ("ChatMessage", "KnowledgeDocument"): ("ChatMessage_KnowledgeDocument", "is cited in"),
}
# Quan hệ chỉ có ở Logical (do FK kiểu "trỏ về" ở README D2): (cha, con, nhãn, bản số đầu cha, bản số đầu con)
EXTRA_EDGES = []   # "confirms" (D2/BR-01) nay đã thuộc Conceptual

# ----------------------------------------------------------------------------- DSL
APP_STATUS_LIST = ("'SUBMITTED','UNDER_REVIEW','SHORTLISTED','REJECTED','INTERVIEW_SCHEDULED','INTERVIEWED_PASSED',"
                   "'INTERVIEWED_FAILED','OFFERED','ACCEPTED','DECLINED','EXPIRED','CANCELLED','VOIDED','WITHDRAWN'")
MILESTONE_LIST = ("'ORIENTATION','REGISTRATION_OPEN','REGISTRATION_CLOSE','INTERVIEW_PERIOD','OFFER_DEADLINE','OJT_START','OJT_END'")
AUDIT_DESC = {
    "Created_At": "Thời điểm tạo bản ghi trong cơ sở dữ liệu.",
    "Updated_At": "Thời điểm cập nhật gần nhất của bản ghi.",
    "Deleted_At": "Thời điểm xóa mềm bản ghi. NULL nghĩa là bản ghi còn hiệu lực.",
}


class Col(object):
    def __init__(self, name, dtype, key, null, dflt, desc, trace):
        self.name, self.dtype, self.key, self.null = name, dtype, key, null
        self.dflt, self.desc, self.trace = dflt, desc, trace
        self.ref = None  # (bảng cha, cột cha) nếu là FK khai báo


class Table(object):
    def __init__(self, name, domain, desc, codes, cols, uniques, checks, junction):
        self.name, self.domain, self.desc, self.codes = name, domain, desc, codes
        self.cols, self.uniques, self.checks, self.junction = cols, uniques, checks, junction


TABLES = []


def PK(name, dtype, desc, ident=True):
    return Col(name, dtype, "PK", False, "IDENTITY(1,1)" if ident else "None", desc, None)


def FK(name, parent, dtype, desc, null=False, dflt=None, pk=False, parent_col=None):
    c = Col(name, dtype, "PK, FK" if pk else "FK", null,
            dflt or "FK -> %s(%s)" % (parent, parent_col or name), desc, None)
    c.ref = (parent, parent_col or name)
    return c


def C(name, dtype, desc, null=False, dflt="None", tr="", ref=None):
    c = Col(name, dtype, "", null, dflt, desc, tr)
    c.ref = ref
    return c


def table(name, domain, desc, codes, cols, audit="CU", uniques=(), checks=(), junction=False):
    cols = list(cols)
    pk = [c for c in cols if "PK" in c.key]
    fk = [c for c in cols if c.key == "FK"]
    rg = [c for c in cols if c.key == ""]
    aud = []
    if "C" in audit:
        aud.append(C("Created_At", "DATETIME2(7)", AUDIT_DESC["Created_At"], False, "SYSDATETIME()", "AUD"))
    if "U" in audit:
        aud.append(C("Updated_At", "DATETIME2(7)", AUDIT_DESC["Updated_At"], False, "SYSDATETIME()", "AUD"))
    if "D" in audit:
        aud.append(C("Deleted_At", "DATETIME2(7)", AUDIT_DESC["Deleted_At"], True, "NULL", "AUD"))
    ordered = pk + fk + rg + aud
    for c in ordered:
        if c.trace is None:
            c.trace = ", ".join(codes)
    TABLES.append(Table(name, domain, desc, codes, ordered, list(uniques), list(checks), junction))


D_ID = "Danh tính và tổ chức"
D_TERM = "Kỳ OJT"
D_CFG = "Cấu hình hệ thống"
D_REC = "Tuyển dụng và ứng tuyển"
D_INT = "Phỏng vấn và Offer"
D_AI = "AI và hội thoại"
D_NOT = "Thông báo"
D_JUN = "Bảng trung gian (tách M:N)"

# ============================================================================= DANH TÍNH VÀ TỔ CHỨC
table("Account", D_ID,
      "Tài khoản đăng nhập (Google OAuth hoặc FEID nội bộ do Admin cấp). Chỉ giữ danh tính, thông tin xác thực và vai trò, không chứa dữ liệu riêng của sinh viên hay đơn vị.",
      ["AD-02", "BR-06", "BR-07"], [
    PK("Account_ID", "INT", "Mã định danh duy nhất của tài khoản."),
    C("Email", "VARCHAR(254)", "Địa chỉ email đăng nhập, duy nhất toàn hệ thống.", False, "UNIQUE CONSTRAINT", "AD-02"),
    C("Display_Name", "NVARCHAR(150)", "Tên hiển thị lấy từ nhà cung cấp đăng nhập.", False, "None", "AD-02"),
    C("Login_Provider", "VARCHAR(20)", "Cách đăng nhập của tài khoản: GOOGLE (OAuth 2.0) hoặc FEID (tài khoản và mật khẩu nội bộ do Admin cấp cho sinh viên).", False, "DEFAULT 'GOOGLE'; CHECK IN ('GOOGLE','FEID')", "AD-02, BR-10"),
    C("External_Subject_ID", "VARCHAR(100)", "Mã chủ thể do nhà cung cấp đăng nhập ngoài cấp, dùng đối chiếu lần đăng nhập sau (không gắn tên hãng). NULL với tài khoản FEID.", True, "UNIQUE CONSTRAINT (lọc NOT NULL)", "AD-02"),
    C("Feid_Username", "VARCHAR(50)", "Tên đăng nhập FEID (bằng MSSV) do Admin cấp khi nhập danh sách sinh viên đủ điều kiện; NULL với tài khoản Google.", True, "UNIQUE CONSTRAINT (lọc NOT NULL)", "AD-02, BR-10"),
    C("Password_Hash", "VARCHAR(255)", "Băm mật khẩu FEID bằng BCrypt (không lưu mật khẩu gốc); NULL với tài khoản Google.", True, "None", "AD-02"),
    C("Is_Password_Change_Required", "BIT", "Cờ bắt buộc đổi mật khẩu ở lần đăng nhập FEID kế tiếp (đặt 1 khi Admin cấp hoặc cấp lại mật khẩu).", False, "DEFAULT 0", "AD-02"),
    C("Failed_Login_Count", "INT", "Số lần đăng nhập FEID sai liên tiếp; về 0 khi đăng nhập thành công.", False, "DEFAULT 0; CHECK (Failed_Login_Count >= 0)", "AD-02"),
    C("Lockout_Ends_At", "DATETIME2(7)", "Thời điểm hết khóa tạm do sai mật khẩu quá ngưỡng LOGIN_MAX_FAILED_ATTEMPTS. Khóa tạm không đổi Account_Status; LOCKED chỉ dành cho khóa thủ công của Admin.", True, "None", "AD-02"),
    C("Account_Role", "VARCHAR(20)", "Vai trò: STUDENT, RECRUITER, ADMIN. Là căn cứ phân quyền xem dữ liệu.", False, "CHECK IN ('STUDENT','RECRUITER','ADMIN')", "AD-02, BR-06"),
    C("Account_Status", "VARCHAR(20)", "Trạng thái tài khoản: ACTIVE, LOCKED, PENDING (chờ kích hoạt hoặc chờ duyệt).", False, "DEFAULT 'PENDING'; CHECK IN ('ACTIVE','LOCKED','PENDING')", "AD-02, BR-07"),
    C("Lock_Reason", "NVARCHAR(300)", "Lý do khóa tài khoản khi Admin thực hiện khóa.", True, "None", "AD-02"),
    C("Last_Login_At", "DATETIME2(7)", "Thời điểm đăng nhập gần nhất.", True, "None", "AD-02"),
    C("Last_Login_IP", "VARCHAR(45)", "Địa chỉ IP (IPv4 hoặc IPv6) của lần đăng nhập gần nhất, phục vụ truy vết bảo mật.", True, "None", "AD-02"),
], audit="CUD",
      uniques=[("UQ_Account_Email", "Email", "Mỗi email chỉ một tài khoản."),
               ("UQ_Account_External_Subject", "External_Subject_ID", "Unique có lọc WHERE External_Subject_ID IS NOT NULL."),
               ("UQ_Account_Feid_Username", "Feid_Username", "Unique có lọc WHERE Feid_Username IS NOT NULL.")],
      checks=[("CK_Account_Role", "Account_Role IN ('STUDENT','RECRUITER','ADMIN')", "Tập vai trò."),
              ("CK_Account_Status", "Account_Status IN ('ACTIVE','LOCKED','PENDING')", "Tập trạng thái tài khoản."),
              ("CK_Account_Login_Provider", "Login_Provider IN ('GOOGLE','FEID')", "Tập cách đăng nhập."),
              ("CK_Account_Credential", "(Login_Provider = 'GOOGLE' AND Password_Hash IS NULL AND Feid_Username IS NULL) OR (Login_Provider = 'FEID' AND Password_Hash IS NOT NULL AND Feid_Username IS NOT NULL AND Account_Role = 'STUDENT')", "Tài khoản Google không có mật khẩu; tài khoản FEID bắt buộc có tên đăng nhập, băm mật khẩu và chỉ dành cho sinh viên."),
              ("CK_Account_Failed_Login", "Failed_Login_Count >= 0", "Bộ đếm không âm.")])

table("StudentProfile", D_ID,
      "Thông tin bền theo người của sinh viên (MSSV, ngành, GPA). Quan hệ 0..1 với Account; dữ liệu theo kỳ nằm ở TermEnrollment.",
      ["SV-02", "SV-03"], [
    PK("Student_Profile_ID", "INT", "Mã định danh hồ sơ sinh viên."),
    FK("Account_ID", "Account", "INT", "Khóa ngoại tới Account(Account_ID): tài khoản sở hữu hồ sơ. Một tài khoản có tối đa một hồ sơ.", dflt="FK -> Account(Account_ID); UNIQUE CONSTRAINT"),
    FK("Major_ID", "Major", "INT", "Khóa ngoại tới Major(Major_ID): ngành đang học."),
    C("Student_Code", "VARCHAR(20)", "Mã số sinh viên (MSSV), dùng đặt tên file CV theo MSSV_HỌ TÊN.", False, "UNIQUE CONSTRAINT", "SV-01, SV-02"),
    C("Full_Name", "NVARCHAR(150)", "Họ và tên chính thức theo hồ sơ nhà trường.", False, "None", "SV-02"),
    C("Gpa_Value", "DECIMAL(3,2)", "Điểm trung bình tích lũy thang 4, đối chiếu ngưỡng GPA của vị trí.", True, "CHECK (Gpa_Value BETWEEN 0 AND 4)", "SV-02, SV-03"),
    C("Language_Proficiency_Text", "NVARCHAR(200)", "Trình độ ngoại ngữ và chứng chỉ dạng văn bản ngắn (mức Should của SV-02).", True, "None", "SV-02"),
    C("Phone_Number", "VARCHAR(20)", "Số điện thoại liên hệ.", True, "None", "SV-02"),
    C("Summary_Text", "NVARCHAR(1000)", "Giới thiệu bản thân ngắn.", True, "None", "SV-02"),
], audit="CUD",
      uniques=[("UQ_StudentProfile_Account", "Account_ID", "Quan hệ 0..1: một Account có tối đa một StudentProfile."),
               ("UQ_StudentProfile_Code", "Student_Code", "Mỗi MSSV một hồ sơ.")],
      checks=[("CK_StudentProfile_Gpa", "Gpa_Value IS NULL OR Gpa_Value BETWEEN 0 AND 4", "GPA thang 4.")])

table("Organization", D_ID,
      "Đơn vị tiếp nhận thực tập. Nhiều thuộc tính cho phép NULL vì dữ liệu 50 file doanh nghiệp còn trống nhiều trường.",
      ["DN-01", "AD-01", "BR-07"], [
    PK("Organization_ID", "INT", "Mã định danh đơn vị tiếp nhận."),
    C("Organization_Name", "NVARCHAR(200)", "Tên đơn vị tiếp nhận.", False, "UNIQUE CONSTRAINT", "DN-01"),
    C("Industry_Field", "NVARCHAR(150)", "Lĩnh vực hoạt động.", True, "None", "DN-01"),
    C("Address_Text", "NVARCHAR(300)", "Địa chỉ trụ sở hoặc nơi làm việc chính.", True, "None", "DN-01"),
    C("Website_Url", "VARCHAR(300)", "Địa chỉ website của đơn vị.", True, "None", "DN-01"),
    C("Introduction_Text", "NVARCHAR(2000)", "Giới thiệu đơn vị hiển thị cho sinh viên.", True, "None", "DN-01"),
    C("Approval_Status", "VARCHAR(20)", "Trạng thái duyệt: PENDING, APPROVED, REJECTED, SUSPENDED. Chỉ APPROVED mới được đăng tin (BR-07).", False, "DEFAULT 'PENDING'; CHECK IN ('PENDING','APPROVED','REJECTED','SUSPENDED')", "AD-01, BR-07"),
    C("Approved_By_Account_ID", "INT", "Mã tài khoản Admin thực hiện duyệt (tham chiếu logic tới Account, không vẽ quan hệ vì Conceptual không có; xem README mục quyết định).", True, "None", "AD-01"),
    C("Approved_At", "DATETIME2(7)", "Thời điểm duyệt hoặc từ chối.", True, "None", "AD-01"),
    C("Rejection_Reason", "NVARCHAR(500)", "Lý do từ chối hoặc đình chỉ đơn vị.", True, "None", "AD-01"),
], audit="CUD",
      uniques=[("UQ_Organization_Name", "Organization_Name", "Mỗi đơn vị một bản ghi.")],
      checks=[("CK_Organization_Approval", "Approval_Status IN ('PENDING','APPROVED','REJECTED','SUSPENDED')", "Tập trạng thái duyệt.")])

table("OrganizationMember", D_ID,
      "Người thuộc đơn vị (Recruiter, người phỏng vấn). Account có thể trống vì người phỏng vấn không cần đăng nhập.",
      ["DN-06", "BR-05", "BR-06"], [
    PK("Organization_Member_ID", "INT", "Mã định danh thành viên đơn vị."),
    FK("Organization_ID", "Organization", "INT", "Khóa ngoại tới Organization(Organization_ID): đơn vị mà thành viên thuộc về."),
    FK("Account_ID", "Account", "INT", "Khóa ngoại tới Account(Account_ID): tài khoản đăng nhập nếu có; NULL với người phỏng vấn không đăng nhập.", null=True, dflt="FK -> Account(Account_ID); NULL"),
    C("Full_Name", "NVARCHAR(150)", "Họ và tên thành viên.", False, "None", "DN-06"),
    C("Email", "VARCHAR(254)", "Email liên hệ thành viên.", True, "None", "DN-06"),
    C("Job_Title", "NVARCHAR(100)", "Chức danh trong đơn vị.", True, "None", "DN-06"),
    C("Member_Role", "VARCHAR(20)", "Vai trò trong đơn vị: OWNER, RECRUITER, INTERVIEWER.", False, "CHECK IN ('OWNER','RECRUITER','INTERVIEWER')", "DN-06, BR-06"),
    C("Is_Active", "BIT", "Cờ còn hoạt động trong đơn vị.", False, "DEFAULT 1", "DN-06"),
], audit="CUD",
      uniques=[("UQ_OrgMember_Org_Account", "Organization_ID, Account_ID", "Một tài khoản chỉ là thành viên một lần trong mỗi đơn vị (unique có lọc Account_ID IS NOT NULL).")],
      checks=[("CK_OrgMember_Role", "Member_Role IN ('OWNER','RECRUITER','INTERVIEWER')", "Tập vai trò thành viên.")])

table("Major", D_ID, "Danh mục ngành học dùng chung cho sinh viên và vị trí tuyển.",
      ["AD-03", "SV-03"], [
    PK("Major_ID", "INT", "Mã định danh ngành."),
    C("Major_Code", "VARCHAR(20)", "Mã ngành.", False, "UNIQUE CONSTRAINT", "AD-03"),
    C("Major_Name", "NVARCHAR(150)", "Tên ngành.", False, "UNIQUE CONSTRAINT", "AD-03, SV-03"),
    C("Is_Active", "BIT", "Cờ ngành còn sử dụng trong danh mục.", False, "DEFAULT 1", "AD-03"),
], audit="CU",
      uniques=[("UQ_Major_Code", "Major_Code", "Mã ngành duy nhất."), ("UQ_Major_Name", "Major_Name", "Tên ngành duy nhất.")])

table("Skill", D_ID, "Danh mục kỹ năng dùng chung cho vị trí và CV, để thống kê thiếu hụt kỹ năng chỉ cần JOIN.",
      ["AD-05", "SV-AI1", "DN-AI1"], [
    PK("Skill_ID", "INT", "Mã định danh kỹ năng."),
    C("Skill_Name", "NVARCHAR(100)", "Tên kỹ năng chuẩn hóa.", False, "UNIQUE CONSTRAINT", "AD-05"),
    C("Skill_Category", "VARCHAR(30)", "Nhóm kỹ năng (ví dụ LANGUAGE, FRAMEWORK, SOFT_SKILL) để gom thống kê.", True, "None", "AD-05"),
    C("Is_Active", "BIT", "Cờ kỹ năng còn sử dụng.", False, "DEFAULT 1", "AD-05"),
], audit="CU",
      uniques=[("UQ_Skill_Name", "Skill_Name", "Tên kỹ năng duy nhất để hai phía cùng trỏ một dòng.")])

# ============================================================================= KỲ OJT
table("OjtTerm", D_TERM, "Kỳ OJT (ví dụ Spring 2027) và thời gian của kỳ.", ["AD-03", "BR-09"], [
    PK("Ojt_Term_ID", "INT", "Mã định danh kỳ OJT."),
    C("Term_Code", "VARCHAR(20)", "Mã kỳ, ví dụ SP2027.", False, "UNIQUE CONSTRAINT", "AD-03"),
    C("Term_Name", "NVARCHAR(100)", "Tên hiển thị của kỳ.", False, "None", "AD-03"),
    C("Starts_At", "DATETIME2(7)", "Thời điểm bắt đầu kỳ.", False, "None", "AD-03, BR-09"),
    C("Ends_At", "DATETIME2(7)", "Thời điểm kết thúc kỳ.", False, "CHECK (Ends_At > Starts_At)", "AD-03, BR-09"),
    C("Is_Current", "BIT", "Cờ kỳ hiện tại. Chỉ một kỳ có giá trị 1.", False, "DEFAULT 0", "AD-03"),
], audit="CU",
      uniques=[("UQ_OjtTerm_Code", "Term_Code", "Mã kỳ duy nhất."),
               ("UQ_OjtTerm_Current", "Is_Current", "Unique có lọc WHERE Is_Current = 1: tối đa một kỳ hiện tại.")],
      checks=[("CK_OjtTerm_Period", "Ends_At > Starts_At", "Kỳ kết thúc sau khi bắt đầu.")])

table("TermMilestone", D_TERM, "Mốc thời gian của kỳ (Orientation, mở/đóng đăng ký, kỳ phỏng vấn...). Mọi nơi chỉ đọc ngày từ đây.",
      ["BR-09", "AD-03"], [
    PK("Term_Milestone_ID", "INT", "Mã định danh mốc."),
    FK("Ojt_Term_ID", "OjtTerm", "INT", "Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ sở hữu mốc."),
    C("Milestone_Type", "VARCHAR(40)", "Loại mốc: ORIENTATION, REGISTRATION_OPEN, REGISTRATION_CLOSE, INTERVIEW_PERIOD, OFFER_DEADLINE, OJT_START, OJT_END.", False,
      "CHECK IN (" + MILESTONE_LIST + ")", "BR-09"),
    C("Starts_At", "DATETIME2(7)", "Thời điểm bắt đầu mốc.", False, "None", "BR-09"),
    C("Ends_At", "DATETIME2(7)", "Thời điểm kết thúc mốc; NULL với mốc một thời điểm.", True, "CHECK (Ends_At IS NULL OR Ends_At >= Starts_At)", "BR-09"),
    C("Description_Text", "NVARCHAR(300)", "Ghi chú hiển thị cho mốc.", True, "None", "BR-09"),
], audit="CU",
      uniques=[("UQ_TermMilestone_Type", "Ojt_Term_ID, Milestone_Type", "Mỗi kỳ một mốc cho mỗi loại.")],
      checks=[("CK_TermMilestone_Type", "Milestone_Type IN (" + MILESTONE_LIST + ")", "Tập loại mốc."),
              ("CK_TermMilestone_Period", "Ends_At IS NULL OR Ends_At >= Starts_At", "Mốc kết thúc không trước khi bắt đầu.")])

table("TermSetting", D_TERM, "Tham số theo kỳ lưu dạng dòng (mã, giá trị): đổi quyết định không phải đổi schema. Tham số toàn cục nằm ở SystemConfig.",
      ["BR-02", "BR-04", "BR-09", "SYS-01", "SYS-02"], [
    PK("Term_Setting_ID", "INT", "Mã định danh tham số."),
    FK("Ojt_Term_ID", "OjtTerm", "INT", "Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ áp dụng tham số."),
    C("Setting_Code", "VARCHAR(50)", "Mã tham số, ví dụ MAX_CONCURRENT_APPLICATIONS (BR-02), OFFER_TTL_HOURS (BR-04), REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS (SYS-01, SYS-02).", False, "None", "BR-02, BR-04, SYS-01, SYS-02"),
    C("Setting_Value", "NVARCHAR(200)", "Giá trị tham số dạng văn bản, ép kiểu theo Value_Type.", False, "None", "BR-02, BR-09"),
    C("Value_Type", "VARCHAR(10)", "Kiểu của giá trị: INT, DECIMAL, TEXT, BOOL.", False, "DEFAULT 'INT'; CHECK IN ('INT','DECIMAL','TEXT','BOOL')", "BR-09"),
    C("Description_Text", "NVARCHAR(300)", "Giải thích ý nghĩa tham số.", True, "None", "BR-09"),
], audit="CU",
      uniques=[("UQ_TermSetting_Code", "Ojt_Term_ID, Setting_Code", "Mỗi kỳ một giá trị cho mỗi mã tham số.")],
      checks=[("CK_TermSetting_ValueType", "Value_Type IN ('INT','DECIMAL','TEXT','BOOL')", "Tập kiểu giá trị.")])

table("SystemConfig", D_CFG, "Tham số vận hành toàn cục lưu dạng dòng (mã, giá trị), không phụ thuộc kỳ OJT. Admin chỉnh trực tiếp, không đặt cố định trong mã nguồn.",
      ["BR-09", "AD-03", "AD-02"], [
    PK("System_Config_ID", "INT", "Mã định danh tham số toàn cục."),
    FK("Updated_By_Account_ID", "Account", "INT", "Khóa ngoại tới Account(Account_ID): Admin chỉnh giá trị gần nhất; NULL với giá trị seed ban đầu.", null=True, parent_col="Account_ID"),
    C("Config_Code", "VARCHAR(60)", "Mã tham số, ví dụ POSTING_REQUIRES_ADMIN_APPROVAL, MAX_CV_FILE_SIZE_MB, RAG_MIN_SIMILARITY_SCORE.", False, "None", "BR-09"),
    C("Config_Value", "NVARCHAR(200)", "Giá trị tham số dạng văn bản, ép kiểu theo Value_Type.", False, "None", "BR-09"),
    C("Value_Type", "VARCHAR(10)", "Kiểu của giá trị: INT, DECIMAL, TEXT, BOOL.", False, "DEFAULT 'INT'; CHECK IN ('INT','DECIMAL','TEXT','BOOL')", "BR-09"),
    C("Description_Text", "NVARCHAR(300)", "Giải thích ý nghĩa tham số.", True, "None", "BR-09"),
], audit="CU",
      uniques=[("UQ_SystemConfig_Code", "Config_Code", "Mỗi mã tham số toàn cục chỉ một dòng.")],
      checks=[("CK_SystemConfig_ValueType", "Value_Type IN ('INT','DECIMAL','TEXT','BOOL')", "Tập kiểu giá trị.")])

table("TermEnrollment", D_TERM,
      "Sinh viên x Kỳ. Giữ điều kiện tham gia theo kỳ và con trỏ tới đơn đã chốt (nơi thể hiện BR-01).",
      ["BR-01", "BR-10", "SV-02"], [
    PK("Term_Enrollment_ID", "INT", "Mã định danh lượt tham gia kỳ."),
    FK("Student_Profile_ID", "StudentProfile", "INT", "Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên tham gia."),
    FK("Ojt_Term_ID", "OjtTerm", "INT", "Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ tham gia."),
    FK("Placed_Application_ID", "Application", "INT", "Khóa ngoại tới Application(Application_ID): đơn đã chốt (đã Accept). NULL khi chưa chốt. Là nơi giữ BR-01.", null=True,
       dflt="FK -> Application(Application_ID); UNIQUE CONSTRAINT (lọc NOT NULL)", parent_col="Application_ID"),
    C("Enrollment_Status", "VARCHAR(25)", "Trạng thái trong kỳ: ELIGIBLE, ACTIVE, PLACED, AWAITING_ASSIGNMENT, INELIGIBLE. ACTIVE khi SV có ít nhất một đơn đang hoạt động, về ELIGIBLE khi không còn đơn nào. AWAITING_ASSIGNMENT chỉ đặt ở cấp này.", False,
      "DEFAULT 'ELIGIBLE'; CHECK IN ('ELIGIBLE','ACTIVE','PLACED','AWAITING_ASSIGNMENT','INELIGIBLE')", "BR-01, BR-10, SV-02"),
    C("Has_Attended_Orientation", "BIT", "Cờ đã dự Orientation, điều kiện ứng tuyển hiển thị cho sinh viên.", False, "DEFAULT 0", "SV-02"),
    C("Eligibility_Note", "NVARCHAR(300)", "Lý do chưa đủ điều kiện (tín chỉ, học phí) nhận từ hệ thống đào tạo.", True, "None", "BR-10, SV-02"),
    C("Eligibility_Synced_At", "DATETIME2(7)", "Thời điểm đồng bộ điều kiện gần nhất từ hệ thống đào tạo giả lập.", True, "None", "SV-02, BR-10"),
    C("Placed_At", "DATETIME2(7)", "Thời điểm chốt vị trí.", True, "None", "BR-01"),
], audit="CU",
      uniques=[("UQ_TermEnrollment_Student_Term", "Student_Profile_ID, Ojt_Term_ID", "Mỗi sinh viên một dòng mỗi kỳ."),
               ("UQ_TermEnrollment_Placed", "Placed_Application_ID", "BR-01: một đơn chỉ chốt cho một lượt tham gia kỳ (unique có lọc WHERE Placed_Application_ID IS NOT NULL). Cùng UQ_TermEnrollment_Student_Term bảo đảm mỗi sinh viên chỉ một vị trí mỗi kỳ.")],
      checks=[("CK_TermEnrollment_Status", "Enrollment_Status IN ('ELIGIBLE','ACTIVE','PLACED','AWAITING_ASSIGNMENT','INELIGIBLE')", "Tập trạng thái theo kỳ."),
              ("CK_TermEnrollment_Placed", "(Enrollment_Status = 'PLACED' AND Placed_Application_ID IS NOT NULL) OR (Enrollment_Status <> 'PLACED' AND Placed_Application_ID IS NULL)", "BR-01: PLACED khi và chỉ khi có đơn đã chốt.")])

# ============================================================================= TUYỂN DỤNG VÀ ỨNG TUYỂN
table("JobPosting", D_REC,
      "Vị trí tuyển của đơn vị trong một kỳ. Thuộc tính lấy từ 50 file PDF doanh nghiệp. Chỉ tiêu còn lại KHÔNG lưu, tính bằng query từ Offer.",
      ["DN-02", "DN-03", "SV-03", "SV-04", "BR-03"], [
    PK("Job_Posting_ID", "INT", "Mã định danh vị trí tuyển."),
    FK("Organization_ID", "Organization", "INT", "Khóa ngoại tới Organization(Organization_ID): đơn vị đăng tin."),
    FK("Ojt_Term_ID", "OjtTerm", "INT", "Khóa ngoại tới OjtTerm(Ojt_Term_ID): kỳ mà vị trí mở."),
    C("Posting_Title", "NVARCHAR(200)", "Tên vị trí.", False, "None", "DN-02, SV-03"),
    C("Job_Description_Text", "NVARCHAR(MAX)", "Mô tả công việc.", False, "None", "DN-02, SV-04"),
    C("Requirement_Text", "NVARCHAR(MAX)", "Yêu cầu đối với ứng viên.", False, "None", "DN-02, SV-04"),
    C("Benefit_Text", "NVARCHAR(MAX)", "Quyền lợi của thực tập sinh.", True, "None", "DN-02, SV-04"),
    C("Quota_Count", "INT", "Chỉ tiêu tuyển. Chỉ tiêu còn lại = Quota_Count trừ số Offer ở trạng thái OFFERED hoặc ACCEPTED (tính bằng query, quyết định D1).", False, "CHECK (Quota_Count > 0)", "DN-02, DN-09, SV-04"),
    C("Deadline_At", "DATETIME2(7)", "Hạn nộp đơn. Quá hạn thì tin tự đóng và ngừng nhận đơn mới.", False, "None", "DN-02, DN-03, BR-03, SYS-04"),
    C("Work_Mode", "VARCHAR(10)", "Hình thức làm việc: ONSITE, HYBRID, ONLINE.", False, "CHECK IN ('ONSITE','HYBRID','ONLINE')", "SV-03"),
    C("Work_Location_Text", "NVARCHAR(300)", "Địa điểm làm việc.", True, "None", "SV-04"),
    C("Has_Allowance", "BIT", "Cờ có trợ cấp (bộ lọc của sinh viên).", False, "DEFAULT 0", "SV-03"),
    C("Allowance_Amount", "DECIMAL(12,2)", "Mức trợ cấp mỗi tháng (VND). NULL khi không có trợ cấp hoặc chưa công bố.", True, "CHECK (Has_Allowance = 1 OR Allowance_Amount IS NULL)", "SV-03, SV-04"),
    C("English_Requirement_Text", "NVARCHAR(100)", "Yêu cầu tiếng Anh dạng văn bản ngắn.", True, "None", "SV-04, DN-AI2"),
    C("Minimum_Gpa", "DECIMAL(3,2)", "Ngưỡng GPA tối thiểu.", True, "CHECK (Minimum_Gpa BETWEEN 0 AND 4)", "SV-04, DN-AI2"),
    C("Weekly_Hour_Count", "INT", "Số giờ làm việc mỗi tuần.", True, "CHECK (Weekly_Hour_Count > 0)", "SV-04"),
    C("Contact_Name", "NVARCHAR(150)", "Người liên hệ của vị trí.", True, "None", "SV-04"),
    C("Contact_Email", "VARCHAR(254)", "Email người liên hệ.", True, "None", "SV-04"),
    C("Contact_Phone", "VARCHAR(20)", "Số điện thoại người liên hệ.", True, "None", "SV-04"),
    C("Posting_Status", "VARCHAR(20)", "Trạng thái tin: DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED. Mặc định có duyệt tin: DRAFT sang PENDING_APPROVAL rồi PUBLISHED khi cờ POSTING_REQUIRES_ADMIN_APPROVAL (SystemConfig) bật (D10).", False,
      "DEFAULT 'DRAFT'; CHECK IN ('DRAFT','PENDING_APPROVAL','PUBLISHED','CLOSED')", "DN-02, DN-03, BR-03, BR-07"),
    C("Published_At", "DATETIME2(7)", "Thời điểm công bố tin.", True, "None", "DN-02"),
    C("Closed_At", "DATETIME2(7)", "Thời điểm tin đóng (thủ công hoặc tự động khi hết hạn).", True, "None", "DN-03, SYS-04"),
], audit="CUD",
      checks=[("CK_JobPosting_Status", "Posting_Status IN ('DRAFT','PENDING_APPROVAL','PUBLISHED','CLOSED')", "Tập trạng thái tin."),
              ("CK_JobPosting_WorkMode", "Work_Mode IN ('ONSITE','HYBRID','ONLINE')", "Tập hình thức làm việc."),
              ("CK_JobPosting_Quota", "Quota_Count > 0", "Chỉ tiêu dương."),
              ("CK_JobPosting_Allowance", "Has_Allowance = 1 OR Allowance_Amount IS NULL", "Không có trợ cấp thì không có mức trợ cấp.")])

table("CV", D_REC,
      "File CV của sinh viên. Xóa mềm vì Application phải giữ đúng bản CV đã nộp (BR-08). Sửa CV nghĩa là tạo bản mới. Không lưu nội dung đã che PII (D12).",
      ["SV-01", "BR-08"], [
    PK("CV_ID", "INT", "Mã định danh bản CV."),
    FK("Student_Profile_ID", "StudentProfile", "INT", "Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên sở hữu CV."),
    C("Original_File_Name", "NVARCHAR(255)", "Tên file gốc, theo quy ước MSSV_HỌ TÊN.", False, "None", "SV-01"),
    C("Storage_Path", "VARCHAR(500)", "Đường dẫn file trong kho lưu trữ đối tượng.", False, "None", "SV-01, BR-08"),
    C("File_Size_Byte", "INT", "Kích thước file tính bằng byte, tối đa 10 MB.", False, "CHECK (File_Size_Byte BETWEEN 1 AND 10485760)", "SV-01"),
    C("Content_Type", "VARCHAR(50)", "Định dạng file, chỉ chấp nhận application/pdf.", False, "DEFAULT 'application/pdf'; CHECK = 'application/pdf'", "SV-01"),
    C("Vector_Point_ID", "VARCHAR(64)", "Mã điểm vector trong kho vector của CV đã che PII; NULL khi chưa lập chỉ mục.", True, "None", "SV-AI1, DN-AI1"),
], audit="CUD",
      checks=[("CK_CV_Size", "File_Size_Byte BETWEEN 1 AND 10485760", "PDF tối đa 10 MB."),
              ("CK_CV_ContentType", "Content_Type = 'application/pdf'", "Chỉ nhận PDF.")])

table("Application", D_REC,
      "Đơn ứng tuyển = TermEnrollment x JobPosting x CV. Application_Status là chủ sở hữu duy nhất của giai đoạn hiện tại của đơn.",
      ["SV-05", "SV-06", "DN-04", "DN-05", "BR-01", "BR-02", "BR-06", "BR-10"], [
    PK("Application_ID", "INT", "Mã định danh đơn ứng tuyển."),
    FK("Term_Enrollment_ID", "TermEnrollment", "INT", "Khóa ngoại tới TermEnrollment(Term_Enrollment_ID): lượt tham gia kỳ của sinh viên nộp đơn."),
    FK("Job_Posting_ID", "JobPosting", "INT", "Khóa ngoại tới JobPosting(Job_Posting_ID): vị trí được ứng tuyển; đơn vị chỉ xem đơn thuộc tin của mình (BR-06)."),
    FK("CV_ID", "CV", "INT", "Khóa ngoại tới CV(CV_ID): đúng bản CV đã nộp."),
    C("Application_Status", "VARCHAR(25)", "Giai đoạn hiện tại của đơn (tập đầy đủ ở CHECK). AWAITING_ASSIGNMENT không đặt ở đây mà ở TermEnrollment.", False,
      "DEFAULT 'SUBMITTED'; CHECK IN (" + APP_STATUS_LIST + ")", "SV-06, DN-05, BR-01, BR-10"),
    C("Submitted_At", "DATETIME2(7)", "Thời điểm nộp đơn.", False, "SYSDATETIME()", "SV-05, SV-06"),
], audit="CU",
      uniques=[("UQ_Application_Enrollment_Posting", "Term_Enrollment_ID, Job_Posting_ID", "Một sinh viên chỉ nộp một đơn cho mỗi vị trí. Số đơn tối đa cùng lúc do TermSetting quyết định (BR-02), kiểm tra ở tầng nghiệp vụ.")],
      checks=[("CK_Application_Status", "Application_Status IN (" + APP_STATUS_LIST + ")",
               "Tập trạng thái đơn (14 giá trị): CANCELLED theo BR-10, VOIDED theo BR-01, WITHDRAWN khi sinh viên rút đơn.")])

table("ApplicationStatusHistory", D_REC,
      "Mỗi lần đổi giai đoạn của đơn: từ, sang, ai đổi, lúc nào, lý do. Bảng bất biến, chỉ thêm dòng.",
      ["SV-06", "BR-01", "BR-10"], [
    PK("Application_Status_History_ID", "BIGINT", "Mã định danh dòng lịch sử."),
    FK("Application_ID", "Application", "INT", "Khóa ngoại tới Application(Application_ID): đơn có thay đổi trạng thái."),
    C("From_Status", "VARCHAR(25)", "Trạng thái trước, cùng tập giá trị với Application_Status; NULL ở dòng khởi tạo đơn.", True, "CHECK IN (cùng danh sách với To_Status) hoặc NULL", "SV-06"),
    C("To_Status", "VARCHAR(25)", "Trạng thái sau, cùng tập giá trị với Application_Status.", False, "CHECK IN (" + APP_STATUS_LIST + ")", "SV-06"),
    C("Changed_By_Account_ID", "INT", "Mã tài khoản thực hiện đổi; NULL nghĩa là hệ thống tự đổi (D11). Tham chiếu logic tới Account, không vẽ quan hệ.", True, "None", "SV-06, BR-10"),
    C("Change_Reason", "NVARCHAR(500)", "Lý do đổi trạng thái (ví dụ đơn bị vô hiệu do sinh viên đã chốt vị trí khác).", True, "None", "BR-01, BR-10"),
    C("Changed_At", "DATETIME2(7)", "Thời điểm đổi trạng thái, dùng dựng dòng thời gian của đơn.", False, "SYSDATETIME()", "SV-06"),
], audit="",
      checks=[("CK_ApplicationStatusHistory_To", "To_Status IN (" + APP_STATUS_LIST + ")", "Giá trị đích hợp lệ.")])

# ============================================================================= PHỎNG VẤN VÀ OFFER
table("Interview", D_INT,
      "Một vòng/ca phỏng vấn của đơn (0..N mỗi đơn). Đổi ca tạo dòng mới, dòng cũ chuyển CANCELLED. Người phỏng vấn nối qua Interview_OrganizationMember.",
      ["DN-06", "DN-07", "SV-07", "SV-08", "BR-05"], [
    PK("Interview_ID", "INT", "Mã định danh ca phỏng vấn."),
    FK("Application_ID", "Application", "INT", "Khóa ngoại tới Application(Application_ID): đơn được phỏng vấn."),
    C("Round_Number", "INT", "Số thứ tự vòng phỏng vấn của đơn, bắt đầu từ 1.", False, "DEFAULT 1; CHECK (Round_Number >= 1)", "DN-06"),
    C("Starts_At", "DATETIME2(7)", "Thời điểm bắt đầu ca. Dùng kiểm tra trùng lịch hai chiều (BR-05).", False, "None", "DN-06, SV-07, BR-05"),
    C("Ends_At", "DATETIME2(7)", "Thời điểm kết thúc ca.", False, "CHECK (Ends_At > Starts_At)", "DN-06, BR-05"),
    C("Interview_Format", "VARCHAR(10)", "Hình thức: ONSITE hoặc ONLINE.", False, "CHECK IN ('ONSITE','ONLINE')", "DN-06, SV-07"),
    C("Location_Text", "NVARCHAR(300)", "Địa điểm khi phỏng vấn trực tiếp.", True, "None", "SV-07"),
    C("Meeting_Url", "VARCHAR(500)", "Đường dẫn họp khi phỏng vấn trực tuyến.", True, "None", "SV-07"),
    C("Interview_Status", "VARCHAR(25)", "Trạng thái ca: PROPOSED, CONFIRMED, RESCHEDULE_REQUESTED, CANCELLED, COMPLETED.", False,
      "DEFAULT 'PROPOSED'; CHECK IN ('PROPOSED','CONFIRMED','RESCHEDULE_REQUESTED','CANCELLED','COMPLETED')", "DN-06, SV-08"),
    C("Interview_Result", "VARCHAR(10)", "Kết quả của vòng: PASSED hoặc FAILED. Chủ sở hữu duy nhất của kết quả vòng.", True, "CHECK IN ('PASSED','FAILED')", "DN-07"),
    C("Score_Value", "DECIMAL(5,2)", "Điểm tổng của vòng phỏng vấn.", True, "None", "DN-07"),
    C("Result_Note", "NVARCHAR(1000)", "Nhận xét của người phỏng vấn.", True, "None", "DN-07"),
    C("Reschedule_Reason", "NVARCHAR(500)", "Lý do sinh viên đề nghị đổi ca.", True, "None", "SV-08"),
], audit="CU",
      uniques=[("UQ_Interview_Round_Slot", "Application_ID, Round_Number, Starts_At", "Không tạo hai ca trùng vòng và giờ cho cùng một đơn.")],
      checks=[("CK_Interview_Period", "Ends_At > Starts_At", "Giờ kết thúc sau giờ bắt đầu."),
              ("CK_Interview_Status", "Interview_Status IN ('PROPOSED','CONFIRMED','RESCHEDULE_REQUESTED','CANCELLED','COMPLETED')", "Tập trạng thái ca."),
              ("CK_Interview_Result", "Interview_Result IS NULL OR Interview_Status = 'COMPLETED'", "Chỉ ca đã hoàn thành mới có kết quả.")])

table("Offer", D_INT,
      "Lời mời cho một đơn (0..N, gửi lại được sau khi hết hạn). Offer ở trạng thái OFFERED hoặc ACCEPTED đang giữ chỗ (D1).",
      ["DN-08", "DN-09", "DN-10", "SV-09", "SV-10", "BR-04", "SYS-02", "SYS-05"], [
    PK("Offer_ID", "INT", "Mã định danh lời mời."),
    FK("Application_ID", "Application", "INT", "Khóa ngoại tới Application(Application_ID): đơn nhận lời mời."),
    C("Offer_Condition_Text", "NVARCHAR(1000)", "Điều kiện của lời mời hiển thị cho sinh viên.", False, "None", "DN-08, SV-09"),
    C("Sent_At", "DATETIME2(7)", "Thời điểm gửi lời mời.", False, "SYSDATETIME()", "DN-08"),
    C("Expires_At", "DATETIME2(7)", "Hạn phản hồi (TTL). Quá hạn thì chuyển EXPIRED, tự trả chỉ tiêu.", False, "CHECK (Expires_At > Sent_At)", "DN-08, SV-09, DN-10, BR-04, SYS-02, SYS-05"),
    C("Responded_At", "DATETIME2(7)", "Thời điểm sinh viên Accept hoặc Decline.", True, "None", "SV-10"),
    C("Offer_Status", "VARCHAR(15)", "Trạng thái lời mời: OFFERED, ACCEPTED, DECLINED, EXPIRED, WITHDRAWN. Chủ sở hữu duy nhất của kết quả lời mời.", False,
      "DEFAULT 'OFFERED'; CHECK IN ('OFFERED','ACCEPTED','DECLINED','EXPIRED','WITHDRAWN')", "DN-08, DN-09, SV-10, BR-01, BR-04"),
], audit="CU",
      uniques=[("UQ_Offer_Active", "Application_ID", "Unique có lọc WHERE Offer_Status IN ('OFFERED','ACCEPTED'): mỗi đơn chỉ một lời mời đang hiệu lực.")],
      checks=[("CK_Offer_Status", "Offer_Status IN ('OFFERED','ACCEPTED','DECLINED','EXPIRED','WITHDRAWN')", "Tập trạng thái lời mời."),
              ("CK_Offer_Ttl", "Expires_At > Sent_At", "Hạn phản hồi sau thời điểm gửi.")])

# ============================================================================= AI VÀ HỘI THOẠI
table("AiAnalysis", D_AI,
      "Mọi kết quả AI trong một bảng, phân biệt bằng Analysis_Type. Đúng một đích (đơn, vị trí hoặc CV). AI chỉ gợi ý, không chứa quyết định (BR-08).",
      ["SV-AI1", "SV-AI2", "DN-AI1", "DN-AI2", "DN-AI3", "DN-AI4", "DN-AI5", "BR-08"], [
    PK("Ai_Analysis_ID", "BIGINT", "Mã định danh kết quả phân tích AI."),
    FK("Application_ID", "Application", "INT", "Khóa ngoại tới Application(Application_ID): đích là đơn. NULL nếu đích khác.", null=True, dflt="FK -> Application(Application_ID); NULL"),
    FK("Job_Posting_ID", "JobPosting", "INT", "Khóa ngoại tới JobPosting(Job_Posting_ID): đích là vị trí. NULL nếu đích khác.", null=True, dflt="FK -> JobPosting(Job_Posting_ID); NULL"),
    FK("CV_ID", "CV", "INT", "Khóa ngoại tới CV(CV_ID): đích là CV. NULL nếu đích khác.", null=True, dflt="FK -> CV(CV_ID); NULL"),
    C("Analysis_Type", "VARCHAR(30)", "Loại phân tích. Thêm tính năng AI là thêm giá trị, không thêm bảng.", False,
      "CHECK IN ('CV_COACH','EVIDENCE_MATCH','JD_REVIEW','GITHUB_VERIFY','INTERVIEW_GUIDE','RESCHEDULE_SUGGEST','FEEDBACK_EMAIL')", "SV-AI1, SV-AI2, DN-AI1, DN-AI2, DN-AI3, DN-AI4, DN-AI5"),
    C("Score_Value", "DECIMAL(5,2)", "Điểm khớp hoặc điểm đánh giá, thang 0 đến 100.", True, "CHECK (Score_Value BETWEEN 0 AND 100)", "SV-AI1, DN-AI1"),
    C("Summary_Text", "NVARCHAR(MAX)", "Tóm tắt kết quả phân tích để người dùng đọc.", False, "None", "SV-AI1, DN-AI1, DN-AI5"),
    C("Model_Version", "VARCHAR(50)", "Phiên bản mô hình đã sinh kết quả, phục vụ truy vết.", False, "None", "BR-08, BR-09"),
    C("Prompt_Version", "VARCHAR(50)", "Phiên bản prompt đã dùng.", True, "None", "BR-08"),
    C("Requested_By_Account_ID", "INT", "Mã tài khoản yêu cầu phân tích. Tham chiếu logic tới Account, không vẽ quan hệ.", True, "None", "BR-08"),
    C("Review_Status", "VARCHAR(10)", "Trạng thái duyệt của người: DRAFT, APPROVED, REJECTED. Chỉ APPROVED mới được gửi đi (DN-AI5).", False,
      "DEFAULT 'DRAFT'; CHECK IN ('DRAFT','APPROVED','REJECTED')", "DN-AI5, BR-08"),
    C("Reviewed_At", "DATETIME2(7)", "Thời điểm người duyệt hoặc từ chối kết quả.", True, "None", "DN-AI5, BR-08"),
], audit="CU",
      checks=[("CK_AiAnalysis_OneTarget", "(CASE WHEN Application_ID IS NULL THEN 0 ELSE 1 END + CASE WHEN Job_Posting_ID IS NULL THEN 0 ELSE 1 END + CASE WHEN CV_ID IS NULL THEN 0 ELSE 1 END) = 1", "Đúng một trong ba khóa ngoại đích khác NULL."),
              ("CK_AiAnalysis_Type", "Analysis_Type IN ('CV_COACH','EVIDENCE_MATCH','JD_REVIEW','GITHUB_VERIFY','INTERVIEW_GUIDE','RESCHEDULE_SUGGEST','FEEDBACK_EMAIL')", "Tập loại phân tích."),
              ("CK_AiAnalysis_Review", "Review_Status IN ('DRAFT','APPROVED','REJECTED')", "Tập trạng thái duyệt.")])

table("AiAnalysisItem", D_AI,
      "Dòng con của AiAnalysis, lưu thành dòng (đạt 1NF), không lưu JSON.",
      ["DN-AI1", "DN-AI4", "DN-AI5", "SV-AI1", "SV-AI2"], [
    PK("Ai_Analysis_Item_ID", "BIGINT", "Mã định danh dòng kết quả."),
    FK("Ai_Analysis_ID", "AiAnalysis", "BIGINT", "Khóa ngoại tới AiAnalysis(Ai_Analysis_ID): kết quả phân tích sở hữu dòng."),
    C("Item_Type", "VARCHAR(30)", "Loại dòng: EVIDENCE_HIGHLIGHT, MISSING_SKILL, QUESTION, RUBRIC_CRITERION, SUGGESTED_SLOT, REWRITE_TIP.", False,
      "CHECK IN ('EVIDENCE_HIGHLIGHT','MISSING_SKILL','QUESTION','RUBRIC_CRITERION','SUGGESTED_SLOT','REWRITE_TIP')", "DN-AI1, DN-AI4, DN-AI5, SV-AI1, SV-AI2"),
    C("Item_Order", "INT", "Thứ tự hiển thị trong cùng kết quả.", False, "CHECK (Item_Order >= 1)", "DN-AI1"),
    C("Content_Text", "NVARCHAR(MAX)", "Nội dung của dòng (đoạn trích, câu hỏi, tiêu chí rubric, khung giờ gợi ý, mẹo viết lại).", False, "None", "DN-AI1, DN-AI4, DN-AI5"),
    C("Source_Page_Number", "INT", "Số trang PDF của đoạn trích dẫn; NULL nếu không áp dụng.", True, "CHECK (Source_Page_Number >= 1)", "DN-AI1"),
    C("Source_Start_Offset", "INT", "Vị trí ký tự bắt đầu của đoạn trích trong trang, dùng highlight trên PDF.", True, "None", "DN-AI1"),
    C("Source_End_Offset", "INT", "Vị trí ký tự kết thúc của đoạn trích trong trang.", True, "None", "DN-AI1"),
], audit="C",
      uniques=[("UQ_AiAnalysisItem_Order", "Ai_Analysis_ID, Item_Order", "Thứ tự duy nhất trong một kết quả.")],
      checks=[("CK_AiAnalysisItem_Type", "Item_Type IN ('EVIDENCE_HIGHLIGHT','MISSING_SKILL','QUESTION','RUBRIC_CRITERION','SUGGESTED_SLOT','REWRITE_TIP')", "Tập loại dòng.")])

table("KnowledgeDocument", D_AI,
      "Tài liệu nguồn của chatbot RAG (quy định, FAQ, thông báo). Ngày hiệu lực và mức tin cậy giải quyết xung đột ngày giữa các nguồn (P5).",
      ["SV-AI3", "BR-09"], [
    PK("Knowledge_Document_ID", "INT", "Mã định danh tài liệu nguồn."),
    C("Document_Title", "NVARCHAR(300)", "Tiêu đề tài liệu dùng khi trích nguồn.", False, "None", "SV-AI3"),
    C("Source_Name", "NVARCHAR(200)", "Nơi ban hành hoặc nguồn gốc tài liệu.", False, "None", "SV-AI3"),
    C("Document_Type", "VARCHAR(20)", "Loại tài liệu: REGULATION, FAQ, ANNOUNCEMENT, ORGANIZATION.", False,
      "CHECK IN ('REGULATION','FAQ','ANNOUNCEMENT','ORGANIZATION')", "SV-AI3"),
    C("Applicable_Term_Code", "VARCHAR(20)", "Mã kỳ tài liệu áp dụng (khớp OjtTerm.Term_Code); NULL nếu dùng chung nhiều kỳ. Không vẽ quan hệ vì Conceptual không có.", True, "None", "SV-AI3, BR-09"),
    C("Effective_From_At", "DATETIME2(7)", "Thời điểm bắt đầu hiệu lực.", False, "None", "BR-09"),
    C("Effective_To_At", "DATETIME2(7)", "Thời điểm hết hiệu lực; NULL nếu chưa có.", True, "CHECK (Effective_To_At IS NULL OR Effective_To_At > Effective_From_At)", "BR-09"),
    C("Confidence_Level", "VARCHAR(10)", "Mức tin cậy của nguồn: HIGH, MEDIUM, LOW.", False, "DEFAULT 'MEDIUM'; CHECK IN ('HIGH','MEDIUM','LOW')", "SV-AI3, BR-09"),
    C("Storage_Path", "VARCHAR(500)", "Đường dẫn tệp gốc trong kho lưu trữ đối tượng.", True, "None", "SV-AI3"),
    C("Vector_Point_ID", "VARCHAR(64)", "Mã điểm vector của tài liệu trong kho vector.", True, "None", "SV-AI3"),
    C("Is_Active", "BIT", "Cờ tài liệu còn được chatbot sử dụng.", False, "DEFAULT 1", "SV-AI3, BR-09"),
], audit="CUD",
      checks=[("CK_KnowledgeDocument_Type", "Document_Type IN ('REGULATION','FAQ','ANNOUNCEMENT','ORGANIZATION')", "Tập loại tài liệu."),
              ("CK_KnowledgeDocument_Confidence", "Confidence_Level IN ('HIGH','MEDIUM','LOW')", "Tập mức tin cậy.")])

table("ChatSession", D_AI, "Phiên hội thoại của một sinh viên với chatbot.",
      ["SV-AI3"], [
    PK("Chat_Session_ID", "BIGINT", "Mã định danh phiên hội thoại."),
    FK("Student_Profile_ID", "StudentProfile", "INT", "Khóa ngoại tới StudentProfile(Student_Profile_ID): sinh viên mở phiên."),
    C("Context_Term_Code", "VARCHAR(20)", "Mã kỳ làm ngữ cảnh trả lời tại thời điểm mở phiên (ảnh chụp, khớp OjtTerm.Term_Code).", True, "None", "SV-AI3"),
    C("Is_Closed", "BIT", "Cờ phiên đã đóng.", False, "DEFAULT 0", "SV-AI3"),
    C("Closed_At", "DATETIME2(7)", "Thời điểm đóng phiên.", True, "None", "SV-AI3"),
], audit="CU")

table("ChatMessage", D_AI,
      "Mỗi câu hỏi hoặc trả lời là một dòng. Câu trả lời của Admin cho câu hỏi rủi ro cũng là một dòng ở đây, không cần bảng ticket. Trích nguồn qua ChatMessage_KnowledgeDocument.",
      ["SV-AI3"], [
    PK("Chat_Message_ID", "BIGINT", "Mã định danh tin nhắn."),
    FK("Chat_Session_ID", "ChatSession", "BIGINT", "Khóa ngoại tới ChatSession(Chat_Session_ID): phiên chứa tin nhắn."),
    C("Sender_Role", "VARCHAR(10)", "Người gửi: STUDENT, BOT, ADMIN.", False, "CHECK IN ('STUDENT','BOT','ADMIN')", "SV-AI3"),
    C("Message_Text", "NVARCHAR(MAX)", "Nội dung tin nhắn.", False, "None", "SV-AI3"),
    C("Feedback_Rating", "VARCHAR(15)", "Đánh giá của sinh viên cho câu trả lời: HELPFUL hoặc NOT_CORRECT; NULL nếu chưa đánh giá.", True, "CHECK IN ('HELPFUL','NOT_CORRECT')", "SV-AI3"),
    C("Is_Escalated", "BIT", "Cờ chuyển câu hỏi rủi ro cho phòng Quan hệ doanh nghiệp.", False, "DEFAULT 0", "SV-AI3"),
    C("Handling_Status", "VARCHAR(10)", "Trạng thái xử lý khi đã chuyển: PENDING, ANSWERED, CLOSED. NULL khi không chuyển.", True,
      "CHECK IN ('PENDING','ANSWERED','CLOSED')", "SV-AI3"),
    C("Escalated_At", "DATETIME2(7)", "Thời điểm chuyển cho phòng Quan hệ doanh nghiệp.", True, "None", "SV-AI3"),
    C("Sent_At", "DATETIME2(7)", "Thời điểm gửi tin nhắn.", False, "SYSDATETIME()", "SV-AI3"),
], audit="C",
      checks=[("CK_ChatMessage_Sender", "Sender_Role IN ('STUDENT','BOT','ADMIN')", "Tập người gửi."),
              ("CK_ChatMessage_Escalation", "(Is_Escalated = 1 AND Handling_Status IS NOT NULL) OR (Is_Escalated = 0 AND Handling_Status IS NULL)", "Trạng thái xử lý chỉ có khi đã chuyển.")])

# ============================================================================= THÔNG BÁO
table("Notification", D_NOT,
      "Một thực thể cho mọi kênh (in-app, email, push). Deduplication_Key chống gửi trùng; không cần bảng outbox riêng.",
      ["SV-11", "SYS-01", "SYS-02", "SYS-03"], [
    PK("Notification_ID", "BIGINT", "Mã định danh thông báo."),
    FK("Account_ID", "Account", "INT", "Khóa ngoại tới Account(Account_ID): người nhận thông báo."),
    C("Notification_Channel", "VARCHAR(10)", "Kênh gửi: IN_APP, EMAIL, PUSH.", False, "CHECK IN ('IN_APP','EMAIL','PUSH')", "SV-11, SYS-03"),
    C("Notification_Type", "VARCHAR(40)", "Loại thông báo: INTERVIEW_REMINDER, OFFER_REMINDER, STATUS_CHANGED, OFFER_RECEIVED, OFFER_EXPIRED...", False, "None", "SV-11, SYS-01, SYS-02"),
    C("Related_Entity_Type", "VARCHAR(30)", "Loại đối tượng liên quan: APPLICATION, INTERVIEW, OFFER, JOB_POSTING (tham chiếu đa hình, không có khóa ngoại).", True, "None", "SV-11"),
    C("Related_Entity_ID", "BIGINT", "Mã đối tượng liên quan, đi cùng Related_Entity_Type.", True, "None", "SV-11"),
    C("Title_Text", "NVARCHAR(200)", "Tiêu đề thông báo.", False, "None", "SV-11"),
    C("Body_Text", "NVARCHAR(1000)", "Nội dung thông báo.", False, "None", "SV-11"),
    C("Deduplication_Key", "VARCHAR(200)", "Khóa chống gửi trùng, ví dụ INTERVIEW_REMINDER:{Interview_ID}:24H.", False, "UNIQUE CONSTRAINT (với Account_ID, Notification_Channel)", "SYS-03"),
    C("Scheduled_At", "DATETIME2(7)", "Thời điểm dự kiến gửi (nhắc 24 giờ và 1 giờ trước sự kiện).", False, "None", "SYS-01, SYS-02"),
    C("Sent_At", "DATETIME2(7)", "Thời điểm gửi thực tế; NULL khi chưa gửi.", True, "None", "SV-11"),
    C("Read_At", "DATETIME2(7)", "Thời điểm người nhận đọc (kênh trong ứng dụng).", True, "None", "SV-11"),
    C("Delivery_Status", "VARCHAR(10)", "Trạng thái gửi: PENDING, SENT, FAILED.", False, "DEFAULT 'PENDING'; CHECK IN ('PENDING','SENT','FAILED')", "SV-11, SYS-03"),
    C("Retry_Count", "INT", "Số lần đã thử gửi lại.", False, "DEFAULT 0; CHECK (Retry_Count >= 0)", "SYS-03"),
], audit="CU",
      uniques=[("UQ_Notification_Dedup", "Account_ID, Notification_Channel, Deduplication_Key", "SYS-03: không gửi trùng cùng một sự kiện trên cùng một kênh cho cùng một người.")],
      checks=[("CK_Notification_Channel", "Notification_Channel IN ('IN_APP','EMAIL','PUSH')", "Tập kênh."),
              ("CK_Notification_Delivery", "Delivery_Status IN ('PENDING','SENT','FAILED')", "Tập trạng thái gửi.")])

# ============================================================================= BẢNG TRUNG GIAN (5)
table("JobPosting_Skill", D_JUN, "Tách M:N JobPosting - Skill: kỹ năng mà vị trí yêu cầu.",
      ["DN-02", "AD-05", "SV-AI1", "DN-AI1"], [
    FK("Job_Posting_ID", "JobPosting", "INT", "Khóa chính tổ hợp 1/2, khóa ngoại tới JobPosting(Job_Posting_ID).", pk=True),
    FK("Skill_ID", "Skill", "INT", "Khóa chính tổ hợp 2/2, khóa ngoại tới Skill(Skill_ID).", pk=True),
    C("Is_Required", "BIT", "Cờ kỹ năng bắt buộc (1) hay ưu tiên (0).", False, "DEFAULT 1", "DN-02, DN-AI1"),
], audit="C", junction=True)

table("JobPosting_Major", D_JUN, "Tách M:N JobPosting - Major: ngành phù hợp với vị trí.",
      ["DN-02", "SV-03"], [
    FK("Job_Posting_ID", "JobPosting", "INT", "Khóa chính tổ hợp 1/2, khóa ngoại tới JobPosting(Job_Posting_ID).", pk=True),
    FK("Major_ID", "Major", "INT", "Khóa chính tổ hợp 2/2, khóa ngoại tới Major(Major_ID).", pk=True),
], audit="C", junction=True)

table("CV_Skill", D_JUN, "Tách M:N CV - Skill: kỹ năng trích từ CV, nguồn dữ liệu cho thống kê thiếu hụt kỹ năng.",
      ["AD-05", "SV-AI1", "DN-AI1"], [
    FK("CV_ID", "CV", "INT", "Khóa chính tổ hợp 1/2, khóa ngoại tới CV(CV_ID).", pk=True),
    FK("Skill_ID", "Skill", "INT", "Khóa chính tổ hợp 2/2, khóa ngoại tới Skill(Skill_ID).", pk=True),
    C("Extraction_Method", "VARCHAR(15)", "Cách xác định kỹ năng: AI_EXTRACTED hoặc MANUAL.", False, "DEFAULT 'AI_EXTRACTED'; CHECK IN ('AI_EXTRACTED','MANUAL')", "AD-05, SV-AI1"),
], audit="C", junction=True,
      checks=[("CK_CVSkill_Method", "Extraction_Method IN ('AI_EXTRACTED','MANUAL')", "Tập cách xác định kỹ năng.")])

table("Interview_OrganizationMember", D_JUN, "Tách M:N Interview - OrganizationMember: hội đồng phỏng vấn. BR-05 kiểm tra trùng lịch người phỏng vấn trên bảng này.",
      ["DN-06", "BR-05"], [
    FK("Interview_ID", "Interview", "INT", "Khóa chính tổ hợp 1/2, khóa ngoại tới Interview(Interview_ID).", pk=True),
    FK("Organization_Member_ID", "OrganizationMember", "INT", "Khóa chính tổ hợp 2/2, khóa ngoại tới OrganizationMember(Organization_Member_ID).", pk=True),
    C("Panel_Role", "VARCHAR(10)", "Vai trò trong hội đồng: LEAD hoặc MEMBER.", False, "DEFAULT 'MEMBER'; CHECK IN ('LEAD','MEMBER')", "DN-06"),
], audit="C", junction=True,
      checks=[("CK_InterviewMember_Role", "Panel_Role IN ('LEAD','MEMBER')", "Tập vai trò hội đồng.")])

table("ChatMessage_KnowledgeDocument", D_JUN, "Tách M:N ChatMessage - KnowledgeDocument: nguồn được trích dẫn trong câu trả lời.",
      ["SV-AI3"], [
    FK("Chat_Message_ID", "ChatMessage", "BIGINT", "Khóa chính tổ hợp 1/2, khóa ngoại tới ChatMessage(Chat_Message_ID).", pk=True),
    FK("Knowledge_Document_ID", "KnowledgeDocument", "INT", "Khóa chính tổ hợp 2/2, khóa ngoại tới KnowledgeDocument(Knowledge_Document_ID).", pk=True),
    C("Citation_Order", "INT", "Thứ tự hiển thị nguồn trong câu trả lời.", False, "DEFAULT 1; CHECK (Citation_Order >= 1)", "SV-AI3"),
    C("Relevance_Score", "DECIMAL(5,4)", "Điểm liên quan của đoạn tài liệu với câu hỏi (0 đến 1).", True, "CHECK (Relevance_Score BETWEEN 0 AND 1)", "SV-AI3"),
], audit="C", junction=True)

# ----------------------------------------------------------------------------- tiện ích truy cập
BY_NAME = dict((t.name, t) for t in TABLES)
JUNCTION_NAMES = [v[0] for v in JUNCTIONS.values()]

# Ghi chú lý do mỗi bảng trung gian có cột liên kết cha (dùng cho README/docx)
PARENTS = {}
for _t in TABLES:
    for _c in _t.cols:
        if _c.ref:
            PARENTS.setdefault(_t.name, []).append((_c.name, _c.ref[0], _c.ref[1], _c))


def derive_logical_edges():
    """Quan hệ Logical: (cha, con, nhãn, bản số đầu cha, bản số đầu con).
    Bản số đầu X = số thể hiện của thực thể ở đầu X ứng với MỘT thể hiện của thực thể đầu kia.
    M:N được tách: cha -> bảng trung gian, cha còn lại -> bảng trung gian."""
    out = []
    for (a, b, lab, ca, cb) in CONCEPTUAL_EDGES:
        mn = ca in ("0..N", "1..N") and cb in ("0..N", "1..N")
        if mn:
            jn, lab2 = JUNCTIONS[(a, b)]
            out.append((a, jn, lab, "1", cb))      # một a có cb dòng trung gian
            out.append((b, jn, lab2, "1", ca))     # một b có ca dòng trung gian
        else:
            out.append((a, b, lab, ca, cb))
    out.extend(EXTRA_EDGES)
    return out


LOGICAL_EDGES = derive_logical_edges()
ARROW = {"1": "ERmandOne", "0..1": "ERzeroToOne", "0..N": "ERzeroToMany", "1..N": "ERoneToMany"}

# ON DELETE cho ma trận toàn vẹn tham chiếu
def on_delete_for(parent, child):
    if child in JUNCTION_NAMES or child in ("AiAnalysisItem", "TermMilestone", "TermSetting"):
        return "CASCADE"
    return "NO ACTION"


# Tham chiếu logic KHÔNG khai báo FK và không vẽ quan hệ (giữ khớp Conceptual 100%)
SOFT_REFS = [
    ("Organization", "Approved_By_Account_ID", "Account"),
    ("ApplicationStatusHistory", "Changed_By_Account_ID", "Account"),
    ("AiAnalysis", "Requested_By_Account_ID", "Account"),
    ("KnowledgeDocument", "Applicable_Term_Code", "OjtTerm.Term_Code"),
    ("ChatSession", "Context_Term_Code", "OjtTerm.Term_Code"),
    ("Notification", "Related_Entity_ID", "đa hình: Application / Interview / Offer / JobPosting"),
]
EXTERNAL_ID_COLUMNS = ("Vector_Point_ID", "External_Subject_ID")   # mã ở hệ thống ngoài, không phải khóa ngoại nội bộ

# Tập mã nghiệp vụ cần bao phủ (README Data Modeling mục 5)
ALL_CODES = (
    ["SV-%02d" % i for i in range(1, 12)] + ["SV-AI1", "SV-AI2", "SV-AI3"] +
    ["DN-%02d" % i for i in range(1, 11)] + ["DN-AI1", "DN-AI2", "DN-AI3", "DN-AI4", "DN-AI5"] +
    ["AD-%02d" % i for i in range(1, 6)] + ["SYS-%02d" % i for i in range(1, 6)] +
    ["BR-%02d" % i for i in range(1, 11)]
)
CODE_TITLES = {
    "SV-01": "Quản lý CV", "SV-02": "Quản lý thông tin cá nhân", "SV-03": "Tìm kiếm và lọc vị trí", "SV-04": "Xem chi tiết vị trí",
    "SV-05": "Nộp đơn vào vị trí", "SV-06": "Theo dõi tiến độ từng đơn", "SV-07": "Xem lịch phỏng vấn đề xuất", "SV-08": "Xác nhận hoặc đề nghị đổi ca",
    "SV-09": "Xem lời mời (Offer)", "SV-10": "Accept / Decline", "SV-11": "Thông báo",
    "SV-AI1": "Pre-Apply CV Coach", "SV-AI2": "Đổi lịch bằng ngôn ngữ tự nhiên", "SV-AI3": "Chatbot RAG tư vấn quy trình OJT",
    "DN-01": "Đăng ký tài khoản đơn vị", "DN-02": "Quản lý tin tuyển dụng", "DN-03": "Tự đóng tin hết hạn", "DN-04": "Xem danh sách ứng viên",
    "DN-05": "Chuyển trạng thái xét duyệt", "DN-06": "Đề xuất và chốt ca phỏng vấn", "DN-07": "Ghi kết quả phỏng vấn", "DN-08": "Gửi lời mời (Offer)",
    "DN-09": "Theo dõi vị trí đã xác nhận", "DN-10": "Thu hồi Offer quá hạn",
    "DN-AI1": "Evidence-Grounded Matching", "DN-AI2": "Đánh giá JD so với thông tin sinh viên", "DN-AI3": "GitHub Verification Agent",
    "DN-AI4": "Interview Assistant", "DN-AI5": "Bộ câu hỏi, rubric và email phản hồi",
    "AD-01": "Phê duyệt tài khoản doanh nghiệp", "AD-02": "Quản lý người dùng", "AD-03": "Quản lý danh mục", "AD-04": "Thống kê tổng quan",
    "AD-05": "Thống kê thiếu hụt kỹ năng",
    "SYS-01": "Nhắc lịch phỏng vấn", "SYS-02": "Nhắc hạn Offer", "SYS-03": "Chống gửi trùng thông báo", "SYS-04": "Tự đóng tin hết hạn",
    "SYS-05": "Thu hồi Offer quá hạn, hoàn chỉ tiêu",
    "BR-01": "Mỗi sinh viên chốt một vị trí mỗi kỳ", "BR-02": "Số đơn nộp cùng lúc là tham số", "BR-03": "Tin hết hạn thì ngừng nhận đơn",
    "BR-04": "Lời mời có hạn phản hồi (TTL)", "BR-05": "Không trùng lịch phỏng vấn", "BR-06": "Đơn vị chỉ xem ứng viên thuộc tin của mình",
    "BR-07": "Tài khoản doanh nghiệp phải được duyệt", "BR-08": "AI chỉ gợi ý, đơn vị luôn thấy CV gốc", "BR-09": "Ngày tháng lấy từ cấu hình có cấu trúc",
    "BR-10": "Không đủ điều kiện thì đơn bị hủy",
}
# Các mã được đáp ứng bằng query/view trên dữ liệu sẵn có (không cần cột riêng): ghi rõ để ma trận trung thực
DERIVED_NOTES = {
    "AD-04": "Truy vấn tổng hợp trên Application, TermEnrollment, JobPosting, Offer (không lưu cột dẫn xuất).",
    "DN-09": "Danh sách Offer ACCEPTED theo vị trí; chỉ tiêu còn lại = Quota_Count trừ số Offer OFFERED/ACCEPTED.",
}

if __name__ == "__main__":
    n_cols = sum(len(t.cols) for t in TABLES)
    print("tables", len(TABLES), "columns", n_cols, "edges", len(LOGICAL_EDGES))
