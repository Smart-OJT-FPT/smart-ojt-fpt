-- =============================================================================
-- SmartOJT - Seed 01: SystemConfig, Major, Skill, OjtTerm, TermMilestone, TermSetting
-- Nguồn trích dẫn:
--   - plan/8. Docs Generators/appendix_data_01.py (APPX_A: 40 khóa tham số)
--   - plan/0. Current Bussiness/2. Drive/OJT UPDATE/EXTRACTED_TIMELINE.md (Timeline SP2027)
--   - plan/0. Current Bussiness/2. Drive/OJT UPDATE/DN TIẾP NHẬN OJT.../EXTRACTED_50_ENTERPRISES.md
-- =============================================================================

USE [SmartOjt];
GO

SET NOCOUNT ON;
GO

-- -----------------------------------------------------------------------------
-- 1. Account Admin đầu tiên (Seed Admin để làm tài khoản hệ thống / Approved_By)
--    Nguồn: docs/05 §6.1 (SEED_ADMIN_EMAIL), docs/06 §3.1 (Login_Provider = 'GOOGLE')
-- -----------------------------------------------------------------------------
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'qhdn.admin@fe.edu.vn')
BEGIN
    INSERT INTO dbo.Account (
        Email, Display_Name, Login_Provider, External_Subject_ID,
        Feid_Username, Password_Hash, Is_Password_Change_Required,
        Failed_Login_Count, Account_Role, Account_Status
    )
    VALUES (
        'qhdn.admin@fe.edu.vn', N'Phòng Quan hệ Doanh nghiệp (Admin)', 'GOOGLE', 'google-sub-admin-qhdn-001',
        NULL, NULL, 0,
        0, 'ADMIN', 'ACTIVE'
    );
END
GO

-- -----------------------------------------------------------------------------
-- 2. SystemConfig (25 khóa toàn cục từ APPX_A - appendix_data_01.py)
-- -----------------------------------------------------------------------------
DECLARE @SystemConfigs TABLE (
    Config_Code      VARCHAR(60),
    Config_Value     NVARCHAR(200),
    Value_Type       VARCHAR(10),
    Description_Text NVARCHAR(300)
);

INSERT INTO @SystemConfigs (Config_Code, Config_Value, Value_Type, Description_Text)
VALUES
    ('POSTING_REQUIRES_ADMIN_APPROVAL', N'true',            'BOOL',    N'Cờ bắt buộc Admin duyệt tin trước khi công bố (BR-ADM-POS-001; D10).'),
    ('ORG_REQUIRES_ADMIN_APPROVAL',     N'true',            'BOOL',    N'Cờ bắt buộc Admin duyệt tài khoản đơn vị trước khi đăng tin (BR-ADM-ORG-001; BR-07).'),
    ('MIN_ACTIVE_ADMIN_ACCOUNTS',       N'1',               'INT',     N'Số tài khoản Admin hoạt động tối thiểu trong hệ thống (BR-ADM-USR-001).'),
    ('SKILL_GAP_MIN_SAMPLE_SIZE',       N'5',               'INT',     N'Ngưỡng mẫu tối thiểu khi thống kê thiếu hụt kỹ năng (BR-ADM-REP-002; gợi ý).'),
    ('MAX_CV_FILE_SIZE_MB',             N'10',              'INT',     N'Dung lượng tệp CV PDF tối đa tính bằng MB (BR-STU-CV-001; email 18/11/2026).'),
    ('ALLOWED_CV_MIME_TYPES',           N'application/pdf', 'TEXT',    N'Loại MIME chấp nhận cho tệp CV (BR-STU-CV-001).'),
    ('CV_FILENAME_PATTERN',             N'MSSV_HỌ VÀ TÊN',  'TEXT',    N'Quy ước đặt tên tệp CV viết hoa (BR-STU-CV-002; email 18/11/2026).'),
    ('RESCHEDULE_MIN_HOURS_BEFORE',     N'12',              'INT',     N'Số giờ tối thiểu trước ca phỏng vấn để sinh viên gửi yêu cầu đổi ca (BR-STU-INT-001).'),
    ('MAX_RESCHEDULE_PER_APPLICATION',  N'2',               'INT',     N'Số lần đề nghị đổi ca tối đa cho mỗi đơn ứng tuyển (BR-STU-INT-001).'),
    ('ALLOWED_STUDENT_EMAIL_DOMAINS',   N'@fpt.edu.vn',     'TEXT',    N'Miền email Google Workspace được phép cho sinh viên (BR-AUTH-001; C-12 chờ xác nhận @fe.edu.vn).'),
    ('JWT_ACCESS_EXPIRY_MINUTES',       N'30',              'INT',     N'Thời hạn Access JWT tính bằng phút (BR-AUTH-002; gợi ý).'),
    ('JWT_REFRESH_EXPIRY_DAYS',         N'7',               'INT',     N'Thời hạn Refresh Token tính bằng ngày (BR-AUTH-002; gợi ý).'),
    ('FEID_PASSWORD_MIN_LENGTH',        N'8',               'INT',     N'Độ dài tối thiểu mật khẩu FEID (BR-AUTH-011; quyết định 02/12/2026).'),
    ('LOGIN_MAX_FAILED_ATTEMPTS',       N'5',               'INT',     N'Số lần sai mật khẩu FEID tối đa trước khi khóa tạm (BR-AUTH-013).'),
    ('LOGIN_LOCKOUT_MINUTES',           N'15',              'INT',     N'Thời gian khóa tạm tài khoản FEID sau khi vượt ngưỡng sai mật khẩu (BR-AUTH-013).'),
    ('SIGNED_URL_TTL_SECONDS',          N'300',             'INT',     N'Thời hạn hiệu lực của signed URL xem CV PDF (BR-AUTH-005).'),
    ('RATE_LIMIT_API_PER_MINUTE',       N'60',              'INT',     N'Giới hạn số request API mỗi phút theo IP/tài khoản (BR-AUTH-008; gợi ý).'),
    ('RATE_LIMIT_AI_PER_DAY',           N'20',              'INT',     N'Giới hạn số lượt gọi tính năng AI mỗi ngày cho mỗi tài khoản (BR-AUTH-008; gợi ý).'),
    ('JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES', N'5',          'INT',     N'Chu kỳ chạy job nền tự đóng tin hết hạn tính bằng phút (BR-SYS-JOB-001).'),
    ('JOB_EXPIRE_OFFERS_INTERVAL_MINUTES',   N'5',          'INT',     N'Chu kỳ chạy job nền thu hồi Offer quá hạn tính bằng phút (BR-SYS-JOB-002).'),
    ('NOTIFICATION_MAX_RETRY_COUNT',    N'3',               'INT',     N'Số lần thử gửi lại thông báo tối đa khi lỗi (BR-SYS-NOT-004).'),
    ('RAG_MIN_SIMILARITY_SCORE',        N'0.65',            'DECIMAL', N'Ngưỡng điểm tương đồng vector tối thiểu để Chatbot RAG trả lời (BR-AI-RAG-001).'),
    ('NL_RESCHEDULE_TOP_K',             N'3',               'INT',     N'Số khung giờ gợi ý tối đa cho tính năng đổi lịch ngôn ngữ tự nhiên (BR-AI-NLR-001).'),
    ('GITHUB_VERIFY_TIMEOUT_SECONDS',   N'30',              'INT',     N'Timeout gọi GitHub Verification Agent (BR-AI-GIT-001; Phase 2).'),
    ('AI_CALL_TIMEOUT_SECONDS',         N'15',              'INT',     N'Timeout cứng khi Backend gọi sang AI-Service (BR-AI-FLB-001).');

INSERT INTO dbo.SystemConfig (Updated_By_Account_ID, Config_Code, Config_Value, Value_Type, Description_Text)
SELECT NULL, s.Config_Code, s.Config_Value, s.Value_Type, s.Description_Text
FROM @SystemConfigs s
WHERE NOT EXISTS (SELECT 1 FROM dbo.SystemConfig c WHERE c.Config_Code = s.Config_Code);
GO

-- -----------------------------------------------------------------------------
-- 3. Major (Ngành đào tạo theo EXTRACTED_50_ENTERPRISES.md & tài liệu FPTU)
-- -----------------------------------------------------------------------------
DECLARE @Majors TABLE (Major_Code VARCHAR(20), Major_Name NVARCHAR(150));
INSERT INTO @Majors (Major_Code, Major_Name)
VALUES
    ('SE',  N'Kỹ thuật phần mềm (Software Engineering)'),
    ('AI',  N'Trí tuệ nhân tạo (Artificial Intelligence)'),
    ('IA',  N'An toàn thông tin (Information Assurance)'),
    ('IS',  N'Hệ thống thông tin (Information Systems)'),
    ('GD',  N'Thiết kế mỹ thuật số (Graphic Design)'),
    ('IB',  N'Kinh doanh quốc tế (International Business)'),
    ('MC',  N'Truyền thông đa phương tiện (Multimedia Communication)'),
    ('JP',  N'Ngôn ngữ Nhật (Japanese Language)');

INSERT INTO dbo.Major (Major_Code, Major_Name, Is_Active)
SELECT m.Major_Code, m.Major_Name, 1
FROM @Majors m
WHERE NOT EXISTS (SELECT 1 FROM dbo.Major x WHERE x.Major_Code = m.Major_Code);
GO

-- -----------------------------------------------------------------------------
-- 4. Skill (Kỹ năng chuẩn hóa trích từ JD 50 doanh nghiệp: FPT IS, AiTA Lab, AIC Lab, HPT...)
-- -----------------------------------------------------------------------------
DECLARE @Skills TABLE (Skill_Name NVARCHAR(100), Skill_Category VARCHAR(30));
INSERT INTO @Skills (Skill_Name, Skill_Category)
VALUES
    (N'C# / .NET', 'LANGUAGE'),
    (N'ASP.NET Core', 'FRAMEWORK'),
    (N'Java', 'LANGUAGE'),
    (N'Python', 'LANGUAGE'),
    (N'TypeScript', 'LANGUAGE'),
    (N'React', 'FRAMEWORK'),
    (N'SQL Server', 'DATABASE'),
    (N'Docker', 'DEVOPS'),
    (N'Apache Kafka', 'DATA_ENGINEERING'),
    (N'PyTorch', 'AI_ML'),
    (N'Computer Vision', 'AI_ML'),
    (N'RAG / LLM', 'AI_ML'),
    (N'Git', 'TOOL'),
    (N'English', 'LANGUAGE_HUMAN'),
    (N'Japanese N3+', 'LANGUAGE_HUMAN'),
    (N'Communication', 'SOFT_SKILL'),
    (N'Verilog / IC Design', 'HARDWARE'),
    (N'Cybersecurity', 'SECURITY'),
    (N'Digital Marketing', 'MARKETING'),
    (N'UI/UX & Video Editing', 'DESIGN');

INSERT INTO dbo.Skill (Skill_Name, Skill_Category, Is_Active)
SELECT s.Skill_Name, s.Skill_Category, 1
FROM @Skills s
WHERE NOT EXISTS (SELECT 1 FROM dbo.Skill x WHERE x.Skill_Name = s.Skill_Name);
GO

-- -----------------------------------------------------------------------------
-- 5. OjtTerm (Kỳ Fall 2026 lịch sử & Spring 2027 hiện tại)
--    Nguồn: EXTRACTED_TIMELINE.md (SP2027: 04/01/2027 - 12/04/2027)
--           EXTRACTED_GUIDE_FAQ_EVAL.md FAQ 1 (FA2026: 07/09/2026 - 14/12/2026)
-- -----------------------------------------------------------------------------
IF NOT EXISTS (SELECT 1 FROM dbo.OjtTerm WHERE Term_Code = 'FA2026')
BEGIN
    INSERT INTO dbo.OjtTerm (Term_Code, Term_Name, Starts_At, Ends_At, Is_Current)
    VALUES ('FA2026', N'Học kỳ Fall 2026', '2026-09-07T08:00:00', '2026-12-14T17:00:00', 0);
END

IF NOT EXISTS (SELECT 1 FROM dbo.OjtTerm WHERE Term_Code = 'SP2027')
BEGIN
    INSERT INTO dbo.OjtTerm (Term_Code, Term_Name, Starts_At, Ends_At, Is_Current)
    VALUES ('SP2027', N'Học kỳ Spring 2027', '2027-01-04T08:00:00', '2027-04-12T17:00:00', 1);
END
GO

-- -----------------------------------------------------------------------------
-- 6. TermMilestone cho SP2027 (trích EXTRACTED_TIMELINE.md)
-- -----------------------------------------------------------------------------
DECLARE @Sp2027Id INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');

DECLARE @Milestones TABLE (
    Milestone_Type   VARCHAR(40),
    Starts_At        DATETIME2(7),
    Ends_At          DATETIME2(7),
    Description_Text NVARCHAR(300)
);

INSERT INTO @Milestones (Milestone_Type, Starts_At, Ends_At, Description_Text)
VALUES
    ('ORIENTATION',        '2026-10-25T08:30:00', '2026-10-25T11:30:00', N'Orientation OJT Spring 2027 (Timeline OJT.jpg)'),
    ('REGISTRATION_OPEN',  '2026-12-01T08:00:00', NULL,                  N'Mở cổng đăng ký doanh nghiệp OJT trực tuyến (Timeline OJT.jpg)'),
    ('REGISTRATION_CLOSE', '2026-12-03T17:00:00', NULL,                  N'Đóng cổng đăng ký doanh nghiệp OJT trực tuyến (Timeline OJT.jpg)'),
    ('INTERVIEW_PERIOD',   '2026-12-04T08:00:00', '2027-01-03T17:00:00', N'Giai đoạn sàng lọc CV, phỏng vấn và test tại doanh nghiệp'),
    ('OFFER_DEADLINE',     '2027-01-03T17:00:00', NULL,                  N'Hạn chót xác nhận vị trí trước ngày bắt đầu kỳ OJT'),
    ('OJT_START',          '2027-01-04T08:00:00', NULL,                  N'Bắt đầu kỳ OJT Spring 2027 (14 tuần)'),
    ('OJT_END',            '2027-04-12T17:00:00', NULL,                  N'Kết thúc kỳ OJT Spring 2027');

INSERT INTO dbo.TermMilestone (Ojt_Term_ID, Milestone_Type, Starts_At, Ends_At, Description_Text)
SELECT @Sp2027Id, m.Milestone_Type, m.Starts_At, m.Ends_At, m.Description_Text
FROM @Milestones m
WHERE NOT EXISTS (
    SELECT 1 FROM dbo.TermMilestone tm
    WHERE tm.Ojt_Term_ID = @Sp2027Id AND tm.Milestone_Type = m.Milestone_Type
);
GO

-- -----------------------------------------------------------------------------
-- 7. TermSetting cho SP2027 (15 khóa theo kỳ từ APPX_A - appendix_data_01.py)
-- -----------------------------------------------------------------------------
DECLARE @Sp2027Id2 INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');

DECLARE @TermSettings TABLE (
    Setting_Code     VARCHAR(50),
    Setting_Value    NVARCHAR(200),
    Value_Type       VARCHAR(10),
    Description_Text NVARCHAR(300)
);

INSERT INTO @TermSettings (Setting_Code, Setting_Value, Value_Type, Description_Text)
VALUES
    ('MAX_CONCURRENT_APPLICATIONS',               N'1',         'INT',     N'Số đơn đang hoạt động tối đa cùng lúc (BR-STU-APP-002; mặc định 1 theo FAQ 10).'),
    ('OFFER_MIN_TTL_HOURS',                       N'24',        'INT',     N'Hạn phản hồi Offer tối thiểu tính bằng giờ (BR-REC-OFR-002).'),
    ('OFFER_DEFAULT_TTL_HOURS',                   N'72',        'INT',     N'Hạn phản hồi Offer mặc định tính bằng giờ (BR-REC-OFR-002).'),
    ('REMINDER_FIRST_HOURS',                      N'24',        'INT',     N'Mốc nhắc lịch phỏng vấn / hạn Offer lần 1 trước sự kiện (SYS-01, SYS-02).'),
    ('REMINDER_SECOND_HOURS',                     N'1',         'INT',     N'Mốc nhắc lịch phỏng vấn / hạn Offer lần 2 trước sự kiện (SYS-01, SYS-02).'),
    ('MIN_CREDIT_PERCENTAGE',                     N'90',        'DECIMAL', N'Tỷ lệ tín chỉ chuyên môn tối thiểu để đủ điều kiện đi OJT (BR-POL-ELG-001; FAQ 14).'),
    ('COMBO_JS_REQUIRED_COURSE',                  N'JPD133',    'TEXT',    N'Môn bắt buộc bổ sung đối với sinh viên combo JS (BR-POL-COM-001; FAQ 14).'),
    ('COMBO_JSV_DEFAULT_ORG_CODE',                N'FSOFT_HCM', 'TEXT',    N'Đơn vị mặc định cho sinh viên combo JSV theo thông báo P. QHDN (BR-POL-COM-001).'),
    ('STANDARD_OJT_WEEKS',                        N'14',        'INT',     N'Thời lượng OJT tiêu chuẩn tính bằng tuần (BR-POL-DUR-001; FAQ 1).'),
    ('STANDARD_OJT_HOURS',                        N'560',       'INT',     N'Tổng số giờ thực tập tiêu chuẩn (BR-POL-DUR-001; Phiếu đánh giá cuối kỳ).'),
    ('MIN_OJT_WEEKS',                             N'12',        'INT',     N'Thời lượng OJT tối thiểu được phép (BR-POL-DUR-001; FAQ 1).'),
    ('NO_RESPONSE_ESCALATION_DAYS',               N'7',         'INT',     N'Số ngày chờ phản hồi sau phỏng vấn trước khi nhắc DN (BR-SYS-ESC-001; FAQ 16).'),
    ('OJT_PASS_MIN_AVG_SCORE',                    N'5',         'DECIMAL', N'Điểm trung bình tối thiểu thang 10 để đạt OJT (BR-POL-EVL-001; FAQ 9).'),
    ('OJT_PASS_MIN_CRITERION_SCORE',              N'4',         'DECIMAL', N'Điểm tối thiểu cho từng tiêu chí thang 10 để đạt OJT (BR-POL-EVL-001; FAQ 9).'),
    ('AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT',  N'2',         'INT',     N'Ngưỡng số lần bị từ chối để chuyển sang AWAITING_ASSIGNMENT (BR-STU-OFR-003).');

INSERT INTO dbo.TermSetting (Ojt_Term_ID, Setting_Code, Setting_Value, Value_Type, Description_Text)
SELECT @Sp2027Id2, ts.Setting_Code, ts.Setting_Value, ts.Value_Type, ts.Description_Text
FROM @TermSettings ts
WHERE NOT EXISTS (
    SELECT 1 FROM dbo.TermSetting x
    WHERE x.Ojt_Term_ID = @Sp2027Id2 AND x.Setting_Code = ts.Setting_Code
);
GO
