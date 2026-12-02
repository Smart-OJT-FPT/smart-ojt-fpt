-- =============================================================================
-- SmartOJT - Seed 02 (Expanded): 105 Accounts, 52 Organizations, 100 OrgMembers,
--   52 StudentProfiles, 62 TermEnrollments, 60 CVs, 100 JobPostings + Mappings
-- Nguồn trích dẫn:
--   - docs/06. Logical Data Model Specification.docx (§3.1..3.4, §3.11..3.13, §3.24..3.26)
--   - plan/0. Current Bussiness/.../EXTRACTED_50_ENTERPRISES.md (50 doanh nghiệp thật)
-- =============================================================================
USE [SmartOjt];
GO
SET NOCOUNT ON;
GO

DECLARE @AdminAccId INT = (SELECT Account_ID FROM dbo.Account WHERE Email = 'qhdn.admin@fe.edu.vn');
DECLARE @Sp2027Id   INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');
DECLARE @Fa2026Id   INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'FA2026');
DECLARE @DemoHash   VARCHAR(255) = '$2a$11$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy';

-- -----------------------------------------------------------------------------
-- 1. 52 Student Accounts (42 FEID + 10 GOOGLE) & 52 StudentProfiles
-- -----------------------------------------------------------------------------
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180001@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180001@fpt.edu.vn', N'Nguyễn Văn An', 'FEID', NULL, 'SE180001', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180001')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180001', N'Nguyễn Văn An', 3.45, N'IELTS 7.0', '0901000001', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180001@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180002@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180002@fpt.edu.vn', N'Trần Thị Bình', 'FEID', NULL, 'AI180002', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180002')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180002', N'Trần Thị Bình', 3.68, N'TOEIC 750', '0901000002', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180002@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180003@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180003@fpt.edu.vn', N'Lê Minh Cường', 'GOOGLE', 'google-sub-stu-se180003', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180003')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180003', N'Lê Minh Cường', 2.96, N'TOEIC 800, JLPT N3', '0901000003', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180003@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180004@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180004@fpt.edu.vn', N'Phạm Quốc Dũng', 'FEID', NULL, 'IA180004', @DemoHash, 1, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180004')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180004', N'Phạm Quốc Dũng', 3.13, N'IELTS 6.0', '0901000004', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180004@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180005@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180005@fpt.edu.vn', N'Nguyễn Thị Hoa', 'FEID', NULL, 'GD180005', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180005')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180005', N'Nguyễn Thị Hoa', 2.55, N'IELTS 6.5', '0901000005', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180005@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180006@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180006@fpt.edu.vn', N'Lê Hoàng Cường', 'FEID', NULL, 'MC180006', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180006')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180006', N'Lê Hoàng Cường', 3.47, N'IELTS 7.0', '0901000006', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180006@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180007@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180007@fpt.edu.vn', N'Huỳnh Xuân Hiếu', 'FEID', NULL, 'IB180007', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180007')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180007', N'Huỳnh Xuân Hiếu', 3.64, N'TOEIC 750', '0901000007', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180007@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180008@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180008@fpt.edu.vn', N'Võ Thanh Linh', 'FEID', NULL, 'JP180008', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180008')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180008', N'Võ Thanh Linh', 3.81, N'TOEIC 800, JLPT N3', '0901000008', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180008@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180009@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180009@fpt.edu.vn', N'Đỗ Thế Nhật', 'FEID', NULL, 'SE180009', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180009')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180009', N'Đỗ Thế Nhật', 2.53, N'IELTS 6.0', '0901000009', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180009@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180010@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180010@fpt.edu.vn', N'Dương Minh Thảo', 'GOOGLE', 'google-sub-stu-ai180010', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180010')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180010', N'Dương Minh Thảo', 2.70, N'IELTS 6.5', '0901000010', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180010@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180011@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180011@fpt.edu.vn', N'Trần Gia Tuấn', 'FEID', NULL, 'IA180011', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180011')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180011', N'Trần Gia Tuấn', 2.87, N'IELTS 7.0', '0901000011', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180011@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180012@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180012@fpt.edu.vn', N'Hoàng Văn Dương', 'FEID', NULL, 'IS180012', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180012')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180012', N'Hoàng Văn Dương', 3.04, N'TOEIC 750', '0901000012', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180012@fpt.edu.vn' AND m.Major_Code = 'IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180013@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180013@fpt.edu.vn', N'Vũ Ngọc Hùng', 'FEID', NULL, 'GD180013', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180013')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180013', N'Vũ Ngọc Hùng', 3.21, N'TOEIC 800, JLPT N3', '0901000013', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180013@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180014@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180014@fpt.edu.vn', N'Bùi Kỳ Minh', 'FEID', NULL, 'MC180014', @DemoHash, 1, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180014')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180014', N'Bùi Kỳ Minh', 3.38, N'IELTS 6.0', '0901000014', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180014@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180015@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180015@fpt.edu.vn', N'Ngô Quốc Phúc', 'GOOGLE', 'google-sub-stu-ib180015', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180015')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180015', N'Ngô Quốc Phúc', 3.55, N'IELTS 6.5', '0901000015', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180015@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180016@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180016@fpt.edu.vn', N'Nguyễn Anh Thư', 'FEID', NULL, 'JP180016', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180016')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180016', N'Nguyễn Anh Thư', 3.72, N'IELTS 7.0', '0901000016', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180016@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180017@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180017@fpt.edu.vn', N'Phạm Thị Vy', 'FEID', NULL, 'SE180017', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180017')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180017', N'Phạm Thị Vy', 3.89, N'TOEIC 750', '0901000017', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180017@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180018@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180018@fpt.edu.vn', N'Phan Hoàng Hà', 'FEID', NULL, 'AI180018', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180018')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180018', N'Phan Hoàng Hà', 2.61, N'TOEIC 800, JLPT N3', '0901000018', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180018@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180019@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180019@fpt.edu.vn', N'Đặng Xuân Khanh', 'FEID', NULL, 'IA180019', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180019')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180019', N'Đặng Xuân Khanh', 2.78, N'IELTS 6.0', '0901000019', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180019@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180020@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180020@fpt.edu.vn', N'Hồ Thanh Nam', 'GOOGLE', 'google-sub-stu-is180020', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180020')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180020', N'Hồ Thanh Nam', 2.95, N'IELTS 6.5', '0901000020', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180020@fpt.edu.vn' AND m.Major_Code = 'IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180021@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180021@fpt.edu.vn', N'Lý Thế Quỳnh', 'FEID', NULL, 'GD180021', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180021')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180021', N'Lý Thế Quỳnh', 3.12, N'IELTS 7.0', '0901000021', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180021@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180022@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180022@fpt.edu.vn', N'Lê Minh Trí', 'FEID', NULL, 'MC180022', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180022')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180022', N'Lê Minh Trí', 3.29, N'TOEIC 750', '0901000022', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180022@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180023@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180023@fpt.edu.vn', N'Huỳnh Gia Bình', 'FEID', NULL, 'IB180023', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180023')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180023', N'Huỳnh Gia Bình', 3.46, N'TOEIC 800, JLPT N3', '0901000023', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180023@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180024@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180024@fpt.edu.vn', N'Võ Văn Hân', 'FEID', NULL, 'JP180024', @DemoHash, 1, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180024')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180024', N'Võ Văn Hân', 3.63, N'IELTS 6.0', '0901000024', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180024@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180025@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180025@fpt.edu.vn', N'Đỗ Ngọc Khôi', 'GOOGLE', 'google-sub-stu-se180025', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180025')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180025', N'Đỗ Ngọc Khôi', 3.80, N'IELTS 6.5', '0901000025', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180025@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180026@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180026@fpt.edu.vn', N'Dương Kỳ Nhi', 'FEID', NULL, 'AI180026', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180026')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180026', N'Dương Kỳ Nhi', 2.52, N'IELTS 7.0', '0901000026', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180026@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180027@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180027@fpt.edu.vn', N'Trần Quốc Tâm', 'FEID', NULL, 'IA180027', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180027')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180027', N'Trần Quốc Tâm', 2.69, N'TOEIC 750', '0901000027', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180027@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180028@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180028@fpt.edu.vn', N'Hoàng Anh Tú', 'FEID', NULL, 'IS180028', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180028')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180028', N'Hoàng Anh Tú', 2.86, N'TOEIC 800, JLPT N3', '0901000028', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180028@fpt.edu.vn' AND m.Major_Code = 'IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180029@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180029@fpt.edu.vn', N'Vũ Thị Dũng', 'FEID', NULL, 'GD180029', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180029')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180029', N'Vũ Thị Dũng', 3.03, N'IELTS 6.0', '0901000029', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180029@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180030@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180030@fpt.edu.vn', N'Bùi Hoàng Hoa', 'GOOGLE', 'google-sub-stu-mc180030', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180030')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180030', N'Bùi Hoàng Hoa', 3.20, N'IELTS 6.5', '0901000030', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180030@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180031@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180031@fpt.edu.vn', N'Ngô Xuân Long', 'FEID', NULL, 'IB180031', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180031')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180031', N'Ngô Xuân Long', 3.37, N'IELTS 7.0', '0901000031', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180031@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180032@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180032@fpt.edu.vn', N'Nguyễn Thanh Phong', 'FEID', NULL, 'JP180032', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180032')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180032', N'Nguyễn Thanh Phong', 3.54, N'TOEIC 750', '0901000032', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180032@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180033@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180033@fpt.edu.vn', N'Phạm Thế Thịnh', 'FEID', NULL, 'SE180033', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180033')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180033', N'Phạm Thế Thịnh', 3.71, N'TOEIC 800, JLPT N3', '0901000033', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180033@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180034@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180034@fpt.edu.vn', N'Phan Minh Tùng', 'FEID', NULL, 'AI180034', @DemoHash, 1, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180034')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180034', N'Phan Minh Tùng', 3.88, N'IELTS 6.0', '0901000034', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180034@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180035@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180035@fpt.edu.vn', N'Đặng Gia Giang', 'GOOGLE', 'google-sub-stu-ia180035', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180035')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180035', N'Đặng Gia Giang', 2.60, N'IELTS 6.5', '0901000035', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180035@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180036@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180036@fpt.edu.vn', N'Hồ Văn Huy', 'FEID', NULL, 'IS180036', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180036')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180036', N'Hồ Văn Huy', 2.77, N'IELTS 7.0', '0901000036', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180036@fpt.edu.vn' AND m.Major_Code = 'IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180037@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180037@fpt.edu.vn', N'Lý Ngọc My', 'FEID', NULL, 'GD180037', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180037')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180037', N'Lý Ngọc My', 2.94, N'TOEIC 750', '0901000037', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180037@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180038@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180038@fpt.edu.vn', N'Lê Kỳ Quân', 'FEID', NULL, 'MC180038', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180038')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180038', N'Lê Kỳ Quân', 3.11, N'TOEIC 800, JLPT N3', '0901000038', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180038@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180039@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180039@fpt.edu.vn', N'Huỳnh Quốc Trang', 'FEID', NULL, 'IB180039', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180039')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180039', N'Huỳnh Quốc Trang', 3.28, N'IELTS 6.0', '0901000039', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180039@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180040@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180040@fpt.edu.vn', N'Võ Anh An', 'GOOGLE', 'google-sub-stu-jp180040', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180040')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180040', N'Võ Anh An', 3.45, N'IELTS 6.5', '0901000040', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180040@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180041@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180041@fpt.edu.vn', N'Đỗ Thị Hải', 'FEID', NULL, 'SE180041', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180041')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180041', N'Đỗ Thị Hải', 3.62, N'IELTS 7.0', '0901000041', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180041@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180042@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180042@fpt.edu.vn', N'Dương Hoàng Khoa', 'FEID', NULL, 'AI180042', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180042')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180042', N'Dương Hoàng Khoa', 3.79, N'TOEIC 750', '0901000042', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180042@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180043@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180043@fpt.edu.vn', N'Trần Xuân Ngân', 'FEID', NULL, 'IA180043', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180043')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180043', N'Trần Xuân Ngân', 2.51, N'TOEIC 800, JLPT N3', '0901000043', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180043@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180044@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180044@fpt.edu.vn', N'Hoàng Thanh Sơn', 'FEID', NULL, 'IS180044', @DemoHash, 1, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180044')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180044', N'Hoàng Thanh Sơn', 2.68, N'IELTS 6.0', '0901000044', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180044@fpt.edu.vn' AND m.Major_Code = 'IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.gd180045@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.gd180045@fpt.edu.vn', N'Vũ Thế Trung', 'GOOGLE', 'google-sub-stu-gd180045', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'GD180045')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'GD180045', N'Vũ Thế Trung', 2.85, N'IELTS 6.5', '0901000045', N'Sinh viên FPTU chuyên ngành GD, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.gd180045@fpt.edu.vn' AND m.Major_Code = 'GD';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.mc180046@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.mc180046@fpt.edu.vn', N'Bùi Minh Cường', 'FEID', NULL, 'MC180046', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'MC180046')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'MC180046', N'Bùi Minh Cường', 3.02, N'IELTS 7.0', '0901000046', N'Sinh viên FPTU chuyên ngành MC, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.mc180046@fpt.edu.vn' AND m.Major_Code = 'MC';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ib180047@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ib180047@fpt.edu.vn', N'Ngô Gia Hiếu', 'FEID', NULL, 'IB180047', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IB180047')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IB180047', N'Ngô Gia Hiếu', 3.19, N'TOEIC 750', '0901000047', N'Sinh viên FPTU chuyên ngành IB, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ib180047@fpt.edu.vn' AND m.Major_Code = 'IB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.jp180048@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.jp180048@fpt.edu.vn', N'Nguyễn Văn Linh', 'FEID', NULL, 'JP180048', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'JP180048')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'JP180048', N'Nguyễn Văn Linh', 3.36, N'TOEIC 800, JLPT N3', '0901000048', N'Sinh viên FPTU chuyên ngành JP, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.jp180048@fpt.edu.vn' AND m.Major_Code = 'JP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.se180049@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.se180049@fpt.edu.vn', N'Phạm Ngọc Nhật', 'FEID', NULL, 'SE180049', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'SE180049')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'SE180049', N'Phạm Ngọc Nhật', 3.53, N'IELTS 6.0', '0901000049', N'Sinh viên FPTU chuyên ngành SE, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.se180049@fpt.edu.vn' AND m.Major_Code = 'SE';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ai180050@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ai180050@fpt.edu.vn', N'Phan Kỳ Thảo', 'GOOGLE', 'google-sub-stu-ai180050', NULL, NULL, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'AI180050')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'AI180050', N'Phan Kỳ Thảo', 3.70, N'IELTS 6.5', '0901000050', N'Sinh viên FPTU chuyên ngành AI, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ai180050@fpt.edu.vn' AND m.Major_Code = 'AI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.ia180051@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.ia180051@fpt.edu.vn', N'Đặng Quốc Tuấn', 'FEID', NULL, 'IA180051', @DemoHash, 0, 'STUDENT', 'ACTIVE', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IA180051')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IA180051', N'Đặng Quốc Tuấn', 3.87, N'IELTS 7.0', '0901000051', N'Sinh viên FPTU chuyên ngành IA, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.ia180051@fpt.edu.vn' AND m.Major_Code = 'IA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'sv.is180052@fpt.edu.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Feid_Username, Password_Hash, Is_Password_Change_Required, Account_Role, Account_Status, Lock_Reason)
    VALUES ('sv.is180052@fpt.edu.vn', N'Hồ Anh Dương', 'FEID', NULL, 'IS180052', @DemoHash, 0, 'STUDENT', 'LOCKED', N'Tài khoản khóa kiểm thử AD-02');
END
IF NOT EXISTS (SELECT 1 FROM dbo.StudentProfile WHERE Student_Code = 'IS180052')
BEGIN
    INSERT INTO dbo.StudentProfile (Account_ID, Major_ID, Student_Code, Full_Name, Gpa_Value, Language_Proficiency_Text, Phone_Number, Summary_Text)
    SELECT a.Account_ID, m.Major_ID, 'IS180052', N'Hồ Anh Dương', 2.59, N'TOEIC 750', '0901000052', N'Sinh viên FPTU chuyên ngành IS, sẵn sàng tham gia kỳ OJT 14 tuần.'
    FROM dbo.Account a CROSS JOIN dbo.Major m WHERE a.Email = 'sv.is180052@fpt.edu.vn' AND m.Major_Code = 'IS';
END
GO

-- -----------------------------------------------------------------------------
-- 2. 52 Organizations (50 DN thật + 2 DN test duyệt) & 52 Recruiter Accounts
--    cùng 100 OrganizationMembers (52 OWNER + 48 INTERVIEWER không cần Account)
-- -----------------------------------------------------------------------------
DECLARE @AdminId2 INT = (SELECT Account_ID FROM dbo.Account WHERE Email = 'qhdn.admin@fe.edu.vn');
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org01@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org01@ojt-partner.vn', N'HR Partner #01 (Đài Phát thanh và Truyền hình )', 'GOOGLE', 'google-sub-rec-org01', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Đài Phát thanh và Truyền hình TP.HCM (HTV)', N'chính trị, kinh tế, văn', N'www.htv.com.vn. Website là nơi cập nhật thường xuyên, liên tục, chính', 'http://www.tfs.vn/', N'Đơn vị đối tác OJT chính thức (#1/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực chính trị, kinh tế, văn.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Email = 'recruiter.org01@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #01', 'recruiter.org01@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND acc.Email = 'recruiter.org01@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Email = 'interviewer.org01@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #01', 'interviewer.org01@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org02@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org02@ojt-partner.vn', N'HR Partner #02 (CÔNG TY TNHH PHẦN MỀM FPT HỒ C)', 'GOOGLE', 'google-sub-rec-org02', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH', N'Công nghệ thông tin', N'Đường D1, Khu Công Nghệ Cao, Phường Tân Phú, TP Thủ', 'https://career.fpt-software.com/about-us/', N'Đơn vị đối tác OJT chính thức (#2/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ thông tin.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Email = 'recruiter.org02@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #02', 'recruiter.org02@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND acc.Email = 'recruiter.org02@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Email = 'interviewer.org02@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #02', 'interviewer.org02@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org03@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org03@ojt-partner.vn', N'HR Partner #03 (JW MARRIOTT PHU QUOC EMERALD B)', 'GOOGLE', 'google-sub-rec-org03', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT', N'Khách sạn', N'OJT Bãi Khem, An Thới, Đảo Phú Quốc, Tỉnh Kiên Giang', 'https://www.jwmarriottemeraldbay.com/', N'Đơn vị đối tác OJT chính thức (#3/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Khách sạn.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Email = 'recruiter.org03@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #03', 'recruiter.org03@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND acc.Email = 'recruiter.org03@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Email = 'interviewer.org03@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #03', 'interviewer.org03@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org04@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org04@ojt-partner.vn', N'HR Partner #04 (Công ty Cổ phần Chứng khoán FP)', 'GOOGLE', 'google-sub-rec-org04', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM', N'Chứng khoán, Dịch vụ tài chính', N'Tầng 3, Tòa nhà 136 – 138 Lê Thị Hồng Gấm, phường Bến', 'https://www.fpts.com.vn/', N'Đơn vị đối tác OJT chính thức (#4/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Chứng khoán, Dịch vụ tài chính.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Email = 'recruiter.org04@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #04', 'recruiter.org04@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND acc.Email = 'recruiter.org04@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Email = 'interviewer.org04@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #04', 'interviewer.org04@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org05@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org05@ojt-partner.vn', N'HR Partner #05 (Phòng Quan hệ Doanh nghiệp – P)', 'GOOGLE', 'google-sub-rec-org05', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học', N'Giáo dục', N'Phân hiệu Trường Đại học FPT tại TP.HCM', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#5/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giáo dục.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Email = 'recruiter.org05@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #05', 'recruiter.org05@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND acc.Email = 'recruiter.org05@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Email = 'interviewer.org05@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #05', 'interviewer.org05@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org06@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org06@ojt-partner.vn', N'HR Partner #06 (Phòng Marketing & Tuyển sinh O)', 'GOOGLE', 'google-sub-rec-org06', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Phòng Marketing & Tuyển sinh Online – FPTU', N'Marketing', N'Phòng 701 - Trường Đại học FPT TP HCM', NULL, N'Đơn vị đối tác OJT chính thức (#6/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Marketing.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Email = 'recruiter.org06@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #06', 'recruiter.org06@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND acc.Email = 'recruiter.org06@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Email = 'interviewer.org06@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #06', 'interviewer.org06@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org07@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org07@ojt-partner.vn', N'HR Partner #07 (NGÂN HÀNG TMCP HÀNG HẢI VIỆT N)', 'GOOGLE', 'google-sub-rec-org07', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)', N'Tài chính – Ngân hàng', N'OJT - CN Lê Văn Việt: A6-7-8 số 99, Lê Văn Việt', NULL, N'Đơn vị đối tác OJT chính thức (#7/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Tài chính – Ngân hàng.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Email = 'recruiter.org07@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #07', 'recruiter.org07@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND acc.Email = 'recruiter.org07@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Email = 'interviewer.org07@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #07', 'interviewer.org07@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org08@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org08@ojt-partner.vn', N'HR Partner #08 (CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG)', 'GOOGLE', 'google-sub-rec-org08', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING', N'Công nghệ Thông tin', N'làm việc Vinhomes Grand Park, TP. Thủ Đức, TP. Hồ Chí Minh', 'https://amazingtech.vn/', N'Đơn vị đối tác OJT chính thức (#8/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ Thông tin.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Email = 'recruiter.org08@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #08', 'recruiter.org08@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND acc.Email = 'recruiter.org08@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Email = 'interviewer.org08@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #08', 'interviewer.org08@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org09@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org09@ojt-partner.vn', N'HR Partner #09 (Ban Công tác học đường - Khối )', 'GOOGLE', 'google-sub-rec-org09', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT', N'Giáo dục', N'Trường Đại học FPT TP. HCM, Lô E2a-7 Đường D1, Khu', 'https://feexp.space/', N'Đơn vị đối tác OJT chính thức (#9/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giáo dục.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Email = 'recruiter.org09@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #09', 'recruiter.org09@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND acc.Email = 'recruiter.org09@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Email = 'interviewer.org09@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #09', 'interviewer.org09@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org10@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org10@ojt-partner.vn', N'HR Partner #10 (AI-Cybersecurity (AIC) Lab)', 'GOOGLE', 'google-sub-rec-org10', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'AI-Cybersecurity (AIC) Lab')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'AI-Cybersecurity (AIC) Lab', N'Nghiên cứu và phát triển trong lĩnh vực Trí tuệ nhân tạo (AI), An toàn', N'AI-Cybersecurity (AIC) Lab, Phân hiệu Trường Đại học FPT tại TP. Hồ', 'https://drive.google.com/drive/folders/1AnUCam_8O0kbUSrR-', N'Đơn vị đối tác OJT chính thức (#10/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Nghiên cứu và phát triển trong lĩnh vực Trí tuệ nhân tạo (AI), An toàn.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND m.Email = 'recruiter.org10@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #10', 'recruiter.org10@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND acc.Email = 'recruiter.org10@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND m.Email = 'interviewer.org10@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #10', 'interviewer.org10@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org11@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org11@ojt-partner.vn', N'HR Partner #11 (AiTALAB)', 'GOOGLE', 'google-sub-rec-org11', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'AiTALAB')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'AiTALAB', N'Nghiên cứu, triển khai', N'LB23, Thư viện FPTU, Campus Hồ Chí Minh', 'https://aitalab.net/', N'Đơn vị đối tác OJT chính thức (#11/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Nghiên cứu, triển khai.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND m.Email = 'recruiter.org11@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #11', 'recruiter.org11@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'AiTALAB' AND acc.Email = 'recruiter.org11@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND m.Email = 'interviewer.org11@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #11', 'interviewer.org11@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'AiTALAB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org12@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org12@ojt-partner.vn', N'HR Partner #12 (Khách sạn Nikko Sài Gòn)', 'GOOGLE', 'google-sub-rec-org12', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Khách sạn Nikko Sài Gòn')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Khách sạn Nikko Sài Gòn', N'Dịch vụ lưu trú và ẩm thực', N'235 Nguyễn Văn Cừ, phường Cầu Ông Lãnh, TP.Hồ Chí', NULL, N'Đơn vị đối tác OJT chính thức (#12/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Dịch vụ lưu trú và ẩm thực.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND m.Email = 'recruiter.org12@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #12', 'recruiter.org12@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND acc.Email = 'recruiter.org12@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND m.Email = 'interviewer.org12@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #12', 'interviewer.org12@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org13@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org13@ojt-partner.vn', N'HR Partner #13 (CÔNG TY CỔ PHẦN TECHLAB)', 'GOOGLE', 'google-sub-rec-org13', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN TECHLAB', N'CNTT', N'OJT', 'https://www.techlabcorp.com/', N'Đơn vị đối tác OJT chính thức (#13/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực CNTT.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND m.Email = 'recruiter.org13@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #13', 'recruiter.org13@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND acc.Email = 'recruiter.org13@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND m.Email = 'interviewer.org13@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #13', 'interviewer.org13@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org14@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org14@ojt-partner.vn', N'HR Partner #14 (Building System and Diagnostic)', 'GOOGLE', 'google-sub-rec-org14', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Building System and Diagnostics Pte Ltd (BSD)', N'Công ty tư vấn phát triển bền vững', N'22 Veerasamy Road, Singapore', 'https://bsd.com.sg/', N'Đơn vị đối tác OJT chính thức (#14/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công ty tư vấn phát triển bền vững.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND m.Email = 'recruiter.org14@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #14', 'recruiter.org14@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND acc.Email = 'recruiter.org14@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND m.Email = 'interviewer.org14@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #14', 'interviewer.org14@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org15@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org15@ojt-partner.vn', N'HR Partner #15 (CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV)', 'GOOGLE', 'google-sub-rec-org15', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV', N'Truyền thông, Công nghệ và Giải trí', N'MCV Complex, Lô B7, Đường 19A, KCX Tân Thuận, P. Tân', 'https://www.mcv.com.vn/', N'Đơn vị đối tác OJT chính thức (#15/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Truyền thông, Công nghệ và Giải trí.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Email = 'recruiter.org15@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #15', 'recruiter.org15@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND acc.Email = 'recruiter.org15@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Email = 'interviewer.org15@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #15', 'interviewer.org15@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org16@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org16@ojt-partner.vn', N'HR Partner #16 (CÔNG TY TNHH EASTBAY)', 'GOOGLE', 'google-sub-rec-org16', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH EASTBAY')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH EASTBAY', N'Công nghệ Thông Tin, Game, AI', N'15A Nguyễn Trung Trực, p.Bình Lợi Trung, TPHCM', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#16/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ Thông Tin, Game, AI.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND m.Email = 'recruiter.org16@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #16', 'recruiter.org16@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND acc.Email = 'recruiter.org16@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND m.Email = 'interviewer.org16@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #16', 'interviewer.org16@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org17@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org17@ojt-partner.vn', N'HR Partner #17 (CÔNG TY CỔ PHẦN NHÀ ANN HOME)', 'GOOGLE', 'google-sub-rec-org17', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN NHÀ ANN HOME', N'Tư vấn, môi giới, đấu giá bất động sản, đấu giá quyền sử', N'Số 122 Nguyễn Hoàng, Phường An Phú, Thành phố Thủ Đức,', 'https://www.annhome.vn/', N'Đơn vị đối tác OJT chính thức (#17/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Tư vấn, môi giới, đấu giá bất động sản, đấu giá quyền sử.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Email = 'recruiter.org17@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #17', 'recruiter.org17@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND acc.Email = 'recruiter.org17@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Email = 'interviewer.org17@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #17', 'interviewer.org17@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org18@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org18@ojt-partner.vn', N'HR Partner #18 (CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG)', 'GOOGLE', 'google-sub-rec-org18', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ', N'Công nghệ thông tin', N'OJT 26 Nguyễn Đình Khơi, phường 4, quận Tân Bình, TP. Hồ Chí', NULL, N'Đơn vị đối tác OJT chính thức (#18/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ thông tin.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Email = 'recruiter.org18@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #18', 'recruiter.org18@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND acc.Email = 'recruiter.org18@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Email = 'interviewer.org18@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #18', 'interviewer.org18@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org19@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org19@ojt-partner.vn', N'HR Partner #19 (Công ty TNHH Bảo hiểm Nhân thọ)', 'GOOGLE', 'google-sub-rec-org19', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)', N'Công nghệ thông tin / AI / Bán dẫn', N'TP. Hồ Chí Minh', 'http://www.cathaylife.com.vn', N'Đơn vị đối tác OJT chính thức (#19/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ thông tin / AI / Bán dẫn.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Email = 'recruiter.org19@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #19', 'recruiter.org19@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND acc.Email = 'recruiter.org19@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Email = 'interviewer.org19@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #19', 'interviewer.org19@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org20@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org20@ojt-partner.vn', N'HR Partner #20 (Công ty Bất động sản Prime Rea)', 'GOOGLE', 'google-sub-rec-org20', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Bất động sản Prime Real Estate')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Bất động sản Prime Real Estate', N'bất động sản và giáo dục.', N'TP. Hồ Chí Minh', 'https://qhdn-', N'Đơn vị đối tác OJT chính thức (#20/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực bất động sản và giáo dục..', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND m.Email = 'recruiter.org20@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #20', 'recruiter.org20@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND acc.Email = 'recruiter.org20@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND m.Email = 'interviewer.org20@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #20', 'interviewer.org20@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org21@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org21@ojt-partner.vn', N'HR Partner #21 (CTY TNHH TRUYỀN THÔNG HELIOS T)', 'GOOGLE', 'google-sub-rec-org21', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT', N'Helios Talent hoạt động trong lĩnh vực truyền thông / dịch vụ', N'97A Bình Thới – phường Phú Thọ TP.HCM ( Quận 11 cũ', 'https://www.facebook.com/helios.talents', N'Đơn vị đối tác OJT chính thức (#21/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Helios Talent hoạt động trong lĩnh vực truyền thông / dịch vụ.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Email = 'recruiter.org21@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #21', 'recruiter.org21@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND acc.Email = 'recruiter.org21@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Email = 'interviewer.org21@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #21', 'interviewer.org21@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org22@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org22@ojt-partner.vn', N'HR Partner #22 (CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT )', 'GOOGLE', 'google-sub-rec-org22', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU', N'BÁN LẺ', N'làm việc ● Số 379-381 Hai Bà Trưng, phường Võ Thị Sáu, Q.3', NULL, N'Đơn vị đối tác OJT chính thức (#22/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực BÁN LẺ.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Email = 'recruiter.org22@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #22', 'recruiter.org22@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND acc.Email = 'recruiter.org22@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Email = 'interviewer.org22@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #22', 'interviewer.org22@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org23@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org23@ojt-partner.vn', N'HR Partner #23 (Công Ty Cổ Phần Sài Gòn Lab)', 'GOOGLE', 'google-sub-rec-org23', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công Ty Cổ Phần Sài Gòn Lab', N'● Xuất bản, gia công phần mềm; Hoạt động dịch vụ công', N'28/61 Cư Xá Lữ Gia , phường 15, quận 11, Tp. HCM', 'https://www.saigonlab.edu.vn/', N'Đơn vị đối tác OJT chính thức (#23/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực ● Xuất bản, gia công phần mềm; Hoạt động dịch vụ công.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND m.Email = 'recruiter.org23@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #23', 'recruiter.org23@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND acc.Email = 'recruiter.org23@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND m.Email = 'interviewer.org23@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #23', 'interviewer.org23@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org24@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org24@ojt-partner.vn', N'HR Partner #24 (Công ty Cổ phần Dịch vụ Công n)', 'GOOGLE', 'google-sub-rec-org24', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT', N'Công nghệ Thông tin', N'Lô E2a-3 đường D1, Khu Công nghệ cao, Phường Tăng', 'https://hpt.vn/', N'Đơn vị đối tác OJT chính thức (#24/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ Thông tin.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Email = 'recruiter.org24@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #24', 'recruiter.org24@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND acc.Email = 'recruiter.org24@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Email = 'interviewer.org24@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #24', 'interviewer.org24@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org25@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org25@ojt-partner.vn', N'HR Partner #25 (PREMIER VILLAGE PHU QUOC RESOR)', 'GOOGLE', 'google-sub-rec-org25', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR', N'DỊCH VỤ NGHỈ DƯỠNG/ĂN UỐNG/GIẢI TRÍ', N'Mũi Ông Đội, phường An Thới, thành phố Phú Quốc', 'https://www.premiervillage-phuquoc.com/vi/', N'Đơn vị đối tác OJT chính thức (#25/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực DỊCH VỤ NGHỈ DƯỠNG/ĂN UỐNG/GIẢI TRÍ.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Email = 'recruiter.org25@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #25', 'recruiter.org25@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND acc.Email = 'recruiter.org25@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Email = 'interviewer.org25@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #25', 'interviewer.org25@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org26@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org26@ojt-partner.vn', N'HR Partner #26 (CÔNG TY TNHH GIẢI PHÁP VIỄN TH)', 'GOOGLE', 'google-sub-rec-org26', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN', N'Cung cấp các giải pháp realtime communication: audio/video', N'OJT', 'https://pitel.vn/', N'Đơn vị đối tác OJT chính thức (#26/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Cung cấp các giải pháp realtime communication: audio/video.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Email = 'recruiter.org26@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #26', 'recruiter.org26@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND acc.Email = 'recruiter.org26@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Email = 'interviewer.org26@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #26', 'interviewer.org26@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org27@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org27@ojt-partner.vn', N'HR Partner #27 (Công ty Cổ phần dịch vụ & Địa )', 'GOOGLE', 'google-sub-rec-org27', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc', N'Bất động sản', N'362 Ung Văn Khiêm, Phường 25, Quận Bình Thạnh,', 'https://datxanhmienbac.com.vn/', N'Đơn vị đối tác OJT chính thức (#27/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Bất động sản.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Email = 'recruiter.org27@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #27', 'recruiter.org27@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND acc.Email = 'recruiter.org27@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Email = 'interviewer.org27@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #27', 'interviewer.org27@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org28@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org28@ojt-partner.vn', N'HR Partner #28 (Công ty Thập Cốc Nông Lâm)', 'GOOGLE', 'google-sub-rec-org28', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Thập Cốc Nông Lâm')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Thập Cốc Nông Lâm', N'Công nghệ thông tin / AI / Bán dẫn', N'TP. Hồ Chí Minh', 'https://thapcocnonglam.com', N'Đơn vị đối tác OJT chính thức (#28/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ thông tin / AI / Bán dẫn.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND m.Email = 'recruiter.org28@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #28', 'recruiter.org28@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND acc.Email = 'recruiter.org28@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND m.Email = 'interviewer.org28@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #28', 'interviewer.org28@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org29@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org29@ojt-partner.vn', N'HR Partner #29 (CÔNG TY CỔ PHẦN GIÁO DỤC YOLA)', 'GOOGLE', 'google-sub-rec-org29', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA', N'Giảng dạy tiếng Anh', N'Trụ sở chính:', 'https://yola.vn/', N'Đơn vị đối tác OJT chính thức (#29/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giảng dạy tiếng Anh.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Email = 'recruiter.org29@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #29', 'recruiter.org29@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND acc.Email = 'recruiter.org29@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Email = 'interviewer.org29@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #29', 'interviewer.org29@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org30@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org30@ojt-partner.vn', N'HR Partner #30 (CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁ)', 'GOOGLE', 'google-sub-rec-org30', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ', N'Công nghệ Giáo dục Edtech', N'152 Điện Biên Phủ, Phường 25, Bình Thạnh, Thành phố Hồ Chí', NULL, N'Đơn vị đối tác OJT chính thức (#30/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ Giáo dục Edtech.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Email = 'recruiter.org30@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #30', 'recruiter.org30@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND acc.Email = 'recruiter.org30@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Email = 'interviewer.org30@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #30', 'interviewer.org30@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org31@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org31@ojt-partner.vn', N'HR Partner #31 (Ohdzee Studio)', 'GOOGLE', 'google-sub-rec-org31', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Ohdzee Studio')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Ohdzee Studio', N'Xây dựng thương hiệu, thiết kế nhận dạng thương hiệu,', N'704 Phạm Văn Thuận, Tam Hiệp, Biên Hoà, Đồng Nai.', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#31/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Xây dựng thương hiệu, thiết kế nhận dạng thương hiệu,.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND m.Email = 'recruiter.org31@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #31', 'recruiter.org31@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Ohdzee Studio' AND acc.Email = 'recruiter.org31@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND m.Email = 'interviewer.org31@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #31', 'interviewer.org31@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ohdzee Studio';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org32@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org32@ojt-partner.vn', N'HR Partner #32 (TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM)', 'GOOGLE', 'google-sub-rec-org32', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM', N'Giới thiệu ngắn về DN Trung tâm Chuyển đổi số Thành phố Hồ Chí Minh là đơn vị', N'Số 06 Tú Xương, phường Xuân Hòa, Thành phố Hồ Chí Minh', 'https://dxcenter.hochiminhcity.gov.vn/', N'Đơn vị đối tác OJT chính thức (#32/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giới thiệu ngắn về DN Trung tâm Chuyển đổi số Thành phố Hồ Chí Minh là đơn vị.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Email = 'recruiter.org32@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #32', 'recruiter.org32@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND acc.Email = 'recruiter.org32@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Email = 'interviewer.org32@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #32', 'interviewer.org32@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org33@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org33@ojt-partner.vn', N'HR Partner #33 (CÔNG TY TNHH KV PRODUCTION)', 'GOOGLE', 'google-sub-rec-org33', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH KV PRODUCTION')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH KV PRODUCTION', N'Sản xuất quảng cáo và hoạt động truyền thông', N'OJT ● Studio & Office: số 9 đường 22, P. An Khánh, TP', 'http://KvProduction.vn', N'Đơn vị đối tác OJT chính thức (#33/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Sản xuất quảng cáo và hoạt động truyền thông.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND m.Email = 'recruiter.org33@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #33', 'recruiter.org33@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND acc.Email = 'recruiter.org33@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND m.Email = 'interviewer.org33@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #33', 'interviewer.org33@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org34@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org34@ojt-partner.vn', N'HR Partner #34 (CÔNG TY TNHH PICARE VIET NAM)', 'GOOGLE', 'google-sub-rec-org34', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH PICARE VIET NAM', N'Dược, mỹ phẩm', N'38/11 Nguyễn Giản Thanh, Phường Hòa Hưng, Thành phố Hồ', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#34/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Dược, mỹ phẩm.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND m.Email = 'recruiter.org34@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #34', 'recruiter.org34@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND acc.Email = 'recruiter.org34@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND m.Email = 'interviewer.org34@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #34', 'interviewer.org34@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org35@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org35@ojt-partner.vn', N'HR Partner #35 (CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC T)', 'GOOGLE', 'google-sub-rec-org35', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT', N'Quảng cáo trực tuyến', N'Lô L 29B-31B-33B, đường Tân Thuận, Phường Tân Thuận,', 'https://fptonline.net/', N'Đơn vị đối tác OJT chính thức (#35/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Quảng cáo trực tuyến.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Email = 'recruiter.org35@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #35', 'recruiter.org35@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND acc.Email = 'recruiter.org35@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Email = 'interviewer.org35@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #35', 'interviewer.org35@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org36@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org36@ojt-partner.vn', N'HR Partner #36 (CÔNG TY TNHH FPT IS)', 'GOOGLE', 'google-sub-rec-org36', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH FPT IS')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH FPT IS', N'Giải pháp phần mềm, Tích hợp hệ thống và Dịch vụ CNTT', N'FPT IS, Lô B3, Đường Sáng Tạo, Khu Chế xuất Tân Thuận,', 'http://www.fpt-is.com/', N'Đơn vị đối tác OJT chính thức (#36/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giải pháp phần mềm, Tích hợp hệ thống và Dịch vụ CNTT.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND m.Email = 'recruiter.org36@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #36', 'recruiter.org36@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND acc.Email = 'recruiter.org36@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND m.Email = 'interviewer.org36@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #36', 'interviewer.org36@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org37@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org37@ojt-partner.vn', N'HR Partner #37 (CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘN)', 'GOOGLE', 'google-sub-rec-org37', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN', N'Tư vấn, môi giới, đấu giá bất động sản, đấu giá quyền sử dụng', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#37/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Tư vấn, môi giới, đấu giá bất động sản, đấu giá quyền sử dụng.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Email = 'recruiter.org37@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #37', 'recruiter.org37@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND acc.Email = 'recruiter.org37@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Email = 'interviewer.org37@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #37', 'interviewer.org37@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org38@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org38@ojt-partner.vn', N'HR Partner #38 (Công ty TNHH TKHS Tiếp Vận Toà)', 'GOOGLE', 'google-sub-rec-org38', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)', N'Dịch vụ logistics', N'80/2 Yên Thế, Phường 2, Quận Tân Bình, Thành phố Hồ Chí', 'https://tkhsgroup.com/', N'Đơn vị đối tác OJT chính thức (#38/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Dịch vụ logistics.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Email = 'recruiter.org38@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #38', 'recruiter.org38@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND acc.Email = 'recruiter.org38@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Email = 'interviewer.org38@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #38', 'interviewer.org38@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org39@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org39@ojt-partner.vn', N'HR Partner #39 (Công ty TNHH Pick Up)', 'GOOGLE', 'google-sub-rec-org39', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH Pick Up')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH Pick Up', N'Thiết kế, Sản xuất Video, Quảng Cáo, Marketing Kỹ thuật số', N'178 Đ. D, Khu Đô Thị Lakeview City, Bình Trưng, Hồ Chí Minh', 'https://pickupcreative.com/', N'Đơn vị đối tác OJT chính thức (#39/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Thiết kế, Sản xuất Video, Quảng Cáo, Marketing Kỹ thuật số.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND m.Email = 'recruiter.org39@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #39', 'recruiter.org39@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND acc.Email = 'recruiter.org39@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND m.Email = 'interviewer.org39@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #39', 'interviewer.org39@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Pick Up';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org40@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org40@ojt-partner.vn', N'HR Partner #40 (CÔNG TY TNHH MTV ỨNG DỤNG CÔNG)', 'GOOGLE', 'google-sub-rec-org40', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN', N'kinh Công nghệ thông tin, Truyền thông số, Viễn thông, Sản xuất In 3D', N'- Alta Media: 86/33 Âu Cơ, Phường Tân Hòa, TP. HCM (Cổng mới:', 'http://altamedia.vn/', N'Đơn vị đối tác OJT chính thức (#40/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực kinh Công nghệ thông tin, Truyền thông số, Viễn thông, Sản xuất In 3D.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Email = 'recruiter.org40@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #40', 'recruiter.org40@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND acc.Email = 'recruiter.org40@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Email = 'interviewer.org40@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #40', 'interviewer.org40@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org41@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org41@ojt-partner.vn', N'HR Partner #41 (CÔNG TY TNHH QUINGROUP)', 'GOOGLE', 'google-sub-rec-org41', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH QUINGROUP')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH QUINGROUP', N'Công nghệ, Digital Marketing, Truyền thông, Kinh doanh, Công nghệ Bất', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường Long Bình, TP', 'https://www.quingroup.vn/vi', N'Đơn vị đối tác OJT chính thức (#41/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ, Digital Marketing, Truyền thông, Kinh doanh, Công nghệ Bất.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND m.Email = 'recruiter.org41@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #41', 'recruiter.org41@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND acc.Email = 'recruiter.org41@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND m.Email = 'interviewer.org41@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #41', 'interviewer.org41@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org42@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org42@ojt-partner.vn', N'HR Partner #42 (RECS Lab)', 'GOOGLE', 'google-sub-rec-org42', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'RECS Lab')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'RECS Lab', N'Giới thiệu ngắn về DN RECS Lab là phòng thí nghiệm tại Trường Đại học FPT', N'Website', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#42/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Giới thiệu ngắn về DN RECS Lab là phòng thí nghiệm tại Trường Đại học FPT.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'RECS Lab' AND m.Email = 'recruiter.org42@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #42', 'recruiter.org42@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'RECS Lab' AND acc.Email = 'recruiter.org42@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'RECS Lab' AND m.Email = 'interviewer.org42@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #42', 'interviewer.org42@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'RECS Lab';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org43@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org43@ojt-partner.vn', N'HR Partner #43 (Công ty Cổ phần Chứng khoán SS)', 'GOOGLE', 'google-sub-rec-org43', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Cổ phần Chứng khoán SSI')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty Cổ phần Chứng khoán SSI', N'Dịch vụ chứng khoán và tài chính; môi giới chứng', N'208 Nguyễn Hữu Cảnh, Vinhome Tân Cảng, Thạnh Mỹ', 'https://www.ssi.com.vn/', N'Đơn vị đối tác OJT chính thức (#43/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Dịch vụ chứng khoán và tài chính; môi giới chứng.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND m.Email = 'recruiter.org43@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #43', 'recruiter.org43@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND acc.Email = 'recruiter.org43@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND m.Email = 'interviewer.org43@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #43', 'interviewer.org43@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org44@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org44@ojt-partner.vn', N'HR Partner #44 (NGÂN HÀNG TMCP NAM Á)', 'GOOGLE', 'google-sub-rec-org44', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'NGÂN HÀNG TMCP NAM Á')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'NGÂN HÀNG TMCP NAM Á', N'TÀI CHÍNH – NGÂN HÀNG', N'NAM A BANK – CHI NHÁNH THỦ ĐỨC', 'https://www.namabank.com.vn', N'Đơn vị đối tác OJT chính thức (#44/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực TÀI CHÍNH – NGÂN HÀNG.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND m.Email = 'recruiter.org44@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #44', 'recruiter.org44@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND acc.Email = 'recruiter.org44@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND m.Email = 'interviewer.org44@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #44', 'interviewer.org44@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org45@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org45@ojt-partner.vn', N'HR Partner #45 (Công ty TNHH Digitalcare.vn)', 'GOOGLE', 'google-sub-rec-org45', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH Digitalcare.vn')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH Digitalcare.vn', N'Dịch vụ Digital Marketing', N'205/14 Cách Mạng Tháng 8, Phường Bàn Cờ, TP Hồ Chí Minh', 'https://digitalcare.vn/', N'Đơn vị đối tác OJT chính thức (#45/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Dịch vụ Digital Marketing.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND m.Email = 'recruiter.org45@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #45', 'recruiter.org45@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND acc.Email = 'recruiter.org45@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND m.Email = 'interviewer.org45@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #45', 'interviewer.org45@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org46@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org46@ojt-partner.vn', N'HR Partner #46 (HCL GUVI - Chương trình Vi mạc)', 'GOOGLE', 'google-sub-rec-org46', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)', N'dịch', N'Tầng 23 (Unit 2) & Tầng 24,', NULL, N'Đơn vị đối tác OJT chính thức (#46/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực dịch.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Email = 'recruiter.org46@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #46', 'recruiter.org46@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND acc.Email = 'recruiter.org46@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Email = 'interviewer.org46@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #46', 'interviewer.org46@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org47@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org47@ojt-partner.vn', N'HR Partner #47 (CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠ)', 'GOOGLE', 'google-sub-rec-org47', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P', N'Thương mại Dịch vụ và Giải trí', N'OJT 32 Đường số 82, Phường Cát Lái, Thành phố Hồ Chí Minh,', NULL, N'Đơn vị đối tác OJT chính thức (#47/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Thương mại Dịch vụ và Giải trí.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Email = 'recruiter.org47@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #47', 'recruiter.org47@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND acc.Email = 'recruiter.org47@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Email = 'interviewer.org47@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #47', 'interviewer.org47@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org48@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org48@ojt-partner.vn', N'HR Partner #48 (HyperDataLab)', 'GOOGLE', 'google-sub-rec-org48', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'HyperDataLab')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'HyperDataLab', N'Công nghệ thông tin, nghiên cứu và phát triển công nghệ, AI, dữ liệu, giáo', N'Nhà Văn hóa Sinh viên TP.HCM, số 01 Lưu Hữu Phước, phường Đông', 'https://qhdn-hcmuni.fpt.edu.vn/', N'Đơn vị đối tác OJT chính thức (#48/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực Công nghệ thông tin, nghiên cứu và phát triển công nghệ, AI, dữ liệu, giáo.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'HyperDataLab' AND m.Email = 'recruiter.org48@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #48', 'recruiter.org48@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'HyperDataLab' AND acc.Email = 'recruiter.org48@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'HyperDataLab' AND m.Email = 'interviewer.org48@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, NULL, N'Technical Mentor #48', 'interviewer.org48@ojt-partner.vn', N'Senior Mentor / Interviewer', 'INTERVIEWER', 1
    FROM dbo.Organization org WHERE org.Organization_Name = N'HyperDataLab';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org49@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org49@ojt-partner.vn', N'HR Partner #49 (CÔNG TY TNHH RIGEL TECH)', 'GOOGLE', 'google-sub-rec-org49', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY TNHH RIGEL TECH')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY TNHH RIGEL TECH', N'• Phát triển phần mềm và ứng dụng Web/Mobile.', N'Văn phòng Công ty TNHH RIGEL TECH tại Vườn Ươm Doanh Nghiệp', NULL, N'Đơn vị đối tác OJT chính thức (#49/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực • Phát triển phần mềm và ứng dụng Web/Mobile..', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND m.Email = 'recruiter.org49@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #49', 'recruiter.org49@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND acc.Email = 'recruiter.org49@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org50@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org50@ojt-partner.vn', N'HR Partner #50 (CÔNG TY CỔ PHẦN VIET DYNAMIC)', 'GOOGLE', 'google-sub-rec-org50', 'RECRUITER', 'ACTIVE');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'CÔNG TY CỔ PHẦN VIET DYNAMIC', N'- Cung cấp giải pháp, thiết kế, chế tạo máy, lắp đặt máy', N'Lô E2-B4, đường D1, Khu Công nghệ cao, Phường Tăng', NULL, N'Đơn vị đối tác OJT chính thức (#50/50 theo danh sách P. QHDN FPTU HCM) hoạt động trong lĩnh vực - Cung cấp giải pháp, thiết kế, chế tạo máy, lắp đặt máy.', 'APPROVED', @AdminId2, '2026-11-15T09:00:00', NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND m.Email = 'recruiter.org50@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #50', 'recruiter.org50@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND acc.Email = 'recruiter.org50@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org51@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org51@ojt-partner.vn', N'HR Partner #51 (Công ty TNHH Giải pháp Số Demo)', 'GOOGLE', 'google-sub-rec-org51', 'RECRUITER', 'PENDING');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH Giải pháp Số Demo (Chờ duyệt)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH Giải pháp Số Demo (Chờ duyệt)', N'Công nghệ thông tin', N'Quận 1, TP. Hồ Chí Minh', 'https://example.org', N'Đơn vị đăng ký mới chờ Admin P. QHDN phê duyệt (test AD-01 / UC-30).', 'PENDING', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Giải pháp Số Demo (Chờ duyệt)' AND m.Email = 'recruiter.org51@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #51', 'recruiter.org51@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH Giải pháp Số Demo (Chờ duyệt)' AND acc.Email = 'recruiter.org51@ojt-partner.vn';
END
IF NOT EXISTS (SELECT 1 FROM dbo.Account WHERE Email = 'recruiter.org52@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.Account (Email, Display_Name, Login_Provider, External_Subject_ID, Account_Role, Account_Status)
    VALUES ('recruiter.org52@ojt-partner.vn', N'HR Partner #52 (Công ty TNHH Thử nghiệm Từ chố)', 'GOOGLE', 'google-sub-rec-org52', 'RECRUITER', 'LOCKED');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty TNHH Thử nghiệm Từ chối (Rejected)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Approved_By_Account_ID, Approved_At, Rejection_Reason)
    VALUES (N'Công ty TNHH Thử nghiệm Từ chối (Rejected)', N'Thương mại điện tử', N'Quận 3, TP. Hồ Chí Minh', NULL, N'Hồ sơ đăng ký không đủ thông tin pháp lý (test AD-01 REJECTED).', 'REJECTED', @AdminId2, '2026-11-15T09:00:00', N'Thiếu giấy phép kinh doanh hợp lệ.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.OrganizationMember m JOIN dbo.Organization org ON org.Organization_ID = m.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Thử nghiệm Từ chối (Rejected)' AND m.Email = 'recruiter.org52@ojt-partner.vn')
BEGIN
    INSERT INTO dbo.OrganizationMember (Organization_ID, Account_ID, Full_Name, Email, Job_Title, Member_Role, Is_Active)
    SELECT org.Organization_ID, acc.Account_ID, N'Đại diện Tuyển dụng #52', 'recruiter.org52@ojt-partner.vn', N'HR / Talent Acquisition', 'OWNER', 1
    FROM dbo.Organization org CROSS JOIN dbo.Account acc WHERE org.Organization_Name = N'Công ty TNHH Thử nghiệm Từ chối (Rejected)' AND acc.Email = 'recruiter.org52@ojt-partner.vn';
END
GO

-- -----------------------------------------------------------------------------
-- 3. 62 TermEnrollments (52 SP2027 + 10 FA2026) & 60 CVs + CV_Skill
-- -----------------------------------------------------------------------------
DECLARE @Sp27 INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');
DECLARE @Fa26 INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'FA2026');
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180001' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180001';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180001' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180001';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180001_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180001_NGUYỄN VĂN AN.pdf', 'smartojt/cvs/sp2027/se180001_v1.pdf', 362345, 'application/pdf', 'vec-cv-se180001-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180001';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180001_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180001_NGUYỄN VĂN AN.pdf', 'smartojt/cvs/sp2027/se180001_v2.pdf', 412345, 'application/pdf', 'vec-cv-se180001-v2' FROM dbo.StudentProfile WHERE Student_Code = 'SE180001';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180002' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180002';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180002' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180002';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180002_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180002_TRẦN THỊ BÌNH.pdf', 'smartojt/cvs/sp2027/ai180002_v1.pdf', 374690, 'application/pdf', 'vec-cv-ai180002-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180002';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180002_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180002_TRẦN THỊ BÌNH.pdf', 'smartojt/cvs/sp2027/ai180002_v2.pdf', 424690, 'application/pdf', 'vec-cv-ai180002-v2' FROM dbo.StudentProfile WHERE Student_Code = 'AI180002';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180003' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180003';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180003' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180003';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180003_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180003_LÊ MINH CƯỜNG.pdf', 'smartojt/cvs/sp2027/se180003_v1.pdf', 387035, 'application/pdf', 'vec-cv-se180003-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180003';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180003_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180003_LÊ MINH CƯỜNG.pdf', 'smartojt/cvs/sp2027/se180003_v2.pdf', 437035, 'application/pdf', 'vec-cv-se180003-v2' FROM dbo.StudentProfile WHERE Student_Code = 'SE180003';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180004' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180004';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180004' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180004';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180004_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180004_PHẠM QUỐC DŨNG.pdf', 'smartojt/cvs/sp2027/ia180004_v1.pdf', 399380, 'application/pdf', 'vec-cv-ia180004-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180004';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180004_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180004_PHẠM QUỐC DŨNG.pdf', 'smartojt/cvs/sp2027/ia180004_v2.pdf', 449380, 'application/pdf', 'vec-cv-ia180004-v2' FROM dbo.StudentProfile WHERE Student_Code = 'IA180004';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180005' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180005';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180005' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180005';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180005_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180005_NGUYỄN THỊ HOA.pdf', 'smartojt/cvs/sp2027/gd180005_v1.pdf', 411725, 'application/pdf', 'vec-cv-gd180005-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180005';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180005_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180005_NGUYỄN THỊ HOA.pdf', 'smartojt/cvs/sp2027/gd180005_v2.pdf', 461725, 'application/pdf', 'vec-cv-gd180005-v2' FROM dbo.StudentProfile WHERE Student_Code = 'GD180005';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180006' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180006';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180006' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180006';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180006_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180006_LÊ HOÀNG CƯỜNG.pdf', 'smartojt/cvs/sp2027/mc180006_v1.pdf', 424070, 'application/pdf', 'vec-cv-mc180006-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180006';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180006_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180006_LÊ HOÀNG CƯỜNG.pdf', 'smartojt/cvs/sp2027/mc180006_v2.pdf', 474070, 'application/pdf', 'vec-cv-mc180006-v2' FROM dbo.StudentProfile WHERE Student_Code = 'MC180006';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180007' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180007';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180007' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180007';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180007_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180007_HUỲNH XUÂN HIẾU.pdf', 'smartojt/cvs/sp2027/ib180007_v1.pdf', 436415, 'application/pdf', 'vec-cv-ib180007-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180007';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180007_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180007_HUỲNH XUÂN HIẾU.pdf', 'smartojt/cvs/sp2027/ib180007_v2.pdf', 486415, 'application/pdf', 'vec-cv-ib180007-v2' FROM dbo.StudentProfile WHERE Student_Code = 'IB180007';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180008' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180008';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180008' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180008';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180008_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180008_VÕ THANH LINH.pdf', 'smartojt/cvs/sp2027/jp180008_v1.pdf', 448760, 'application/pdf', 'vec-cv-jp180008-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180008';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180008_v2.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180008_VÕ THANH LINH.pdf', 'smartojt/cvs/sp2027/jp180008_v2.pdf', 498760, 'application/pdf', 'vec-cv-jp180008-v2' FROM dbo.StudentProfile WHERE Student_Code = 'JP180008';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180009' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180009';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180009' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180009';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180009_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180009_ĐỖ THẾ NHẬT.pdf', 'smartojt/cvs/sp2027/se180009_v1.pdf', 461105, 'application/pdf', 'vec-cv-se180009-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180009';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180010' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180010';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180010' AND te.Ojt_Term_ID = @Fa26)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Fa26, NULL, 'ELIGIBLE', 1, N'Dữ liệu kỳ trước FA2026 (hoãn sang SP2027).', '2026-08-10T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180010';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180010_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180010_DƯƠNG MINH THẢO.pdf', 'smartojt/cvs/sp2027/ai180010_v1.pdf', 473450, 'application/pdf', 'vec-cv-ai180010-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180010';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180011' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180011';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180011_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180011_TRẦN GIA TUẤN.pdf', 'smartojt/cvs/sp2027/ia180011_v1.pdf', 485795, 'application/pdf', 'vec-cv-ia180011-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180011';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180012' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180012';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180012_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180012_HOÀNG VĂN DƯƠNG.pdf', 'smartojt/cvs/sp2027/is180012_v1.pdf', 498140, 'application/pdf', 'vec-cv-is180012-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180012';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180013' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180013';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180013_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180013_VŨ NGỌC HÙNG.pdf', 'smartojt/cvs/sp2027/gd180013_v1.pdf', 510485, 'application/pdf', 'vec-cv-gd180013-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180013';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180014' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180014';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180014_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180014_BÙI KỲ MINH.pdf', 'smartojt/cvs/sp2027/mc180014_v1.pdf', 522830, 'application/pdf', 'vec-cv-mc180014-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180014';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180015' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180015';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180015_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180015_NGÔ QUỐC PHÚC.pdf', 'smartojt/cvs/sp2027/ib180015_v1.pdf', 535175, 'application/pdf', 'vec-cv-ib180015-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180015';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180016' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180016';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180016_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180016_NGUYỄN ANH THƯ.pdf', 'smartojt/cvs/sp2027/jp180016_v1.pdf', 547520, 'application/pdf', 'vec-cv-jp180016-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180016';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180017' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180017';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180017_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180017_PHẠM THỊ VY.pdf', 'smartojt/cvs/sp2027/se180017_v1.pdf', 559865, 'application/pdf', 'vec-cv-se180017-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180017';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180018' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180018';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180018_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180018_PHAN HOÀNG HÀ.pdf', 'smartojt/cvs/sp2027/ai180018_v1.pdf', 572210, 'application/pdf', 'vec-cv-ai180018-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180018';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180019' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180019';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180019_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180019_ĐẶNG XUÂN KHANH.pdf', 'smartojt/cvs/sp2027/ia180019_v1.pdf', 584555, 'application/pdf', 'vec-cv-ia180019-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180019';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180020' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180020';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180020_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180020_HỒ THANH NAM.pdf', 'smartojt/cvs/sp2027/is180020_v1.pdf', 596900, 'application/pdf', 'vec-cv-is180020-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180020';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180021' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180021';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180021_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180021_LÝ THẾ QUỲNH.pdf', 'smartojt/cvs/sp2027/gd180021_v1.pdf', 609245, 'application/pdf', 'vec-cv-gd180021-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180021';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180022' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180022';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180022_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180022_LÊ MINH TRÍ.pdf', 'smartojt/cvs/sp2027/mc180022_v1.pdf', 621590, 'application/pdf', 'vec-cv-mc180022-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180022';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180023' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180023';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180023_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180023_HUỲNH GIA BÌNH.pdf', 'smartojt/cvs/sp2027/ib180023_v1.pdf', 633935, 'application/pdf', 'vec-cv-ib180023-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180023';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180024' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180024';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180024_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180024_VÕ VĂN HÂN.pdf', 'smartojt/cvs/sp2027/jp180024_v1.pdf', 646280, 'application/pdf', 'vec-cv-jp180024-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180024';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180025' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180025';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180025_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180025_ĐỖ NGỌC KHÔI.pdf', 'smartojt/cvs/sp2027/se180025_v1.pdf', 658625, 'application/pdf', 'vec-cv-se180025-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180025';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180026' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180026';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180026_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180026_DƯƠNG KỲ NHI.pdf', 'smartojt/cvs/sp2027/ai180026_v1.pdf', 670970, 'application/pdf', 'vec-cv-ai180026-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180026';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180027' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180027';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180027_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180027_TRẦN QUỐC TÂM.pdf', 'smartojt/cvs/sp2027/ia180027_v1.pdf', 683315, 'application/pdf', 'vec-cv-ia180027-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180027';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180028' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180028';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180028_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180028_HOÀNG ANH TÚ.pdf', 'smartojt/cvs/sp2027/is180028_v1.pdf', 695660, 'application/pdf', 'vec-cv-is180028-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180028';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180029' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180029';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180029_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180029_VŨ THỊ DŨNG.pdf', 'smartojt/cvs/sp2027/gd180029_v1.pdf', 708005, 'application/pdf', 'vec-cv-gd180029-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180029';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180030' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180030';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180030_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180030_BÙI HOÀNG HOA.pdf', 'smartojt/cvs/sp2027/mc180030_v1.pdf', 720350, 'application/pdf', 'vec-cv-mc180030-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180030';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180031' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180031';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180031_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180031_NGÔ XUÂN LONG.pdf', 'smartojt/cvs/sp2027/ib180031_v1.pdf', 732695, 'application/pdf', 'vec-cv-ib180031-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180031';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180032' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180032';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180032_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180032_NGUYỄN THANH PHONG.pdf', 'smartojt/cvs/sp2027/jp180032_v1.pdf', 745040, 'application/pdf', 'vec-cv-jp180032-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180032';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180033' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180033';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180033_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180033_PHẠM THẾ THỊNH.pdf', 'smartojt/cvs/sp2027/se180033_v1.pdf', 757385, 'application/pdf', 'vec-cv-se180033-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180033';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180034' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180034';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180034_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180034_PHAN MINH TÙNG.pdf', 'smartojt/cvs/sp2027/ai180034_v1.pdf', 769730, 'application/pdf', 'vec-cv-ai180034-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180034';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180035' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180035';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180035_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180035_ĐẶNG GIA GIANG.pdf', 'smartojt/cvs/sp2027/ia180035_v1.pdf', 782075, 'application/pdf', 'vec-cv-ia180035-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180035';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180036' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180036';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180036_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180036_HỒ VĂN HUY.pdf', 'smartojt/cvs/sp2027/is180036_v1.pdf', 794420, 'application/pdf', 'vec-cv-is180036-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180036';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180037' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180037';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180037_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180037_LÝ NGỌC MY.pdf', 'smartojt/cvs/sp2027/gd180037_v1.pdf', 806765, 'application/pdf', 'vec-cv-gd180037-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180037';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180038' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ACTIVE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180038';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180038_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180038_LÊ KỲ QUÂN.pdf', 'smartojt/cvs/sp2027/mc180038_v1.pdf', 819110, 'application/pdf', 'vec-cv-mc180038-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180038';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180039' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180039';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180039_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180039_HUỲNH QUỐC TRANG.pdf', 'smartojt/cvs/sp2027/ib180039_v1.pdf', 831455, 'application/pdf', 'vec-cv-ib180039-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180039';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180040' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180040';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180040_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180040_VÕ ANH AN.pdf', 'smartojt/cvs/sp2027/jp180040_v1.pdf', 843800, 'application/pdf', 'vec-cv-jp180040-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180040';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180041' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180041';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180041_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180041_ĐỖ THỊ HẢI.pdf', 'smartojt/cvs/sp2027/se180041_v1.pdf', 856145, 'application/pdf', 'vec-cv-se180041-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180041';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180042' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180042';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180042_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180042_DƯƠNG HOÀNG KHOA.pdf', 'smartojt/cvs/sp2027/ai180042_v1.pdf', 868490, 'application/pdf', 'vec-cv-ai180042-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180042';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180043' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180043';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180043_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180043_TRẦN XUÂN NGÂN.pdf', 'smartojt/cvs/sp2027/ia180043_v1.pdf', 880835, 'application/pdf', 'vec-cv-ia180043-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180043';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180044' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180044';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180044_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180044_HOÀNG THANH SƠN.pdf', 'smartojt/cvs/sp2027/is180044_v1.pdf', 893180, 'application/pdf', 'vec-cv-is180044-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180044';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180045' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'ELIGIBLE', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'GD180045';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/gd180045_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'GD180045_VŨ THẾ TRUNG.pdf', 'smartojt/cvs/sp2027/gd180045_v1.pdf', 905525, 'application/pdf', 'vec-cv-gd180045-v1' FROM dbo.StudentProfile WHERE Student_Code = 'GD180045';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180046' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'AWAITING_ASSIGNMENT', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'MC180046';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/mc180046_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'MC180046_BÙI MINH CƯỜNG.pdf', 'smartojt/cvs/sp2027/mc180046_v1.pdf', 917870, 'application/pdf', 'vec-cv-mc180046-v1' FROM dbo.StudentProfile WHERE Student_Code = 'MC180046';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180047' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'AWAITING_ASSIGNMENT', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IB180047';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ib180047_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IB180047_NGÔ GIA HIẾU.pdf', 'smartojt/cvs/sp2027/ib180047_v1.pdf', 930215, 'application/pdf', 'vec-cv-ib180047-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IB180047';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180048' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'AWAITING_ASSIGNMENT', 1, N'Đủ điều kiện tham gia OJT SP2027.', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'JP180048';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/jp180048_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'JP180048_NGUYỄN VĂN LINH.pdf', 'smartojt/cvs/sp2027/jp180048_v1.pdf', 942560, 'application/pdf', 'vec-cv-jp180048-v1' FROM dbo.StudentProfile WHERE Student_Code = 'JP180048';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180049' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'INELIGIBLE', 0, N'Chưa đạt 90% tín chỉ chuyên môn (BR-10).', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'SE180049';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/se180049_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'SE180049_PHẠM NGỌC NHẬT.pdf', 'smartojt/cvs/sp2027/se180049_v1.pdf', 954905, 'application/pdf', 'vec-cv-se180049-v1' FROM dbo.StudentProfile WHERE Student_Code = 'SE180049';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180050' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'INELIGIBLE', 0, N'Chưa đạt 90% tín chỉ chuyên môn (BR-10).', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'AI180050';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ai180050_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'AI180050_PHAN KỲ THẢO.pdf', 'smartojt/cvs/sp2027/ai180050_v1.pdf', 967250, 'application/pdf', 'vec-cv-ai180050-v1' FROM dbo.StudentProfile WHERE Student_Code = 'AI180050';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180051' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'INELIGIBLE', 0, N'Chưa đạt 90% tín chỉ chuyên môn (BR-10).', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IA180051';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/ia180051_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IA180051_ĐẶNG QUỐC TUẤN.pdf', 'smartojt/cvs/sp2027/ia180051_v1.pdf', 979595, 'application/pdf', 'vec-cv-ia180051-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IA180051';
END
IF NOT EXISTS (SELECT 1 FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180052' AND te.Ojt_Term_ID = @Sp27)
BEGIN
    INSERT INTO dbo.TermEnrollment (Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID, Enrollment_Status, Has_Attended_Orientation, Eligibility_Note, Eligibility_Synced_At)
    SELECT Student_Profile_ID, @Sp27, NULL, 'INELIGIBLE', 0, N'Chưa đạt 90% tín chỉ chuyên môn (BR-10).', '2026-11-18T10:00:00' FROM dbo.StudentProfile WHERE Student_Code = 'IS180052';
END
IF NOT EXISTS (SELECT 1 FROM dbo.CV WHERE Storage_Path = 'smartojt/cvs/sp2027/is180052_v1.pdf')
BEGIN
    INSERT INTO dbo.CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID)
    SELECT Student_Profile_ID, N'IS180052_HỒ ANH DƯƠNG.pdf', 'smartojt/cvs/sp2027/is180052_v1.pdf', 991940, 'application/pdf', 'vec-cv-is180052-v1' FROM dbo.StudentProfile WHERE Student_Code = 'IS180052';
END

INSERT INTO dbo.CV_Skill (CV_ID, Skill_ID, Extraction_Method)
SELECT c.CV_ID, sk.Skill_ID, CASE WHEN c.CV_ID % 3 = 0 THEN 'MANUAL' ELSE 'AI_EXTRACTED' END
FROM dbo.CV c
JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID
JOIN dbo.Major m ON m.Major_ID = sp.Major_ID
JOIN dbo.Skill sk ON (
    (m.Major_Code = 'SE' AND sk.Skill_Name IN (N'C# / .NET', N'ASP.NET Core', N'React', N'SQL Server'))
 OR (m.Major_Code = 'AI' AND sk.Skill_Name IN (N'Python', N'PyTorch', N'Computer Vision', N'RAG / LLM'))
 OR (m.Major_Code = 'IA' AND sk.Skill_Name IN (N'Cybersecurity', N'Python', N'Docker'))
 OR (m.Major_Code = 'IS' AND sk.Skill_Name IN (N'SQL Server', N'Java', N'Communication'))
 OR (m.Major_Code = 'GD' AND sk.Skill_Name IN (N'UI/UX & Video Editing', N'Digital Marketing', N'Communication'))
 OR (m.Major_Code = 'MC' AND sk.Skill_Name IN (N'Digital Marketing', N'UI/UX & Video Editing', N'Communication'))
 OR (m.Major_Code = 'IB' AND sk.Skill_Name IN (N'Communication', N'Digital Marketing', N'English'))
 OR (m.Major_Code = 'JP' AND sk.Skill_Name IN (N'Japanese N3+', N'Communication', N'English'))
)
WHERE NOT EXISTS (SELECT 1 FROM dbo.CV_Skill x WHERE x.CV_ID = c.CV_ID AND x.Skill_ID = sk.Skill_ID);
GO

-- -----------------------------------------------------------------------------
-- 4. 100 JobPostings (2 vị trí / 50 DN thật) + JobPosting_Major + JobPosting_Skill
-- -----------------------------------------------------------------------------
DECLARE @TermSp27_2 INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'www.htv.com.vn. Website là nơi cập nhật thường xuyên, liên tục, chính', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #01', 'recruiter.org01@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'www.htv.com.vn. Website là nơi cập nhật thường xuyên, liên tục, chính', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #01', 'recruiter.org01@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 20, '2026-12-25T23:59:59', 'ONLINE', N'Đường D1, Khu Công Nghệ Cao, Phường Tân Phú, TP Thủ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #02', 'recruiter.org02@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONLINE', N'Đường D1, Khu Công Nghệ Cao, Phường Tân Phú, TP Thủ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #02', 'recruiter.org02@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PHẦN MỀM FPT HỒ CHÍ MINH' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONLINE', N'OJT Bãi Khem, An Thới, Đảo Phú Quốc, Tỉnh Kiên Giang', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #03', 'recruiter.org03@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONLINE', N'OJT Bãi Khem, An Thới, Đảo Phú Quốc, Tỉnh Kiên Giang', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #03', 'recruiter.org03@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'Tầng 3, Tòa nhà 136 – 138 Lê Thị Hồng Gấm, phường Bến', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #04', 'recruiter.org04@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'Tầng 3, Tòa nhà 136 – 138 Lê Thị Hồng Gấm, phường Bến', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #04', 'recruiter.org04@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán FPT – CN TPHCM' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'Phân hiệu Trường Đại học FPT tại TP.HCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #05', 'recruiter.org05@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'Phân hiệu Trường Đại học FPT tại TP.HCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #05', 'recruiter.org05@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONLINE', N'Phòng 701 - Trường Đại học FPT TP HCM', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #06', 'recruiter.org06@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONLINE', N'Phòng 701 - Trường Đại học FPT TP HCM', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #06', 'recruiter.org06@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Phòng Marketing & Tuyển sinh Online – FPTU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Marketing & Tuyển sinh Online – FPTU' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONLINE', N'OJT - CN Lê Văn Việt: A6-7-8 số 99, Lê Văn Việt', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #07', 'recruiter.org07@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONLINE', N'OJT - CN Lê Văn Việt: A6-7-8 số 99, Lê Văn Việt', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #07', 'recruiter.org07@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'làm việc Vinhomes Grand Park, TP. Thủ Đức, TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #08', 'recruiter.org08@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'làm việc Vinhomes Grand Park, TP. Thủ Đức, TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #08', 'recruiter.org08@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ AMAZING' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Trường Đại học FPT TP. HCM, Lô E2a-7 Đường D1, Khu', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #09', 'recruiter.org09@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Trường Đại học FPT TP. HCM, Lô E2a-7 Đường D1, Khu', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #09', 'recruiter.org09@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 30 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'AI-Cybersecurity (AIC) Lab, Phân hiệu Trường Đại học FPT tại TP. Hồ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.20, 30, N'HR Partner #10', 'recruiter.org10@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 30 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'AI-Cybersecurity (AIC) Lab, Phân hiệu Trường Đại học FPT tại TP. Hồ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 30, N'HR Partner #10', 'recruiter.org10@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AI-Cybersecurity (AIC) Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AI-Cybersecurity (AIC) Lab' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - AiTALAB', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'LB23, Thư viện FPTU, Campus Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #11', 'recruiter.org11@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'AiTALAB';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - AiTALAB', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'LB23, Thư viện FPTU, Campus Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #11', 'recruiter.org11@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'AiTALAB';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'235 Nguyễn Văn Cừ, phường Cầu Ông Lãnh, TP.Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #12', 'recruiter.org12@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'235 Nguyễn Văn Cừ, phường Cầu Ông Lãnh, TP.Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #12', 'recruiter.org12@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Khách sạn Nikko Sài Gòn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Khách sạn Nikko Sài Gòn' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'OJT', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #13', 'recruiter.org13@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'OJT', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #13', 'recruiter.org13@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONLINE', N'22 Veerasamy Road, Singapore', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #14', 'recruiter.org14@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONLINE', N'22 Veerasamy Road, Singapore', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #14', 'recruiter.org14@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Building System and Diagnostics Pte Ltd (BSD)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Building System and Diagnostics Pte Ltd (BSD)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONSITE', N'MCV Complex, Lô B7, Đường 19A, KCX Tân Thuận, P. Tân', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #15', 'recruiter.org15@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'MCV Complex, Lô B7, Đường 19A, KCX Tân Thuận, P. Tân', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #15', 'recruiter.org15@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'15A Nguyễn Trung Trực, p.Bình Lợi Trung, TPHCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #16', 'recruiter.org16@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'15A Nguyễn Trung Trực, p.Bình Lợi Trung, TPHCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #16', 'recruiter.org16@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH EASTBAY' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Số 122 Nguyễn Hoàng, Phường An Phú, Thành phố Thủ Đức,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #17', 'recruiter.org17@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Số 122 Nguyễn Hoàng, Phường An Phú, Thành phố Thủ Đức,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #17', 'recruiter.org17@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONLINE', N'OJT 26 Nguyễn Đình Khơi, phường 4, quận Tân Bình, TP. Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #18', 'recruiter.org18@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONLINE', N'OJT 26 Nguyễn Đình Khơi, phường 4, quận Tân Bình, TP. Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #18', 'recruiter.org18@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #19', 'recruiter.org19@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #19', 'recruiter.org19@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'HYBRID', N'TP. Hồ Chí Minh', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 36, N'HR Partner #20', 'recruiter.org20@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'HYBRID', N'TP. Hồ Chí Minh', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 36, N'HR Partner #20', 'recruiter.org20@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Bất động sản Prime Real Estate' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'97A Bình Thới – phường Phú Thọ TP.HCM ( Quận 11 cũ', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #21', 'recruiter.org21@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'97A Bình Thới – phường Phú Thọ TP.HCM ( Quận 11 cũ', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #21', 'recruiter.org21@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONLINE', N'làm việc ● Số 379-381 Hai Bà Trưng, phường Võ Thị Sáu, Q.3', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #22', 'recruiter.org22@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONLINE', N'làm việc ● Số 379-381 Hai Bà Trưng, phường Võ Thị Sáu, Q.3', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #22', 'recruiter.org22@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'HYBRID', N'28/61 Cư Xá Lữ Gia , phường 15, quận 11, Tp. HCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 36, N'HR Partner #23', 'recruiter.org23@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'HYBRID', N'28/61 Cư Xá Lữ Gia , phường 15, quận 11, Tp. HCM', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 36, N'HR Partner #23', 'recruiter.org23@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONLINE', N'Lô E2a-3 đường D1, Khu Công nghệ cao, Phường Tăng', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #24', 'recruiter.org24@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONLINE', N'Lô E2a-3 đường D1, Khu Công nghệ cao, Phường Tăng', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #24', 'recruiter.org24@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Mũi Ông Đội, phường An Thới, thành phố Phú Quốc', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #25', 'recruiter.org25@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Mũi Ông Đội, phường An Thới, thành phố Phú Quốc', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #25', 'recruiter.org25@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'OJT', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #26', 'recruiter.org26@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'OJT', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #26', 'recruiter.org26@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONLINE', N'362 Ung Văn Khiêm, Phường 25, Quận Bình Thạnh,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #27', 'recruiter.org27@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONLINE', N'362 Ung Văn Khiêm, Phường 25, Quận Bình Thạnh,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #27', 'recruiter.org27@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm', N'Giám sát an toàn hệ thống, phân tích log bảo mật và kiểm thử lỗ hổng ứng dụng web.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONLINE', N'TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #28', 'recruiter.org28@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm' AND m.Major_Code = 'IS'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm', N'Tổng hợp dữ liệu SQL, xây dựng báo cáo trực quan và hỗ trợ phân tích vận hành doanh nghiệp.', N'Sinh viên FPTU chuyên ngành IS, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONLINE', N'TP. Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #28', 'recruiter.org28@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND m.Major_Code = 'GD'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND m.Major_Code = 'IS'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'SQL Server'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'Java'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Data & BI Analyst Intern - Công ty Thập Cốc Nông Lâm' AND s.Skill_Name = N'C# / .NET'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONLINE', N'Trụ sở chính:', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #29', 'recruiter.org29@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONLINE', N'Trụ sở chính:', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #29', 'recruiter.org29@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'152 Điện Biên Phủ, Phường 25, Bình Thạnh, Thành phố Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #30', 'recruiter.org30@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONSITE', N'152 Điện Biên Phủ, Phường 25, Bình Thạnh, Thành phố Hồ Chí', 1, 2500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #30', 'recruiter.org30@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Ohdzee Studio', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONLINE', N'704 Phạm Văn Thuận, Tam Hiệp, Biên Hoà, Đồng Nai.', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #31', 'recruiter.org31@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ohdzee Studio';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Ohdzee Studio', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONLINE', N'704 Phạm Văn Thuận, Tam Hiệp, Biên Hoà, Đồng Nai.', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #31', 'recruiter.org31@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Ohdzee Studio';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ohdzee Studio' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'Số 06 Tú Xương, phường Xuân Hòa, Thành phố Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #32', 'recruiter.org32@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Số 06 Tú Xương, phường Xuân Hòa, Thành phố Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #32', 'recruiter.org32@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONLINE', N'OJT ● Studio & Office: số 9 đường 22, P. An Khánh, TP', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #33', 'recruiter.org33@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONLINE', N'OJT ● Studio & Office: số 9 đường 22, P. An Khánh, TP', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #33', 'recruiter.org33@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH KV PRODUCTION' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'38/11 Nguyễn Giản Thanh, Phường Hòa Hưng, Thành phố Hồ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #34', 'recruiter.org34@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'38/11 Nguyễn Giản Thanh, Phường Hòa Hưng, Thành phố Hồ', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #34', 'recruiter.org34@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH PICARE VIET NAM' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONLINE', N'Lô L 29B-31B-33B, đường Tân Thuận, Phường Tân Thuận,', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #35', 'recruiter.org35@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONLINE', N'Lô L 29B-31B-33B, đường Tân Thuận, Phường Tân Thuận,', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #35', 'recruiter.org35@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'FPT IS, Lô B3, Đường Sáng Tạo, Khu Chế xuất Tân Thuận,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #36', 'recruiter.org36@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'FPT IS, Lô B3, Đường Sáng Tạo, Khu Chế xuất Tân Thuận,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #36', 'recruiter.org36@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH FPT IS' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #37', 'recruiter.org37@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #37', 'recruiter.org37@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'80/2 Yên Thế, Phường 2, Quận Tân Bình, Thành phố Hồ Chí', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #38', 'recruiter.org38@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONSITE', N'80/2 Yên Thế, Phường 2, Quận Tân Bình, Thành phố Hồ Chí', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #38', 'recruiter.org38@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'HYBRID', N'178 Đ. D, Khu Đô Thị Lakeview City, Bình Trưng, Hồ Chí Minh', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 36, N'HR Partner #39', 'recruiter.org39@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Pick Up';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty TNHH Pick Up', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-01T23:59:59', 'HYBRID', N'178 Đ. D, Khu Đô Thị Lakeview City, Bình Trưng, Hồ Chí Minh', 1, 4000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 36, N'HR Partner #39', 'recruiter.org39@ojt-partner.vn', 'CLOSED', '2026-11-25T09:00:00', '2026-12-01T23:59:59'
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Pick Up';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Pick Up' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'- Alta Media: 86/33 Âu Cơ, Phường Tân Hòa, TP. HCM (Cổng mới:', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #40', 'recruiter.org40@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-01T23:59:59', 'ONSITE', N'- Alta Media: 86/33 Âu Cơ, Phường Tân Hòa, TP. HCM (Cổng mới:', 1, 4500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #40', 'recruiter.org40@ojt-partner.vn', 'CLOSED', '2026-11-25T09:00:00', '2026-12-01T23:59:59'
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH MTV ỨNG DỤNG CÔNG NGHỆ & TRUYỀN' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường Long Bình, TP', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #41', 'recruiter.org41@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-01T23:59:59', 'ONSITE', N'Số D2a-40, The Manhattan, Vinhomes Grand Park, Phường Long Bình, TP', 1, 5000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #41', 'recruiter.org41@ojt-partner.vn', 'CLOSED', '2026-11-25T09:00:00', '2026-12-01T23:59:59'
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH QUINGROUP' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - RECS Lab', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Website', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #42', 'recruiter.org42@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'RECS Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - RECS Lab' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - RECS Lab', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'Website', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #42', 'recruiter.org42@ojt-partner.vn', 'DRAFT', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'RECS Lab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'RECS Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - RECS Lab' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'208 Nguyễn Hữu Cảnh, Vinhome Tân Cảng, Thạnh Mỹ', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #43', 'recruiter.org43@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'208 Nguyễn Hữu Cảnh, Vinhome Tân Cảng, Thạnh Mỹ', 1, 3000000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #43', 'recruiter.org43@ojt-partner.vn', 'DRAFT', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Chứng khoán SSI' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 8, '2026-12-25T23:59:59', 'ONSITE', N'NAM A BANK – CHI NHÁNH THỦ ĐỨC', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #44', 'recruiter.org44@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'NAM A BANK – CHI NHÁNH THỦ ĐỨC', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #44', 'recruiter.org44@ojt-partner.vn', 'DRAFT', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'NGÂN HÀNG TMCP NAM Á' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP NAM Á' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 9, '2026-12-25T23:59:59', 'ONSITE', N'205/14 Cách Mạng Tháng 8, Phường Bàn Cờ, TP Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #45', 'recruiter.org45@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'ONSITE', N'205/14 Cách Mạng Tháng 8, Phường Bàn Cờ, TP Hồ Chí Minh', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 40, N'HR Partner #45', 'recruiter.org45@ojt-partner.vn', 'DRAFT', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty TNHH Digitalcare.vn' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 10, '2026-12-25T23:59:59', 'HYBRID', N'Tầng 23 (Unit 2) & Tầng 24,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 3.00, 36, N'HR Partner #46', 'recruiter.org46@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 36 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'HYBRID', N'Tầng 23 (Unit 2) & Tầng 24,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 36, N'HR Partner #46', 'recruiter.org46@ojt-partner.vn', 'PENDING_APPROVAL', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HCL GUVI - Chương trình Vi mạch Bán dẫn (HCLTech)' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 3, '2026-12-25T23:59:59', 'ONSITE', N'OJT 32 Đường số 82, Phường Cát Lái, Thành phố Hồ Chí Minh,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.50, 40, N'HR Partner #47', 'recruiter.org47@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'OJT 32 Đường số 82, Phường Cát Lái, Thành phố Hồ Chí Minh,', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #47', 'recruiter.org47@ojt-partner.vn', 'PENDING_APPROVAL', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - HyperDataLab', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 4, '2026-12-25T23:59:59', 'ONSITE', N'Nhà Văn hóa Sinh viên TP.HCM, số 01 Lưu Hữu Phước, phường Đông', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.60, 40, N'HR Partner #48', 'recruiter.org48@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'HyperDataLab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - HyperDataLab' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - HyperDataLab', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Nhà Văn hóa Sinh viên TP.HCM, số 01 Lưu Hữu Phước, phường Đông', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #48', 'recruiter.org48@ojt-partner.vn', 'PENDING_APPROVAL', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'HyperDataLab';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'HyperDataLab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - HyperDataLab' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 5, '2026-12-25T23:59:59', 'ONSITE', N'Văn phòng Công ty TNHH RIGEL TECH tại Vườn Ươm Doanh Nghiệp', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.70, 40, N'HR Partner #49', 'recruiter.org49@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Văn phòng Công ty TNHH RIGEL TECH tại Vườn Ươm Doanh Nghiệp', 0, NULL, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #49', 'recruiter.org49@ojt-partner.vn', 'PENDING_APPROVAL', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH RIGEL TECH' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC', N'Nghiên cứu, huấn luyện và đánh giá mô hình Computer Vision / Anomaly Detection trên dữ liệu thực tế.', N'Sinh viên FPTU chuyên ngành AI, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 6, '2026-12-25T23:59:59', 'ONSITE', N'Lô E2-B4, đường D1, Khu Công nghệ cao, Phường Tăng', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.80, 40, N'HR Partner #50', 'recruiter.org50@ojt-partner.vn', 'PUBLISHED', '2026-11-25T09:00:00', NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND m.Major_Code = 'AI'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'PyTorch'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'Computer Vision'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC')
BEGIN
    INSERT INTO dbo.JobPosting (Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text, Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount, English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Posting_Status, Published_At, Closed_At)
    SELECT org.Organization_ID, @TermSp27_2, N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC', N'Hỗ trợ cấu hình Docker, mạng nội bộ, rà soát bảo mật và tự động hóa kiểm tra an toàn thông tin.', N'Sinh viên FPTU chuyên ngành IA, đáp ứng tối thiểu 40 giờ/tuần.', N'Được hướng dẫn trực tiếp bởi mentor doanh nghiệp, đánh giá OJT 14 tuần.', 7, '2026-12-25T23:59:59', 'ONSITE', N'Lô E2-B4, đường D1, Khu Công nghệ cao, Phường Tăng', 1, 3500000.00, N'Đọc hiểu tài liệu chuyên ngành tiếng Anh', 2.90, 40, N'HR Partner #50', 'recruiter.org50@ojt-partner.vn', 'PENDING_APPROVAL', NULL, NULL
    FROM dbo.Organization org WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC';
END
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND m.Major_Code = 'IA'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Major (Job_Posting_ID, Major_ID)
SELECT jp.Job_Posting_ID, m.Major_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Major m
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND m.Major_Code = 'SE'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Major x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Major_ID = m.Major_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'Cybersecurity'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 1 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'Python'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
INSERT INTO dbo.JobPosting_Skill (Job_Posting_ID, Skill_ID, Is_Required)
SELECT jp.Job_Posting_ID, s.Skill_ID, 0 FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID CROSS JOIN dbo.Skill s
WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN VIET DYNAMIC' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN VIET DYNAMIC' AND s.Skill_Name = N'Docker'
AND NOT EXISTS (SELECT 1 FROM dbo.JobPosting_Skill x WHERE x.Job_Posting_ID = jp.Job_Posting_ID AND x.Skill_ID = s.Skill_ID);
GO
