-- =============================================================================
-- SmartOJT - Deferred Foreign Key, Filtered Unique Indexes & Query Indexes
-- Nguồn trích dẫn:
--   - docs/06. Logical Data Model Specification.docx (Phần 3, Phụ lục A D2, Phụ lục B)
--   - plan/4. Data Modeling/2. Logical ERD/model_data.py
-- =============================================================================

USE [SmartOjt];
GO

-- -----------------------------------------------------------------------------
-- 1. Vòng khóa ngoại thứ hai giữa TermEnrollment và Application (Quyết định D2)
--    TermEnrollment(Placed_Application_ID) -> Application(Application_ID)
-- -----------------------------------------------------------------------------
ALTER TABLE dbo.TermEnrollment
    ADD CONSTRAINT FK_TermEnrollment_PlacedApplication
    FOREIGN KEY (Placed_Application_ID)
    REFERENCES dbo.Application(Application_ID)
    ON DELETE NO ACTION;
GO

ALTER TABLE dbo.TermEnrollment
    ADD CONSTRAINT FK_TermEnrollment_PlacedProposal
    FOREIGN KEY (Placed_Proposal_ID)
    REFERENCES dbo.EnterpriseProposal(Enterprise_Proposal_ID)
    ON DELETE NO ACTION;
GO

-- -----------------------------------------------------------------------------
-- 2. Filtered Unique Indexes (theo docs/06 Phần 3: các UNIQUE có điều kiện lọc)
-- -----------------------------------------------------------------------------

-- docs/06 §3.1: UQ_Account_External_Subject (WHERE External_Subject_ID IS NOT NULL)
CREATE UNIQUE NONCLUSTERED INDEX UQ_Account_External_Subject
    ON dbo.Account (External_Subject_ID)
    WHERE External_Subject_ID IS NOT NULL;
GO

-- docs/06 §3.1: UQ_Account_Feid_Username (WHERE Feid_Username IS NOT NULL)
CREATE UNIQUE NONCLUSTERED INDEX UQ_Account_Feid_Username
    ON dbo.Account (Feid_Username)
    WHERE Feid_Username IS NOT NULL;
GO

-- docs/06 §3.4: UQ_OrgMember_Org_Account (WHERE Account_ID IS NOT NULL)
CREATE UNIQUE NONCLUSTERED INDEX UQ_OrgMember_Org_Account
    ON dbo.OrganizationMember (Organization_ID, Account_ID)
    WHERE Account_ID IS NOT NULL;
GO

-- docs/06 §3.7: UQ_OjtTerm_Current (WHERE Is_Current = 1: tối đa một kỳ hiện tại)
CREATE UNIQUE NONCLUSTERED INDEX UQ_OjtTerm_Current
    ON dbo.OjtTerm (Is_Current)
    WHERE Is_Current = 1;
GO

-- docs/06 §3.11: UQ_TermEnrollment_Placed (WHERE Placed_Application_ID IS NOT NULL - BR-01)
CREATE UNIQUE NONCLUSTERED INDEX UQ_TermEnrollment_Placed
    ON dbo.TermEnrollment (Placed_Application_ID)
    WHERE Placed_Application_ID IS NOT NULL;
GO

-- docs/06 §3.17: UQ_Offer_Active (WHERE Offer_Status IN ('OFFERED','ACCEPTED'))
CREATE UNIQUE NONCLUSTERED INDEX UQ_Offer_Active
    ON dbo.Offer (Application_ID)
    WHERE Offer_Status IN ('OFFERED', 'ACCEPTED');
GO

-- -----------------------------------------------------------------------------
-- 3. Nonclustered Indexes phục vụ truy vấn và Background Jobs (docs/05 §4.1)
-- -----------------------------------------------------------------------------

-- JobPosting: lọc theo kỳ, trạng thái, hạn nộp (FN-POST-01, FN-SYS-01)
CREATE NONCLUSTERED INDEX IX_JobPosting_Term_Status_Deadline
    ON dbo.JobPosting (Ojt_Term_ID, Posting_Status, Deadline_At)
    WHERE Deleted_At IS NULL;
GO

-- Application: tra cứu theo tin tuyển dụng & trạng thái (FN-APP-05, FN-ADM-19)
CREATE NONCLUSTERED INDEX IX_Application_Posting_Status
    ON dbo.Application (Job_Posting_ID, Application_Status);
GO

-- ApplicationStatusHistory: dựng timeline theo đơn (FN-APP-03)
CREATE NONCLUSTERED INDEX IX_AppStatusHistory_App_ChangedAt
    ON dbo.ApplicationStatusHistory (Application_ID, Changed_At);
GO

-- Interview: kiểm tra trùng lịch & nhắc lịch (BR-05, FN-SYS-03)
CREATE NONCLUSTERED INDEX IX_Interview_Status_StartsAt
    ON dbo.Interview (Interview_Status, Starts_At, Ends_At);
GO

-- Offer: tính chỉ tiêu còn lại (D1) & job thu hồi Offer quá hạn (FN-SYS-02)
CREATE NONCLUSTERED INDEX IX_Offer_Status_ExpiresAt
    ON dbo.Offer (Offer_Status, Expires_At)
    INCLUDE (Application_ID);
GO

-- Notification: hiển thị hộp thư của tài khoản & job gửi thông báo (FN-NOTI-01, FN-SYS-05)
CREATE NONCLUSTERED INDEX IX_Notification_Account_Status_Scheduled
    ON dbo.Notification (Account_ID, Delivery_Status, Scheduled_At);
GO

-- ChatMessage: lấy lịch sử phiên & hàng đợi câu hỏi chuyển tiếp QHDN (FN-ADM-24)
CREATE NONCLUSTERED INDEX IX_ChatMessage_Session_SentAt
    ON dbo.ChatMessage (Chat_Session_ID, Sent_At);
GO

CREATE NONCLUSTERED INDEX IX_ChatMessage_Escalation_Queue
    ON dbo.ChatMessage (Is_Escalated, Handling_Status, Escalated_At)
    WHERE Is_Escalated = 1;
GO

-- TermEnrollment: mỗi đề xuất được duyệt chỉ gắn tối đa 1 TermEnrollment (BR-01)
CREATE UNIQUE NONCLUSTERED INDEX UQ_TermEnrollment_PlacedProposal
    ON dbo.TermEnrollment (Placed_Proposal_ID)
    WHERE Placed_Proposal_ID IS NOT NULL;
GO

-- EnterpriseProposal: mỗi sinh viên trong kỳ chỉ có tối đa 1 đề xuất đang hiệu lực
CREATE UNIQUE NONCLUSTERED INDEX UQ_EnterpriseProposal_Active
    ON dbo.EnterpriseProposal (Term_Enrollment_ID)
    WHERE Proposal_Status IN ('SUBMITTED', 'NEED_SUPPLEMENT', 'APPROVED_PENDING_HARDCOPY', 'COMPLETED');
GO

-- EnterpriseProposal: Admin lọc theo trạng thái & theo dõi SLA 7 ngày làm việc
CREATE NONCLUSTERED INDEX IX_EnterpriseProposal_Status_Sla
    ON dbo.EnterpriseProposal (Proposal_Status, Sla_Deadline_At);
GO
