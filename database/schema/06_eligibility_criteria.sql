SET QUOTED_IDENTIFIER ON;
GO
USE [SmartOjt];
GO

IF COL_LENGTH('dbo.TermEnrollment', 'Tuition_Paid') IS NULL
BEGIN
    ALTER TABLE dbo.TermEnrollment
        ADD Tuition_Paid BIT NOT NULL CONSTRAINT DF_TermEnrollment_TuitionPaid DEFAULT (1);
END
GO

IF COL_LENGTH('dbo.TermEnrollment', 'Credit_Percent') IS NULL
BEGIN
    ALTER TABLE dbo.TermEnrollment
        ADD Credit_Percent DECIMAL(5,2) NOT NULL CONSTRAINT DF_TermEnrollment_CreditPercent DEFAULT (95.00);
END
GO

-- Cập nhật vài sinh viên INELIGIBLE có tiêu chí rõ ràng (thiếu tín chỉ / chưa nộp học phí)
UPDATE dbo.TermEnrollment
SET Tuition_Paid = 0, Credit_Percent = 82.00
WHERE Enrollment_Status = 'INELIGIBLE';

-- Cập nhật Storage_Url cho các tài liệu đề xuất mẫu trỏ tới PDF thật trong frontend/public/org-jds/
UPDATE dbo.EnterpriseProposalDocument
SET Storage_Url = '/org-jds/org-01.pdf'
WHERE Storage_Url LIKE '%proposal_zalopay.pdf%';

UPDATE dbo.EnterpriseProposalDocument
SET Storage_Url = '/org-jds/org-02.pdf'
WHERE Storage_Url LIKE '%mou_zalopay.pdf%';

UPDATE dbo.EnterpriseProposalDocument
SET Storage_Url = '/org-jds/org-07.pdf'
WHERE Storage_Url LIKE '%proposal_nab.pdf%';
GO
