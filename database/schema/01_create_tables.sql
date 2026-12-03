-- =============================================================================
-- SmartOJT - Logical Data Model DDL (28 Tables, 273 Columns, 3NF)
-- Nguồn trích dẫn:
--   - docs/06. Logical Data Model Specification.docx (Phần 3: 3.1..3.28; Phụ lục A, B)
--   - plan/4. Data Modeling/2. Logical ERD/model_data.py (28 bảng, 273 cột, 36 quan hệ)
-- Lưu ý:
--   - Toàn bộ cột, kiểu dữ liệu SQL Server, NULL/NOT NULL, DEFAULT, CHECK và ON DELETE
--     khớp 1:1 với docs/06 và model_data.py.
--   - Vòng FK thứ hai TermEnrollment(Placed_Application_ID) -> Application(Application_ID)
--     và các Filtered Unique Indexes nằm trong 02_constraints_and_indexes.sql (Quyết định D2).
-- =============================================================================

USE [SmartOjt];
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- =============================================================================
-- NHÓM 1: DANH TÍNH VÀ TỔ CHỨC (6 bảng)
-- =============================================================================

-- 3.1. Account (18 cột)
CREATE TABLE dbo.Account (
    Account_ID                  INT IDENTITY(1,1) NOT NULL,
    Email                       VARCHAR(254)      NOT NULL,
    Display_Name                NVARCHAR(150)     NOT NULL,
    Login_Provider              VARCHAR(20)       NOT NULL CONSTRAINT DF_Account_LoginProvider DEFAULT ('GOOGLE'),
    External_Subject_ID         VARCHAR(100)      NULL,
    Feid_Username               VARCHAR(50)       NULL,
    Password_Hash               VARCHAR(255)      NULL,
    Is_Password_Change_Required BIT               NOT NULL CONSTRAINT DF_Account_PwdChangeReq DEFAULT (0),
    Failed_Login_Count          INT               NOT NULL CONSTRAINT DF_Account_FailedLogin DEFAULT (0),
    Lockout_Ends_At             DATETIME2(7)      NULL,
    Account_Role                VARCHAR(20)       NOT NULL,
    Account_Status              VARCHAR(20)       NOT NULL CONSTRAINT DF_Account_Status DEFAULT ('PENDING'),
    Lock_Reason                 NVARCHAR(300)     NULL,
    Last_Login_At               DATETIME2(7)      NULL,
    Last_Login_IP               VARCHAR(45)       NULL,
    Created_At                  DATETIME2(7)      NOT NULL CONSTRAINT DF_Account_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At                  DATETIME2(7)      NOT NULL CONSTRAINT DF_Account_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At                  DATETIME2(7)      NULL,

    CONSTRAINT PK_Account PRIMARY KEY CLUSTERED (Account_ID),
    CONSTRAINT UQ_Account_Email UNIQUE (Email),
    CONSTRAINT CK_Account_Role CHECK (Account_Role IN ('STUDENT', 'RECRUITER', 'ADMIN')),
    CONSTRAINT CK_Account_Status CHECK (Account_Status IN ('ACTIVE', 'LOCKED', 'PENDING')),
    CONSTRAINT CK_Account_Login_Provider CHECK (Login_Provider IN ('GOOGLE', 'FEID')),
    CONSTRAINT CK_Account_Credential CHECK (
        (Login_Provider = 'GOOGLE' AND Password_Hash IS NULL AND Feid_Username IS NULL)
        OR
        (Login_Provider = 'FEID' AND Password_Hash IS NOT NULL AND Feid_Username IS NOT NULL AND Account_Role IN ('STUDENT', 'RECRUITER'))
    ),
    CONSTRAINT CK_Account_Failed_Login CHECK (Failed_Login_Count >= 0)
);
GO

-- 3.5. Major (6 cột)
CREATE TABLE dbo.Major (
    Major_ID    INT IDENTITY(1,1) NOT NULL,
    Major_Code  VARCHAR(20)       NOT NULL,
    Major_Name  NVARCHAR(150)     NOT NULL,
    Is_Active   BIT               NOT NULL CONSTRAINT DF_Major_IsActive DEFAULT (1),
    Created_At  DATETIME2(7)      NOT NULL CONSTRAINT DF_Major_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At  DATETIME2(7)      NOT NULL CONSTRAINT DF_Major_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Major PRIMARY KEY CLUSTERED (Major_ID),
    CONSTRAINT UQ_Major_Code UNIQUE (Major_Code),
    CONSTRAINT UQ_Major_Name UNIQUE (Major_Name)
);
GO

-- 3.6. Skill (6 cột)
CREATE TABLE dbo.Skill (
    Skill_ID       INT IDENTITY(1,1) NOT NULL,
    Skill_Name     NVARCHAR(100)     NOT NULL,
    Skill_Category VARCHAR(30)       NULL,
    Is_Active      BIT               NOT NULL CONSTRAINT DF_Skill_IsActive DEFAULT (1),
    Created_At     DATETIME2(7)      NOT NULL CONSTRAINT DF_Skill_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At     DATETIME2(7)      NOT NULL CONSTRAINT DF_Skill_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Skill PRIMARY KEY CLUSTERED (Skill_ID),
    CONSTRAINT UQ_Skill_Name UNIQUE (Skill_Name)
);
GO

-- 3.7. OjtTerm (8 cột)
CREATE TABLE dbo.OjtTerm (
    Ojt_Term_ID INT IDENTITY(1,1) NOT NULL,
    Term_Code   VARCHAR(20)       NOT NULL,
    Term_Name   NVARCHAR(100)     NOT NULL,
    Starts_At   DATETIME2(7)      NOT NULL,
    Ends_At     DATETIME2(7)      NOT NULL,
    Is_Current  BIT               NOT NULL CONSTRAINT DF_OjtTerm_IsCurrent DEFAULT (0),
    Created_At  DATETIME2(7)      NOT NULL CONSTRAINT DF_OjtTerm_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At  DATETIME2(7)      NOT NULL CONSTRAINT DF_OjtTerm_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_OjtTerm PRIMARY KEY CLUSTERED (Ojt_Term_ID),
    CONSTRAINT UQ_OjtTerm_Code UNIQUE (Term_Code),
    CONSTRAINT CK_OjtTerm_Period CHECK (Ends_At > Starts_At)
);
GO

-- 3.3. Organization (13 cột)
CREATE TABLE dbo.Organization (
    Organization_ID        INT IDENTITY(1,1) NOT NULL,
    Organization_Name      NVARCHAR(200)     NOT NULL,
    Industry_Field         NVARCHAR(150)     NULL,
    Address_Text           NVARCHAR(300)     NULL,
    Website_Url            VARCHAR(300)      NULL,
    Introduction_Text      NVARCHAR(2000)    NULL,
    Approval_Status        VARCHAR(20)       NOT NULL CONSTRAINT DF_Organization_Approval DEFAULT ('PENDING'),
    Approved_By_Account_ID INT               NULL, -- Tham chiếu logic tới Account(Account_ID), không khai báo FK (docs/06 §3.3)
    Approved_At            DATETIME2(7)      NULL,
    Rejection_Reason       NVARCHAR(500)     NULL,
    Created_At             DATETIME2(7)      NOT NULL CONSTRAINT DF_Organization_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At             DATETIME2(7)      NOT NULL CONSTRAINT DF_Organization_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At             DATETIME2(7)      NULL,

    CONSTRAINT PK_Organization PRIMARY KEY CLUSTERED (Organization_ID),
    CONSTRAINT UQ_Organization_Name UNIQUE (Organization_Name),
    CONSTRAINT CK_Organization_Approval CHECK (Approval_Status IN ('PENDING', 'APPROVED', 'REJECTED', 'SUSPENDED'))
);
GO

-- 3.20. KnowledgeDocument (14 cột)
CREATE TABLE dbo.KnowledgeDocument (
    Knowledge_Document_ID INT IDENTITY(1,1) NOT NULL,
    Document_Title        NVARCHAR(300)     NOT NULL,
    Source_Name           NVARCHAR(200)     NOT NULL,
    Document_Type         VARCHAR(20)       NOT NULL,
    Applicable_Term_Code  VARCHAR(20)       NULL, -- Tham chiếu logic tới OjtTerm(Term_Code), không khai báo FK (docs/06 §3.20)
    Effective_From_At     DATETIME2(7)      NOT NULL,
    Effective_To_At       DATETIME2(7)      NULL,
    Confidence_Level      VARCHAR(10)       NOT NULL CONSTRAINT DF_KnowledgeDoc_Confidence DEFAULT ('MEDIUM'),
    Storage_Path          VARCHAR(500)      NULL,
    Vector_Point_ID       VARCHAR(64)       NULL,
    Is_Active             BIT               NOT NULL CONSTRAINT DF_KnowledgeDoc_IsActive DEFAULT (1),
    Created_At            DATETIME2(7)      NOT NULL CONSTRAINT DF_KnowledgeDoc_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At            DATETIME2(7)      NOT NULL CONSTRAINT DF_KnowledgeDoc_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At            DATETIME2(7)      NULL,

    CONSTRAINT PK_KnowledgeDocument PRIMARY KEY CLUSTERED (Knowledge_Document_ID),
    CONSTRAINT CK_KnowledgeDocument_Type CHECK (Document_Type IN ('REGULATION', 'FAQ', 'ANNOUNCEMENT', 'ORGANIZATION')),
    CONSTRAINT CK_KnowledgeDocument_Confidence CHECK (Confidence_Level IN ('HIGH', 'MEDIUM', 'LOW')),
    CONSTRAINT CK_KnowledgeDocument_Period CHECK (Effective_To_At IS NULL OR Effective_To_At > Effective_From_At)
);
GO

-- 3.10. SystemConfig (8 cột)
CREATE TABLE dbo.SystemConfig (
    System_Config_ID      INT IDENTITY(1,1) NOT NULL,
    Updated_By_Account_ID INT               NULL,
    Config_Code           VARCHAR(60)       NOT NULL,
    Config_Value          NVARCHAR(200)     NOT NULL,
    Value_Type            VARCHAR(10)       NOT NULL CONSTRAINT DF_SystemConfig_ValueType DEFAULT ('INT'),
    Description_Text      NVARCHAR(300)     NULL,
    Created_At            DATETIME2(7)      NOT NULL CONSTRAINT DF_SystemConfig_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At            DATETIME2(7)      NOT NULL CONSTRAINT DF_SystemConfig_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_SystemConfig PRIMARY KEY CLUSTERED (System_Config_ID),
    CONSTRAINT FK_SystemConfig_Account FOREIGN KEY (Updated_By_Account_ID) REFERENCES dbo.Account(Account_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_SystemConfig_Code UNIQUE (Config_Code),
    CONSTRAINT CK_SystemConfig_ValueType CHECK (Value_Type IN ('INT', 'DECIMAL', 'TEXT', 'BOOL'))
);
GO

-- 3.2. StudentProfile (12 cột)
CREATE TABLE dbo.StudentProfile (
    Student_Profile_ID        INT IDENTITY(1,1) NOT NULL,
    Account_ID                INT               NOT NULL,
    Major_ID                  INT               NOT NULL,
    Student_Code              VARCHAR(20)       NOT NULL,
    Full_Name                 NVARCHAR(150)     NOT NULL,
    Gpa_Value                 DECIMAL(3,2)      NULL,
    Language_Proficiency_Text NVARCHAR(200)     NULL,
    Phone_Number              VARCHAR(20)       NULL,
    Summary_Text              NVARCHAR(1000)    NULL,
    Created_At                DATETIME2(7)      NOT NULL CONSTRAINT DF_StudentProfile_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At                DATETIME2(7)      NOT NULL CONSTRAINT DF_StudentProfile_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At                DATETIME2(7)      NULL,

    CONSTRAINT PK_StudentProfile PRIMARY KEY CLUSTERED (Student_Profile_ID),
    CONSTRAINT FK_StudentProfile_Account FOREIGN KEY (Account_ID) REFERENCES dbo.Account(Account_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_StudentProfile_Major FOREIGN KEY (Major_ID) REFERENCES dbo.Major(Major_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_StudentProfile_Account UNIQUE (Account_ID),
    CONSTRAINT UQ_StudentProfile_Code UNIQUE (Student_Code),
    CONSTRAINT CK_StudentProfile_Gpa CHECK (Gpa_Value IS NULL OR Gpa_Value BETWEEN 0 AND 4)
);
GO

-- 3.4. OrganizationMember (11 cột)
CREATE TABLE dbo.OrganizationMember (
    Organization_Member_ID INT IDENTITY(1,1) NOT NULL,
    Organization_ID        INT               NOT NULL,
    Account_ID             INT               NULL,
    Full_Name              NVARCHAR(150)     NOT NULL,
    Email                  VARCHAR(254)      NULL,
    Job_Title              NVARCHAR(100)     NULL,
    Member_Role            VARCHAR(20)       NOT NULL,
    Is_Active              BIT               NOT NULL CONSTRAINT DF_OrgMember_IsActive DEFAULT (1),
    Created_At             DATETIME2(7)      NOT NULL CONSTRAINT DF_OrgMember_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At             DATETIME2(7)      NOT NULL CONSTRAINT DF_OrgMember_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At             DATETIME2(7)      NULL,

    CONSTRAINT PK_OrganizationMember PRIMARY KEY CLUSTERED (Organization_Member_ID),
    CONSTRAINT FK_OrganizationMember_Organization FOREIGN KEY (Organization_ID) REFERENCES dbo.Organization(Organization_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_OrganizationMember_Account FOREIGN KEY (Account_ID) REFERENCES dbo.Account(Account_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_OrgMember_Role CHECK (Member_Role IN ('OWNER', 'RECRUITER', 'INTERVIEWER'))
);
GO

-- =============================================================================
-- NHÓM 2: KỲ OJT (4 bảng: OjtTerm đã tạo ở trên)
-- =============================================================================

-- 3.8. TermMilestone (8 cột)
CREATE TABLE dbo.TermMilestone (
    Term_Milestone_ID INT IDENTITY(1,1) NOT NULL,
    Ojt_Term_ID       INT               NOT NULL,
    Milestone_Type    VARCHAR(40)       NOT NULL,
    Starts_At         DATETIME2(7)      NOT NULL,
    Ends_At           DATETIME2(7)      NULL,
    Description_Text  NVARCHAR(300)     NULL,
    Created_At        DATETIME2(7)      NOT NULL CONSTRAINT DF_TermMilestone_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At        DATETIME2(7)      NOT NULL CONSTRAINT DF_TermMilestone_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_TermMilestone PRIMARY KEY CLUSTERED (Term_Milestone_ID),
    CONSTRAINT FK_TermMilestone_OjtTerm FOREIGN KEY (Ojt_Term_ID) REFERENCES dbo.OjtTerm(Ojt_Term_ID) ON DELETE CASCADE,
    CONSTRAINT UQ_TermMilestone_Type UNIQUE (Ojt_Term_ID, Milestone_Type),
    CONSTRAINT CK_TermMilestone_Type CHECK (Milestone_Type IN ('ORIENTATION', 'REGISTRATION_OPEN', 'REGISTRATION_CLOSE', 'INTERVIEW_PERIOD', 'OFFER_DEADLINE', 'OJT_START', 'OJT_END')),
    CONSTRAINT CK_TermMilestone_Period CHECK (Ends_At IS NULL OR Ends_At >= Starts_At)
);
GO

-- 3.9. TermSetting (8 cột)
CREATE TABLE dbo.TermSetting (
    Term_Setting_ID  INT IDENTITY(1,1) NOT NULL,
    Ojt_Term_ID      INT               NOT NULL,
    Setting_Code     VARCHAR(50)       NOT NULL,
    Setting_Value    NVARCHAR(200)     NOT NULL,
    Value_Type       VARCHAR(10)       NOT NULL CONSTRAINT DF_TermSetting_ValueType DEFAULT ('INT'),
    Description_Text NVARCHAR(300)     NULL,
    Created_At       DATETIME2(7)      NOT NULL CONSTRAINT DF_TermSetting_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At       DATETIME2(7)      NOT NULL CONSTRAINT DF_TermSetting_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_TermSetting PRIMARY KEY CLUSTERED (Term_Setting_ID),
    CONSTRAINT FK_TermSetting_OjtTerm FOREIGN KEY (Ojt_Term_ID) REFERENCES dbo.OjtTerm(Ojt_Term_ID) ON DELETE CASCADE,
    CONSTRAINT UQ_TermSetting_Code UNIQUE (Ojt_Term_ID, Setting_Code),
    CONSTRAINT CK_TermSetting_ValueType CHECK (Value_Type IN ('INT', 'DECIMAL', 'TEXT', 'BOOL'))
);
GO

-- =============================================================================
-- NHÓM 3: TUYỂN DỤNG VÀ ỨNG TUYỂN
-- =============================================================================

-- 3.12. JobPosting (25 cột)
CREATE TABLE dbo.JobPosting (
    Job_Posting_ID           INT IDENTITY(1,1) NOT NULL,
    Organization_ID          INT               NOT NULL,
    Ojt_Term_ID              INT               NOT NULL,
    Posting_Title            NVARCHAR(200)     NOT NULL,
    Job_Description_Text     NVARCHAR(MAX)     NOT NULL,
    Requirement_Text         NVARCHAR(MAX)     NOT NULL,
    Benefit_Text             NVARCHAR(MAX)     NULL,
    Quota_Count              INT               NOT NULL,
    Deadline_At              DATETIME2(7)      NOT NULL,
    Work_Mode                VARCHAR(10)       NOT NULL,
    Work_Location_Text       NVARCHAR(300)     NULL,
    Has_Allowance            BIT               NOT NULL CONSTRAINT DF_JobPosting_HasAllowance DEFAULT (0),
    Allowance_Amount         DECIMAL(12,2)     NULL,
    English_Requirement_Text NVARCHAR(100)     NULL,
    Minimum_Gpa              DECIMAL(3,2)      NULL,
    Weekly_Hour_Count        INT               NULL,
    Contact_Name             NVARCHAR(150)     NULL,
    Contact_Email            VARCHAR(254)      NULL,
    Contact_Phone            VARCHAR(20)       NULL,
    Posting_Status           VARCHAR(20)       NOT NULL CONSTRAINT DF_JobPosting_Status DEFAULT ('DRAFT'),
    Published_At             DATETIME2(7)      NULL,
    Closed_At                DATETIME2(7)      NULL,
    Created_At               DATETIME2(7)      NOT NULL CONSTRAINT DF_JobPosting_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At               DATETIME2(7)      NOT NULL CONSTRAINT DF_JobPosting_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At               DATETIME2(7)      NULL,

    CONSTRAINT PK_JobPosting PRIMARY KEY CLUSTERED (Job_Posting_ID),
    CONSTRAINT FK_JobPosting_Organization FOREIGN KEY (Organization_ID) REFERENCES dbo.Organization(Organization_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_JobPosting_OjtTerm FOREIGN KEY (Ojt_Term_ID) REFERENCES dbo.OjtTerm(Ojt_Term_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_JobPosting_Status CHECK (Posting_Status IN ('DRAFT', 'PENDING_APPROVAL', 'PUBLISHED', 'CLOSED')),
    CONSTRAINT CK_JobPosting_WorkMode CHECK (Work_Mode IN ('ONSITE', 'HYBRID', 'ONLINE')),
    CONSTRAINT CK_JobPosting_Quota CHECK (Quota_Count > 0),
    CONSTRAINT CK_JobPosting_Allowance CHECK (Has_Allowance = 1 OR Allowance_Amount IS NULL),
    CONSTRAINT CK_JobPosting_MinimumGpa CHECK (Minimum_Gpa IS NULL OR Minimum_Gpa BETWEEN 0 AND 4),
    CONSTRAINT CK_JobPosting_WeeklyHours CHECK (Weekly_Hour_Count IS NULL OR Weekly_Hour_Count > 0)
);
GO

-- 3.13. CV (10 cột)
CREATE TABLE dbo.CV (
    CV_ID              INT IDENTITY(1,1) NOT NULL,
    Student_Profile_ID INT               NOT NULL,
    Original_File_Name NVARCHAR(255)     NOT NULL,
    Storage_Path       VARCHAR(500)      NOT NULL,
    File_Size_Byte     INT               NOT NULL,
    Content_Type       VARCHAR(50)       NOT NULL CONSTRAINT DF_CV_ContentType DEFAULT ('application/pdf'),
    Vector_Point_ID    VARCHAR(64)       NULL,
    Created_At         DATETIME2(7)      NOT NULL CONSTRAINT DF_CV_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At         DATETIME2(7)      NOT NULL CONSTRAINT DF_CV_UpdatedAt DEFAULT (SYSDATETIME()),
    Deleted_At         DATETIME2(7)      NULL,

    CONSTRAINT PK_CV PRIMARY KEY CLUSTERED (CV_ID),
    CONSTRAINT FK_CV_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_CV_Size CHECK (File_Size_Byte BETWEEN 1 AND 10485760),
    CONSTRAINT CK_CV_ContentType CHECK (Content_Type = 'application/pdf')
);
GO

-- 3.11. TermEnrollment (12 cột) - FK Placed_Application_ID và Placed_Proposal_ID thêm ở 02_constraints_and_indexes.sql (D2)
CREATE TABLE dbo.TermEnrollment (
    Term_Enrollment_ID       INT IDENTITY(1,1) NOT NULL,
    Student_Profile_ID       INT               NOT NULL,
    Ojt_Term_ID              INT               NOT NULL,
    Placed_Application_ID    INT               NULL,
    Placed_Proposal_ID       INT               NULL,
    Enrollment_Status        VARCHAR(25)       NOT NULL CONSTRAINT DF_TermEnrollment_Status DEFAULT ('ELIGIBLE'),
    Has_Attended_Orientation BIT               NOT NULL CONSTRAINT DF_TermEnrollment_Orientation DEFAULT (0),
    Eligibility_Note         NVARCHAR(300)     NULL,
    Eligibility_Synced_At    DATETIME2(7)      NULL,
    Placed_At                DATETIME2(7)      NULL,
    Created_At               DATETIME2(7)      NOT NULL CONSTRAINT DF_TermEnrollment_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At               DATETIME2(7)      NOT NULL CONSTRAINT DF_TermEnrollment_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_TermEnrollment PRIMARY KEY CLUSTERED (Term_Enrollment_ID),
    CONSTRAINT FK_TermEnrollment_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_TermEnrollment_OjtTerm FOREIGN KEY (Ojt_Term_ID) REFERENCES dbo.OjtTerm(Ojt_Term_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_TermEnrollment_Student_Term UNIQUE (Student_Profile_ID, Ojt_Term_ID),
    CONSTRAINT CK_TermEnrollment_Status CHECK (Enrollment_Status IN ('ELIGIBLE', 'ACTIVE', 'PLACED', 'AWAITING_ASSIGNMENT', 'INELIGIBLE')),
    CONSTRAINT CK_TermEnrollment_Placed CHECK (
        (Enrollment_Status = 'PLACED' AND (
            (Placed_Application_ID IS NOT NULL AND Placed_Proposal_ID IS NULL)
            OR
            (Placed_Application_ID IS NULL AND Placed_Proposal_ID IS NOT NULL)
        ))
        OR
        (Enrollment_Status <> 'PLACED' AND Placed_Application_ID IS NULL AND Placed_Proposal_ID IS NULL)
    )
);
GO

-- 3.14. Application (8 cột)
CREATE TABLE dbo.Application (
    Application_ID     INT IDENTITY(1,1) NOT NULL,
    Term_Enrollment_ID INT               NOT NULL,
    Job_Posting_ID     INT               NOT NULL,
    CV_ID              INT               NOT NULL,
    Application_Status VARCHAR(25)       NOT NULL CONSTRAINT DF_Application_Status DEFAULT ('SUBMITTED'),
    Submitted_At       DATETIME2(7)      NOT NULL CONSTRAINT DF_Application_SubmittedAt DEFAULT (SYSDATETIME()),
    Created_At         DATETIME2(7)      NOT NULL CONSTRAINT DF_Application_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At         DATETIME2(7)      NOT NULL CONSTRAINT DF_Application_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Application PRIMARY KEY CLUSTERED (Application_ID),
    CONSTRAINT FK_Application_TermEnrollment FOREIGN KEY (Term_Enrollment_ID) REFERENCES dbo.TermEnrollment(Term_Enrollment_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_Application_JobPosting FOREIGN KEY (Job_Posting_ID) REFERENCES dbo.JobPosting(Job_Posting_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_Application_CV FOREIGN KEY (CV_ID) REFERENCES dbo.CV(CV_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_Application_Enrollment_Posting UNIQUE (Term_Enrollment_ID, Job_Posting_ID),
    CONSTRAINT CK_Application_Status CHECK (Application_Status IN (
        'SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'REJECTED',
        'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', 'INTERVIEWED_FAILED',
        'OFFERED', 'ACCEPTED', 'DECLINED', 'EXPIRED',
        'CANCELLED', 'VOIDED', 'WITHDRAWN'
    ))
);
GO

-- 3.15. ApplicationStatusHistory (7 cột - bảng bất biến)
CREATE TABLE dbo.ApplicationStatusHistory (
    Application_Status_History_ID BIGINT IDENTITY(1,1) NOT NULL,
    Application_ID                INT                  NOT NULL,
    From_Status                   VARCHAR(25)          NULL,
    To_Status                     VARCHAR(25)          NOT NULL,
    Changed_By_Account_ID         INT                  NULL, -- Tham chiếu logic tới Account(Account_ID); NULL = hệ thống (D11)
    Change_Reason                 NVARCHAR(500)        NULL,
    Changed_At                    DATETIME2(7)         NOT NULL CONSTRAINT DF_AppStatusHistory_ChangedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_ApplicationStatusHistory PRIMARY KEY CLUSTERED (Application_Status_History_ID),
    CONSTRAINT FK_AppStatusHistory_Application FOREIGN KEY (Application_ID) REFERENCES dbo.Application(Application_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_ApplicationStatusHistory_From CHECK (
        From_Status IS NULL OR From_Status IN (
            'SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'REJECTED',
            'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', 'INTERVIEWED_FAILED',
            'OFFERED', 'ACCEPTED', 'DECLINED', 'EXPIRED',
            'CANCELLED', 'VOIDED', 'WITHDRAWN'
        )
    ),
    CONSTRAINT CK_ApplicationStatusHistory_To CHECK (To_Status IN (
        'SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'REJECTED',
        'INTERVIEW_SCHEDULED', 'INTERVIEWED_PASSED', 'INTERVIEWED_FAILED',
        'OFFERED', 'ACCEPTED', 'DECLINED', 'EXPIRED',
        'CANCELLED', 'VOIDED', 'WITHDRAWN'
    ))
);
GO

-- =============================================================================
-- NHÓM 4: PHỎNG VẤN VÀ OFFER
-- =============================================================================

-- 3.16. Interview (15 cột)
CREATE TABLE dbo.Interview (
    Interview_ID      INT IDENTITY(1,1) NOT NULL,
    Application_ID    INT               NOT NULL,
    Round_Number      INT               NOT NULL CONSTRAINT DF_Interview_Round DEFAULT (1),
    Starts_At         DATETIME2(7)      NOT NULL,
    Ends_At           DATETIME2(7)      NOT NULL,
    Interview_Format  VARCHAR(10)       NOT NULL,
    Location_Text     NVARCHAR(300)     NULL,
    Meeting_Url       VARCHAR(500)      NULL,
    Interview_Status  VARCHAR(25)       NOT NULL CONSTRAINT DF_Interview_Status DEFAULT ('PROPOSED'),
    Interview_Result  VARCHAR(10)       NULL,
    Score_Value       DECIMAL(5,2)      NULL,
    Result_Note       NVARCHAR(1000)    NULL,
    Reschedule_Reason NVARCHAR(500)     NULL,
    Created_At        DATETIME2(7)      NOT NULL CONSTRAINT DF_Interview_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At        DATETIME2(7)      NOT NULL CONSTRAINT DF_Interview_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Interview PRIMARY KEY CLUSTERED (Interview_ID),
    CONSTRAINT FK_Interview_Application FOREIGN KEY (Application_ID) REFERENCES dbo.Application(Application_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_Interview_Round_Slot UNIQUE (Application_ID, Round_Number, Starts_At),
    CONSTRAINT CK_Interview_Round CHECK (Round_Number >= 1),
    CONSTRAINT CK_Interview_Period CHECK (Ends_At > Starts_At),
    CONSTRAINT CK_Interview_Format CHECK (Interview_Format IN ('ONSITE', 'ONLINE')),
    CONSTRAINT CK_Interview_Status CHECK (Interview_Status IN ('PROPOSED', 'CONFIRMED', 'RESCHEDULE_REQUESTED', 'CANCELLED', 'COMPLETED')),
    CONSTRAINT CK_Interview_ResultValue CHECK (Interview_Result IS NULL OR Interview_Result IN ('PASSED', 'FAILED')),
    CONSTRAINT CK_Interview_Result CHECK (Interview_Result IS NULL OR Interview_Status = 'COMPLETED')
);
GO

-- 3.17. Offer (9 cột)
CREATE TABLE dbo.Offer (
    Offer_ID             INT IDENTITY(1,1) NOT NULL,
    Application_ID       INT               NOT NULL,
    Offer_Condition_Text NVARCHAR(1000)    NOT NULL,
    Sent_At              DATETIME2(7)      NOT NULL CONSTRAINT DF_Offer_SentAt DEFAULT (SYSDATETIME()),
    Expires_At           DATETIME2(7)      NOT NULL,
    Responded_At         DATETIME2(7)      NULL,
    Offer_Status         VARCHAR(15)       NOT NULL CONSTRAINT DF_Offer_Status DEFAULT ('OFFERED'),
    Created_At           DATETIME2(7)      NOT NULL CONSTRAINT DF_Offer_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At           DATETIME2(7)      NOT NULL CONSTRAINT DF_Offer_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Offer PRIMARY KEY CLUSTERED (Offer_ID),
    CONSTRAINT FK_Offer_Application FOREIGN KEY (Application_ID) REFERENCES dbo.Application(Application_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_Offer_Status CHECK (Offer_Status IN ('OFFERED', 'ACCEPTED', 'DECLINED', 'EXPIRED', 'WITHDRAWN')),
    CONSTRAINT CK_Offer_Ttl CHECK (Expires_At > Sent_At)
);
GO

-- =============================================================================
-- NHÓM 5: AI VÀ HỘI THOẠI
-- =============================================================================

-- 3.18. AiAnalysis (14 cột)
CREATE TABLE dbo.AiAnalysis (
    Ai_Analysis_ID          BIGINT IDENTITY(1,1) NOT NULL,
    Application_ID          INT                  NULL,
    Job_Posting_ID          INT                  NULL,
    CV_ID                   INT                  NULL,
    Analysis_Type           VARCHAR(30)          NOT NULL,
    Score_Value             DECIMAL(5,2)         NULL,
    Summary_Text            NVARCHAR(MAX)        NOT NULL,
    Model_Version           VARCHAR(50)          NOT NULL,
    Prompt_Version          VARCHAR(50)          NULL,
    Requested_By_Account_ID INT                  NULL, -- Tham chiếu logic tới Account(Account_ID) (docs/06 §3.18)
    Review_Status           VARCHAR(10)          NOT NULL CONSTRAINT DF_AiAnalysis_ReviewStatus DEFAULT ('DRAFT'),
    Reviewed_At             DATETIME2(7)         NULL,
    Created_At              DATETIME2(7)         NOT NULL CONSTRAINT DF_AiAnalysis_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At              DATETIME2(7)         NOT NULL CONSTRAINT DF_AiAnalysis_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_AiAnalysis PRIMARY KEY CLUSTERED (Ai_Analysis_ID),
    CONSTRAINT FK_AiAnalysis_Application FOREIGN KEY (Application_ID) REFERENCES dbo.Application(Application_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_AiAnalysis_JobPosting FOREIGN KEY (Job_Posting_ID) REFERENCES dbo.JobPosting(Job_Posting_ID) ON DELETE NO ACTION,
    CONSTRAINT FK_AiAnalysis_CV FOREIGN KEY (CV_ID) REFERENCES dbo.CV(CV_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_AiAnalysis_OneTarget CHECK (
        (CASE WHEN Application_ID IS NULL THEN 0 ELSE 1 END
         + CASE WHEN Job_Posting_ID IS NULL THEN 0 ELSE 1 END
         + CASE WHEN CV_ID IS NULL THEN 0 ELSE 1 END) = 1
    ),
    CONSTRAINT CK_AiAnalysis_Type CHECK (Analysis_Type IN (
        'CV_COACH', 'EVIDENCE_MATCH', 'JD_REVIEW', 'GITHUB_VERIFY',
        'INTERVIEW_GUIDE', 'RESCHEDULE_SUGGEST', 'FEEDBACK_EMAIL'
    )),
    CONSTRAINT CK_AiAnalysis_Score CHECK (Score_Value IS NULL OR Score_Value BETWEEN 0 AND 100),
    CONSTRAINT CK_AiAnalysis_Review CHECK (Review_Status IN ('DRAFT', 'APPROVED', 'REJECTED'))
);
GO

-- 3.19. AiAnalysisItem (9 cột)
CREATE TABLE dbo.AiAnalysisItem (
    Ai_Analysis_Item_ID BIGINT IDENTITY(1,1) NOT NULL,
    Ai_Analysis_ID      BIGINT               NOT NULL,
    Item_Type           VARCHAR(30)          NOT NULL,
    Item_Order          INT                  NOT NULL,
    Content_Text        NVARCHAR(MAX)        NOT NULL,
    Source_Page_Number  INT                  NULL,
    Source_Start_Offset INT                  NULL,
    Source_End_Offset   INT                  NULL,
    Created_At          DATETIME2(7)         NOT NULL CONSTRAINT DF_AiAnalysisItem_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_AiAnalysisItem PRIMARY KEY CLUSTERED (Ai_Analysis_Item_ID),
    CONSTRAINT FK_AiAnalysisItem_AiAnalysis FOREIGN KEY (Ai_Analysis_ID) REFERENCES dbo.AiAnalysis(Ai_Analysis_ID) ON DELETE CASCADE,
    CONSTRAINT UQ_AiAnalysisItem_Order UNIQUE (Ai_Analysis_ID, Item_Order),
    CONSTRAINT CK_AiAnalysisItem_Type CHECK (Item_Type IN (
        'EVIDENCE_HIGHLIGHT', 'MISSING_SKILL', 'QUESTION',
        'RUBRIC_CRITERION', 'SUGGESTED_SLOT', 'REWRITE_TIP'
    )),
    CONSTRAINT CK_AiAnalysisItem_Order CHECK (Item_Order >= 1),
    CONSTRAINT CK_AiAnalysisItem_SourcePage CHECK (Source_Page_Number IS NULL OR Source_Page_Number >= 1)
);
GO

-- 3.21. ChatSession (7 cột)
CREATE TABLE dbo.ChatSession (
    Chat_Session_ID    BIGINT IDENTITY(1,1) NOT NULL,
    Student_Profile_ID INT                  NOT NULL,
    Context_Term_Code  VARCHAR(20)          NULL, -- Tham chiếu logic tới OjtTerm(Term_Code) (docs/06 §3.21)
    Is_Closed          BIT                  NOT NULL CONSTRAINT DF_ChatSession_IsClosed DEFAULT (0),
    Closed_At          DATETIME2(7)         NULL,
    Created_At         DATETIME2(7)         NOT NULL CONSTRAINT DF_ChatSession_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At         DATETIME2(7)         NOT NULL CONSTRAINT DF_ChatSession_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_ChatSession PRIMARY KEY CLUSTERED (Chat_Session_ID),
    CONSTRAINT FK_ChatSession_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID) ON DELETE NO ACTION
);
GO

-- 3.22. ChatMessage (10 cột)
CREATE TABLE dbo.ChatMessage (
    Chat_Message_ID BIGINT IDENTITY(1,1) NOT NULL,
    Chat_Session_ID BIGINT               NOT NULL,
    Sender_Role     VARCHAR(10)          NOT NULL,
    Message_Text    NVARCHAR(MAX)        NOT NULL,
    Feedback_Rating VARCHAR(15)          NULL,
    Is_Escalated    BIT                  NOT NULL CONSTRAINT DF_ChatMessage_IsEscalated DEFAULT (0),
    Handling_Status VARCHAR(10)          NULL,
    Escalated_At    DATETIME2(7)         NULL,
    Sent_At         DATETIME2(7)         NOT NULL CONSTRAINT DF_ChatMessage_SentAt DEFAULT (SYSDATETIME()),
    Created_At      DATETIME2(7)         NOT NULL CONSTRAINT DF_ChatMessage_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_ChatMessage PRIMARY KEY CLUSTERED (Chat_Message_ID),
    CONSTRAINT FK_ChatMessage_ChatSession FOREIGN KEY (Chat_Session_ID) REFERENCES dbo.ChatSession(Chat_Session_ID) ON DELETE NO ACTION,
    CONSTRAINT CK_ChatMessage_Sender CHECK (Sender_Role IN ('STUDENT', 'BOT', 'ADMIN')),
    CONSTRAINT CK_ChatMessage_Feedback CHECK (Feedback_Rating IS NULL OR Feedback_Rating IN ('HELPFUL', 'NOT_CORRECT')),
    CONSTRAINT CK_ChatMessage_Handling CHECK (Handling_Status IS NULL OR Handling_Status IN ('PENDING', 'ANSWERED', 'CLOSED')),
    CONSTRAINT CK_ChatMessage_Escalation CHECK (
        (Is_Escalated = 1 AND Handling_Status IS NOT NULL)
        OR
        (Is_Escalated = 0 AND Handling_Status IS NULL)
    )
);
GO

-- =============================================================================
-- NHÓM 6: THÔNG BÁO
-- =============================================================================

-- 3.23. Notification (16 cột)
CREATE TABLE dbo.Notification (
    Notification_ID      BIGINT IDENTITY(1,1) NOT NULL,
    Account_ID           INT                  NOT NULL,
    Notification_Channel VARCHAR(10)          NOT NULL,
    Notification_Type    VARCHAR(40)          NOT NULL,
    Related_Entity_Type  VARCHAR(30)          NULL,
    Related_Entity_ID    BIGINT               NULL, -- Tham chiếu đa hình Application/Interview/Offer/JobPosting (docs/06 §3.23)
    Title_Text           NVARCHAR(200)        NOT NULL,
    Body_Text            NVARCHAR(1000)       NOT NULL,
    Deduplication_Key    VARCHAR(200)         NOT NULL,
    Scheduled_At         DATETIME2(7)         NOT NULL,
    Sent_At              DATETIME2(7)         NULL,
    Read_At              DATETIME2(7)         NULL,
    Delivery_Status      VARCHAR(10)          NOT NULL CONSTRAINT DF_Notification_DeliveryStatus DEFAULT ('PENDING'),
    Retry_Count          INT                  NOT NULL CONSTRAINT DF_Notification_RetryCount DEFAULT (0),
    Created_At           DATETIME2(7)         NOT NULL CONSTRAINT DF_Notification_CreatedAt DEFAULT (SYSDATETIME()),
    Updated_At           DATETIME2(7)         NOT NULL CONSTRAINT DF_Notification_UpdatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Notification PRIMARY KEY CLUSTERED (Notification_ID),
    CONSTRAINT FK_Notification_Account FOREIGN KEY (Account_ID) REFERENCES dbo.Account(Account_ID) ON DELETE NO ACTION,
    CONSTRAINT UQ_Notification_Dedup UNIQUE (Account_ID, Notification_Channel, Deduplication_Key),
    CONSTRAINT CK_Notification_Channel CHECK (Notification_Channel IN ('IN_APP', 'EMAIL', 'PUSH')),
    CONSTRAINT CK_Notification_Delivery CHECK (Delivery_Status IN ('PENDING', 'SENT', 'FAILED')),
    CONSTRAINT CK_Notification_RetryCount CHECK (Retry_Count >= 0)
);
GO

-- =============================================================================
-- NHÓM 7: 5 BẢNG TRUNG GIAN PHÂN RÃ M:N
-- =============================================================================

-- 3.24. JobPosting_Skill (4 cột)
CREATE TABLE dbo.JobPosting_Skill (
    Job_Posting_ID INT          NOT NULL,
    Skill_ID       INT          NOT NULL,
    Is_Required    BIT          NOT NULL CONSTRAINT DF_JobPostingSkill_IsRequired DEFAULT (1),
    Created_At     DATETIME2(7) NOT NULL CONSTRAINT DF_JobPostingSkill_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_JobPosting_Skill PRIMARY KEY CLUSTERED (Job_Posting_ID, Skill_ID),
    CONSTRAINT FK_JobPostingSkill_JobPosting FOREIGN KEY (Job_Posting_ID) REFERENCES dbo.JobPosting(Job_Posting_ID) ON DELETE CASCADE,
    CONSTRAINT FK_JobPostingSkill_Skill FOREIGN KEY (Skill_ID) REFERENCES dbo.Skill(Skill_ID) ON DELETE CASCADE
);
GO

-- 3.25. JobPosting_Major (3 cột)
CREATE TABLE dbo.JobPosting_Major (
    Job_Posting_ID INT          NOT NULL,
    Major_ID       INT          NOT NULL,
    Created_At     DATETIME2(7) NOT NULL CONSTRAINT DF_JobPostingMajor_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_JobPosting_Major PRIMARY KEY CLUSTERED (Job_Posting_ID, Major_ID),
    CONSTRAINT FK_JobPostingMajor_JobPosting FOREIGN KEY (Job_Posting_ID) REFERENCES dbo.JobPosting(Job_Posting_ID) ON DELETE CASCADE,
    CONSTRAINT FK_JobPostingMajor_Major FOREIGN KEY (Major_ID) REFERENCES dbo.Major(Major_ID) ON DELETE CASCADE
);
GO

-- 3.26. CV_Skill (4 cột)
CREATE TABLE dbo.CV_Skill (
    CV_ID             INT          NOT NULL,
    Skill_ID          INT          NOT NULL,
    Extraction_Method VARCHAR(15)  NOT NULL CONSTRAINT DF_CVSkill_ExtractionMethod DEFAULT ('AI_EXTRACTED'),
    Created_At        DATETIME2(7) NOT NULL CONSTRAINT DF_CVSkill_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_CV_Skill PRIMARY KEY CLUSTERED (CV_ID, Skill_ID),
    CONSTRAINT FK_CVSkill_CV FOREIGN KEY (CV_ID) REFERENCES dbo.CV(CV_ID) ON DELETE CASCADE,
    CONSTRAINT FK_CVSkill_Skill FOREIGN KEY (Skill_ID) REFERENCES dbo.Skill(Skill_ID) ON DELETE CASCADE,
    CONSTRAINT CK_CVSkill_Method CHECK (Extraction_Method IN ('AI_EXTRACTED', 'MANUAL'))
);
GO

-- 3.27. Interview_OrganizationMember (4 cột)
CREATE TABLE dbo.Interview_OrganizationMember (
    Interview_ID           INT          NOT NULL,
    Organization_Member_ID INT          NOT NULL,
    Panel_Role             VARCHAR(10)  NOT NULL CONSTRAINT DF_InterviewMember_PanelRole DEFAULT ('MEMBER'),
    Created_At             DATETIME2(7) NOT NULL CONSTRAINT DF_InterviewMember_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_Interview_OrganizationMember PRIMARY KEY CLUSTERED (Interview_ID, Organization_Member_ID),
    CONSTRAINT FK_InterviewMember_Interview FOREIGN KEY (Interview_ID) REFERENCES dbo.Interview(Interview_ID) ON DELETE CASCADE,
    CONSTRAINT FK_InterviewMember_OrgMember FOREIGN KEY (Organization_Member_ID) REFERENCES dbo.OrganizationMember(Organization_Member_ID) ON DELETE CASCADE,
    CONSTRAINT CK_InterviewMember_Role CHECK (Panel_Role IN ('LEAD', 'MEMBER'))
);
GO

-- 3.28. ChatMessage_KnowledgeDocument (5 cột)
CREATE TABLE dbo.ChatMessage_KnowledgeDocument (
    Chat_Message_ID       BIGINT       NOT NULL,
    Knowledge_Document_ID INT          NOT NULL,
    Citation_Order        INT          NOT NULL CONSTRAINT DF_ChatMsgDoc_Order DEFAULT (1),
    Relevance_Score       DECIMAL(5,4) NULL,
    Created_At            DATETIME2(7) NOT NULL CONSTRAINT DF_ChatMsgDoc_CreatedAt DEFAULT (SYSDATETIME()),

    CONSTRAINT PK_ChatMessage_KnowledgeDocument PRIMARY KEY CLUSTERED (Chat_Message_ID, Knowledge_Document_ID),
    CONSTRAINT FK_ChatMsgDoc_ChatMessage FOREIGN KEY (Chat_Message_ID) REFERENCES dbo.ChatMessage(Chat_Message_ID) ON DELETE CASCADE,
    CONSTRAINT FK_ChatMsgDoc_KnowledgeDoc FOREIGN KEY (Knowledge_Document_ID) REFERENCES dbo.KnowledgeDocument(Knowledge_Document_ID) ON DELETE CASCADE,
    CONSTRAINT CK_ChatMsgDoc_Order CHECK (Citation_Order >= 1),
    CONSTRAINT CK_ChatMsgDoc_Relevance CHECK (Relevance_Score IS NULL OR Relevance_Score BETWEEN 0 AND 1)
);
GO

-- =============================================================================
-- NHÓM 8: ĐỀ XUẤT DOANH NGHIỆP OJT NGOÀI DANH SÁCH (Mục 5 Tài liệu hướng dẫn OJT)
-- =============================================================================

-- 3.29. EnterpriseProposal (29 cột)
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
GO

-- 3.30. EnterpriseProposalDocument (9 cột)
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
GO
