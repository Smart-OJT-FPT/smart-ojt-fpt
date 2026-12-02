# Use Case Diagram – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Nguồn (xây mới từ các tài liệu trong `plan/`):**
> - `1. Bussiness Requirement/README.md`: 3 Actor, nghiệp vụ SV-xx / DN-xx / AD-xx / SYS-xx, Business Rules BR-01–BR-10, thứ tự ưu tiên Must / Should / Could.
> - `2. Scope - Context Diagram/README.md`: phạm vi và các hệ thống ngoài (Google OAuth 2.0, AI Service, Gmail SMTP, FAP giả lập, Cloudinary).
> - `3. Mainflows - Swimplane/README.md`: 4 main flow, dùng để đối chiếu use case có nằm trong luồng nghiệp vụ.
>
> **File sơ đồ:** [OJT_Use_Case_Diagram.drawio](OJT_Use_Case_Diagram.drawio) (mở và sửa bằng draw.io, đường nối đã gắn vào hình nên kéo hình thì đường đi theo) và [OJT_Use_Case_Diagram.svg](OJT_Use_Case_Diagram.svg) (ảnh để chèn báo cáo, slide).
>
> **Chuẩn vẽ:** UML 2.5, đen trắng, nét mảnh, theo mẫu `UseCase_Diagram.drawio` của môn (hình elip trắng, khung System dạng swimlane, nhãn `<<include>>` / `<<extend>>`). Sơ đồ không ghi mã UC, mã chỉ dùng trong các bảng dưới đây để truy vết. Nhãn trong sơ đồ dùng tiếng Anh, thống nhất với Context Diagram và Swimlane.

---

## 1. Sơ đồ

![Use Case Diagram SmartOJT](OJT_Use_Case_Diagram.svg)

**Cách đọc**

| Ký hiệu | Ý nghĩa |
|---|---|
| Actor bên **trái** | Actor chính (Primary), người thao tác và khởi tạo use case: Student, Recruiter, Admin |
| Actor bên **phải** | Actor phụ (Secondary), hệ thống ngoài hỗ trợ use case: Google OAuth 2.0, AI Service, Scheduler, Gmail SMTP |
| Hình elip | Use case. Tên có hậu tố `with AI` là tính năng AI hỗ trợ, chỉ gợi ý, quyết định cuối thuộc con người (BR-08) |
| Nét đứt `<<include>>` | Use case gốc **bắt buộc** gọi use case được bao gồm (mũi tên: gốc → được bao gồm) |
| Nét đứt `<<extend>>` | Use case mở rộng **tùy chọn** thêm vào use case gốc (mũi tên: mở rộng → gốc) |
| Tam giác rỗng | Generalization: Student, Recruiter, Admin đều là một `User`; `Log in with Google` và `Log in with FEID` (tài khoản nội bộ, không có actor ngoài) là hai dạng của `Log in` |

---

## 2. Actor

| Actor | Loại | Đại diện ngoài đời | Vai trò trong hệ thống |
|---|---|---|---|
| **User** (trừu tượng) | Primary | Mọi người dùng đã có tài khoản | Cha của 3 actor dưới, giữ use case dùng chung (đăng nhập) |
| **Student** | Primary | Sinh viên FPTU học kỳ OJT | Tìm vị trí, nộp đơn, phỏng vấn, chốt đúng một vị trí OJT |
| **Recruiter** | Primary | Đơn vị tiếp nhận, người làm tuyển dụng | Đăng tin, sàng lọc, phỏng vấn, gửi Offer |
| **Admin** | Primary (phụ) | P. Quan hệ doanh nghiệp (QHDN) | Duyệt tài khoản, nhập danh sách SV và cấp tài khoản FEID, quản lý danh mục, xem thống kê, xuất kết quả OJT sang FAP, trả lời câu hỏi chatbot chuyển lên |
| **Google OAuth 2.0** | Secondary | Identity Provider | Xác thực đăng nhập bằng Google |
| **AI Service** | Secondary | Gemini LLM và Embedding | Chấm điểm khớp CV–JD, gợi ý ca thay thế, sinh câu hỏi |
| **Scheduler** | Secondary | Đồng hồ hệ thống | Kích hoạt tác vụ theo thời gian (đóng tin, thu hồi Offer, nhắc lịch) |
| **Gmail SMTP** | Secondary | Dịch vụ email | Gửi email nhắc lịch phỏng vấn và hạn Offer (chỉ kênh email) |

**Không vẽ thành actor:** Cloudinary (lưu CV, là hạ tầng nằm trong use case Manage CV), FAP (chỉ giả lập, đầu vào/ra của UC40 và UC43, nằm ở ranh giới hệ thống nên giữ trong Context Diagram), FEID (tài khoản nội bộ do Admin cấp, không phải hệ thống ngoài) và SignalR (thông báo trong ứng dụng, thuộc hệ thống).

---

## 3. Danh sách use case

Cột **Mã nghiệp vụ** truy vết về `1. Bussiness Requirement`.

### 3.1 Common

| ID | Use case | Actor | Mã nghiệp vụ | Ưu tiên |
|---|---|---|---|---|
| UC01 | Log in (use case cha) | User | Nền tảng (FLOW-01) | Must |
| UC38 | Log in with Google | User, Google OAuth 2.0 | Nền tảng | Must |
| UC39 | Log in with FEID (username = MSSV, mật khẩu BCrypt; tài khoản nội bộ do Admin cấp) | User | Nền tảng | Must |
| UC41 | Change password (bắt buộc ở lần đăng nhập FEID đầu tiên) | User | Nền tảng | Must |

Hệ thống **không có chức năng tự đăng ký tài khoản**. Đăng nhập = Google OAuth **và** FEID. FEID là tài khoản username/mật khẩu nội bộ, Admin cấp ở UC40 sau khi nhập danh sách SV đủ điều kiện từ FAP giả lập; lần đăng nhập đầu phải đổi mật khẩu (UC41). UC38 và UC39 là hai dạng cụ thể của UC01 (generalization). Tài khoản doanh nghiệp đăng nhập bằng Google và được Admin duyệt ở UC30 mới được đăng tin.

### 3.2 Student

| ID | Use case | Mã nghiệp vụ | Ưu tiên | Quan hệ |
|---|---|---|---|---|
| UC02 | Manage CV (PDF ≤ 10MB, tên `MSSV_HỌ TÊN`) | SV-01 | Must | |
| UC03 | Manage profile | SV-02 | Should | |
| UC04 | Search & filter positions | SV-03 | Must | |
| UC05 | View position details (chỉ tiêu còn lại, đếm ngược hạn) | SV-04 | Must | |
| UC06 | Apply to position | SV-05 | Must | `<<include>>` UC12 |
| UC07 | Track application status | SV-06 | Must | |
| UC08 | Confirm or reschedule interview | SV-07, SV-08 | Must | |
| UC09 | Respond to offer (Accept / Decline) | SV-09, SV-10 | Must | `<<include>>` UC15 |
| UC10 | View notifications | SV-11 | Should | |
| UC11 | Ask OJT chatbot (RAG) | SV-AI3 | Should | |
| UC12 | Validate deadline & quota | SV-05, BR-03 | Must | được UC06 include |
| UC13 | Pre-Apply CV Coach with AI | SV-AI1 | Must (nhóm chọn) | `<<extend>>` UC06 |
| UC14 | Reschedule by natural language with AI | SV-AI2 | Must (nhóm chọn) | `<<extend>>` UC08 |
| UC15 | Lock single placement (vô hiệu các đơn/Offer còn lại) | BR-01 | Must | được UC09 include |

### 3.3 Recruiter

| ID | Use case | Mã nghiệp vụ | Ưu tiên | Quan hệ |
|---|---|---|---|---|
| UC17 | Manage job postings (tạo nháp, công bố, sửa, đóng; quota, hạn nộp) | DN-02 | Must | |
| UC18 | View applicants (chỉ thấy ứng viên thuộc tin của mình) | DN-04, BR-06 | Must | |
| UC19 | Review application (Shortlisted / Rejected) | DN-05 | Must | |
| UC20 | Schedule interview | DN-06 | Must | `<<include>>` UC27 |
| UC21 | Record interview result (PASSED / FAILED) | DN-07 | Must | |
| UC22 | Send offer (kèm hạn phản hồi) | DN-08 | Must | |
| UC23 | Track confirmed students | DN-09 | Must | |
| UC24 | Review JD vs student pool with AI | DN-AI2 | Should | `<<extend>>` UC17 |
| UC25 | Evidence-grounded matching with AI | DN-AI1 | Must (nhóm chọn) | `<<extend>>` UC18 |
| UC26 | Verify GitHub evidence with AI | DN-AI3 | Could | `<<extend>>` UC19 |
| UC27 | Check interview conflicts (hai chiều) | DN-06, BR-05 | Must | được UC20 include |
| UC28 | Generate interview questions with AI | DN-AI4 | Should | `<<extend>>` UC20 |
| UC29 | Draft rubric & reply email with AI | DN-AI5 | Should | `<<extend>>` UC21 |

### 3.4 Admin

| ID | Use case | Mã nghiệp vụ | Ưu tiên | Quan hệ |
|---|---|---|---|---|
| UC30 | Approve organization accounts | AD-01, BR-07 | Must | |
| UC31 | Manage users (xem, khóa, mở khóa, phân quyền) | AD-02 | Must | |
| UC32 | Manage catalog & OJT terms | AD-03 | Must | |
| UC33 | View statistics | AD-04 | Must | |
| UC34 | Skill-gap analytics | AD-05 | Should | `<<extend>>` UC33 |
| UC40 | Import eligible students & issue FEID accounts (nhập danh sách từ FAP giả lập, cấp username = MSSV) | Quyết định 02/12/2026 | Must | |
| UC42 | Answer escalated chatbot questions & manage knowledge base | Quyết định 02/12/2026 (liên quan UC11) | Should | |
| UC43 | Export OJT results to FAP (file kết quả) | Quyết định 02/12/2026 | Must | |

### 3.5 System automation (Scheduler)

| ID | Use case | Actor phụ | Mã nghiệp vụ | Ưu tiên |
|---|---|---|---|---|
| UC35 | Auto-close expired postings | Scheduler | DN-03, SYS-04, BR-03 | Must |
| UC36 | Revoke expired offers & restore quota | Scheduler | DN-10, SYS-05, BR-04 | Must |
| UC37 | Send interview & offer reminders (trước 24h và 1h, chống gửi trùng) | Scheduler, Gmail SMTP | SYS-01, SYS-02, SYS-03 | Should |

**Tổng:** 42 use case (UC16 đã bỏ vì không có đăng ký tài khoản) = 32 Must, 9 Should, 1 Could. UC40 đến UC43 thêm theo quyết định ngày 02/12/2026.

---

## 4. Vì sao include / extend như vậy

| Quan hệ | Lý do |
|---|---|
| UC06 `<<include>>` UC12 | Mọi lần nộp đơn đều phải kiểm tra hạn nộp và chỉ tiêu (BR-03), không thể bỏ qua |
| UC09 `<<include>>` UC15 | Accept Offer luôn dẫn đến chốt một vị trí và vô hiệu phần còn lại (BR-01) |
| UC20 `<<include>>` UC27 | Đặt lịch luôn phải kiểm tra trùng lịch hai chiều (BR-05) |
| UC13, UC14, UC24–UC26, UC28, UC29 `<<extend>>` | Tính năng AI chỉ là phần thêm tùy chọn, người dùng vẫn làm được nghiệp vụ gốc khi không dùng AI hoặc AI lỗi (BR-08) |
| UC34 `<<extend>>` UC33 | Phân tích thiếu hụt kỹ năng là mở rộng của thống kê tổng quan |

---

## 5. Giả định và điểm cần xác nhận

1. **Scheduler là Actor phụ.** Mục 7 của `1. Bussiness Requirement` hỏi có thêm Actor "Time/System" hay không. Sơ đồ đang **có vẽ** vì SYS-04, SYS-05 thuộc Must. Nếu giảng viên yêu cầu chỉ 3 actor, bỏ gói *System automation* và chuyển UC35–UC37 sang ghi chú nghiệp vụ nền.
2. **Chatbot RAG (UC11)** dùng AI Service bên trong nhưng không nối đường tới AI Service để tránh đường cắt ngang sơ đồ. Quan hệ này được mô tả ở Context Diagram.
3. **Admin đang vẽ đầy đủ** AD-01 đến AD-05. Nếu chỉ làm mức tối thiểu, giữ UC30, UC31, UC33 và bỏ UC32, UC34.
4. **Chọn 2–3 AI làm điểm nhấn:** đang đánh dấu Must cho UC13, UC14, UC25. Các use case AI còn lại (cam) có thể chuyển sang mở rộng nếu thiếu thời gian.
5. **BR-02** (số đơn nộp đồng thời) chưa chốt nên UC06 chưa thể hiện giới hạn này.

**Đã chốt ngày 02/12/2026:** FEID là tài khoản nội bộ (không phải hệ thống ngoài, không có trong Context Diagram); nhập danh sách SV đủ điều kiện từ FAP giả lập và xuất kết quả OJT đã thành UC40 và UC43; hạ tầng ngoài theo `5. System Architecture` (Google OAuth, Cloudinary, Gmail SMTP, FAP giả lập, Gemini qua AI Service); thông báo tức thời là SignalR nội bộ.
