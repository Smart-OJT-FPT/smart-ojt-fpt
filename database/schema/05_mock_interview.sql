-- =============================================================================
-- 05_mock_interview.sql
-- Voice-to-Voice Multi-Agent Mock Interview & Persistent Skill Graph (feat/nvmtamm/interview-ai)
-- =============================================================================

IF OBJECT_ID(N'dbo.MockInterviewSession', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.MockInterviewSession (
        Session_ID           BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        Student_Profile_ID   INT NOT NULL,
        Interview_ID         INT NULL,
        Application_ID       INT NULL,
        Posting_Title        NVARCHAR(200) NOT NULL,
        State_Json           NVARCHAR(MAX) NOT NULL,
        Current_Stage        VARCHAR(40) NOT NULL,
        Turn_Count           INT NOT NULL DEFAULT 1,
        Status               VARCHAR(30) NOT NULL DEFAULT 'IN_PROGRESS',
        Locale               VARCHAR(10) NOT NULL DEFAULT 'vi',
        Started_At           DATETIME2(7) NOT NULL,
        Ended_At             DATETIME2(7) NULL,
        CONSTRAINT FK_MockInterviewSession_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID),
        CONSTRAINT FK_MockInterviewSession_Interview FOREIGN KEY (Interview_ID) REFERENCES dbo.Interview(Interview_ID),
        CONSTRAINT FK_MockInterviewSession_Application FOREIGN KEY (Application_ID) REFERENCES dbo.Application(Application_ID)
    );
    CREATE INDEX IX_MockInterviewSession_Student ON dbo.MockInterviewSession(Student_Profile_ID, Started_At DESC);
END
GO

IF OBJECT_ID(N'dbo.MockInterviewTurn', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.MockInterviewTurn (
        Turn_ID                BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        Session_ID             BIGINT NOT NULL,
        Turn_Order             INT NOT NULL,
        Stage                  VARCHAR(40) NOT NULL,
        Ai_Question_Text       NVARCHAR(MAX) NOT NULL,
        Student_Transcript     NVARCHAR(MAX) NULL,
        Duration_Seconds       FLOAT NULL,
        Word_Count             INT NULL,
        Wpm                    FLOAT NULL,
        Long_Pause_Count       INT NULL,
        Pause_Ratio            FLOAT NULL,
        Filler_Word_Count      INT NULL,
        Acoustic_Fluency_Score FLOAT NULL,
        Created_At             DATETIME2(7) NOT NULL,
        CONSTRAINT FK_MockInterviewTurn_Session FOREIGN KEY (Session_ID) REFERENCES dbo.MockInterviewSession(Session_ID) ON DELETE CASCADE
    );
    CREATE INDEX IX_MockInterviewTurn_Session_Order ON dbo.MockInterviewTurn(Session_ID, Turn_Order);
END
GO

IF OBJECT_ID(N'dbo.MockInterviewEvaluation', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.MockInterviewEvaluation (
        Evaluation_ID          BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        Session_ID             BIGINT NOT NULL UNIQUE,
        Overall_Score          FLOAT NOT NULL,
        Fluency_Score          FLOAT NOT NULL,
        Clarity_Score          FLOAT NOT NULL,
        Technical_Score        FLOAT NOT NULL,
        Cv_Consistency_Score   FLOAT NOT NULL,
        Acoustic_Summary_Json  NVARCHAR(MAX) NOT NULL,
        Summary_Feedback       NVARCHAR(MAX) NOT NULL,
        Turn_Breakdowns_Json   NVARCHAR(MAX) NOT NULL,
        Improvement_Plan_Json  NVARCHAR(MAX) NOT NULL,
        Model_Version          VARCHAR(100) NOT NULL,
        Created_At             DATETIME2(7) NOT NULL,
        CONSTRAINT FK_MockInterviewEvaluation_Session FOREIGN KEY (Session_ID) REFERENCES dbo.MockInterviewSession(Session_ID) ON DELETE CASCADE
    );
END
GO

IF OBJECT_ID(N'dbo.StudentSkillMastery', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.StudentSkillMastery (
        Mastery_ID           BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        Student_Profile_ID   INT NOT NULL,
        Skill_Name           NVARCHAR(120) NOT NULL,
        Mastery_Level        FLOAT NOT NULL,
        Practice_Count       INT NOT NULL DEFAULT 1,
        Last_Feedback        NVARCHAR(500) NULL,
        Updated_At           DATETIME2(7) NOT NULL,
        CONSTRAINT FK_StudentSkillMastery_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID),
        CONSTRAINT UQ_StudentSkillMastery_Student_Skill UNIQUE (Student_Profile_ID, Skill_Name)
    );
END
GO
