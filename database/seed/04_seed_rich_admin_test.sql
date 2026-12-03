SET QUOTED_IDENTIFIER ON;
GO
USE [SmartOjt];
GO
SET NOCOUNT ON;
GO

DECLARE @Sp2027Id INT = (SELECT TOP 1 Ojt_Term_ID FROM dbo.OjtTerm WHERE Is_Current = 1);

-- =============================================================================
-- 1. Thêm 3 Doanh nghiệp PENDING để test Duyệt đơn vị (/admin/organizations)
-- =============================================================================
IF NOT EXISTS (SELECT 1 FROM dbo.Organization WHERE Organization_Name = N'Công ty Cổ phần Công nghệ MoMo (M_Service)')
BEGIN
    INSERT INTO dbo.Organization (Organization_Name, Industry_Field, Address_Text, Website_Url, Introduction_Text, Approval_Status, Created_At, Updated_At)
    VALUES
    (N'Công ty Cổ phần Công nghệ MoMo (M_Service)', N'Fintech & Ví điện tử', N'Tòa nhà Phú Mỹ Hưng, 8 Hoàng Văn Thái, Q.7, TP.HCM', 'https://momo.vn', N'Siêu ứng dụng tài chính hàng đầu Việt Nam, tiếp nhận sinh viên OJT các vị trí Backend, Mobile, Data.', 'PENDING', DATEADD(HOUR, -12, SYSDATETIME()), DATEADD(HOUR, -12, SYSDATETIME())),
    (N'Công ty TNHH Grab Việt Nam', N'Công nghệ & Siêu ứng dụng', N'268 Tô Hiến Thành, P.15, Q.10, TP.HCM', 'https://www.grab.com/vn', N'Nền tảng công nghệ đa dịch vụ khu vực Đông Nam Á, tuyển dụng thực tập sinh Software, QA, Business Analytics.', 'PENDING', DATEADD(HOUR, -8, SYSDATETIME()), DATEADD(HOUR, -8, SYSDATETIME())),
    (N'Công ty Cổ phần Giao Hàng Tiết Kiệm (GHTK)', N'Logistics & E-Commerce Tech', N'Tòa nhà Pico Plaza, 20 Cộng Hòa, Q.Tân Bình, TP.HCM', 'https://giaohangtietkiem.vn', N'Doanh nghiệp công nghệ logistics hàng đầu Việt Nam, phát triển hệ thống dữ liệu lớn và vận hành tự động.', 'PENDING', DATEADD(HOUR, -3, SYSDATETIME()), DATEADD(HOUR, -3, SYSDATETIME()));
END
GO

-- =============================================================================
-- 2. Thêm 8 Tin tuyển dụng PENDING_APPROVAL để test Duyệt tin (/admin/postings)
-- =============================================================================
DECLARE @Sp2027Id INT = (SELECT TOP 1 Ojt_Term_ID FROM dbo.OjtTerm WHERE Is_Current = 1);
DECLARE @Deadline DATETIME2(7) = DATEADD(DAY, 30, SYSDATETIME());

IF NOT EXISTS (SELECT 1 FROM dbo.JobPosting WHERE Posting_Title = N'Thực tập sinh Fullstack ReactJS & .NET 8' AND Posting_Status = 'PENDING_APPROVAL')
BEGIN
    DECLARE @OrgFpt INT = (SELECT TOP 1 Organization_ID FROM dbo.Organization WHERE Approval_Status = 'APPROVED' AND Organization_Name LIKE N'%PHẦN MỀM FPT%');
    DECLARE @OrgHtv INT = (SELECT TOP 1 Organization_ID FROM dbo.Organization WHERE Approval_Status = 'APPROVED' AND Organization_ID <> ISNULL(@OrgFpt, 0) ORDER BY Organization_ID);
    DECLARE @Org3   INT = (SELECT TOP 1 Organization_ID FROM dbo.Organization WHERE Approval_Status = 'APPROVED' AND Organization_ID NOT IN (ISNULL(@OrgFpt,0), ISNULL(@OrgHtv,0)) ORDER BY Organization_ID);
    DECLARE @Org4   INT = (SELECT TOP 1 Organization_ID FROM dbo.Organization WHERE Approval_Status = 'APPROVED' AND Organization_ID NOT IN (ISNULL(@OrgFpt,0), ISNULL(@OrgHtv,0), ISNULL(@Org3,0)) ORDER BY Organization_ID);
    DECLARE @Org5   INT = (SELECT TOP 1 Organization_ID FROM dbo.Organization WHERE Approval_Status = 'APPROVED' AND Organization_ID NOT IN (ISNULL(@OrgFpt,0), ISNULL(@OrgHtv,0), ISNULL(@Org3,0), ISNULL(@Org4,0)) ORDER BY Organization_ID);

    INSERT INTO dbo.JobPosting (
        Organization_ID, Ojt_Term_ID, Posting_Title, Job_Description_Text, Requirement_Text, Benefit_Text,
        Quota_Count, Deadline_At, Work_Mode, Work_Location_Text, Has_Allowance, Allowance_Amount,
        English_Requirement_Text, Minimum_Gpa, Weekly_Hour_Count, Contact_Name, Contact_Email, Contact_Phone,
        Posting_Status, Created_At, Updated_At
    ) VALUES
    (ISNULL(@OrgFpt, 2), @Sp2027Id, N'Thực tập sinh Fullstack ReactJS & .NET 8',
     N'Tham gia phát triển các module quản trị doanh nghiệp sử dụng React TypeScript và ASP.NET Core 8 Web API. Làm việc trực tiếp trong team Agile/Scrum cùng mentor kỹ thuật.',
     N'Sinh viên ngành SE/IS, nắm vững OOP, SQL Server, HTML/CSS/TypeScript. Có dự án cá nhân hoặc môn SWP391 là lợi thế.',
     N'Trợ cấp 4.500.000đ/tháng, hỗ trợ cơm trưa và cấp chứng nhận OJT.',
     12, @Deadline, 'ONSITE', N'Khu Công nghệ cao, TP. Thủ Đức, TP.HCM', 1, 4500000, N'Đọc hiểu tài liệu tiếng Anh', 2.50, 40, N'Nguyễn Minh Tuấn', 'tuyendung@fsoft.com.vn', '02873005588', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@OrgFpt, 2), @Sp2027Id, N'Thực tập sinh AI Engineer (RAG & LLM)',
     N'Nghiên cứu và tối ưu pipeline RAG trên Qdrant Vector DB, xây dựng prompt đánh giá tự động bằng Python FastAPI và Gemini API.',
     N'Sinh viên ngành AI/SE, thành thạo Python, có kiến thức về Vector Database, NLP hoặc Machine Learning.',
     N'Trợ cấp 5.000.000đ/tháng, GPU lab thực hành và cơ hội ký hợp đồng chính thức.',
     6, @Deadline, 'HYBRID', N'Lô E2a-7, Đường D1, Khu CNC, Thủ Đức', 1, 5000000, N'IELTS >= 6.0 hoặc tương đương', 2.80, 40, N'Lê Hoàng Anh', 'ai-hr@fsoft.com.vn', '02873005599', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@OrgHtv, 1), @Sp2027Id, N'Thực tập sinh Thiết kế UI/UX & Đồ họa số',
     N'Thiết kế giao diện web/mobile app cho hệ thống truyền thông số, dựng wireframe/prototype trên Figma và hỗ trợ bộ nhận diện chiến dịch.',
     N'Sinh viên ngành GD/MC, sử dụng thành thạo Figma, Adobe Illustrator/Photoshop, có portfolio đính kèm.',
     N'Trợ cấp 3.000.000đ/tháng, tham gia trực tiếp các dự án phát sóng lớn.',
     4, @Deadline, 'ONSITE', N'14 Đinh Tiên Hoàng, Q.1, TP.HCM', 1, 3000000, N'Cơ bản', 2.30, 40, N'Phạm Ngọc Lan', 'hr@htv.com.vn', '02838291000', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@Org3, 3), @Sp2027Id, N'Thực tập sinh Kiểm thử phần mềm (QA/QC Automation)',
     N'Viết test case, thực hiện kiểm thử chức năng, API testing với Postman và viết script automation bằng Playwright/Selenium.',
     N'Sinh viên ngành SE/IA, hiểu quy trình kiểm thử phần mềm (SWT301), cẩn thận và tư duy logic tốt.',
     N'Trợ cấp 3.500.000đ/tháng, được đào tạo bài bản chứng chỉ ISTQB.',
     8, @Deadline, 'ONSITE', N'Quận 7, TP.HCM', 1, 3500000, N'Đọc hiểu tài liệu kỹ thuật', 2.40, 40, N'Trần Quốc Bảo', 'qa-talent@partner.vn', '0903456789', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@Org4, 4), @Sp2027Id, N'Thực tập sinh Phân tích Nghiệp vụ (Business Analyst)',
     N'Thu thập yêu cầu người dùng, vẽ Use Case / Activity Diagram, viết tài liệu SRS và phối hợp với đội Dev/QA kiểm soát tiến độ sprint.',
     N'Sinh viên ngành SE/IS/IB, kỹ năng giao tiếp và trình bày tài liệu rõ ràng, biết SQL cơ bản.',
     N'Trợ cấp 4.000.000đ/tháng, mentor 1-1 từ Senior BA.',
     5, @Deadline, 'HYBRID', N'Quận 1, TP.HCM', 1, 4000000, N'Giao tiếp tốt tiếng Anh', 2.70, 40, N'Võ Minh Châu', 'ba-ojt@partner.vn', '0908887766', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@Org5, 7), @Sp2027Id, N'Thực tập sinh Digital Marketing & Content Growth',
     N'Lên kế hoạch nội dung social media, chạy thử nghiệm chiến dịch quảng cáo Meta/Google Ads và phân tích chỉ số chuyển đổi.',
     N'Sinh viên ngành MKT/IB/MC, sáng tạo, hiểu về SEO/Content và các công cụ đo lường cơ bản.',
     N'Trợ cấp 3.200.000đ/tháng + thưởng KPI chiến dịch.',
     5, @Deadline, 'ONSITE', N'Quận 3, TP.HCM', 1, 3200000, N'Cơ bản', 2.40, 40, N'Đặng Thu Thảo', 'mkt@partner.vn', '0912334455', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@Org3, 3), @Sp2027Id, N'Thực tập sinh An toàn thông tin (SOC Analyst Intern)',
     N'Giám sát cảnh báo an ninh mạng, phân tích log hệ thống SIEM và hỗ trợ kiểm tra lỗ hổng bảo mật ứng dụng web.',
     N'Sinh viên ngành IA/SE, nắm kiến thức mạng máy tính, Linux và OWASP Top 10.',
     N'Trợ cấp 4.800.000đ/tháng, hỗ trợ thi chứng chỉ bảo mật.',
     3, @Deadline, 'ONSITE', N'Quận Tân Bình, TP.HCM', 1, 4800000, N'Đọc hiểu tài liệu chuyên ngành', 2.60, 40, N'Hoàng Gia Bảo', 'soc@partner.vn', '0987112233', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME()),

    (ISNULL(@Org4, 4), @Sp2027Id, N'Thực tập sinh Mobile Flutter / React Native',
     N'Phát triển ứng dụng di động đa nền tảng, tối ưu hiệu năng UI và tích hợp RESTful API / thông báo đẩy.',
     N'Sinh viên ngành SE, đã từng làm ứng dụng mobile bằng Flutter hoặc React Native.',
     N'Trợ cấp 4.000.000đ/tháng, làm việc linh hoạt.',
     4, @Deadline, 'ONLINE', N'Làm việc từ xa (Remote)', 1, 4000000, N'Đọc hiểu tài liệu', 2.50, 40, N'Bùi Anh Khoa', 'mobile@partner.vn', '0933221100', 'PENDING_APPROVAL', SYSDATETIME(), SYSDATETIME());
END
GO

-- =============================================================================
-- 3. Thêm 6 Đề xuất doanh nghiệp phong phú đa trạng thái (/admin/proposals)
-- =============================================================================
DECLARE @Sp2027Id INT = (SELECT TOP 1 Ojt_Term_ID FROM dbo.OjtTerm WHERE Is_Current = 1);

-- Lấy danh sách Term_Enrollment_ID kỳ hiện tại chưa có đề xuất đang hoạt động
DECLARE @AvailableEnrs TABLE (RowNum INT IDENTITY(1,1), TermEnrollmentId INT, MajorCode VARCHAR(20));
INSERT INTO @AvailableEnrs (TermEnrollmentId, MajorCode)
SELECT TOP 8 te.Term_Enrollment_ID, m.Major_Code
FROM dbo.TermEnrollment te
INNER JOIN dbo.StudentProfile sp ON sp.Student_Profile_ID = te.Student_Profile_ID
INNER JOIN dbo.Major m ON m.Major_ID = sp.Major_ID
WHERE te.Ojt_Term_ID = @Sp2027Id
  AND te.Enrollment_Status IN ('ELIGIBLE', 'ACTIVE')
  AND NOT EXISTS (
      SELECT 1 FROM dbo.EnterpriseProposal ep
      WHERE ep.Term_Enrollment_ID = te.Term_Enrollment_ID
        AND ep.Proposal_Status IN ('DRAFT', 'SUBMITTED', 'NEED_SUPPLEMENT', 'APPROVED_PENDING_HARDCOPY')
  )
ORDER BY te.Term_Enrollment_ID;

IF NOT EXISTS (SELECT 1 FROM dbo.EnterpriseProposal WHERE Company_Name = N'Công ty Cổ phần ZaloPay (VNG Fintech)')
BEGIN
    DECLARE @E1 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 1);
    DECLARE @E2 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 2);
    DECLARE @E3 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 3);
    DECLARE @E4 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 4);
    DECLARE @E5 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 5);
    DECLARE @E6 INT = (SELECT TermEnrollmentId FROM @AvailableEnrs WHERE RowNum = 6);

    IF @E1 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @E1, 'VNR500_OR_MNC', 1, 1, 0, 1,
            N'Công ty Cổ phần ZaloPay (VNG Fintech)', N'Backend Software Engineer Intern',
            N'Phát triển dịch vụ thanh toán phân tán bằng Go/Java, viết unit test và tham gia review code cùng Senior Engineer.',
            40, N'6.000.000 VND', N'Z06 Đường số 13, KCX Tân Thuận, Q.7, TP.HCM', 'https://zalopay.vn',
            N'Việt Nam', N'500-1000', N'Fintech & Payment', N'Nguyễn Thảo Nguyên', N'Talent Acquisition', '0901122334', 'careers@zalopay.vn',
            'SUBMITTED', DATEADD(HOUR, -10, SYSDATETIME()), DATEADD(DAY, 5, SYSDATETIME())
        );
        DECLARE @P1 INT = SCOPE_IDENTITY();
        INSERT INTO dbo.EnterpriseProposalDocument (Enterprise_Proposal_ID, Document_Type, Original_File_Name, Storage_Url, Content_Type, File_Size_Byte)
        VALUES (@P1, 'PROPOSAL_FORM', N'Phieu_De_Xuat_ZaloPay.pdf', 'https://res.cloudinary.com/demo/raw/upload/proposal_zalopay.pdf', 'application/pdf', 245760),
               (@P1, 'MOU', N'MOU_ZaloPay_FPTU.pdf', 'https://res.cloudinary.com/demo/raw/upload/mou_zalopay.pdf', 'application/pdf', 512000);
    END

    IF @E2 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @E2, 'ACTIVE_PROJECT', 1, 1, 0, 1,
            N'Công ty TNHH NAB Innovation Centre Vietnam', N'Frontend React & Cloud Intern',
            N'Xây dựng micro-frontend với React/TypeScript và triển khai tự động trên AWS cho hệ thống ngân hàng Úc.',
            40, N'7.000.000 VND', N'Tòa nhà Etown 5, 364 Cộng Hòa, Q.Tân Bình, TP.HCM', 'https://nab.com.au',
            N'Úc', N'1000+', N'Banking Technology', N'Trần Anh Thư', N'Campus Lead', '0902233445', 'campus@nab.com',
            'SUBMITTED', DATEADD(HOUR, -6, SYSDATETIME()), DATEADD(DAY, 5, SYSDATETIME())
        );
        DECLARE @P2 INT = SCOPE_IDENTITY();
        INSERT INTO dbo.EnterpriseProposalDocument (Enterprise_Proposal_ID, Document_Type, Original_File_Name, Storage_Url, Content_Type, File_Size_Byte)
        VALUES (@P2, 'PROPOSAL_FORM', N'Phieu_De_Xuat_NAB.pdf', 'https://res.cloudinary.com/demo/raw/upload/proposal_nab.pdf', 'application/pdf', 198400);
    END

    IF @E3 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @E3, 'ACTIVE_PROJECT', 1, 0, 1, 1,
            N'Công ty TNHH Thương mại Xuất nhập khẩu Á Châu', N'Thực tập sinh Logistics & Xuất nhập khẩu',
            N'Hỗ trợ lập chứng từ hải quan, theo dõi đơn hàng vận tải quốc tế và điều phối kho bãi.',
            36, N'3.000.000 VND', N'120 Nguyễn Văn Trỗi, Q.Phú Nhuận, TP.HCM', 'https://achau-logistics.vn',
            N'Việt Nam', N'50-100', N'Logistics & Supply Chain', N'Lê Văn Hải', N'Trưởng phòng Nhân sự', '0903344556', 'hr@achau-logistics.vn',
            'SUBMITTED', DATEADD(HOUR, -2, SYSDATETIME()), DATEADD(DAY, 5, SYSDATETIME())
        );
    END

    IF @E4 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Submitted_At, Sla_Deadline_At
        ) VALUES (
            @E4, 'VNR500_OR_MNC', 1, 1, 0, 1,
            N'Tập đoàn Công nghiệp - Viễn thông Viettel (Viettel Digital)', N'Data Science & AI Intern',
            N'Xây dựng mô hình dự báo hành vi khách hàng và phân tích dữ liệu lớn trên Spark/Python.',
            40, N'5.500.000 VND', N'285 Cách Mạng Tháng 8, Q.10, TP.HCM', 'https://viettel.com.vn',
            N'Việt Nam', N'1000+', N'Telecom & Digital', N'Phạm Minh Đức', N'HR Partner', '0988776655', 'tuyendung@viettel.com.vn',
            'SUBMITTED', DATEADD(HOUR, -1, SYSDATETIME()), DATEADD(DAY, 5, SYSDATETIME())
        );
    END

    IF @E5 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Review_Note, Submitted_At, Sla_Deadline_At, Reviewed_At
        ) VALUES (
            @E5, 'ACTIVE_PROJECT', 1, 0, 1, 1,
            N'Công ty TNHH Thiết kế Sáng tạo PixelCraft', N'UI/UX Product Design Intern',
            N'Thiết kế giao diện ứng dụng đặt lịch và tối ưu trải nghiệm người dùng trên Figma.',
            40, N'3.500.000 VND', N'72 Lê Thánh Tôn, Q.1, TP.HCM', 'https://pixelcraft.vn',
            N'Việt Nam', N'20-50', N'Creative & Design', N'Đỗ Bảo Ngọc', N'Design Lead', '0911223344', 'hello@pixelcraft.vn',
            'NEED_SUPPLEMENT', N'Cần bổ sung giấy phép đăng ký kinh doanh và chữ ký xác nhận của người hướng dẫn.', DATEADD(DAY, -3, SYSDATETIME()), DATEADD(DAY, 2, SYSDATETIME()), DATEADD(DAY, -1, SYSDATETIME())
        );
    END

    IF @E6 IS NOT NULL
    BEGIN
        INSERT INTO dbo.EnterpriseProposal (
            Term_Enrollment_ID, Condition_Type, Time_Condition_Confirmed, Mou_Agreement_Confirmed, Defer_Mou, Student_Commitment_Confirmed,
            Company_Name, Position_Title, Job_Description, Weekly_Hours, Salary_Text, Company_Address, Company_Website,
            Company_Nationality, Company_Size, Industry_Field, Contact_Name, Contact_Title, Contact_Phone, Contact_Email,
            Proposal_Status, Review_Note, Submitted_At, Reviewed_At
        ) VALUES (
            @E6, 'ACTIVE_PROJECT', 1, 0, 0, 1,
            N'Hộ kinh doanh Cửa hàng Linh kiện ABC', N'Nhân viên bán hàng & nhập liệu',
            N'Bán hàng trực tiếp tại quầy và kiểm kê kho hàng ngày.',
            40, N'2.500.000 VND', N'Quận Bình Thạnh, TP.HCM', NULL,
            N'Việt Nam', N'Under 10', N'Retail', N'Nguyễn Văn Tèo', N'Chủ cửa hàng', '0909000111', 'abc@gmail.com',
            'REJECTED', N'Đơn vị không đáp ứng tiêu chí pháp nhân doanh nghiệp / dự án công nghệ hoặc VNR500 theo quy chế OJT.', DATEADD(DAY, -4, SYSDATETIME()), DATEADD(DAY, -2, SYSDATETIME())
        );
    END
END
GO

-- =============================================================================
-- 4. Tạo 2 sinh viên trượt đủ 3 nguyện vọng để test đẩy FPT Software (/admin/wishes)
-- =============================================================================
DECLARE @Sp2027Id INT = (SELECT TOP 1 Ojt_Term_ID FROM dbo.OjtTerm WHERE Is_Current = 1);
DECLARE @FailEnr1 INT = (
    SELECT TOP 1 te.Term_Enrollment_ID
    FROM dbo.TermEnrollment te
    WHERE te.Ojt_Term_ID = @Sp2027Id AND te.Enrollment_Status = 'ELIGIBLE'
      AND (SELECT COUNT(*) FROM dbo.Application a WHERE a.Term_Enrollment_ID = te.Term_Enrollment_ID) = 0
    ORDER BY te.Term_Enrollment_ID DESC
);

IF @FailEnr1 IS NOT NULL
BEGIN
    DECLARE @SpId1 INT = (SELECT Student_Profile_ID FROM dbo.TermEnrollment WHERE Term_Enrollment_ID = @FailEnr1);
    DECLARE @CvId1 INT = (SELECT TOP 1 CV_ID FROM dbo.CV WHERE Student_Profile_ID = @SpId1 AND Deleted_At IS NULL);
    IF @CvId1 IS NOT NULL
    BEGIN
        INSERT INTO dbo.Application (Term_Enrollment_ID, Job_Posting_ID, CV_ID, Application_Status, Submitted_At, Created_At, Updated_At)
        SELECT TOP 3 @FailEnr1, jp.Job_Posting_ID, @CvId1, 'REJECTED', DATEADD(DAY, -5, SYSDATETIME()), SYSDATETIME(), SYSDATETIME()
        FROM dbo.JobPosting jp
        INNER JOIN dbo.Organization o ON o.Organization_ID = jp.Organization_ID
        WHERE jp.Ojt_Term_ID = @Sp2027Id AND jp.Posting_Status = 'PUBLISHED' AND o.Organization_Name NOT LIKE '%FPT%'
        ORDER BY jp.Job_Posting_ID;
    END
END
GO
