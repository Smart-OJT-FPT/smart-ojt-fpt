# SmartOJT — Hệ thống Quản lý Ứng tuyển & Xác nhận Vị trí OJT tích hợp AI

**SmartOJT** là nền tảng tập trung giúp **Sinh viên**, **Doanh nghiệp tiếp nhận (Recruiter)** và **Phòng Quan hệ Doanh nghiệp (Admin / QHDN)** tại ĐH FPT thực hiện toàn bộ quy trình thực tập OJT trên một hệ thống thống nhất: đăng & duyệt tin tuyển dụng, nộp hồ sơ, sàng lọc & huấn luyện CV bằng AI, xếp lịch phỏng vấn chống trùng hai phía, luyện phỏng vấn AI bằng giọng nói, quản lý Offer có thời hạn và chốt duy nhất một vị trí OJT mỗi kỳ.

---

## Nhóm thực hiện — Nhóm 2 · VETERAN

Dự án thuộc môn học **AI Modern — Fall 2026** (Đại học FPT TP.HCM).

| Thành viên | Vai trò chính |
|---|---|
| **Nguyễn Văn Minh Tâm** | Leader · Frontend · AI Service |
| **Nguyễn Lê Kỳ Thư** | Backend (.NET API & Database) |
| **Nguyễn Ngọc Anh** | Frontend · AI Service |
| **Quách Thế Dương** | Frontend |

---

## Bối cảnh & Phạm vi hệ thống (Context Diagram)

![SmartOJT Context Diagram](docs/assets/context-diagram.png)

Ở mức ngữ cảnh (Level-0 DFD), **SmartOJT System** đóng vai trò trung tâm kết nối 3 nhóm người dùng chính cùng 5 hệ thống/dịch vụ bên ngoài:

- **Student (Sinh viên OJT):** Đăng nhập, hoàn thiện hồ sơ & tải CV (PDF), tra cứu vị trí, ứng tuyển, xác nhận lịch phỏng vấn và phản hồi Offer.
- **Recruiter (Doanh nghiệp tiếp nhận):** Đăng tin tuyển dụng theo hạn nộp & chỉ tiêu, xem ứng viên kèm điểm AI, đề xuất khung giờ phỏng vấn, ghi nhận kết quả và gửi Offer.
- **OJT Office (Phòng QHDN · Admin):** Duyệt doanh nghiệp & tin tuyển dụng, duyệt đề xuất doanh nghiệp ngoài danh sách, nạp danh sách sinh viên đủ điều kiện và theo dõi thống kê / xuất báo cáo.
- **Google OAuth 2.0:** Xác thực danh tính qua tài khoản Google Workspace và cấp ID token.
- **AI Service (Gemini LLM + Embedding / Qdrant):** Xử lý CV & JD đã che thông tin cá nhân (PII-masked) để chấm điểm khớp CV–JD, gợi ý cải thiện, trả lời RAG Chatbot và gợi ý khung giờ rảnh.
- **Cloudinary / Local Storage:** Lưu trữ tệp CV (PDF) và phát hành URL ký tạm thời có thời hạn.
- **Gmail SMTP:** Gửi thông báo và nhắc lịch phỏng vấn, hạn phản hồi Offer tự động.
- **FAP (Hệ thống đào tạo — mô phỏng):** Đồng bộ danh sách sinh viên đủ điều kiện đầu kỳ và xuất tệp kết quả OJT cuối kỳ.

---

## Các chức năng chính của dự án

![Phòng Phỏng vấn AI SmartOJT](docs/assets/ai-mock-interview.jpg)

### 1. Sinh viên (Student)
- **Hồ sơ, CV & Tài liệu OJT:** Đăng nhập Google/FEID, quản lý nhiều phiên bản CV (PDF), tra cứu bộ tài liệu/quy chế OJT chính thức.
- **Tìm kiếm & Pre-Apply CV Coach:** Lọc vị trí theo chuyên ngành/kỹ năng/chỉ tiêu còn lại; kiểm tra mức độ phù hợp CV–JD và nhận gợi ý chỉnh sửa trước khi nộp đơn.
- **Phỏng vấn & Luyện phỏng vấn AI (Voice Mock Interview):** Theo dõi lịch phỏng vấn, gửi yêu cầu đổi ca bằng ngôn ngữ tự nhiên, và luyện phỏng vấn bằng giọng nói 5 chặng (*Chào hỏi → Hỏi CV → Chuyên môn JD → Tình huống STAR → Tổng kết*) kèm báo cáo đánh giá & lộ trình cải thiện.
- **RAG Chatbot & Hỏi đáp P. QHDN:** Tra cứu quy chế OJT có trích dẫn tài liệu nguồn hoặc chuyển câu hỏi trực tiếp tới Phòng QHDN.
- **Đề xuất Doanh nghiệp OJT ngoài danh sách & Offer:** Nộp phiếu đề xuất kèm minh chứng/MOU (theo SLA 7 ngày làm việc) và theo dõi đếm ngược hạn phản hồi Offer để chốt **duy nhất 1 vị trí** mỗi kỳ.

### 2. Doanh nghiệp tiếp nhận (Recruiter)
- **Quản lý tin tuyển dụng & AI JD Review:** Tạo bản nháp JD, nhờ AI đánh giá độ rõ ràng & kỹ năng khan hiếm trước khi gửi P. QHDN duyệt.
- **Sàng lọc ứng viên với AI Evidence Matching:** Xem điểm khớp kèm trích dẫn dẫn chứng trực tiếp từ CV và kỹ năng còn thiếu.
- **Lên lịch phỏng vấn chống trùng hai phía:** Hệ thống kiểm tra trùng lịch giữa ứng viên, đại diện doanh nghiệp và lịch học FAP; hỗ trợ sinh câu hỏi phỏng vấn xoáy điểm mờ CV và soạn email/rubric đánh giá.
- **Quản lý Offer:** Gửi Offer có thời hạn phản hồi (TTL) cho ứng viên đạt phỏng vấn và tự động giải phóng chỉ tiêu khi hết hạn hoặc bị từ chối.

### 3. Phòng QHDN (Admin)
- **Vận hành kỳ OJT & Danh mục:** Cấu hình kỳ OJT, hạn nộp, quy tắc hệ thống, danh mục chuyên ngành/kỹ năng và import/export dữ liệu FAP.
- **Thẩm định & Sàng lọc AI:** Duyệt doanh nghiệp, tin tuyển dụng, thẩm định hồ sơ đề xuất doanh nghiệp ngoài (kèm phân tích AI về mức độ phù hợp ngành) và hỗ trợ phân bổ fallback 3 nguyện vọng.
- **Quản trị tri thức & Phân tích:** Quản lý kho tài liệu RAG Chatbot, trả lời câu hỏi leo thang từ sinh viên và xem báo cáo Skill-Gap toàn kỳ.

---

## Cấu trúc thư mục & Chạy nhanh

| Thư mục | Vai trò |
|---|---|
| `frontend/` | React 18 + TypeScript + Vite + Tailwind CSS SPA (3 vai trò) |
| `backend/` | ASP.NET Core 8 Web API (3 lớp + SignalR + Background Jobs) |
| `ai-service/` | FastAPI + Gemini + Groq + Qdrant (CV Coach, Matching, RAG, Mock Interview) |
| `database/` | SQL Server Database-First (`schema/`, `seed/`, `setup.ps1` / `setup.sh`) |
| `docs/` | Bộ tài liệu đặc tả SRS, Use Case, Business Rules, API & OpenAPI |
| `plan/` & `present/` | Tài liệu phân tích, sơ đồ kiến trúc/ERD và slide trình bày |

```bash
# 1. Khởi chạy hạ tầng (SQL Server, Redis, Qdrant)
cp .env.example .env && docker compose up -d

# 2. Dựng database & dữ liệu mẫu
./database/setup.sh   # hoặc .\database\setup.ps1 trên Windows
```
