SET QUOTED_IDENTIFIER ON;
GO
USE [SmartOjt];
GO

-- 1. Bổ sung cột Is_Mandatory vào dbo.KnowledgeDocument (Feature 8)
IF COL_LENGTH('dbo.KnowledgeDocument', 'Is_Mandatory') IS NULL
BEGIN
    ALTER TABLE dbo.KnowledgeDocument
        ADD Is_Mandatory BIT NOT NULL CONSTRAINT DF_KnowledgeDocument_IsMandatory DEFAULT (0);
END
GO

-- 2. Tạo bảng dbo.StudentFapSchedule (Feature 12: Kiểm tra trùng lịch học FAP)
IF OBJECT_ID('dbo.StudentFapSchedule', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.StudentFapSchedule (
        Fap_Schedule_ID    INT IDENTITY(1,1) NOT NULL,
        Student_Profile_ID INT               NOT NULL,
        Course_Code        VARCHAR(20)       NOT NULL,
        Slot_Label         NVARCHAR(50)      NOT NULL,
        Starts_At          DATETIME2(7)      NOT NULL,
        Ends_At            DATETIME2(7)      NOT NULL,
        Created_At         DATETIME2(7)      NOT NULL CONSTRAINT DF_StudentFapSchedule_CreatedAt DEFAULT (SYSDATETIME()),

        CONSTRAINT PK_StudentFapSchedule PRIMARY KEY CLUSTERED (Fap_Schedule_ID),
        CONSTRAINT FK_StudentFapSchedule_StudentProfile FOREIGN KEY (Student_Profile_ID) REFERENCES dbo.StudentProfile(Student_Profile_ID) ON DELETE CASCADE
    );

    CREATE NONCLUSTERED INDEX IX_StudentFapSchedule_Student_Time
        ON dbo.StudentFapSchedule (Student_Profile_ID, Starts_At, Ends_At);
END
GO

-- 3. Seed lịch học FAP mẫu cho 10 sinh viên đầu tiên trong kỳ hiện tại (nếu bảng chưa có dữ liệu)
IF NOT EXISTS (SELECT 1 FROM dbo.StudentFapSchedule)
BEGIN
    DECLARE @Tomorrow DATE = DATEADD(DAY, 1, CAST(GETDATE() AS DATE));
    DECLARE @DayAfter DATE = DATEADD(DAY, 2, CAST(GETDATE() AS DATE));

    INSERT INTO dbo.StudentFapSchedule (Student_Profile_ID, Course_Code, Slot_Label, Starts_At, Ends_At)
    SELECT TOP 10
        sp.Student_Profile_ID,
        'SWP391',
        N'Slot 1 (07:30 - 09:45)',
        DATEADD(MINUTE, 450, CAST(@Tomorrow AS DATETIME2(7))),
        DATEADD(MINUTE, 585, CAST(@Tomorrow AS DATETIME2(7)))
    FROM dbo.StudentProfile sp
    INNER JOIN dbo.TermEnrollment te ON te.Student_Profile_ID = sp.Student_Profile_ID
    INNER JOIN dbo.OjtTerm ot ON ot.Ojt_Term_ID = te.Ojt_Term_ID AND ot.Is_Current = 1
    ORDER BY sp.Student_Profile_ID;

    INSERT INTO dbo.StudentFapSchedule (Student_Profile_ID, Course_Code, Slot_Label, Starts_At, Ends_At)
    SELECT TOP 10
        sp.Student_Profile_ID,
        'SWR302',
        N'Slot 2 (10:00 - 12:15)',
        DATEADD(MINUTE, 600, CAST(@DayAfter AS DATETIME2(7))),
        DATEADD(MINUTE, 735, CAST(@DayAfter AS DATETIME2(7)))
    FROM dbo.StudentProfile sp
    INNER JOIN dbo.TermEnrollment te ON te.Student_Profile_ID = sp.Student_Profile_ID
    INNER JOIN dbo.OjtTerm ot ON ot.Ojt_Term_ID = te.Ojt_Term_ID AND ot.Is_Current = 1
    ORDER BY sp.Student_Profile_ID;
END
GO

-- 4. Seed 2 hồ sơ đề xuất doanh nghiệp mẫu (nếu bảng EnterpriseProposal đang trống)
IF NOT EXISTS (SELECT 1 FROM dbo.EnterpriseProposal)
BEGIN
    DECLARE @Enr1 INT = (
        SELECT TOP 1 te.Term_Enrollment_ID
        FROM dbo.TermEnrollment te
        INNER JOIN dbo.OjtTerm ot ON ot.Ojt_Term_ID = te.Ojt_Term_ID AND ot.Is_Current = 1
        WHERE te.Enrollment_Status = 'ELIGIBLE'
        ORDER BY te.Term_Enrollment_ID
    );
    DECLARE @Enr2 INT = (
        SELECT TOP 1 te.Term_Enrollment_ID
        FROM dbo.TermEnrollment te
        INNER JOIN dbo.OjtTerm ot ON ot.Ojt_Term_ID = te.Ojt_Term_ID AND ot.Is_Current = 1
        WHERE te.Enrollment_Status = 'ELIGIBLE' AND te.Term_Enrollment_ID <> ISNULL(@Enr1, 0)
        ORDER BY te.Term_Enrollment_ID
    );

    IF @Enr1 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @Enr1, 'ACTIVE_PROJECT', 1, 1, 0, 1,
            N'Công ty Cổ phần Công nghệ VNG Cloud', N'Cloud Backend Intern',
            N'Tham gia phát triển microservices Go/Java, cấu hình CI/CD và giám sát hệ thống cloud.',
            40, N'4.000.000 VND', N'Z06 Đường số 13, KCX Tân Thuận, Q.7, TP.HCM', 'https://vngcloud.vn',
            N'Việt Nam', N'200-500', N'Cloud & Infrastructure', N'Trần Minh Khoa', N'HR Specialist', '0908123456', 'hr@vngcloud.vn',
            'SUBMITTED', SYSDATETIME(), DATEADD(DAY, 5, SYSDATETIME())
        );
    END

    IF @Enr2 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Review_Note, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @Enr2, 'VNR500_OR_MNC', 1, 1, 1, 1,
            N'Bosch Global Software Technologies Vietnam', N'Embedded Software Intern',
            N'Phát triển và kiểm thử phần mềm nhúng C/C++ cho hệ thống ô tô theo chuẩn AUTOSAR.',
            40, N'5.500.000 VND', N'364 Cộng Hòa, P.13, Q.Tân Bình, TP.HCM', 'https://www.bosch-softwaretechnologies.com',
            N'Đức', N'1000+', N'Automotive & Embedded', N'Lê Thu Hà', N'Campus Recruiter', '0909777888', 'campus@bosch.com',
            'NEED_SUPPLEMENT', N'Vui lòng bổ sung bản scan giấy xác nhận tiếp nhận thực tập có mộc công ty.', DATEADD(DAY, -2, SYSDATETIME()), DATEADD(DAY, 3, SYSDATETIME())
        );
    END
END
GO
