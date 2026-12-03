SET QUOTED_IDENTIFIER ON;
GO
USE [SmartOjt];
GO

-- 1. Tạo bảng dbo.EnterpriseProposal nếu chưa có
IF OBJECT_ID('dbo.EnterpriseProposal', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.EnterpriseProposal (
        Enterprise_Proposal_ID       INT IDENTITY(1,1) NOT NULL,
        Term_Enrollment_ID           INT               NOT NULL,
        Condition_Type               VARCHAR(30)       NOT NULL,
        Time_Condition_Confirmed     BIT               NOT NULL CONSTRAINT DF_EnterpriseProposal_TimeCond DEFAULT (0),
        Mou_Agreement_Confirmed      BIT               NOT NULL CONSTRAINT DF_EnterpriseProposal_MouCond DEFAULT (0),
        Defer_Mou                    BIT               NOT NULL CONSTRAINT DF_EnterpriseProposal_DeferMou DEFAULT (0),
        Student_Commitment_Confirmed BIT               NOT NULL CONSTRAINT DF_EnterpriseProposal_Commitment DEFAULT (0),
        Company_Name                 NVARCHAR(200)     NOT NULL,
        Position_Title               NVARCHAR(200)     NOT NULL,
        Job_Description              NVARCHAR(2000)    NOT NULL,
        Weekly_Hours                 INT               NOT NULL,
        Salary_Text                  NVARCHAR(150)     NULL,
        Company_Address              NVARCHAR(300)     NOT NULL,
        Company_Website              VARCHAR(300)      NULL,
        Company_Nationality          NVARCHAR(100)     NULL,
        Company_Size                 NVARCHAR(100)     NULL,
        Industry_Field               NVARCHAR(150)     NOT NULL,
        Contact_Name                 NVARCHAR(150)     NOT NULL,
        Contact_Title                NVARCHAR(150)     NULL,
        Contact_Phone                VARCHAR(30)       NOT NULL,
        Contact_Email                VARCHAR(254)      NOT NULL,
        Proposal_Status              VARCHAR(30)       NOT NULL CONSTRAINT DF_EnterpriseProposal_Status DEFAULT ('DRAFT'),
        Review_Note                  NVARCHAR(1000)    NULL,
        Reviewed_By_Account_ID       INT               NULL,
        Submitted_At                 DATETIME2(7)      NULL,
        Sla_Deadline_At              DATETIME2(7)      NULL,
        Reviewed_At                  DATETIME2(7)      NULL,
        Hardcopy_Received_At         DATETIME2(7)      NULL,
        Created_At                   DATETIME2(7)      NOT NULL CONSTRAINT DF_EnterpriseProposal_CreatedAt DEFAULT (SYSDATETIME()),
        Updated_At                   DATETIME2(7)      NOT NULL CONSTRAINT DF_EnterpriseProposal_UpdatedAt DEFAULT (SYSDATETIME()),

        CONSTRAINT PK_EnterpriseProposal PRIMARY KEY CLUSTERED (Enterprise_Proposal_ID),
        CONSTRAINT FK_EnterpriseProposal_TermEnrollment FOREIGN KEY (Term_Enrollment_ID) REFERENCES dbo.TermEnrollment(Term_Enrollment_ID) ON DELETE NO ACTION,
        CONSTRAINT FK_EnterpriseProposal_ReviewedBy FOREIGN KEY (Reviewed_By_Account_ID) REFERENCES dbo.Account(Account_ID) ON DELETE NO ACTION,
        CONSTRAINT CK_EnterpriseProposal_ConditionType CHECK (Condition_Type IN ('ACTIVE_PROJECT', 'VNR500_OR_MNC')),
        CONSTRAINT CK_EnterpriseProposal_WeeklyHours CHECK (Weekly_Hours BETWEEN 1 AND 80),
        CONSTRAINT CK_EnterpriseProposal_Status CHECK (Proposal_Status IN (
            'DRAFT', 'SUBMITTED', 'NEED_SUPPLEMENT',
            'APPROVED_PENDING_HARDCOPY', 'COMPLETED', 'REJECTED', 'WITHDRAWN'
        ))
    );
END
GO

-- 2. Tạo bảng dbo.EnterpriseProposalDocument nếu chưa có
IF OBJECT_ID('dbo.EnterpriseProposalDocument', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.EnterpriseProposalDocument (
        Proposal_Document_ID   INT IDENTITY(1,1) NOT NULL,
        Enterprise_Proposal_ID INT               NOT NULL,
        Document_Type          VARCHAR(25)       NOT NULL,
        Original_File_Name     NVARCHAR(255)     NOT NULL,
        Storage_Url            VARCHAR(500)      NOT NULL,
        Storage_Public_Id      VARCHAR(255)      NULL,
        Content_Type           VARCHAR(100)      NOT NULL,
        File_Size_Byte         BIGINT            NOT NULL,
        Uploaded_At            DATETIME2(7)      NOT NULL CONSTRAINT DF_EnterpriseProposalDoc_UploadedAt DEFAULT (SYSDATETIME()),

        CONSTRAINT PK_EnterpriseProposalDocument PRIMARY KEY CLUSTERED (Proposal_Document_ID),
        CONSTRAINT FK_EnterpriseProposalDoc_Proposal FOREIGN KEY (Enterprise_Proposal_ID) REFERENCES dbo.EnterpriseProposal(Enterprise_Proposal_ID) ON DELETE CASCADE,
        CONSTRAINT CK_EnterpriseProposalDoc_Type CHECK (Document_Type IN ('PROPOSAL_FORM', 'MOU', 'EVIDENCE')),
        CONSTRAINT CK_EnterpriseProposalDoc_FileSize CHECK (File_Size_Byte > 0 AND File_Size_Byte <= 10485760)
    );
END
GO

-- 3. Bổ sung cột Placed_Proposal_ID vào dbo.TermEnrollment và cập nhật CK_TermEnrollment_Placed
IF COL_LENGTH('dbo.TermEnrollment', 'Placed_Proposal_ID') IS NULL
BEGIN
    ALTER TABLE dbo.TermEnrollment ADD Placed_Proposal_ID INT NULL;
END
GO

IF OBJECT_ID('dbo.FK_TermEnrollment_PlacedProposal', 'F') IS NULL
BEGIN
    ALTER TABLE dbo.TermEnrollment
        ADD CONSTRAINT FK_TermEnrollment_PlacedProposal
        FOREIGN KEY (Placed_Proposal_ID) REFERENCES dbo.EnterpriseProposal(Enterprise_Proposal_ID) ON DELETE NO ACTION;
END
GO

IF OBJECT_ID('dbo.CK_TermEnrollment_Placed', 'C') IS NOT NULL
BEGIN
    ALTER TABLE dbo.TermEnrollment DROP CONSTRAINT CK_TermEnrollment_Placed;
END
GO

ALTER TABLE dbo.TermEnrollment
    ADD CONSTRAINT CK_TermEnrollment_Placed CHECK (
        (Enrollment_Status = 'PLACED' AND (
            (Placed_Application_ID IS NOT NULL AND Placed_Proposal_ID IS NULL)
            OR
            (Placed_Application_ID IS NULL AND Placed_Proposal_ID IS NOT NULL)
        ))
        OR
        (Enrollment_Status <> 'PLACED' AND Placed_Application_ID IS NULL AND Placed_Proposal_ID IS NULL)
    );
GO

-- 4. Indexes
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'UQ_TermEnrollment_PlacedProposal' AND object_id = OBJECT_ID('dbo.TermEnrollment'))
BEGIN
    CREATE UNIQUE NONCLUSTERED INDEX UQ_TermEnrollment_PlacedProposal
        ON dbo.TermEnrollment (Placed_Proposal_ID)
        WHERE Placed_Proposal_ID IS NOT NULL;
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'UQ_EnterpriseProposal_Active' AND object_id = OBJECT_ID('dbo.EnterpriseProposal'))
BEGIN
    CREATE UNIQUE NONCLUSTERED INDEX UQ_EnterpriseProposal_Active
        ON dbo.EnterpriseProposal (Term_Enrollment_ID)
        WHERE Proposal_Status IN ('SUBMITTED', 'NEED_SUPPLEMENT', 'APPROVED_PENDING_HARDCOPY', 'COMPLETED');
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'IX_EnterpriseProposal_Status_Sla' AND object_id = OBJECT_ID('dbo.EnterpriseProposal'))
BEGIN
    CREATE NONCLUSTERED INDEX IX_EnterpriseProposal_Status_Sla
        ON dbo.EnterpriseProposal (Proposal_Status, Sla_Deadline_At);
END
GO
