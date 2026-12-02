-- =============================================================================
-- SmartOJT - Seed 03 (Expanded): 100 Applications, ~300 StatusHistories,
--   55 Interviews, ~110 PanelMembers, 35 Offers, 50 AiAnalyses, ~120 Items,
--   30 KnowledgeDocuments, 25 ChatSessions, ~80 ChatMessages, ~100 Notifications
-- =============================================================================
USE [SmartOjt];
GO
SET NOCOUNT ON;
GO

DECLARE @Sp27 INT = (SELECT Ojt_Term_ID FROM dbo.OjtTerm WHERE Term_Code = 'SP2027');
DECLARE @AdminAccId INT = (SELECT Account_ID FROM dbo.Account WHERE Email = 'qhdn.admin@fe.edu.vn');

-- -----------------------------------------------------------------------------
-- 1. 100 Applications + ApplicationStatusHistory + Interviews + Offers
-- -----------------------------------------------------------------------------
DECLARE @CurEnrId INT, @CurJobId INT, @CurCvId INT, @CurAppId INT, @CurStuAccId INT, @CurRecAccId INT, @CurOrgId INT, @CurIntId INT;
-- App #1: SE180001 -> JW MARRIOTT PHU QUOC EMERALD BAY RE (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180001' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180001';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T09:03:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:03:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:03:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T09:03:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T09:03:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T09:03:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T09:03:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T09:03:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T09:00:00', '2026-12-03T09:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-05T09:00:00', '2026-12-05T09:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 79.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #2: AI180002 -> Phòng Quan hệ Doanh nghiệp – Phân h (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180002' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180002';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T10:06:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:06:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:06:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T10:06:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T10:06:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T10:06:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T10:06:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T10:06:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T10:00:00', '2026-12-03T10:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-002', 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-06T10:00:00', '2026-12-06T10:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-002', 'COMPLETED', 'PASSED', 80.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #3: SE180003 -> NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (M (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180003' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180003';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T11:09:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:09:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:09:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T11:09:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T11:09:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T11:09:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T11:09:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T11:09:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T11:00:00', '2026-12-03T11:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-07T11:00:00', '2026-12-07T11:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 81.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #4: IA180004 -> Ban Công tác học đường - Khối Giáo  (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180004' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180004';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T12:12:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:12:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:12:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T12:12:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T12:12:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T12:12:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T12:12:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T12:12:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-08T12:00:00', '2026-12-08T12:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-004', 'COMPLETED', 'PASSED', 82.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #5: GD180005 -> AiTALAB (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180005' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180005';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T13:15:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:15:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:15:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T13:15:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T13:15:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T13:15:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T13:15:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T13:15:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-09T13:00:00', '2026-12-09T13:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 83.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #6: MC180006 -> CÔNG TY CỔ PHẦN TECHLAB (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180006' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180006';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T14:18:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:18:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:18:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T14:18:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T14:18:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T14:18:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T14:18:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T14:18:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-10T14:00:00', '2026-12-10T14:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-006', 'COMPLETED', 'PASSED', 84.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #7: IB180007 -> CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180007' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180007';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T15:21:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:21:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:21:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T15:21:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T15:21:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T15:21:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T15:21:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T15:21:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-11T15:00:00', '2026-12-11T15:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 85.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #8: JP180008 -> CÔNG TY CỔ PHẦN NHÀ ANN HOME (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180008' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180008';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T16:24:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:24:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:24:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T16:24:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T16:24:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T16:24:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T16:24:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T16:24:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-12T16:00:00', '2026-12-12T16:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-008', 'COMPLETED', 'PASSED', 86.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #9: SE180009 -> Công ty TNHH Bảo hiểm Nhân thọ Cath (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180009' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180009';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T17:27:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:27:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:27:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T17:27:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T17:27:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T17:27:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T17:27:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T17:27:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-13T08:00:00', '2026-12-13T08:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 87.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #10: AI180010 -> CTY TNHH TRUYỀN THÔNG HELIOS TALENT (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180010' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180010';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T08:30:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:30:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:30:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T08:30:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T08:30:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T08:30:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T08:30:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T08:30:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-04T09:00:00', '2026-12-04T09:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-010', 'COMPLETED', 'PASSED', 88.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #11: IA180011 -> Công Ty Cổ Phần Sài Gòn Lab (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180011' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180011';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T09:33:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:33:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:33:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T09:33:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T09:33:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T09:33:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T09:33:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T09:33:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-05T10:00:00', '2026-12-05T10:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 89.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #12: IS180012 -> PREMIER VILLAGE PHU QUOC RESORT MAN (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180012' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180012';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T10:36:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:36:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:36:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T10:36:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T10:36:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T10:36:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T10:36:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T10:36:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-06T11:00:00', '2026-12-06T11:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-012', 'COMPLETED', 'PASSED', 90.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #13: GD180013 -> Công ty Cổ phần dịch vụ & Địa ốc Đấ (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180013' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180013';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T11:39:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:39:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:39:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T11:39:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T11:39:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T11:39:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T11:39:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T11:39:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-07T12:00:00', '2026-12-07T12:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 91.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #14: MC180014 -> CÔNG TY CỔ PHẦN GIÁO DỤC YOLA (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180014' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180014';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T12:42:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:42:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:42:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T12:42:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T12:42:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T12:42:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T12:42:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T12:42:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-08T13:00:00', '2026-12-08T13:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-014', 'COMPLETED', 'PASSED', 92.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #15: IB180015 -> Ohdzee Studio (ACCEPTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180015' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180015';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'ACCEPTED', '2026-12-01T13:45:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:45:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:45:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T13:45:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T13:45:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T13:45:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T13:45:00')),
        (@CurAppId, 'OFFERED', 'ACCEPTED', @CurStuAccId, N'Sinh viên Accept Offer (BR-01).', DATEADD(HOUR, 24, '2026-12-01T13:45:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-09T14:00:00', '2026-12-09T14:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 93.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'ACCEPTED');
END
UPDATE dbo.TermEnrollment SET Enrollment_Status = 'PLACED', Placed_Application_ID = @CurAppId, Placed_At = '2026-12-08T15:00:00'
WHERE Term_Enrollment_ID = @CurEnrId AND Placed_Application_ID IS NULL;
-- App #16: JP180016 -> CÔNG TY TNHH KV PRODUCTION (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180016' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180016';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T14:48:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:48:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:48:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T14:48:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T14:48:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T14:48:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T14:48:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-10T15:00:00', '2026-12-10T15:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-016', 'COMPLETED', 'PASSED', 94.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #17: SE180017 -> CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN  (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180017' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180017';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T15:51:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:51:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:51:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T15:51:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T15:51:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T15:51:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T15:51:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-11T16:00:00', '2026-12-11T16:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 95.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #18: AI180018 -> CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180018' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180018';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T16:54:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:54:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:54:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T16:54:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T16:54:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T16:54:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T16:54:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-12T08:00:00', '2026-12-12T08:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-018', 'COMPLETED', 'PASSED', 96.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #19: IA180019 -> Công ty TNHH Pick Up (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180019' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180019';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T17:57:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:57:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:57:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T17:57:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T17:57:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T17:57:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T17:57:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-13T09:00:00', '2026-12-13T09:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 97.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #20: IS180020 -> Công ty Cổ phần Chứng khoán SSI (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180020' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180020';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T08:00:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:00:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:00:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T08:00:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T08:00:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T08:00:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T08:00:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-04T10:00:00', '2026-12-04T10:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-020', 'COMPLETED', 'PASSED', 78.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #21: GD180021 -> CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢ (OFFERED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180021' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180021';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'OFFERED', '2026-12-01T09:03:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:03:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:03:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T09:03:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T09:03:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T09:03:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer kèm TTL 72 giờ.', DATEADD(HOUR, 20, '2026-12-01T09:03:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-05T11:00:00', '2026-12-05T11:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 79.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', NULL, 'OFFERED');
END
-- App #22: MC180022 -> Đài Phát thanh và Truyền hình TP.HC (INTERVIEWED_PASSED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180022' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180022';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_PASSED', '2026-12-01T10:06:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:06:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:06:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T10:06:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T10:06:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt kết quả phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T10:06:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-06T12:00:00', '2026-12-06T12:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-022', 'COMPLETED', 'PASSED', 80.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #23: IB180023 -> JW MARRIOTT PHU QUOC EMERALD BAY RE (INTERVIEWED_PASSED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180023' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180023';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_PASSED', '2026-12-01T11:09:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:09:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:09:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T11:09:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T11:09:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt kết quả phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T11:09:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-07T13:00:00', '2026-12-07T13:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 81.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #24: JP180024 -> Phòng Quan hệ Doanh nghiệp – Phân h (INTERVIEWED_PASSED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180024' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180024';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_PASSED', '2026-12-01T12:12:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:12:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:12:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T12:12:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T12:12:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt kết quả phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T12:12:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-08T14:00:00', '2026-12-08T14:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-024', 'COMPLETED', 'PASSED', 82.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #25: SE180025 -> NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (M (INTERVIEWED_PASSED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180025' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180025';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_PASSED', '2026-12-01T13:15:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:15:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:15:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T13:15:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T13:15:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt kết quả phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T13:15:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-09T15:00:00', '2026-12-09T15:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 83.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #26: AI180026 -> Ban Công tác học đường - Khối Giáo  (INTERVIEWED_PASSED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180026' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180026';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_PASSED', '2026-12-01T14:18:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:18:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:18:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T14:18:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T14:18:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt kết quả phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T14:18:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-10T16:00:00', '2026-12-10T16:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-026', 'COMPLETED', 'PASSED', 84.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #27: IA180027 -> AiTALAB (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180027' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180027';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T15:21:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:21:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:21:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T15:21:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T15:21:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T08:00:00', '2026-12-03T08:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-11T08:00:00', '2026-12-11T08:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CONFIRMED', NULL, NULL, NULL, NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #28: IS180028 -> CÔNG TY CỔ PHẦN TECHLAB (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180028' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180028';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T16:24:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:24:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:24:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T16:24:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T16:24:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T09:00:00', '2026-12-03T09:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-028', 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-12T09:00:00', '2026-12-12T09:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-028', 'CONFIRMED', NULL, NULL, NULL, NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId AND Offer_Status = 'WITHDRAWN')
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Offer nháp/đã thu hồi để điều chỉnh điều kiện thực tập.', '2026-12-03T10:00:00', '2026-12-06T10:00:00', NULL, 'WITHDRAWN');
END
-- App #29: GD180029 -> CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180029' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180029';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T17:27:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:27:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:27:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T17:27:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T17:27:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T10:00:00', '2026-12-03T10:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-13T10:00:00', '2026-12-13T10:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CONFIRMED', NULL, NULL, NULL, NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #30: MC180030 -> CÔNG TY CỔ PHẦN NHÀ ANN HOME (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180030' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180030';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T08:30:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:30:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:30:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T08:30:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T08:30:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T11:00:00', '2026-12-03T11:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-030', 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-04T11:00:00', '2026-12-04T11:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-030', 'CONFIRMED', NULL, NULL, NULL, NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #31: IB180031 -> Công ty TNHH Bảo hiểm Nhân thọ Cath (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180031' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180031';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T09:33:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:33:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:33:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T09:33:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T09:33:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status = 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-03T12:00:00', '2026-12-03T12:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'CANCELLED', N'Sinh viên xin đổi ca phỏng vấn.');
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-05T12:00:00', '2026-12-05T12:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'RESCHEDULE_REQUESTED', NULL, NULL, NULL, N'Trùng lịch thi môn chuyên ngành, xin dời sang buổi chiều.');
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #32: JP180032 -> CTY TNHH TRUYỀN THÔNG HELIOS TALENT (INTERVIEW_SCHEDULED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180032' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180032';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEW_SCHEDULED', '2026-12-01T10:36:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:36:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:36:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Vào danh sách phỏng vấn.', DATEADD(HOUR, 8, '2026-12-01T10:36:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Sinh viên xác nhận ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T10:36:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-06T13:00:00', '2026-12-06T13:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-032', 'PROPOSED', NULL, NULL, NULL, NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #33: SE180033 -> Công Ty Cổ Phần Sài Gòn Lab (SHORTLISTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180033' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180033';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công Ty Cổ Phần Sài Gòn Lab';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SHORTLISTED', '2026-12-01T11:39:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:39:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:39:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Đạt vòng sàng lọc CV.', DATEADD(HOUR, 8, '2026-12-01T11:39:00'));
END
-- App #34: AI180034 -> PREMIER VILLAGE PHU QUOC RESORT MAN (SHORTLISTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180034' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180034';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SHORTLISTED', '2026-12-01T12:42:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:42:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:42:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Đạt vòng sàng lọc CV.', DATEADD(HOUR, 8, '2026-12-01T12:42:00'));
END
-- App #35: IA180035 -> Công ty Cổ phần dịch vụ & Địa ốc Đấ (SHORTLISTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180035' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180035';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần dịch vụ & Địa ốc Đất Xanh Miền Bắc';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SHORTLISTED', '2026-12-01T13:45:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:45:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:45:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Đạt vòng sàng lọc CV.', DATEADD(HOUR, 8, '2026-12-01T13:45:00'));
END
-- App #36: IS180036 -> CÔNG TY CỔ PHẦN GIÁO DỤC YOLA (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180036' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180036';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIÁO DỤC YOLA' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIÁO DỤC YOLA';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T14:48:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:48:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T14:48:00'));
END
-- App #37: GD180037 -> Ohdzee Studio (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180037' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180037';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T15:51:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T15:51:00'));
END
-- App #38: MC180038 -> CÔNG TY TNHH KV PRODUCTION (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180038' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180038';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T16:54:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:54:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T16:54:00'));
END
-- App #39: SE180001 -> CÔNG TY TNHH EASTBAY (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180001' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180001';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH EASTBAY' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH EASTBAY';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T17:57:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:57:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:57:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T17:57:00'));
END
-- App #40: AI180002 -> CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ  (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180002' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180002';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN GIẢI PHÁP TỔNG THỂ KỶ';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T08:00:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:00:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:00:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T08:00:00'));
END
-- App #41: SE180003 -> Công ty Bất động sản Prime Real Est (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180003' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180003';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T09:03:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:03:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:03:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T09:03:00'));
END
-- App #42: IA180004 -> CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG  (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180004' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180004';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T10:06:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:06:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:06:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T10:06:00'));
END
-- App #43: GD180005 -> Công ty Cổ phần Dịch vụ Công nghệ T (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180005' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180005';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T11:09:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:09:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:09:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T11:09:00'));
END
-- App #44: MC180006 -> CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG T (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180006' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180006';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T12:12:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:12:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:12:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T12:12:00'));
END
-- App #45: IB180007 -> Công ty Thập Cốc Nông Lâm (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180007' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180007';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T13:15:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:15:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:15:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T13:15:00'));
END
-- App #46: JP180008 -> CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠ (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180008' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180008';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T14:18:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:18:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:18:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T14:18:00'));
END
-- App #47: SE180009 -> TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180009' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180009';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T15:21:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:21:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:21:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T15:21:00'));
END
-- App #48: AI180010 -> CÔNG TY TNHH PICARE VIET NAM (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180010' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180010';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T16:24:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:24:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:24:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T16:24:00'));
END
-- App #49: IA180011 -> CÔNG TY TNHH FPT IS (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180011' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180011';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH FPT IS' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH FPT IS';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T17:27:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:27:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:27:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T17:27:00'));
END
-- App #50: IS180012 -> Công ty TNHH TKHS Tiếp Vận Toàn Cầu (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180012' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180012';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH TKHS Tiếp Vận Toàn Cầu (Viet Nam)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T08:30:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:30:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:30:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T08:30:00'));
END
-- App #51: GD180013 -> CÔNG TY TNHH QUINGROUP (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180013' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180013';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH QUINGROUP' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH QUINGROUP';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T09:33:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:33:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:33:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T09:33:00'));
END
-- App #52: MC180014 -> Công ty TNHH Digitalcare.vn (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180014' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180014';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Digitalcare.vn' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Digitalcare.vn';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T10:36:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:36:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:36:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T10:36:00'));
END
-- App #53: IB180015 -> CÔNG TY TNHH RIGEL TECH (VOIDED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180015' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180015';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH RIGEL TECH' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH RIGEL TECH';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'VOIDED', '2026-12-01T11:39:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:39:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:39:00')),
        (@CurAppId, 'UNDER_REVIEW', 'VOIDED', NULL, N'Tự động vô hiệu do sinh viên đã chốt vị trí khác (BR-01).', DATEADD(HOUR, 8, '2026-12-01T11:39:00'));
END
-- App #54: MC180046 -> CÔNG TY CỔ PHẦN NHÀ ANN HOME (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180046' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180046';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T12:42:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:42:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:42:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T12:42:00'));
END
-- App #55: IB180047 -> Công ty TNHH Bảo hiểm Nhân thọ Cath (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180047' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180047';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T13:45:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:45:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:45:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T13:45:00'));
END
-- App #56: JP180048 -> CTY TNHH TRUYỀN THÔNG HELIOS TALENT (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180048' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180048';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T14:48:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:48:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:48:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T14:48:00'));
END
-- App #57: MC180046 -> CTY TNHH TRUYỀN THÔNG HELIOS TALENT (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180046' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180046';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T15:51:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:51:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:51:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T15:51:00'));
END
-- App #58: IB180047 -> Công Ty Cổ Phần Sài Gòn Lab (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180047' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180047';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công Ty Cổ Phần Sài Gòn Lab' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công Ty Cổ Phần Sài Gòn Lab';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T16:54:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:54:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:54:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T16:54:00'));
END
-- App #59: JP180048 -> PREMIER VILLAGE PHU QUOC RESORT MAN (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180048' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180048';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR' AND jp.Posting_Title = N'System Security & DevSecOps Intern - PREMIER VILLAGE PHU QUOC RESORT MANAGED BY ACCOR';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T17:57:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:57:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:57:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T17:57:00'));
END
-- App #60: JP180016 -> AiTALAB (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180016' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180016';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - AiTALAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T08:00:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:00:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:00:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T08:00:00'));
END
-- App #61: SE180017 -> CÔNG TY CỔ PHẦN TECHLAB (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180017' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180017';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TECHLAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T09:03:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:03:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:03:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T09:03:00'));
END
-- App #62: AI180018 -> CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180018' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180018';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN TẬP ĐOÀN MCV';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T10:06:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:06:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:06:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T10:06:00'));
END
-- App #63: IA180019 -> CÔNG TY CỔ PHẦN NHÀ ANN HOME (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180019' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180019';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN NHÀ ANN HOME' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN NHÀ ANN HOME';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T11:09:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:09:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:09:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T11:09:00'));
END
-- App #64: IS180020 -> Công ty TNHH Bảo hiểm Nhân thọ Cath (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180020' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180020';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Bảo hiểm Nhân thọ Cathay Việt Nam (Cathay Life)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T12:12:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:12:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:12:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T12:12:00'));
END
-- App #65: GD180021 -> CTY TNHH TRUYỀN THÔNG HELIOS TALENT (REJECTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180021' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180021';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CTY TNHH TRUYỀN THÔNG HELIOS TALENT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CTY TNHH TRUYỀN THÔNG HELIOS TALENT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'REJECTED', '2026-12-01T13:15:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:15:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:15:00')),
        (@CurAppId, 'UNDER_REVIEW', 'REJECTED', @CurRecAccId, N'Chưa phù hợp yêu cầu vị trí.', DATEADD(HOUR, 8, '2026-12-01T13:15:00'));
END
-- App #66: JP180016 -> Công ty Bất động sản Prime Real Est (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180016' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180016';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Bất động sản Prime Real Estate' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Bất động sản Prime Real Estate';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T14:18:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:18:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:18:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T14:18:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T14:18:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T14:18:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-10T11:00:00', '2026-12-10T11:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-066', 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #67: SE180017 -> CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG  (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180017' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180017';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T15:21:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:21:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:21:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T15:21:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T15:21:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T15:21:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-11T12:00:00', '2026-12-11T12:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #68: AI180018 -> Công ty Cổ phần Dịch vụ Công nghệ T (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180018' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180018';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T16:24:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:24:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:24:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T16:24:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T16:24:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T16:24:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-12T13:00:00', '2026-12-12T13:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-068', 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #69: IA180019 -> CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG T (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180019' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180019';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T17:27:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:27:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:27:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T17:27:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T17:27:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T17:27:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-13T14:00:00', '2026-12-13T14:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #70: IS180020 -> Công ty Thập Cốc Nông Lâm (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180020' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180020';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T08:30:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:30:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:30:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T08:30:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T08:30:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T08:30:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-04T15:00:00', '2026-12-04T15:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-070', 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #71: GD180021 -> CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠ (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'GD180021' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'GD180021';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T09:33:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:33:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T09:33:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T09:33:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T09:33:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T09:33:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-05T16:00:00', '2026-12-05T16:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #72: MC180022 -> TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180022' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180022';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T10:36:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:36:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T10:36:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T10:36:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T10:36:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T10:36:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-06T08:00:00', '2026-12-06T08:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-072', 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #73: IB180023 -> CÔNG TY TNHH PICARE VIET NAM (INTERVIEWED_FAILED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180023' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180023';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH PICARE VIET NAM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH PICARE VIET NAM';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'INTERVIEWED_FAILED', '2026-12-01T11:39:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:39:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T11:39:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T11:39:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca phỏng vấn.', DATEADD(HOUR, 12, '2026-12-01T11:39:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_FAILED', @CurRecAccId, N'Không đạt yêu cầu phỏng vấn kỹ thuật.', DATEADD(HOUR, 16, '2026-12-01T11:39:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-07T09:00:00', '2026-12-07T09:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'FAILED', 48.00, N'Cần củng cố thêm nền tảng thuật toán và SQL.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
-- App #74: MC180022 -> CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN  (DECLINED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180022' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180022';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'DECLINED', '2026-12-01T12:42:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:42:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T12:42:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T12:42:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T12:42:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T12:42:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T12:42:00')),
        (@CurAppId, 'OFFERED', 'DECLINED', @CurStuAccId, N'Sinh viên từ chối Offer.', DATEADD(HOUR, 24, '2026-12-01T12:42:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-08T10:00:00', '2026-12-08T10:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-074', 'COMPLETED', 'PASSED', 92.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'DECLINED');
END
-- App #75: IB180023 -> CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN (DECLINED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180023' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180023';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'DECLINED', '2026-12-01T13:45:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:45:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T13:45:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T13:45:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T13:45:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T13:45:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T13:45:00')),
        (@CurAppId, 'OFFERED', 'DECLINED', @CurStuAccId, N'Sinh viên từ chối Offer.', DATEADD(HOUR, 24, '2026-12-01T13:45:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-09T11:00:00', '2026-12-09T11:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 93.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'DECLINED');
END
-- App #76: JP180024 -> Công ty TNHH Pick Up (DECLINED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180024' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180024';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'DECLINED', '2026-12-01T14:48:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:48:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T14:48:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T14:48:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T14:48:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T14:48:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T14:48:00')),
        (@CurAppId, 'OFFERED', 'DECLINED', @CurStuAccId, N'Sinh viên từ chối Offer.', DATEADD(HOUR, 24, '2026-12-01T14:48:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-10T12:00:00', '2026-12-10T12:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-076', 'COMPLETED', 'PASSED', 94.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'DECLINED');
END
-- App #77: SE180025 -> Công ty Cổ phần Chứng khoán SSI (DECLINED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180025' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180025';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'DECLINED', '2026-12-01T15:51:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:51:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T15:51:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T15:51:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T15:51:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T15:51:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T15:51:00')),
        (@CurAppId, 'OFFERED', 'DECLINED', @CurStuAccId, N'Sinh viên từ chối Offer.', DATEADD(HOUR, 24, '2026-12-01T15:51:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-11T13:00:00', '2026-12-11T13:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 95.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-20T23:59:59', '2026-12-08T15:00:00', 'DECLINED');
END
-- App #78: AI180026 -> CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢ (EXPIRED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180026' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180026';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH DỊCH VỤ THƯƠNG MẠI GIẢI TRÍ P';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'EXPIRED', '2026-12-01T16:54:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:54:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T16:54:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T16:54:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T16:54:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T16:54:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T16:54:00')),
        (@CurAppId, 'OFFERED', 'EXPIRED', NULL, N'Quá hạn phản hồi TTL, hệ thống thu hồi (BR-04).', DATEADD(HOUR, 24, '2026-12-01T16:54:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-12T14:00:00', '2026-12-12T14:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-078', 'COMPLETED', 'PASSED', 96.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-05T09:00:00', NULL, 'EXPIRED');
END
-- App #79: IA180027 -> Đài Phát thanh và Truyền hình TP.HC (EXPIRED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180027' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180027';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Đài Phát thanh và Truyền hình TP.HCM (HTV)' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Đài Phát thanh và Truyền hình TP.HCM (HTV)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'EXPIRED', '2026-12-01T17:57:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:57:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T17:57:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T17:57:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T17:57:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T17:57:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T17:57:00')),
        (@CurAppId, 'OFFERED', 'EXPIRED', NULL, N'Quá hạn phản hồi TTL, hệ thống thu hồi (BR-04).', DATEADD(HOUR, 24, '2026-12-01T17:57:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-13T15:00:00', '2026-12-13T15:45:00', 'ONSITE', N'Phòng Phỏng vấn Tầng 3, Văn phòng Doanh nghiệp', NULL, 'COMPLETED', 'PASSED', 97.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-05T09:00:00', NULL, 'EXPIRED');
END
-- App #80: IS180028 -> JW MARRIOTT PHU QUOC EMERALD BAY RE (EXPIRED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180028' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180028';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'JW MARRIOTT PHU QUOC EMERALD BAY RESORT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - JW MARRIOTT PHU QUOC EMERALD BAY RESORT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'EXPIRED', '2026-12-01T08:00:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:00:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Đang xét duyệt.', DATEADD(HOUR, 4, '2026-12-01T08:00:00')),
        (@CurAppId, 'UNDER_REVIEW', 'SHORTLISTED', @CurRecAccId, N'Shortlist.', DATEADD(HOUR, 8, '2026-12-01T08:00:00')),
        (@CurAppId, 'SHORTLISTED', 'INTERVIEW_SCHEDULED', NULL, N'Chốt ca.', DATEADD(HOUR, 12, '2026-12-01T08:00:00')),
        (@CurAppId, 'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', @CurRecAccId, N'Đạt phỏng vấn.', DATEADD(HOUR, 16, '2026-12-01T08:00:00')),
        (@CurAppId, 'INTERVIEWED_PASSED', 'OFFERED', @CurRecAccId, N'Gửi Offer.', DATEADD(HOUR, 20, '2026-12-01T08:00:00')),
        (@CurAppId, 'OFFERED', 'EXPIRED', NULL, N'Quá hạn phản hồi TTL, hệ thống thu hồi (BR-04).', DATEADD(HOUR, 24, '2026-12-01T08:00:00'));
END
IF NOT EXISTS (SELECT 1 FROM dbo.Interview WHERE Application_ID = @CurAppId AND Round_Number = 1 AND Interview_Status <> 'CANCELLED')
BEGIN
    INSERT INTO dbo.Interview (Application_ID, Round_Number, Starts_At, Ends_At, Interview_Format, Location_Text, Meeting_Url, Interview_Status, Interview_Result, Score_Value, Result_Note, Reschedule_Reason)
    VALUES (@CurAppId, 1, '2026-12-04T16:00:00', '2026-12-04T16:45:00', 'ONLINE', NULL, 'https://meet.google.com/ojt-int-080', 'COMPLETED', 'PASSED', 78.50, N'Ứng viên đáp ứng tốt yêu cầu chuyên môn và giao tiếp.', NULL);
END
SELECT TOP 1 @CurIntId = Interview_ID FROM dbo.Interview WHERE Application_ID = @CurAppId AND Interview_Status <> 'CANCELLED';
INSERT INTO dbo.Interview_OrganizationMember (Interview_ID, Organization_Member_ID, Panel_Role)
SELECT TOP 2 @CurIntId, om.Organization_Member_ID, CASE WHEN om.Member_Role = 'OWNER' THEN 'LEAD' ELSE 'MEMBER' END
FROM dbo.OrganizationMember om WHERE om.Organization_ID = @CurOrgId
AND NOT EXISTS (SELECT 1 FROM dbo.Interview_OrganizationMember x WHERE x.Interview_ID = @CurIntId AND x.Organization_Member_ID = om.Organization_Member_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.Offer WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.Offer (Application_ID, Offer_Condition_Text, Sent_At, Expires_At, Responded_At, Offer_Status)
    VALUES (@CurAppId, N'Thực tập OJT 14 tuần (04/01/2027 - 12/04/2027), tuân thủ nội quy doanh nghiệp.', '2026-12-04T09:00:00', '2026-12-05T09:00:00', NULL, 'EXPIRED');
END
-- App #81: MC180030 -> Phòng Quan hệ Doanh nghiệp – Phân h (WITHDRAWN)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'MC180030' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'MC180030';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Phòng Quan hệ Doanh nghiệp – Phân hiệu Trường Đại học';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'WITHDRAWN', '2026-12-01T09:03:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T09:03:00')),
        (@CurAppId, 'SUBMITTED', 'WITHDRAWN', @CurStuAccId, N'Sinh viên chủ động rút đơn.', DATEADD(HOUR, 4, '2026-12-01T09:03:00'));
END
-- App #82: IB180031 -> NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (M (WITHDRAWN)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180031' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180031';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)' AND jp.Posting_Title = N'System Security & DevSecOps Intern - NGÂN HÀNG TMCP HÀNG HẢI VIỆT NAM (MSB)';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'WITHDRAWN', '2026-12-01T10:06:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T10:06:00')),
        (@CurAppId, 'SUBMITTED', 'WITHDRAWN', @CurStuAccId, N'Sinh viên chủ động rút đơn.', DATEADD(HOUR, 4, '2026-12-01T10:06:00'));
END
-- App #83: JP180032 -> Ban Công tác học đường - Khối Giáo  (WITHDRAWN)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180032' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180032';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Ban Công tác học đường - Khối Giáo dục Tập đoàn FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'WITHDRAWN', '2026-12-01T11:09:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T11:09:00')),
        (@CurAppId, 'SUBMITTED', 'WITHDRAWN', @CurStuAccId, N'Sinh viên chủ động rút đơn.', DATEADD(HOUR, 4, '2026-12-01T11:09:00'));
END
-- App #84: SE180033 -> AiTALAB (WITHDRAWN)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180033' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180033';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'AiTALAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - AiTALAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'WITHDRAWN', '2026-12-01T12:12:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T12:12:00')),
        (@CurAppId, 'SUBMITTED', 'WITHDRAWN', @CurStuAccId, N'Sinh viên chủ động rút đơn.', DATEADD(HOUR, 4, '2026-12-01T12:12:00'));
END
-- App #85: AI180034 -> CÔNG TY CỔ PHẦN TECHLAB (WITHDRAWN)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180034' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180034';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN TECHLAB' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN TECHLAB';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'WITHDRAWN', '2026-12-01T13:15:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:15:00')),
        (@CurAppId, 'SUBMITTED', 'WITHDRAWN', @CurStuAccId, N'Sinh viên chủ động rút đơn.', DATEADD(HOUR, 4, '2026-12-01T13:15:00'));
END
-- App #86: SE180049 -> CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG  (CANCELLED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180049' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180049';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'CANCELLED', '2026-12-01T14:18:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:18:00')),
        (@CurAppId, 'SUBMITTED', 'CANCELLED', NULL, N'Hệ thống hủy đơn do không đủ điều kiện OJT (BR-10).', DATEADD(HOUR, 4, '2026-12-01T14:18:00'));
END
-- App #87: AI180050 -> Công ty Cổ phần Dịch vụ Công nghệ T (CANCELLED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180050' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180050';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'System Security & DevSecOps Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'CANCELLED', '2026-12-01T15:21:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:21:00')),
        (@CurAppId, 'SUBMITTED', 'CANCELLED', NULL, N'Hệ thống hủy đơn do không đủ điều kiện OJT (BR-10).', DATEADD(HOUR, 4, '2026-12-01T15:21:00'));
END
-- App #88: IA180051 -> CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG T (CANCELLED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180051' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180051';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'System Security & DevSecOps Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'CANCELLED', '2026-12-01T16:24:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:24:00')),
        (@CurAppId, 'SUBMITTED', 'CANCELLED', NULL, N'Hệ thống hủy đơn do không đủ điều kiện OJT (BR-10).', DATEADD(HOUR, 4, '2026-12-01T16:24:00'));
END
-- App #89: IB180039 -> CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG  (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180039' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180039';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DƯỢC PHẨM FPT LONG CHÂU';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T17:27:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T17:27:00'));
END
-- App #90: JP180040 -> Công ty Cổ phần Dịch vụ Công nghệ T (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180040' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180040';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Dịch vụ Công nghệ Tin học HPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T08:30:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T08:30:00'));
END
-- App #91: SE180041 -> CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG T (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180041' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180041';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH GIẢI PHÁP VIỄN THÔNG TEL4VN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T09:33:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T09:33:00'));
END
-- App #92: AI180042 -> Công ty Thập Cốc Nông Lâm (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180042' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180042';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Thập Cốc Nông Lâm' AND jp.Posting_Title = N'Cybersecurity & SOC Analyst Intern - Công ty Thập Cốc Nông Lâm';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T10:36:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T10:36:00'));
END
-- App #93: IA180043 -> CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠ (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180043' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180043';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN CÔNG NGHỆ & SÁNG TẠO TRẺ';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T11:39:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T11:39:00'));
END
-- App #94: IS180044 -> TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM (SUBMITTED)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180044' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180044';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - TRUNG TÂM CHUYỂN ĐỔI SỐ TP.HCM';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'SUBMITTED', '2026-12-01T12:42:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn ứng tuyển.', DATEADD(HOUR, 0, '2026-12-01T12:42:00'));
END
-- App #95: IB180039 -> Ohdzee Studio (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IB180039' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IB180039';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Ohdzee Studio' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Ohdzee Studio';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T13:45:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T13:45:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T13:45:00'));
END
-- App #96: JP180040 -> CÔNG TY TNHH KV PRODUCTION (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'JP180040' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'JP180040';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH KV PRODUCTION' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH KV PRODUCTION';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T14:48:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T14:48:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T14:48:00'));
END
-- App #97: SE180041 -> CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN  (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'SE180041' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'SE180041';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY CỔ PHẦN DỊCH VỤ TRỰC TUYẾN FPT';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T15:51:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T15:51:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T15:51:00'));
END
-- App #98: AI180042 -> CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'AI180042' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'AI180042';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - CÔNG TY TNHH CÔNG NGHỆ BẤT ĐỘNG SẢN';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T16:54:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T16:54:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T16:54:00'));
END
-- App #99: IA180043 -> Công ty TNHH Pick Up (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IA180043' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IA180043';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty TNHH Pick Up' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty TNHH Pick Up';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T17:57:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T17:57:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T17:57:00'));
END
-- App #100: IS180044 -> Công ty Cổ phần Chứng khoán SSI (UNDER_REVIEW)
SELECT @CurEnrId = te.Term_Enrollment_ID, @CurStuAccId = sp.Account_ID FROM dbo.TermEnrollment te JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID WHERE sp.Student_Code = 'IS180044' AND te.Ojt_Term_ID = @Sp27;
SELECT @CurCvId = MAX(CV_ID) FROM dbo.CV c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE sp.Student_Code = 'IS180044';
SELECT @CurJobId = jp.Job_Posting_ID, @CurOrgId = jp.Organization_ID FROM dbo.JobPosting jp JOIN dbo.Organization org ON org.Organization_ID = jp.Organization_ID WHERE org.Organization_Name = N'Công ty Cổ phần Chứng khoán SSI' AND jp.Posting_Title = N'AI Research & Computer Vision Intern - Công ty Cổ phần Chứng khoán SSI';
SELECT TOP 1 @CurRecAccId = Account_ID FROM dbo.OrganizationMember WHERE Organization_ID = @CurOrgId AND Account_ID IS NOT NULL;
IF NOT EXISTS (SELECT 1 FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId)
BEGIN
    INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At)
    VALUES (@CurEnrId, @CurJobId, @CurCvId, 'UNDER_REVIEW', '2026-12-01T08:00:00');
END
SELECT @CurAppId = Application_ID FROM dbo.Application WHERE Term_Enrollment_ID = @CurEnrId AND Job_Posting_ID = @CurJobId;
IF NOT EXISTS (SELECT 1 FROM dbo.ApplicationStatusHistory WHERE Application_ID = @CurAppId)
BEGIN
    INSERT INTO dbo.ApplicationStatusHistory (Application_ID, From_Status, To_Status, Changed_By_Account_ID, Change_Reason, Changed_At)
    VALUES
        (@CurAppId, NULL, 'SUBMITTED', @CurStuAccId, N'Sinh viên nộp đơn.', DATEADD(HOUR, 0, '2026-12-01T08:00:00')),
        (@CurAppId, 'SUBMITTED', 'UNDER_REVIEW', @CurRecAccId, N'Recruiter bắt đầu xem xét hồ sơ.', DATEADD(HOUR, 4, '2026-12-01T08:00:00'));
END
GO

-- -----------------------------------------------------------------------------
-- 2. 50 AiAnalyses + ~120 AiAnalysisItems (đúng 1 đích per CK_AiAnalysis_OneTarget)
-- -----------------------------------------------------------------------------
DECLARE @AiId BIGINT;
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #01 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 73.50, N'Kết quả phân tích AI #01 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 1;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #01 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #1-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #1-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #02 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 74.50, N'Kết quả phân tích AI #02 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 2;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #02 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #2-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #2-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #03 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 75.50, N'Kết quả phân tích AI #03 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 3;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #03 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #3-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #3-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #04 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 76.50, N'Kết quả phân tích AI #04 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'DRAFT', NULL
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 4;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #04 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #4-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #4-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #05 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 77.50, N'Kết quả phân tích AI #05 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 5;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #05 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #5-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #5-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #06 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 78.50, N'Kết quả phân tích AI #06 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 6;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #06 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #6-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #6-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #07 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 79.50, N'Kết quả phân tích AI #07 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 7;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #07 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #7-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #7-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #08 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 80.50, N'Kết quả phân tích AI #08 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'DRAFT', NULL
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 8;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #08 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #8-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #8-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #09 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 81.50, N'Kết quả phân tích AI #09 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 9;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #09 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #9-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #9-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #10 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 82.50, N'Kết quả phân tích AI #10 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 10;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #10 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #10-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #10-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #11 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 83.50, N'Kết quả phân tích AI #11 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 11;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #11 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #11-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #11-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #12 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 84.50, N'Kết quả phân tích AI #12 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'DRAFT', NULL
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 12;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #12 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #12-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #12-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #13 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 85.50, N'Kết quả phân tích AI #13 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 13;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #13 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #13-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #13-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #14 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 86.50, N'Kết quả phân tích AI #14 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 14;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #14 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #14-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #14-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #15 (CV_COACH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Requested_By_Account_ID, Review_Status, Reviewed_At)
    SELECT NULL, NULL, c.CV_ID, 'CV_COACH', 87.50, N'Kết quả phân tích AI #15 (CV_COACH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'cv_coach-v1.0', sp.Account_ID, 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT CV_ID, Student_Profile_ID, ROW_NUMBER() OVER (ORDER BY CV_ID) AS rn FROM dbo.CV) c JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = c.Student_Profile_ID WHERE c.rn = 15;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #15 (CV_COACH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Chuẩn hóa thành tích theo cấu trúc STAR và định lượng kết quả. (mục #15-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Bổ sung minh chứng về kỹ năng kiểm thử tự động / Git workflow. (mục #15-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #16 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 88.50, N'Kết quả phân tích AI #16 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 16;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #16 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #16-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #16-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #16-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #17 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 89.50, N'Kết quả phân tích AI #17 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 17;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #17 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #17-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #17-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #17-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #18 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 90.50, N'Kết quả phân tích AI #18 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 18;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #18 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #18-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #18-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #18-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #19 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 91.50, N'Kết quả phân tích AI #19 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 19;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #19 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #19-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #19-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #19-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #20 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 92.50, N'Kết quả phân tích AI #20 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 20;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #20 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #20-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #20-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #20-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #21 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 93.50, N'Kết quả phân tích AI #21 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 21;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #21 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #21-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #21-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #21-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #22 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 94.50, N'Kết quả phân tích AI #22 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 22;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #22 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #22-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #22-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #22-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #23 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 95.50, N'Kết quả phân tích AI #23 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 23;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #23 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #23-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #23-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #23-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #24 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 96.50, N'Kết quả phân tích AI #24 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 24;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #24 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #24-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #24-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #24-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #25 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 72.50, N'Kết quả phân tích AI #25 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 25;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #25 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #25-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #25-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #25-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #26 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 73.50, N'Kết quả phân tích AI #26 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 26;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #26 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #26-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #26-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #26-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #27 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 74.50, N'Kết quả phân tích AI #27 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 27;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #27 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #27-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #27-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #27-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #28 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 75.50, N'Kết quả phân tích AI #28 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 28;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #28 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #28-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #28-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #28-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #29 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 76.50, N'Kết quả phân tích AI #29 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 29;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #29 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #29-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #29-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #29-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #30 (EVIDENCE_MATCH) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'EVIDENCE_MATCH', 77.50, N'Kết quả phân tích AI #30 (EVIDENCE_MATCH) tham khảo theo BR-08.', 'gemini-3.8-flash', 'evidence_match-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 30;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #30 (EVIDENCE_MATCH) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'EVIDENCE_HIGHLIGHT', 1, N'CV thể hiện rõ kinh nghiệm thực tế phù hợp yêu cầu công việc. (mục #30-1)', 1, 100, 180),
        (@AiId, 'EVIDENCE_HIGHLIGHT', 2, N'Kỹ năng chuyên ngành đáp ứng tiêu chí cốt lõi của vị trí. (mục #30-2)', 1, 200, 280),
        (@AiId, 'MISSING_SKILL', 3, N'Chưa nêu rõ chứng chỉ ngoại ngữ tương ứng. (mục #30-3)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #31 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 78.50, N'Kết quả phân tích AI #31 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 1;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #31 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #31-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #31-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #32 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 79.50, N'Kết quả phân tích AI #32 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'DRAFT', NULL
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 2;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #32 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #32-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #32-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #33 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 80.50, N'Kết quả phân tích AI #33 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 3;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #33 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #33-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #33-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #34 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 81.50, N'Kết quả phân tích AI #34 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 4;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #34 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #34-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #34-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #35 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 82.50, N'Kết quả phân tích AI #35 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 5;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #35 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #35-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #35-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #36 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 83.50, N'Kết quả phân tích AI #36 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'DRAFT', NULL
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 6;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #36 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #36-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #36-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #37 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 84.50, N'Kết quả phân tích AI #37 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 7;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #37 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #37-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #37-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #38 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 85.50, N'Kết quả phân tích AI #38 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 8;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #38 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #38-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #38-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #39 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 86.50, N'Kết quả phân tích AI #39 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 9;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #39 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #39-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #39-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #40 (JD_REVIEW) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT NULL, j.Job_Posting_ID, NULL, 'JD_REVIEW', 87.50, N'Kết quả phân tích AI #40 (JD_REVIEW) tham khảo theo BR-08.', 'gemini-3.8-flash', 'jd_review-v1.0', 'DRAFT', NULL
    FROM (SELECT Job_Posting_ID, ROW_NUMBER() OVER (ORDER BY Job_Posting_ID) AS rn FROM dbo.JobPosting) j WHERE j.rn = 10;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #40 (JD_REVIEW) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'REWRITE_TIP', 1, N'Mô tả công việc rõ ràng, nên bổ sung mức độ ưu tiên kỹ năng bắt buộc. (mục #40-1)', NULL, NULL, NULL),
        (@AiId, 'MISSING_SKILL', 2, N'Mức yêu cầu phù hợp với mặt bằng sinh viên kỳ 6. (mục #40-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #41 (INTERVIEW_GUIDE) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'INTERVIEW_GUIDE', NULL, N'Kết quả phân tích AI #41 (INTERVIEW_GUIDE) tham khảo theo BR-08.', 'gemini-3.8-flash', 'interview_guide-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 26;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #41 (INTERVIEW_GUIDE) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'QUESTION', 1, N'Hãy trình bày kiến trúc dự án gần nhất và cách xử lý lỗi đồng thời? (mục #41-1)', NULL, NULL, NULL),
        (@AiId, 'RUBRIC_CRITERION', 2, N'Kiến thức nền tảng (40%), Tư duy giải quyết vấn đề (30%), Thái độ (30%). (mục #41-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #42 (INTERVIEW_GUIDE) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'INTERVIEW_GUIDE', NULL, N'Kết quả phân tích AI #42 (INTERVIEW_GUIDE) tham khảo theo BR-08.', 'gemini-3.8-flash', 'interview_guide-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 27;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #42 (INTERVIEW_GUIDE) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'QUESTION', 1, N'Hãy trình bày kiến trúc dự án gần nhất và cách xử lý lỗi đồng thời? (mục #42-1)', NULL, NULL, NULL),
        (@AiId, 'RUBRIC_CRITERION', 2, N'Kiến thức nền tảng (40%), Tư duy giải quyết vấn đề (30%), Thái độ (30%). (mục #42-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #43 (INTERVIEW_GUIDE) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'INTERVIEW_GUIDE', NULL, N'Kết quả phân tích AI #43 (INTERVIEW_GUIDE) tham khảo theo BR-08.', 'gemini-3.8-flash', 'interview_guide-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 28;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #43 (INTERVIEW_GUIDE) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'QUESTION', 1, N'Hãy trình bày kiến trúc dự án gần nhất và cách xử lý lỗi đồng thời? (mục #43-1)', NULL, NULL, NULL),
        (@AiId, 'RUBRIC_CRITERION', 2, N'Kiến thức nền tảng (40%), Tư duy giải quyết vấn đề (30%), Thái độ (30%). (mục #43-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #44 (INTERVIEW_GUIDE) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'INTERVIEW_GUIDE', NULL, N'Kết quả phân tích AI #44 (INTERVIEW_GUIDE) tham khảo theo BR-08.', 'gemini-3.8-flash', 'interview_guide-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 29;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #44 (INTERVIEW_GUIDE) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'QUESTION', 1, N'Hãy trình bày kiến trúc dự án gần nhất và cách xử lý lỗi đồng thời? (mục #44-1)', NULL, NULL, NULL),
        (@AiId, 'RUBRIC_CRITERION', 2, N'Kiến thức nền tảng (40%), Tư duy giải quyết vấn đề (30%), Thái độ (30%). (mục #44-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #45 (INTERVIEW_GUIDE) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'INTERVIEW_GUIDE', NULL, N'Kết quả phân tích AI #45 (INTERVIEW_GUIDE) tham khảo theo BR-08.', 'gemini-3.8-flash', 'interview_guide-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 30;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #45 (INTERVIEW_GUIDE) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'QUESTION', 1, N'Hãy trình bày kiến trúc dự án gần nhất và cách xử lý lỗi đồng thời? (mục #45-1)', NULL, NULL, NULL),
        (@AiId, 'RUBRIC_CRITERION', 2, N'Kiến thức nền tảng (40%), Tư duy giải quyết vấn đề (30%), Thái độ (30%). (mục #45-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #46 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'RESCHEDULE_SUGGEST', NULL, N'Kết quả phân tích AI #46 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.', 'gemini-3.8-flash', 'reschedule_suggest-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 31;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #46 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'SUGGESTED_SLOT', 1, N'Đề xuất khung giờ 14:00-15:00 ngày 06/12/2026 (không trùng lịch 2 chiều). (mục #46-1)', NULL, NULL, NULL),
        (@AiId, 'REWRITE_TIP', 2, N'Nội dung thông báo lịch sự, giữ nguyên thông tin xác nhận. (mục #46-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #47 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'RESCHEDULE_SUGGEST', NULL, N'Kết quả phân tích AI #47 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.', 'gemini-3.8-flash', 'reschedule_suggest-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 32;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #47 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'SUGGESTED_SLOT', 1, N'Đề xuất khung giờ 14:00-15:00 ngày 06/12/2026 (không trùng lịch 2 chiều). (mục #47-1)', NULL, NULL, NULL),
        (@AiId, 'REWRITE_TIP', 2, N'Nội dung thông báo lịch sự, giữ nguyên thông tin xác nhận. (mục #47-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #48 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'RESCHEDULE_SUGGEST', NULL, N'Kết quả phân tích AI #48 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.', 'gemini-3.8-flash', 'reschedule_suggest-v1.0', 'DRAFT', NULL
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 33;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #48 (RESCHEDULE_SUGGEST) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'SUGGESTED_SLOT', 1, N'Đề xuất khung giờ 14:00-15:00 ngày 06/12/2026 (không trùng lịch 2 chiều). (mục #48-1)', NULL, NULL, NULL),
        (@AiId, 'REWRITE_TIP', 2, N'Nội dung thông báo lịch sự, giữ nguyên thông tin xác nhận. (mục #48-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #49 (FEEDBACK_EMAIL) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'FEEDBACK_EMAIL', NULL, N'Kết quả phân tích AI #49 (FEEDBACK_EMAIL) tham khảo theo BR-08.', 'gemini-3.8-flash', 'feedback_email-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 34;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #49 (FEEDBACK_EMAIL) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'SUGGESTED_SLOT', 1, N'Đề xuất khung giờ 14:00-15:00 ngày 06/12/2026 (không trùng lịch 2 chiều). (mục #49-1)', NULL, NULL, NULL),
        (@AiId, 'REWRITE_TIP', 2, N'Nội dung thông báo lịch sự, giữ nguyên thông tin xác nhận. (mục #49-2)', NULL, NULL, NULL);
END
IF NOT EXISTS (SELECT 1 FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #50 (FEEDBACK_EMAIL) tham khảo theo BR-08.')
BEGIN
    INSERT INTO dbo.AiAnalysis (Application_ID, Job_Posting_ID, CV_ID, Analysis_Type, Score_Value, Summary_Text, Model_Version, Prompt_Version, Review_Status, Reviewed_At)
    SELECT a.Application_ID, NULL, NULL, 'FEEDBACK_EMAIL', NULL, N'Kết quả phân tích AI #50 (FEEDBACK_EMAIL) tham khảo theo BR-08.', 'gemini-3.8-flash', 'feedback_email-v1.0', 'APPROVED', '2026-12-02T11:00:00'
    FROM (SELECT Application_ID, ROW_NUMBER() OVER (ORDER BY Application_ID) AS rn FROM dbo.Application) a WHERE a.rn = 35;
END
SELECT TOP 1 @AiId = Ai_Analysis_ID FROM dbo.AiAnalysis WHERE Summary_Text = N'Kết quả phân tích AI #50 (FEEDBACK_EMAIL) tham khảo theo BR-08.';
IF @AiId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.AiAnalysisItem WHERE Ai_Analysis_ID = @AiId)
BEGIN
    INSERT INTO dbo.AiAnalysisItem (Ai_Analysis_ID, Item_Type, Item_Order, Content_Text, Source_Page_Number, Source_Start_Offset, Source_End_Offset)
    VALUES
        (@AiId, 'SUGGESTED_SLOT', 1, N'Đề xuất khung giờ 14:00-15:00 ngày 06/12/2026 (không trùng lịch 2 chiều). (mục #50-1)', NULL, NULL, NULL),
        (@AiId, 'REWRITE_TIP', 2, N'Nội dung thông báo lịch sự, giữ nguyên thông tin xác nhận. (mục #50-2)', NULL, NULL, NULL);
END
GO

-- -----------------------------------------------------------------------------
-- 3. 30 KnowledgeDocuments (24 FAQ thật + 3 Quy định + 3 Thông báo SP2027)
-- -----------------------------------------------------------------------------
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-01')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #01: Kỳ OJT diễn ra trong bao lâu ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-01', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-02')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #02: Chương trình OJT của trường mình khác gì với chương trình thực tập thông thường của Trường khác ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-02', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-03')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #03: Buổi Orientation OJT được tổ chức khi nào?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-03', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-04')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #04: Khi nào sẽ được bắt đầu đăng ký Doanh nghiệp OJT ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-04', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-05')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #05: Sinh viên có được tham gia OJT tại các Doanh nghiệp nằm ngoài Danh sách của Trường không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-05', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-06')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #06: Em thích theo một mảng cụ thể (ví dụ 3D, mảng chuyên sâu em định hướng…) nhưng trong danh sách doanh nghiệp của trường không có vị trí đúng mảng đó thì em phải làm sao ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-06', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-07')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #07: Bao lâu sau khi đăng ký thì doanh nghiệp sẽ gọi phỏng vấn?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-07', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-08')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #08: Sinh viên cần chuẩn bị gì trước khi đi OJT?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-08', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-09')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #09: Cách tính điểm và đánh giá cuối kỳ như thế nào?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-09', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-10')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #10: Sinh viên có được phép đăng ký cùng lúc nhiều Doanh nghiệp không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-10', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-11')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #11: Em vừa đăng ký tham gia OJT Nước ngoài và OJT trong nước thì có được không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-11', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-12')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #12: Khi đi OJT thì em có nhận được lương không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-12', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-13')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #13: Sau khi hoàn thành xong OJT nếu em muốn ở lại để tiếp tục thì có được không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-13', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-14')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #14: Em chưa đủ điều kiện OJT thì có thể vẫn được tham gia OJT không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-14', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-15')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #15: Nếu em liên tục bị các DN mà em chọn từ chối thì em phải làm sao ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-15', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-16')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #16: Em đã tham gia phỏng vấn tại DN mà em đăng ký nhưng vẫn chưa thấy phản hồi nào từ DN về kết quả, em phải làm sao ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-16', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-17')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #17: Khi đăng ký DN xong, em nhận thấy DN đầu tiên không phù hợp nữa và muốn đi DN 2 hoặc 3 thì có được không?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-17', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-18')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #18: Em được bảo lưu kỳ OJT trong bao lâu ạ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-18', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-19')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #19: Điểm OJT có tính vào GPA không?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-19', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-20')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #20: Nếu rớt OJT thì em phải đóng lại bao nhiêu tiền ạ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-20', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-21')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #21: Trường hợp nào thì sẽ được xem xét đặc cách OJT?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-21', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-22')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #22: Thời gian em sẽ tham gia trong Kỳ OJT như thế nào ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-22', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-23')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #23: Em hiện chưa đến Kỳ OJT nhưng em đang đi làm tại Công ty ABC thì em có được miễn Kỳ OJT không ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-23', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-faq-24')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'FAQ #24: Nếu em muốn tiếp tục làm việc tại doanh nghiệp hoặc được Doanh nghiệp nhận vào chính thức thì có được không ạ?', N'FAQ_OJT.xlsx - Phòng QHDN FPTU HCM', 'FAQ', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/faq_ojt.xlsx', 'vec-kdoc-faq-24', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-reg-01')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Tài liệu hướng dẫn sinh viên tham gia OJT (Chương trình trong nước)', N'TÀI LIỆU HƯỚNG DẪN SV OJT.pdf', 'REGULATION', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/ojt_docs.pdf', 'vec-kdoc-reg-01', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-reg-02')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Quy trình đề xuất doanh nghiệp ngoài danh sách & mẫu MOU', N'Tài liệu OJT Mục 5 & MOU mẫu', 'REGULATION', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/ojt_docs.pdf', 'vec-kdoc-reg-02', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-reg-03')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Tiêu chí đánh giá cuối kỳ OJT (40% Chuyên môn, 30% Kỹ năng mềm, 30% Thái độ)', N'ĐÁNH GIÁ CUỐI KỲ SV OJT.xlsx', 'REGULATION', NULL, '2026-09-01T00:00:00', 'HIGH', 'knowledge/ojt_docs.pdf', 'vec-kdoc-reg-03', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-ann-01')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Timeline dự kiến học kỳ OJT Spring 2027 (04/01/2027 - 12/04/2027)', N'Timeline OJT.jpg - P. QHDN', 'ANNOUNCEMENT', 'SP2027', '2026-10-15T00:00:00', 'MEDIUM', 'knowledge/ojt_docs.pdf', 'vec-kdoc-ann-01', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-ann-02')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Thông báo tham dự Orientation OJT Spring 2027', N'Email P. QHDN', 'ANNOUNCEMENT', 'SP2027', '2026-10-12T00:00:00', 'HIGH', 'knowledge/ojt_docs.pdf', 'vec-kdoc-ann-02', 1);
END
IF NOT EXISTS (SELECT 1 FROM dbo.KnowledgeDocument WHERE Vector_Point_ID = 'vec-kdoc-ann-03')
BEGIN
    INSERT INTO dbo.KnowledgeDocument (Document_Title, Source_Name, Document_Type, Applicable_Term_Code, Effective_From_At, Confidence_Level, Storage_Path, Vector_Point_ID, Is_Active)
    VALUES (N'Thông báo mở cổng đăng ký doanh nghiệp OJT kỳ Spring 2027', N'Email P. QHDN 18/11/2026', 'ANNOUNCEMENT', 'SP2027', '2026-11-18T00:00:00', 'HIGH', 'knowledge/ojt_docs.pdf', 'vec-kdoc-ann-03', 1);
END
GO

-- -----------------------------------------------------------------------------
-- 4. 25 ChatSessions, ~80 ChatMessages & ChatMessage_KnowledgeDocument
-- -----------------------------------------------------------------------------
DECLARE @SessId BIGINT, @BotId BIGINT;
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180001')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'SE180001';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180001';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Kỳ OJT diễn ra trong bao lâu ?', NULL, 0, NULL, NULL, '2026-12-02T09:01:00'),
        (@SessId, 'BOT', N'Thời gian chuẩn của Kỳ OJT là 14 tuần, tính từ ngày sinh viên chính thức Onboard tại Doanh nghiệp. Tùy theo tình hình thực tế và yêu cầu của Doanh nghiệp, thời gian có thể thay đổi nhưng không ít hơn 12 tuần.  VD: Kỳ Fall 2026 bắt đầu OJT từ ngày 07/09 đến ngày 14/12/2026. (Nguồn: FAQ #01)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:01:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (SE180001) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:01:30', '2026-12-02T09:01:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:01:00', '2026-12-02T10:01:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180002')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'AI180002';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180002';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Chương trình OJT của trường mình khác gì với chương trình thực tập thông thường của Trường khác ?', NULL, 0, NULL, NULL, '2026-12-02T09:02:00'),
        (@SessId, 'BOT', N'Kỳ OJT và kỳ thực tập có một điểm giống nhau: sinh viên đều được trải nghiệm làm việc và học tập thực tế tại doanh nghiệp, tích lũy thêm kiến thức và kỹ năng. Tuy nhiên, hai chương trình khác nhau ở những điểm cốt lõi sau:  - Về thời điểm: Kỳ OJT bắt đầu ngay ở Học kỳ 6, sau khi sinh viên hoàn thành khối kiến thức nền tảng ở 5 học kỳ đầu; kết thúc OJT, sinh viên quay lại trường học tiếp các học ph (Nguồn: FAQ #02)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:02:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (AI180002) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:02:30', '2026-12-02T09:02:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:02:00', '2026-12-02T10:02:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-02'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180003')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'SE180003';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180003';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Buổi Orientation OJT được tổ chức khi nào?', NULL, 0, NULL, NULL, '2026-12-02T09:03:00'),
        (@SessId, 'BOT', N'Vào tuần thứ 8 của học kỳ ngay trước khi đi OJT, sinh viên sẽ tham gia buổi Orientation. Tại buổi này, Nhà trường phổ biến và sinh hoạt nội quy, các quy định về OJT, hướng dẫn thủ tục và cách thức chuẩn bị, đồng thời trực tiếp giải đáp thắc mắc cho sinh viên. Đây cũng là dịp để sinh viên giao lưu với các Doanh nghiệp và với các anh chị sinh viên đã đi OJT ở các kỳ trước. Ngoài ra, sinh viên còn đư (Nguồn: FAQ #03)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:03:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (SE180003) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:03:30', '2026-12-02T09:03:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:03:00', '2026-12-02T10:03:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-03'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180004')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IA180004';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180004';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Khi nào sẽ được bắt đầu đăng ký Doanh nghiệp OJT ?', NULL, 0, NULL, NULL, '2026-12-02T09:04:00'),
        (@SessId, 'BOT', N'Sau buổi Orientation, dự kiến vào khoảng tuần thứ 12 (4 tuần sau Orientation), Nhà trường sẽ có thông báo cho sinh viên đăng ký đi OJT. Trong thời gian này, Nhà trường cũng cung cấp thông tin các Doanh nghiệp để sinh viên tìm hiểu trước khi đăng ký.  Kỳ Fall 2026 mở Form tiếp nhận đăng ký từ ngày 11/08 đến ngày 14/08/2026 (thông tin và hướng dẫn được gửi qua mail trước ngày 11/08). (Nguồn: FAQ #04)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:04:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (IA180004) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:04:30', '2026-12-02T09:04:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:04:00', '2026-12-02T10:04:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-04'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180005')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'GD180005';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180005';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Sinh viên có được tham gia OJT tại các Doanh nghiệp nằm ngoài Danh sách của Trường không ?', NULL, 0, NULL, NULL, '2026-12-02T09:05:00'),
        (@SessId, 'BOT', N'Về nguyên tắc, sinh viên sẽ đi theo sự phân bổ của Nhà trường vào các Doanh nghiệp đối tác. Tuy nhiên, nếu sinh viên có nguyện vọng đăng ký Doanh nghiệp ngoài Danh sách, vui lòng tham khảo hướng dẫn chi tiết về việc Đề xuất Doanh nghiệp trong Tài liệu OJT (đã gửi qua mail hoặc theo Link bên cạnh). (Nguồn: FAQ #05)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:05:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (GD180005) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:05:30', '2026-12-02T09:05:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:05:00', '2026-12-02T10:05:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-05'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180006')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'MC180006';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180006';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em thích theo một mảng cụ thể (ví dụ 3D, mảng chuyên sâu em định hướng…) nhưng trong danh sách doanh nghiệp của trường không có vị trí đúng mảng đó thì em phải làm sao ?', NULL, 0, NULL, NULL, '2026-12-02T09:06:00'),
        (@SessId, 'BOT', N'Đây là thắc mắc rất thường gặp. Mục đích của OJT là để sinh viên trang bị kiến thức, kỹ năng và được trải nghiệm môi trường làm việc có liên quan đến ngành học, chứ không tập trung vào nguyện vọng hay định hướng nghề nghiệp cá nhân của từng sinh viên.  Tại thời điểm đi OJT, sinh viên mới hoàn thành 5 học kỳ kiến thức nền tảng, chưa chọn chuyên ngành hẹp và chưa được đào tạo chuyên sâu. Vì vậy, tro (Nguồn: FAQ #06)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:06:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (MC180006) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'ANSWERED', '2026-12-02T09:06:30', '2026-12-02T09:06:30'),
        (@SessId, 'ADMIN', N'Phòng QHDN đã ghi nhận trường hợp của bạn, vui lòng theo dõi thông báo xử lý trên hệ thống.', NULL, 1, 'ANSWERED', '2026-12-02T10:06:00', '2026-12-02T10:06:00');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-06'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180007')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IB180007';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180007';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Bao lâu sau khi đăng ký thì doanh nghiệp sẽ gọi phỏng vấn?', NULL, 0, NULL, NULL, '2026-12-02T09:07:00'),
        (@SessId, 'BOT', N'Tùy theo yêu cầu của từng Doanh nghiệp, đơn vị sẽ tiếp nhận, sàng lọc và phỏng vấn/Test (nếu có) để sắp xếp vị trí phù hợp với năng lực của từng sinh viên. Đợt phỏng vấn dự kiến diễn ra từ ngày 16/08 đến ngày 06/09/2026.  Trong thời gian này, sinh viên cần chủ động thường xuyên kiểm tra Mail/Điện thoại/Zalo để tránh bỏ lỡ thông báo.  Nếu đến ngày 06/09 mà vẫn chưa nhận được thông báo nào, sinh viê (Nguồn: FAQ #07)', 'NOT_CORRECT', 0, NULL, NULL, '2026-12-02T09:07:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (IB180007) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'PENDING', '2026-12-02T09:07:30', '2026-12-02T09:07:30');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-07'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180008')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'JP180008';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180008';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Sinh viên cần chuẩn bị gì trước khi đi OJT?', NULL, 0, NULL, NULL, '2026-12-02T09:08:00'),
        (@SessId, 'BOT', N'Sinh viên cần nghiên cứu kỹ Tài liệu về OJT và bắt buộc tham gia đầy đủ buổi Orientation để nắm rõ về quy định, thời gian, các vấn đề liên quan đến Kỳ OJT.  Sinh viên cần chuẩn bị hoàn chỉnh CV/Portfolio trước khi đăng ký Doanh nghiệp.  Chủ động thường xuyên kiểm tra Mail/Số điện thoại/Zalo để tránh bị bỏ lỡ thông báo từ Doanh nghiệp hoặc từ Trường. (Nguồn: FAQ #08)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:08:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (JP180008) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'PENDING', '2026-12-02T09:08:30', '2026-12-02T09:08:30');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-08'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180009')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'SE180009';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180009';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Cách tính điểm và đánh giá cuối kỳ như thế nào?', NULL, 0, NULL, NULL, '2026-12-02T09:09:00'),
        (@SessId, 'BOT', N'Kết quả OJT do Doanh nghiệp đánh giá dựa trên 3 cột điểm thành phần (kỹ năng mềm, kỹ năng chuyên môn, thái độ). Sinh viên được công nhận ĐẠT khi điểm tổng hợp trung bình các tiêu chí từ 5 trở lên (tức 50% theo thang điểm 10) và đồng thời không có tiêu chí nào dưới 4.   Nhà trường không can thiệp vào quá trình đánh giá điểm OJT của Doanh nghiệp.  VD: Nếu một trong 3 cột điểm có điểm dưới 4, hoặc đi (Nguồn: FAQ #09)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:09:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (SE180009) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'PENDING', '2026-12-02T09:09:30', '2026-12-02T09:09:30');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-09'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180010')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'AI180010';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180010';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Sinh viên có được phép đăng ký cùng lúc nhiều Doanh nghiệp không ?', NULL, 0, NULL, NULL, '2026-12-02T09:10:00'),
        (@SessId, 'BOT', N'Mỗi sinh viên chỉ chọn và đăng ký một Doanh nghiệp. Trong trường hợp Doanh nghiệp đã chọn từ chối tiếp nhận, Nhà trường (P.QHDN) sẽ hỗ trợ sắp xếp, phân bổ sinh viên sang một Doanh nghiệp khác. (Nguồn: FAQ #10)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:10:03'),
        (@SessId, 'STUDENT', N'Trường hợp riêng của em (AI180010) có thể xin xác nhận bổ sung từ P. QHDN không ạ?', NULL, 1, 'PENDING', '2026-12-02T09:10:30', '2026-12-02T09:10:30');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-10'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180011')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IA180011';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180011';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em vừa đăng ký tham gia OJT Nước ngoài và OJT trong nước thì có được không ?', NULL, 0, NULL, NULL, '2026-12-02T09:11:00'),
        (@SessId, 'BOT', N'Sinh viên chỉ được phép chọn tham gia 1 trong 2 chương trình (trong nước hoặc nước ngoài), không được tham gia song song cùng lúc. Vì thời gian và thủ tục đăng ký của hai chương trình khác nhau, sinh viên cần phối hợp chặt chẽ và theo dõi thông báo của Phòng QHDN và Phòng IC-PDP để được tư vấn, hỗ trợ tốt nhất.  Liên quan đến OJT nước ngoài, sinh viên liên hệ Phòng IC-PDP: https://www.facebook.com (Nguồn: FAQ #11)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:11:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-11'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IS180012')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IS180012';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IS180012';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Khi đi OJT thì em có nhận được lương không ?', NULL, 0, NULL, NULL, '2026-12-02T09:12:00'),
        (@SessId, 'BOT', N'Việc nhận lương/phụ cấp tùy thuộc vào chính sách của từng Doanh nghiệp và vị trí công việc, dựa trên sự thỏa thuận trực tiếp giữa sinh viên và Doanh nghiệp; Nhà trường không can thiệp.  Nhà trường khuyến khích sinh viên tập trung vào mục tiêu trải nghiệm môi trường thực tế và rèn luyện kỹ năng.  Thông tin chi tiết về chế độ (nếu có), sinh viên xem trong Form/Tài liệu Doanh nghiệp đã gửi qua mail h (Nguồn: FAQ #12)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:12:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-12'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180013')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'GD180013';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180013';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Sau khi hoàn thành xong OJT nếu em muốn ở lại để tiếp tục thì có được không ?', NULL, 0, NULL, NULL, '2026-12-02T09:13:00'),
        (@SessId, 'BOT', N'Sau khi hoàn thành học kỳ OJT, nếu sinh viên có hợp đồng làm việc với doanh nghiệp sẽ được nhà trường xem xét miễn điểm danh ở các học kỳ tiếp theo. Sinh viên theo dõi hướng dẫn của Phòng Tổ chức và Quản lý đào tạo và làm thủ tục đề nghị trên FAP. (Nguồn: FAQ #13)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:13:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-13'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180014')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'MC180014';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180014';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em chưa đủ điều kiện OJT thì có thể vẫn được tham gia OJT không ?', NULL, 0, NULL, NULL, '2026-12-02T09:14:00'),
        (@SessId, 'BOT', N'Để tham gia OJT, sinh viên cần hoàn thành tối thiểu 90% tổng số tín chỉ các học phần chuyên môn trước giai đoạn OJT (không bao gồm Giáo dục thể chất); riêng sinh viên hệ JS cần đạt thêm môn JPD133. Một số trường hợp đặc biệt, sinh viên có thể làm đơn xin đi OJT — liên hệ Phòng Tổ chức và Quản lý đào tạo để được hướng dẫn. Để biết thêm chi tiết, sinh viên tham khảo tài liệu hướng dẫn trên FPT Unive (Nguồn: FAQ #14)', 'NOT_CORRECT', 0, NULL, NULL, '2026-12-02T09:14:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-14'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180015')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IB180015';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180015';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Nếu em liên tục bị các DN mà em chọn từ chối thì em phải làm sao ?', NULL, 0, NULL, NULL, '2026-12-02T09:15:00'),
        (@SessId, 'BOT', N'Việc phân bổ và sắp xếp sinh viên tham gia OJT nhằm đảm bảo cam kết của Nhà trường với Doanh nghiệp, do đó sinh viên cần tuân thủ đúng hướng dẫn. Trong trường hợp bị nhiều Doanh nghiệp từ chối, Nhà trường sẽ chỉ định Doanh nghiệp OJT để sinh viên hoàn thành đúng tiến độ. Với một số trường hợp đặc biệt, sinh viên vui lòng liên hệ Phòng QHDN để được hướng dẫn. (Nguồn: FAQ #15)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:15:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-15'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180016')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'JP180016';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180016';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em đã tham gia phỏng vấn tại DN mà em đăng ký nhưng vẫn chưa thấy phản hồi nào từ DN về kết quả, em phải làm sao ?', NULL, 0, NULL, NULL, '2026-12-02T09:16:00'),
        (@SessId, 'BOT', N'Nếu tính từ ngày phỏng vấn mà sau hơn 7 ngày vẫn chưa có thông báo, sinh viên cần chủ động liên hệ hỏi lại Doanh nghiệp, hoặc liên hệ P.QHDN qua Mail/Hotline để được hỗ trợ kiểm tra thông tin. Trong thời gian này, sinh viên nên thường xuyên kiểm tra Mail/Điện thoại/Zalo (lưu ý kiểm tra cả hộp thư spam). (Nguồn: FAQ #16)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:16:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-16'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180017')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'SE180017';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180017';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Khi đăng ký DN xong, em nhận thấy DN đầu tiên không phù hợp nữa và muốn đi DN 2 hoặc 3 thì có được không?', NULL, 0, NULL, NULL, '2026-12-02T09:17:00'),
        (@SessId, 'BOT', N'Sinh viên đã có hơn 1 tháng để tìm hiểu kỹ lưỡng các Doanh nghiệp trước khi cổng đăng ký mở, vì vậy các bạn cần cân nhắc thật kỹ trước khi đăng ký. Sau khi đã đăng ký và dữ liệu được chuyển sang phía Doanh nghiệp, Nhà trường chỉ xem xét việc thay đổi trong trường hợp sinh viên có lý do chính đáng. Do đó, sinh viên không tự ý thay đổi nguyện vọng khi chưa có sự đồng ý của Nhà trường. Nếu có nhu cầu (Nguồn: FAQ #17)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:17:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-17'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180018')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'AI180018';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'AI180018';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em được bảo lưu kỳ OJT trong bao lâu ạ?', NULL, 0, NULL, NULL, '2026-12-02T09:18:00'),
        (@SessId, 'BOT', N'Liên quan đến việc bảo lưu/tạm hoãn Kỳ OJT cũng tương tự các học kỳ khác, sinh viên có thể liên hệ Phòng Dịch vụ Sinh viên (P.DVSV) hoặc xem thông tin chính xác trên FAP. (Nguồn: FAQ #18)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:18:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-18'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180019')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IA180019';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IA180019';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Điểm OJT có tính vào GPA không?', NULL, 0, NULL, NULL, '2026-12-02T09:19:00'),
        (@SessId, 'BOT', N'Kết quả kỳ OJT được ghi nhận dưới dạng Đạt (Pass) hoặc Không đạt (Fail) và không tính vào điểm GPA (Nguồn: FAQ #19)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:19:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-19'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IS180020')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IS180020';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IS180020';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Nếu rớt OJT thì em phải đóng lại bao nhiêu tiền ạ?', NULL, 0, NULL, NULL, '2026-12-02T09:20:00'),
        (@SessId, 'BOT', N'Các nghĩa vụ tài chính được thực hiện theo đúng quy định của Nhà trường. Sinh viên vui lòng liên hệ Phòng Dịch vụ Sinh viên (P.DVSV) để được tư vấn chi tiết hơn. (Nguồn: FAQ #20)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:20:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-20'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180021')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'GD180021';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'GD180021';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Trường hợp nào thì sẽ được xem xét đặc cách OJT?', NULL, 0, NULL, NULL, '2026-12-02T09:21:00'),
        (@SessId, 'BOT', N'Sinh viên sẽ được xem xét đặc cách OJT nếu thiếu 1TC với trường hợp sinh viên đã đăng ký môn học trong block 3w hoặc thi thẩm định môn online nhưng sau khi có kết quả chưa đạt môn. Sinh viên làm đơn FAP trình bày và đóng học phí CN6 đúng hạn để nhà Trường xem xét. (Nguồn: FAQ #21)', 'NOT_CORRECT', 0, NULL, NULL, '2026-12-02T09:21:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-21'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180022')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'MC180022';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'MC180022';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Thời gian em sẽ tham gia trong Kỳ OJT như thế nào ?', NULL, 0, NULL, NULL, '2026-12-02T09:22:00'),
        (@SessId, 'BOT', N'Sinh viên có nghĩa vụ tham gia Kỳ OJT full-time trong 14 tuần theo quy định. Thời lượng và hình thức làm việc (Online/Offline) cụ thể do Doanh nghiệp sắp xếp và sinh viên phải tuân thủ nghiêm túc. Lưu ý: các trường hợp thường xuyên vắng mặt không có lý do chính đáng, nếu bị Doanh nghiệp phản hồi về Trường, sẽ bị trừ điểm đánh giá hoặc ghi nhận Không đạt Học kỳ OJT. (Nguồn: FAQ #22)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:22:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-22'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180023')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'IB180023';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'IB180023';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Em hiện chưa đến Kỳ OJT nhưng em đang đi làm tại Công ty ABC thì em có được miễn Kỳ OJT không ?', NULL, 0, NULL, NULL, '2026-12-02T09:23:00'),
        (@SessId, 'BOT', N'Kỳ OJT (Học kỳ 6) là một học kỳ bắt buộc nằm trong lộ trình đào tạo 9 học kỳ của Trường. Việc em chủ động đi làm sớm tại doanh nghiệp là một trải nghiệm cá nhân rất đáng khuyến khích, nhưng không thể dùng để thay thế hay quy đổi cho Kỳ OJT. Do đó, việc em chủ động làm việc tại một công ty khác trước đó sẽ không thỏa điều kiện để bỏ qua Kỳ OJT. Sinh viên bắt buộc phải tham gia và hoàn thành Kỳ 6 th (Nguồn: FAQ #23)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:23:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-23'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180024')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'JP180024';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'JP180024';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Nếu em muốn tiếp tục làm việc tại doanh nghiệp hoặc được Doanh nghiệp nhận vào chính thức thì có được không ạ?', NULL, 0, NULL, NULL, '2026-12-02T09:24:00'),
        (@SessId, 'BOT', N'Đối với sinh viên được Doanh nghiệp giữ lại khi hoàn thành xong kỳ OJT cần phải làm thủ tục miễn điểm danh ở trang FAP của sinh viên (tuân thủ đúng thời gian nộp đơn trên FAP) Phòng QHDN không có thẩm quyền duyệt đơn đó mà sẽ do phòng Đào tạo thực hiện (Nguồn: FAQ #24)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:24:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-24'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
IF NOT EXISTS (SELECT 1 FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180025')
BEGIN
    INSERT INTO dbo.ChatSession (Student_Profile_ID, Context_Term_Code, Is_Closed)
    SELECT Student_Profile_ID, 'SP2027', 0 FROM dbo.StudentProfile WHERE Student_Code = 'SE180025';
END
SELECT TOP 1 @SessId = cs.Chat_Session_ID FROM dbo.ChatSession cs JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = cs.Student_Profile_ID WHERE sp.Student_Code = 'SE180025';
IF NOT EXISTS (SELECT 1 FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId)
BEGIN
    INSERT INTO dbo.ChatMessage (Chat_Session_ID, Sender_Role, Message_Text, Feedback_Rating, Is_Escalated, Handling_Status, Escalated_At, Sent_At)
    VALUES
        (@SessId, 'STUDENT', N'Kỳ OJT diễn ra trong bao lâu ?', NULL, 0, NULL, NULL, '2026-12-02T09:25:00'),
        (@SessId, 'BOT', N'Thời gian chuẩn của Kỳ OJT là 14 tuần, tính từ ngày sinh viên chính thức Onboard tại Doanh nghiệp. Tùy theo tình hình thực tế và yêu cầu của Doanh nghiệp, thời gian có thể thay đổi nhưng không ít hơn 12 tuần.  VD: Kỳ Fall 2026 bắt đầu OJT từ ngày 07/09 đến ngày 14/12/2026. (Nguồn: FAQ #01)', 'HELPFUL', 0, NULL, NULL, '2026-12-02T09:25:03');
END
SELECT TOP 1 @BotId = Chat_Message_ID FROM dbo.ChatMessage WHERE Chat_Session_ID = @SessId AND Sender_Role = 'BOT';
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 1, 0.9100 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-faq-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
INSERT INTO dbo.ChatMessage_KnowledgeDocument (Chat_Message_ID, Knowledge_Document_ID, Citation_Order, Relevance_Score)
SELECT @BotId, kd.Knowledge_Document_ID, 2, 0.7850 FROM dbo.KnowledgeDocument kd WHERE kd.Vector_Point_ID = 'vec-kdoc-reg-01'
AND @BotId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.ChatMessage_KnowledgeDocument x WHERE x.Chat_Message_ID = @BotId AND x.Knowledge_Document_ID = kd.Knowledge_Document_ID);
GO

-- -----------------------------------------------------------------------------
-- 5. 100 Notifications (IN_APP + EMAIL, có Deduplication_Key theo SYS-03)
-- -----------------------------------------------------------------------------
INSERT INTO dbo.Notification (Account_ID, Notification_Channel, Notification_Type, Related_Entity_Type, Related_Entity_ID, Title_Text, Body_Text, Deduplication_Key, Scheduled_At, Sent_At, Delivery_Status, Retry_Count)
SELECT sp.Account_ID,
       ch.Channel,
       CASE WHEN a.Application_Status IN ('OFFERED','ACCEPTED') THEN 'OFFER_RECEIVED' WHEN a.Application_Status = 'INTERVIEW_SCHEDULED' THEN 'INTERVIEW_REMINDER' ELSE 'STATUS_CHANGED' END,
       'APPLICATION',
       a.Application_ID,
       CONCAT(N'Cập nhật trạng thái đơn #', a.Application_ID),
       CONCAT(N'Đơn ứng tuyển của bạn hiện ở trạng thái: ', a.Application_Status),
       CONCAT('APP_STATUS:', a.Application_ID, ':', a.Application_Status, ':', ch.Channel),
       a.Submitted_At,
       CASE WHEN ch.Channel = 'IN_APP' THEN a.Submitted_At ELSE NULL END,
       CASE WHEN ch.Channel = 'IN_APP' THEN 'SENT' ELSE 'PENDING' END,
       0
FROM (SELECT TOP 50 Application_ID, Term_Enrollment_ID, Application_Status, Submitted_At FROM dbo.Application ORDER BY Application_ID) a
JOIN dbo.TermEnrollment te ON te.Term_Enrollment_ID = a.Term_Enrollment_ID
JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID
CROSS JOIN (VALUES ('IN_APP'), ('EMAIL')) ch(Channel)
WHERE NOT EXISTS (
    SELECT 1 FROM dbo.Notification n
    WHERE n.Account_ID = sp.Account_ID
      AND n.Notification_Channel = ch.Channel
      AND n.Deduplication_Key = CONCAT('APP_STATUS:', a.Application_ID, ':', a.Application_Status, ':', ch.Channel)
);
GO
