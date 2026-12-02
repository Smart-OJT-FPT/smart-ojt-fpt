# Logical ERD (3NF) – SmartOJT – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT

> **Trạng thái:** đã dựng và nghiệm thu bằng code (ngày 02/12/2026). Sinh bởi `build_logical_erd.py`, `build_data_dictionary.py`, `build_readme.py` từ **một nguồn dữ liệu duy nhất** là `model_data.py`; chạy lại là ra cùng kết quả. Không sửa tay `.svg`, `.drawio`, `.docx`.

## 1. Tổng quan

Mô hình dữ liệu mức Logical (quan hệ, chuẩn 3NF, ký hiệu Crow's Foot thuần) được chuyển từ Conceptual ERD (`../1. Conceptual ERD/build_conceptual_erd.py` là nguồn sự thật):

| Chỉ số | Giá trị |
|---|---|
| Bảng | **28** = 23 thực thể Conceptual + **5** bảng trung gian (tách M:N) |
| Thuộc tính (cột) | **273** (đã gồm bộ audit) |
| Quan hệ vẽ trên sơ đồ | **36** = 30 (Conceptual) − 5 (M:N) + 10 (cạnh vào bảng trung gian) |
| Kiểu dữ liệu | SQL Server: INT, BIGINT, VARCHAR, NVARCHAR, DECIMAL, BIT, DATETIME2(7) |
| Đầu ra | `OJT_Logical_ERD.drawio`, `OJT_Logical_ERD.svg`, `OJT_Logical_Data_Model_Specification.docx` (Data Dictionary 6 cột) |

Nhãn trên sơ đồ bằng tiếng Anh; giải thích trong tài liệu này bằng tiếng Việt. Trên sơ đồ chỉ hiện **tên thuộc tính**, kiểu dữ liệu nằm ở `.docx`.

## 2. Sơ đồ

![OJT Logical ERD](OJT_Logical_ERD.svg)

Mở chỉnh sửa: `OJT_Logical_ERD.drawio` (diagrams.net). Mỗi bảng: cột Key rộng 44px, dòng PK in đậm gạch chân có viền đáy 1.5px, **toàn bộ FK gom ngay dưới đường kẻ PK**, không có viền ngang giữa các dòng thường, bộ audit nằm cuối. Nhãn quan hệ 13pt đậm, nền trắng viền đen.

## 3. Danh sách 28 bảng

| # | Bảng | Miền | Số cột | PK | FK → bảng cha |
|---|---|---|---|---|---|
| 1 | `Account` | Danh tính và tổ chức | 18 | `Account_ID` | – |
| 2 | `StudentProfile` | Danh tính và tổ chức | 12 | `Student_Profile_ID` | Account_ID → Account, Major_ID → Major |
| 3 | `Organization` | Danh tính và tổ chức | 13 | `Organization_ID` | – |
| 4 | `OrganizationMember` | Danh tính và tổ chức | 11 | `Organization_Member_ID` | Organization_ID → Organization, Account_ID → Account |
| 5 | `Major` | Danh tính và tổ chức | 6 | `Major_ID` | – |
| 6 | `Skill` | Danh tính và tổ chức | 6 | `Skill_ID` | – |
| 7 | `OjtTerm` | Kỳ OJT | 8 | `Ojt_Term_ID` | – |
| 8 | `TermMilestone` | Kỳ OJT | 8 | `Term_Milestone_ID` | Ojt_Term_ID → OjtTerm |
| 9 | `TermSetting` | Kỳ OJT | 8 | `Term_Setting_ID` | Ojt_Term_ID → OjtTerm |
| 10 | `SystemConfig` | Cấu hình hệ thống | 8 | `System_Config_ID` | Updated_By_Account_ID → Account |
| 11 | `TermEnrollment` | Kỳ OJT | 11 | `Term_Enrollment_ID` | Student_Profile_ID → StudentProfile, Ojt_Term_ID → OjtTerm, Placed_Application_ID → Application |
| 12 | `JobPosting` | Tuyển dụng và ứng tuyển | 25 | `Job_Posting_ID` | Organization_ID → Organization, Ojt_Term_ID → OjtTerm |
| 13 | `CV` | Tuyển dụng và ứng tuyển | 10 | `CV_ID` | Student_Profile_ID → StudentProfile |
| 14 | `Application` | Tuyển dụng và ứng tuyển | 8 | `Application_ID` | Term_Enrollment_ID → TermEnrollment, Job_Posting_ID → JobPosting, CV_ID → CV |
| 15 | `ApplicationStatusHistory` | Tuyển dụng và ứng tuyển | 7 | `Application_Status_History_ID` | Application_ID → Application |
| 16 | `Interview` | Phỏng vấn và Offer | 15 | `Interview_ID` | Application_ID → Application |
| 17 | `Offer` | Phỏng vấn và Offer | 9 | `Offer_ID` | Application_ID → Application |
| 18 | `AiAnalysis` | AI và hội thoại | 14 | `Ai_Analysis_ID` | Application_ID → Application, Job_Posting_ID → JobPosting, CV_ID → CV |
| 19 | `AiAnalysisItem` | AI và hội thoại | 9 | `Ai_Analysis_Item_ID` | Ai_Analysis_ID → AiAnalysis |
| 20 | `KnowledgeDocument` | AI và hội thoại | 14 | `Knowledge_Document_ID` | – |
| 21 | `ChatSession` | AI và hội thoại | 7 | `Chat_Session_ID` | Student_Profile_ID → StudentProfile |
| 22 | `ChatMessage` | AI và hội thoại | 10 | `Chat_Message_ID` | Chat_Session_ID → ChatSession |
| 23 | `Notification` | Thông báo | 16 | `Notification_ID` | Account_ID → Account |
| 24 | `JobPosting_Skill` | Bảng trung gian (tách M:N) | 4 | `Job_Posting_ID + Skill_ID` | Job_Posting_ID → JobPosting, Skill_ID → Skill |
| 25 | `JobPosting_Major` | Bảng trung gian (tách M:N) | 3 | `Job_Posting_ID + Major_ID` | Job_Posting_ID → JobPosting, Major_ID → Major |
| 26 | `CV_Skill` | Bảng trung gian (tách M:N) | 4 | `CV_ID + Skill_ID` | CV_ID → CV, Skill_ID → Skill |
| 27 | `Interview_OrganizationMember` | Bảng trung gian (tách M:N) | 4 | `Interview_ID + Organization_Member_ID` | Interview_ID → Interview, Organization_Member_ID → OrganizationMember |
| 28 | `ChatMessage_KnowledgeDocument` | Bảng trung gian (tách M:N) | 5 | `Chat_Message_ID + Knowledge_Document_ID` | Chat_Message_ID → ChatMessage, Knowledge_Document_ID → KnowledgeDocument |

### Ý nghĩa từng bảng

- **Account** – Tài khoản đăng nhập (Google OAuth hoặc FEID nội bộ do Admin cấp). Chỉ giữ danh tính, thông tin xác thực và vai trò, không chứa dữ liệu riêng của sinh viên hay đơn vị. *(Mã: AD-02, BR-06, BR-07)*
- **StudentProfile** – Thông tin bền theo người của sinh viên (MSSV, ngành, GPA). Quan hệ 0..1 với Account; dữ liệu theo kỳ nằm ở TermEnrollment. *(Mã: SV-02, SV-03)*
- **Organization** – Đơn vị tiếp nhận thực tập. Nhiều thuộc tính cho phép NULL vì dữ liệu 50 file doanh nghiệp còn trống nhiều trường. *(Mã: DN-01, AD-01, BR-07)*
- **OrganizationMember** – Người thuộc đơn vị (Recruiter, người phỏng vấn). Account có thể trống vì người phỏng vấn không cần đăng nhập. *(Mã: DN-06, BR-05, BR-06)*
- **Major** – Danh mục ngành học dùng chung cho sinh viên và vị trí tuyển. *(Mã: AD-03, SV-03)*
- **Skill** – Danh mục kỹ năng dùng chung cho vị trí và CV, để thống kê thiếu hụt kỹ năng chỉ cần JOIN. *(Mã: AD-05, SV-AI1, DN-AI1)*
- **OjtTerm** – Kỳ OJT (ví dụ Spring 2027) và thời gian của kỳ. *(Mã: AD-03, BR-09)*
- **TermMilestone** – Mốc thời gian của kỳ (Orientation, mở/đóng đăng ký, kỳ phỏng vấn...). Mọi nơi chỉ đọc ngày từ đây. *(Mã: BR-09, AD-03)*
- **TermSetting** – Tham số theo kỳ lưu dạng dòng (mã, giá trị): đổi quyết định không phải đổi schema. Tham số toàn cục nằm ở SystemConfig. *(Mã: BR-02, BR-04, BR-09, SYS-01, SYS-02)*
- **SystemConfig** – Tham số vận hành toàn cục lưu dạng dòng (mã, giá trị), không phụ thuộc kỳ OJT. Admin chỉnh trực tiếp, không đặt cố định trong mã nguồn. *(Mã: BR-09, AD-03, AD-02)*
- **TermEnrollment** – Sinh viên x Kỳ. Giữ điều kiện tham gia theo kỳ và con trỏ tới đơn đã chốt (nơi thể hiện BR-01). *(Mã: BR-01, BR-10, SV-02)*
- **JobPosting** – Vị trí tuyển của đơn vị trong một kỳ. Thuộc tính lấy từ 50 file PDF doanh nghiệp. Chỉ tiêu còn lại KHÔNG lưu, tính bằng query từ Offer. *(Mã: DN-02, DN-03, SV-03, SV-04, BR-03)*
- **CV** – File CV của sinh viên. Xóa mềm vì Application phải giữ đúng bản CV đã nộp (BR-08). Sửa CV nghĩa là tạo bản mới. Không lưu nội dung đã che PII (D12). *(Mã: SV-01, BR-08)*
- **Application** – Đơn ứng tuyển = TermEnrollment x JobPosting x CV. Application_Status là chủ sở hữu duy nhất của giai đoạn hiện tại của đơn. *(Mã: SV-05, SV-06, DN-04, DN-05, BR-01, BR-02, BR-06, BR-10)*
- **ApplicationStatusHistory** – Mỗi lần đổi giai đoạn của đơn: từ, sang, ai đổi, lúc nào, lý do. Bảng bất biến, chỉ thêm dòng. *(Mã: SV-06, BR-01, BR-10)*
- **Interview** – Một vòng/ca phỏng vấn của đơn (0..N mỗi đơn). Đổi ca tạo dòng mới, dòng cũ chuyển CANCELLED. Người phỏng vấn nối qua Interview_OrganizationMember. *(Mã: DN-06, DN-07, SV-07, SV-08, BR-05)*
- **Offer** – Lời mời cho một đơn (0..N, gửi lại được sau khi hết hạn). Offer ở trạng thái OFFERED hoặc ACCEPTED đang giữ chỗ (D1). *(Mã: DN-08, DN-09, DN-10, SV-09, SV-10, BR-04, SYS-02, SYS-05)*
- **AiAnalysis** – Mọi kết quả AI trong một bảng, phân biệt bằng Analysis_Type. Đúng một đích (đơn, vị trí hoặc CV). AI chỉ gợi ý, không chứa quyết định (BR-08). *(Mã: SV-AI1, SV-AI2, DN-AI1, DN-AI2, DN-AI3, DN-AI4, DN-AI5, BR-08)*
- **AiAnalysisItem** – Dòng con của AiAnalysis, lưu thành dòng (đạt 1NF), không lưu JSON. *(Mã: DN-AI1, DN-AI4, DN-AI5, SV-AI1, SV-AI2)*
- **KnowledgeDocument** – Tài liệu nguồn của chatbot RAG (quy định, FAQ, thông báo). Ngày hiệu lực và mức tin cậy giải quyết xung đột ngày giữa các nguồn (P5). *(Mã: SV-AI3, BR-09)*
- **ChatSession** – Phiên hội thoại của một sinh viên với chatbot. *(Mã: SV-AI3)*
- **ChatMessage** – Mỗi câu hỏi hoặc trả lời là một dòng. Câu trả lời của Admin cho câu hỏi rủi ro cũng là một dòng ở đây, không cần bảng ticket. Trích nguồn qua ChatMessage_KnowledgeDocument. *(Mã: SV-AI3)*
- **Notification** – Một thực thể cho mọi kênh (in-app, email, push). Deduplication_Key chống gửi trùng; không cần bảng outbox riêng. *(Mã: SV-11, SYS-01, SYS-02, SYS-03)*
- **JobPosting_Skill** – Tách M:N JobPosting - Skill: kỹ năng mà vị trí yêu cầu. *(Mã: DN-02, AD-05, SV-AI1, DN-AI1)*
- **JobPosting_Major** – Tách M:N JobPosting - Major: ngành phù hợp với vị trí. *(Mã: DN-02, SV-03)*
- **CV_Skill** – Tách M:N CV - Skill: kỹ năng trích từ CV, nguồn dữ liệu cho thống kê thiếu hụt kỹ năng. *(Mã: AD-05, SV-AI1, DN-AI1)*
- **Interview_OrganizationMember** – Tách M:N Interview - OrganizationMember: hội đồng phỏng vấn. BR-05 kiểm tra trùng lịch người phỏng vấn trên bảng này. *(Mã: DN-06, BR-05)*
- **ChatMessage_KnowledgeDocument** – Tách M:N ChatMessage - KnowledgeDocument: nguồn được trích dẫn trong câu trả lời. *(Mã: SV-AI3)*

## 4. Bảng trung gian (5 bảng, tách từ M:N của Conceptual)

| Bảng trung gian | Từ M:N | Khóa chính tổ hợp (PK, FK) | Thuộc tính kết hợp |
|---|---|---|---|
| `JobPosting_Skill` | JobPosting – Skill | `Job_Posting_ID + Skill_ID` | Is_Required |
| `JobPosting_Major` | JobPosting – Major | `Job_Posting_ID + Major_ID` | – |
| `CV_Skill` | CV – Skill | `CV_ID + Skill_ID` | Extraction_Method |
| `Interview_OrganizationMember` | Interview – OrganizationMember | `Interview_ID + Organization_Member_ID` | Panel_Role |
| `ChatMessage_KnowledgeDocument` | ChatMessage – KnowledgeDocument | `Chat_Message_ID + Knowledge_Document_ID` | Citation_Order, Relevance_Score |

Mỗi bảng trung gian có đúng hai quan hệ 1:N từ hai bảng cha; bảng cha luôn là đầu Một, bảng trung gian là đầu Nhiều.

## 5. Quan hệ (Crow's Foot)

| Cha (đầu Một) | Con (đầu Nhiều) | Nhãn | Bản số cha : con | FK ở bảng con | ON DELETE |
|---|---|---|---|---|---|
| Account | StudentProfile | has | 1 : 0..1 | Account_ID | NO ACTION |
| StudentProfile | TermEnrollment | enrolls in | 1 : 0..N | Student_Profile_ID | NO ACTION |
| OjtTerm | TermEnrollment | includes | 1 : 0..N | Ojt_Term_ID | NO ACTION |
| OjtTerm | TermMilestone | schedules | 1 : 0..N | Ojt_Term_ID | CASCADE |
| OjtTerm | TermSetting | configures | 1 : 0..N | Ojt_Term_ID | CASCADE |
| Organization | OrganizationMember | employs | 1 : 1..N | Organization_ID | NO ACTION |
| Account | OrganizationMember | acts as | 0..1 : 0..N | Account_ID | NO ACTION |
| Organization | JobPosting | posts | 1 : 0..N | Organization_ID | NO ACTION |
| OjtTerm | JobPosting | opens | 1 : 0..N | Ojt_Term_ID | NO ACTION |
| JobPosting | JobPosting_Skill | requires | 1 : 0..N | Job_Posting_ID | CASCADE |
| Skill | JobPosting_Skill | is required by | 1 : 0..N | Skill_ID | CASCADE |
| JobPosting | JobPosting_Major | suits | 1 : 0..N | Job_Posting_ID | CASCADE |
| Major | JobPosting_Major | is suited by | 1 : 0..N | Major_ID | CASCADE |
| Major | StudentProfile | majors in | 1 : 0..N | Major_ID | NO ACTION |
| StudentProfile | CV | owns | 1 : 0..N | Student_Profile_ID | NO ACTION |
| CV | CV_Skill | lists | 1 : 0..N | CV_ID | CASCADE |
| Skill | CV_Skill | is listed in | 1 : 0..N | Skill_ID | CASCADE |
| TermEnrollment | Application | submits | 1 : 0..N | Term_Enrollment_ID | NO ACTION |
| JobPosting | Application | receives | 1 : 0..N | Job_Posting_ID | NO ACTION |
| CV | Application | attached to | 1 : 0..N | CV_ID | NO ACTION |
| Application | ApplicationStatusHistory | logs | 1 : 1..N | Application_ID | NO ACTION |
| Application | Interview | schedules | 1 : 0..N | Application_ID | NO ACTION |
| Interview | Interview_OrganizationMember | conducted by | 1 : 1..N | Interview_ID | CASCADE |
| OrganizationMember | Interview_OrganizationMember | conducts | 1 : 0..N | Organization_Member_ID | CASCADE |
| Application | Offer | results in | 1 : 0..N | Application_ID | NO ACTION |
| Application | AiAnalysis | evaluated by | 0..1 : 0..N | Application_ID | NO ACTION |
| JobPosting | AiAnalysis | reviewed by | 0..1 : 0..N | Job_Posting_ID | NO ACTION |
| CV | AiAnalysis | scored by | 0..1 : 0..N | CV_ID | NO ACTION |
| AiAnalysis | AiAnalysisItem | contains | 1 : 0..N | Ai_Analysis_ID | CASCADE |
| StudentProfile | ChatSession | opens | 1 : 0..N | Student_Profile_ID | NO ACTION |
| ChatSession | ChatMessage | contains | 1 : 1..N | Chat_Session_ID | NO ACTION |
| ChatMessage | ChatMessage_KnowledgeDocument | cites | 1 : 0..N | Chat_Message_ID | CASCADE |
| KnowledgeDocument | ChatMessage_KnowledgeDocument | is cited in | 1 : 0..N | Knowledge_Document_ID | CASCADE |
| Account | Notification | receives | 1 : 0..N | Account_ID | NO ACTION |
| Application | TermEnrollment | confirms | 0..1 : 0..1 | Placed_Application_ID | NO ACTION |
| Account | SystemConfig | updates | 0..1 : 0..N | Updated_By_Account_ID | NO ACTION |

Quan hệ `Application – TermEnrollment (confirms)` đã được đưa vào Conceptual (quyết định D2). FK `TermEnrollment.Placed_Application_ID` giữ BR-01 (quyết định D2 của README). Hai bảng tạo vòng FK nên cần `ALTER TABLE` để thêm ràng buộc thứ hai khi tạo schema.

## 6. Các quyết định thiết kế chính (đã bám README §3.4)

- **D1 – không lưu chỉ tiêu còn lại:** `Còn lại = Quota_Count − COUNT(Offer có Offer_Status IN ('OFFERED','ACCEPTED'))`. Offer giữ chỗ khi OFFERED hoặc ACCEPTED, giao dịch Offer/Accept khóa dòng `JobPosting`.
- **D2 – BR-01 qua `TermEnrollment`:** `Placed_Application_ID` (nullable) + `Enrollment_Status = 'PLACED'`; ràng buộc `UNIQUE CONSTRAINT` (lọc NOT NULL) và `CHECK` PLACED khi và chỉ khi có đơn chốt. Không dùng badge UK.
- **D3 – BR-02:** `Application` luôn 0..N theo `TermEnrollment`; số đơn tối đa là dòng `MAX_CONCURRENT_APPLICATIONS` ở `TermSetting`.
- **D4/D5 – người phỏng vấn:** `OrganizationMember` (Account nullable) nối `Interview` qua `Interview_OrganizationMember`; BR-05 kiểm tra trùng lịch trên bảng này.
- **D6 – CV xóa mềm** (`Deleted_At`); `Application.CV_ID` trỏ đúng bản đã nộp.
- **D7 – AI:** một `AiAnalysis` có `Analysis_Type` và ràng buộc **đúng một đích** (`CK_AiAnalysis_OneTarget`: đúng một trong `Application_ID`, `Job_Posting_ID`, `CV_ID` khác NULL); `AiAnalysisItem` lưu thành dòng, không JSON.
- **D8 – `ChatMessage`:** có `Feedback_Rating`, `Is_Escalated`, `Handling_Status`; trả lời của Admin cũng là một dòng (`Sender_Role = 'ADMIN'`), không có bảng ticket.
- **D9 – `Notification`:** một thực thể cho mọi kênh (`Notification_Channel`), `Deduplication_Key` duy nhất theo (`Account_ID`, kênh).
- **D10 – `JobPosting.Posting_Status`:** DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED. Mặc định có duyệt tin (cờ `POSTING_REQUIRES_ADMIN_APPROVAL` trong `SystemConfig`).
- **D11 – `ApplicationStatusHistory.Changed_By_Account_ID` nullable** (NULL = hệ thống).
- **D12 – không lưu CV đã che PII** trong CSDL quan hệ, chỉ `Vector_Point_ID` và kết quả `AiAnalysis`.
- **Tập trạng thái `Application_Status` (14 giá trị):** SUBMITTED, UNDER_REVIEW, SHORTLISTED, REJECTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, INTERVIEWED_FAILED, OFFERED, ACCEPTED, DECLINED, EXPIRED, CANCELLED (BR-10), VOIDED (BR-01), WITHDRAWN.
- **Tham số dạng dòng:** `TermSetting` (mã, giá trị) và `TermMilestone` (loại mốc, `Starts_At`, `Ends_At`).

## 7. Điểm buộc phải quyết định mà README chưa chốt

- **`AWAITING_ASSIGNMENT` (README §6.2 câu 2):** đặt ở **cấp `TermEnrollment`** (`Enrollment_Status`), KHÔNG đặt ở `Application_Status` để một sự thật chỉ ở một chỗ. Vì vậy CHECK của đơn chỉ có 14 giá trị.
- **Cột tham chiếu logic không khai báo FK (giữ khớp Conceptual 100%, không thêm cạnh):** `Organization.Approved_By_Account_ID`, `ApplicationStatusHistory.Changed_By_Account_ID`, `AiAnalysis.Requested_By_Account_ID`, `KnowledgeDocument.Applicable_Term_Code`, `ChatSession.Context_Term_Code`, `Notification.Related_Entity_ID`. Nếu nhóm muốn FK thật thì phải thêm quan hệ vào Conceptual trước.
- **`CV_COACH` và đúng-một-đích:** CV Coach chấm khớp CV–JD *trước khi nộp* (chưa có Application) nên cần cả CV lẫn vị trí, trong khi README bắt buộc đúng một đích. Hiện CV_COACH gắn đích là **CV**; vị trí đối chiếu được ghi trong `Summary_Text`/`AiAnalysisItem` chứ chưa có cột/FK riêng. Cần nhóm xác nhận có nới CHECK thành "đúng một đích, hoặc cặp CV + Job" hay không.
- **`Enrollment_Status` có ELIGIBLE/INELIGIBLE** theo README nên không tạo thêm cột `Is_Eligible` (tránh hai nơi giữ một sự thật); chi tiết lý do ở `Eligibility_Note`.
- **Đổi ca phỏng vấn** tạo dòng `Interview` mới, dòng cũ chuyển `CANCELLED` (README cho phép nhiều lần đổi ca). `UNIQUE (Application_ID, Round_Number, Starts_At)`.
- **Một Offer hiệu lực mỗi đơn:** unique có lọc `Offer_Status IN ('OFFERED','ACCEPTED')`; vẫn cho gửi lại sau EXPIRED.
- **Bộ audit:** `Created_At`, `Updated_At` cho bảng nghiệp vụ; thêm `Deleted_At` cho Account, StudentProfile, Organization, OrganizationMember, JobPosting, CV, KnowledgeDocument; `ApplicationStatusHistory` bất biến (chỉ `Changed_At`); bảng trung gian và `ChatMessage`, `AiAnalysisItem` chỉ `Created_At`.
- **Đồng bộ điều kiện từ FAP giả lập:** thêm `Eligibility_Synced_At` ở `TermEnrollment` (không có trong README) để biết độ cũ của dữ liệu.
- **Mã tham số khởi tạo của `TermSetting`** (seed, không phải cột): MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS (24), REMINDER_SECOND_HOURS (1), MIN_CREDIT_PERCENTAGE. Tham số toàn cục seed ở `SystemConfig` (danh mục ở `docs/01. Business Rules.docx`, Phụ lục A).
- **Đồ thị quan hệ không phẳng:** xem mục 9 (ngoại lệ).

## 8. Ma trận truy vết (mã nghiệp vụ / BR → bảng)

| Mã | Nghiệp vụ / Quy tắc | Bảng đáp ứng |
|---|---|---|
| SV-01 | Quản lý CV | StudentProfile, CV |
| SV-02 | Quản lý thông tin cá nhân | StudentProfile, TermEnrollment |
| SV-03 | Tìm kiếm và lọc vị trí | StudentProfile, Major, JobPosting, JobPosting_Major |
| SV-04 | Xem chi tiết vị trí | JobPosting |
| SV-05 | Nộp đơn vào vị trí | Application |
| SV-06 | Theo dõi tiến độ từng đơn | Application, ApplicationStatusHistory |
| SV-07 | Xem lịch phỏng vấn đề xuất | Interview |
| SV-08 | Xác nhận hoặc đề nghị đổi ca | Interview |
| SV-09 | Xem lời mời (Offer) | Offer |
| SV-10 | Accept / Decline | Offer |
| SV-11 | Thông báo | Notification |
| SV-AI1 | Pre-Apply CV Coach | Skill, CV, AiAnalysis, AiAnalysisItem, JobPosting_Skill, CV_Skill |
| SV-AI2 | Đổi lịch bằng ngôn ngữ tự nhiên | AiAnalysis, AiAnalysisItem |
| SV-AI3 | Chatbot RAG tư vấn quy trình OJT | KnowledgeDocument, ChatSession, ChatMessage, ChatMessage_KnowledgeDocument |
| DN-01 | Đăng ký tài khoản đơn vị | Organization |
| DN-02 | Quản lý tin tuyển dụng | JobPosting, JobPosting_Skill, JobPosting_Major |
| DN-03 | Tự đóng tin hết hạn | JobPosting |
| DN-04 | Xem danh sách ứng viên | Application |
| DN-05 | Chuyển trạng thái xét duyệt | Application |
| DN-06 | Đề xuất và chốt ca phỏng vấn | OrganizationMember, Interview, Interview_OrganizationMember |
| DN-07 | Ghi kết quả phỏng vấn | Interview |
| DN-08 | Gửi lời mời (Offer) | Offer |
| DN-09 | Theo dõi vị trí đã xác nhận | JobPosting, Offer – *Danh sách Offer ACCEPTED theo vị trí; chỉ tiêu còn lại = Quota_Count trừ số Offer OFFERED/ACCEPTED.* |
| DN-10 | Thu hồi Offer quá hạn | Offer |
| DN-AI1 | Evidence-Grounded Matching | Skill, CV, AiAnalysis, AiAnalysisItem, JobPosting_Skill, CV_Skill |
| DN-AI2 | Đánh giá JD so với thông tin sinh viên | JobPosting, AiAnalysis |
| DN-AI3 | GitHub Verification Agent | AiAnalysis |
| DN-AI4 | Interview Assistant | AiAnalysis, AiAnalysisItem |
| DN-AI5 | Bộ câu hỏi, rubric và email phản hồi | AiAnalysis, AiAnalysisItem |
| AD-01 | Phê duyệt tài khoản doanh nghiệp | Organization |
| AD-02 | Quản lý người dùng | Account, SystemConfig |
| AD-03 | Quản lý danh mục | Major, OjtTerm, TermMilestone, SystemConfig |
| AD-04 | Thống kê tổng quan |  – *Truy vấn tổng hợp trên Application, TermEnrollment, JobPosting, Offer (không lưu cột dẫn xuất).* |
| AD-05 | Thống kê thiếu hụt kỹ năng | Skill, JobPosting_Skill, CV_Skill |
| SYS-01 | Nhắc lịch phỏng vấn | TermSetting, Notification |
| SYS-02 | Nhắc hạn Offer | TermSetting, Offer, Notification |
| SYS-03 | Chống gửi trùng thông báo | Notification |
| SYS-04 | Tự đóng tin hết hạn | JobPosting |
| SYS-05 | Thu hồi Offer quá hạn, hoàn chỉ tiêu | Offer |
| BR-01 | Mỗi sinh viên chốt một vị trí mỗi kỳ | TermEnrollment, Application, ApplicationStatusHistory, Offer |
| BR-02 | Số đơn nộp cùng lúc là tham số | TermSetting, Application |
| BR-03 | Tin hết hạn thì ngừng nhận đơn | JobPosting |
| BR-04 | Lời mời có hạn phản hồi (TTL) | TermSetting, Offer |
| BR-05 | Không trùng lịch phỏng vấn | OrganizationMember, Interview, Interview_OrganizationMember |
| BR-06 | Đơn vị chỉ xem ứng viên thuộc tin của mình | Account, OrganizationMember, Application |
| BR-07 | Tài khoản doanh nghiệp phải được duyệt | Account, Organization, JobPosting |
| BR-08 | AI chỉ gợi ý, đơn vị luôn thấy CV gốc | CV, AiAnalysis |
| BR-09 | Ngày tháng lấy từ cấu hình có cấu trúc | OjtTerm, TermMilestone, TermSetting, SystemConfig, AiAnalysis, KnowledgeDocument |
| BR-10 | Không đủ điều kiện thì đơn bị hủy | Account, TermEnrollment, Application, ApplicationStatusHistory |

Truy vết theo từng cột (cột → mã nghiệp vụ) nằm trong `model_data.py` (trường `trace`); mọi cột đều có mã hoặc `AUD` (nhóm audit bắt buộc theo skill). Kiểm tra: mọi cột có truy vết, 49 mã SV/DN/AD/SYS/BR đều có bảng đáp ứng.

## 9. Kết quả nghiệm thu (chạy thật bằng `verify_logical.py`)

| Gate | Tiêu chí | Kết quả | Chi tiết |
|---|---|---|---|
| G1 | Tách 100% quan hệ M:N thành bảng trung gian (PK, FK tổ hợp, 2 quan hệ 1:N) | PASS | 0 quan hệ M:N trực tiếp; 5 bảng trung gian đều có 2 dòng PK, FK và đúng 2 quan hệ đến |
| G2 | 0 giao cắt đường quan hệ, định tuyến trực giao | FAIL | giao cắt=2, chồng đoạn=0, đoạn đè hộp=0, đoạn chéo=0; đồ thị KHÔNG phẳng |
| G3 | 0 badge UK (drawio, svg, cột Keys của docx) | PASS | giá trị cột Keys trong docx: ['FK', 'None', 'PK', 'PK, FK'] |
| G4 | Gom 100% FK ngay dưới đường kẻ PK, trước mọi thuộc tính thường | PASS | bảng sai: [] |
| G5 | Template bảng 2 cột liền nét; cột tên thuộc tính KHÔNG chứa kiểu dữ liệu | PASS | lỗi template=0; chuỗi kiểu dữ liệu trong drawio=0, trong svg=0 |
| G6 | Nhãn quan hệ 13pt đậm, nền trắng viền đen; đường trực giao liền nét; 0 hình thoi | PASS | nhãn drawio sai=0; nhãn svg=36/36 |
| G7 | Đặt tên ISO/IEC 11179 (Is_/Has_ cho BIT, _At cho thời điểm, không từ khóa SQL, không tên hãng) | PASS | vi phạm: [] |
| G8 | Bộ ba .drawio/.svg/.docx đồng bộ tên cột, parse được, docx mở được | PASS | drawio==model: True; svg==model: True; docx==model: True (28 bảng 6 cột); kiểu/nullability/keys docx==model: True; viền 1.5/0.75pt + tblHeader + cantSplit + 0 emoji: True; font: ['Arial', 'Times New Roman'] |

### Đối chiếu Conceptual và kiểm tra bổ sung

| Kết quả | Kiểm tra | Chi tiết |
|---|---|---|
| PASS | Conceptual: bản chụp ENTITIES trong model_data == ENTITIES của tệp Conceptual thật | 23 thực thể |
| PASS | Conceptual: bản chụp EDGES == EDGES của tệp Conceptual thật | 31 quan hệ |
| PASS | Logical: 23 bảng thực thể trùng tên 100% với 23 thực thể Conceptual | 23 bảng thực thể |
| PASS | Logical: đúng 5 bảng trung gian = số quan hệ M:N của Conceptual | JobPosting_Skill, JobPosting_Major, CV_Skill, Interview_OrganizationMember, ChatMessage_KnowledgeDocument |
| PASS | Quan hệ Logical suy ra từ EDGES: 36 cạnh dẫn xuất, 0 cạnh bổ sung | 30 - 5 + 10 = 36 |
| PASS | FK: mọi khóa ngoại trỏ đúng PK của bảng cha, cùng kiểu dữ liệu |  |
| PASS | FK <-> quan hệ vẽ: mỗi quan hệ có FK ở bảng con và mỗi FK có quan hệ | thiếu FK: []; FK không có quan hệ: [] |
| PASS | Tham chiếu logic KHÔNG khai báo FK: 6 cột, đã liệt kê đủ (ngoại lệ có chủ đích) | Organization.Approved_By_Account_ID; ApplicationStatusHistory.Changed_By_Account_ID; AiAnalysis.Requested_By_Account_ID; KnowledgeDocument.Applicable_Term_Code; ChatSession.Context_Term_Code; Notification.Related_Entity_ID |
| PASS | Truy vết: 100% cột có mã nghiệp vụ/BR (hoặc AUD) | thiếu: [] |
| PASS | Truy vết: bao phủ 49 mã (SV, DN, AD, SYS, BR) bằng cột hoặc truy vấn dẫn xuất | chưa phủ: [] |
| PASS | 3NF: không có cột dẫn xuất (Remaining/Total/Average/Available) | [] |

### Điểm ngoại lệ (skill logical-data-modeling mục 4.5)

Đồ thị 28 bảng và 36 quan hệ **không phẳng** (kiểm tra bằng `networkx.check_planarity`). Đồ thị con Kuratowski (đồng phôi với K3,3) tìm được gồm các cạnh: Account–OrganizationMember, Account–StudentProfile, Application–AiAnalysis, Application–Interview, CV–AiAnalysis, Interview_OrganizationMember–Interview, JobPosting–AiAnalysis, JobPosting–Organization, OjtTerm–JobPosting, OrganizationMember–Interview_OrganizationMember, OrganizationMember–Organization, StudentProfile–CV, StudentProfile–TermEnrollment, TermEnrollment–Application, TermEnrollment–OjtTerm. Khi giữ đúng 22 thực thể và các quan hệ của Conceptual thì **0 giao cắt tuyệt đối là bất khả**. Đã áp dụng thứ tự ưu tiên của skill: (1) tái bố trí để tìm bố cục ít giao cắt nhất, (2) định tuyến hành lang/chu vi, (3) với giao cắt không tránh được dùng **cầu nhảy bán nguyệt** (`lineJumps=1`, `jumpStyle=arc`), không để dấu thập `+`. Số giao cắt còn lại trên sơ đồ: **2**.

## 10. Cách dựng lại

```bash
cd "plan/4. Data Modeling/2. Logical ERD"
pip3 install --user python-docx networkx   # nếu thiếu
python3 build_logical_erd.py         # .drawio + .svg (bố cục LAYOUT đã chốt)
python3 build_data_dictionary.py     # .docx 6 cột
python3 verify_logical.py            # 8 Quality Gates + đối chiếu Conceptual
python3 build_readme.py              # README này
```

Tìm lại bố cục: `python3 build_logical_erd.py --search <seed>` rồi `--refine <giây> <tệp bố cục...>` (dùng router thật để giảm giao cắt); dán kết quả vào `LAYOUT` và `ROUTE_SEED`.

| Tệp | Vai trò |
|---|---|
| `model_data.py` | Nguồn dữ liệu duy nhất: bảng, cột, kiểu, khóa, ràng buộc, truy vết, quan hệ |
| `layout_router.py` | Lưới bố cục và bộ định tuyến trực giao (Dijkstra, phạt góc cua) |
| `build_logical_erd.py` | Dựng `.drawio` + `.svg`, kiểm tra hình học, đặt nhãn |
| `build_data_dictionary.py` | Dựng `.docx` đặc tả 6 cột, 5 phần |
| `verify_logical.py` | Đối chiếu Conceptual + 8 Quality Gates đọc lại từ tệp đã sinh |
| `build_readme.py` | Sinh README này |
