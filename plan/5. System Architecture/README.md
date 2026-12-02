# System Architecture – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Nguồn:**
> - Ảnh mẫu kiến trúc **VeggieLife** do nhóm cung cấp (ưu tiên cao nhất về công nghệ và cách trình bày).
> - `2. Scope - Context Diagram/README.md`: 8 thực thể ngoài (Google OAuth, AI Service, Object Storage, FAP giả lập, Email/Push).
> - `4. Data Modeling/README.md`: Backend ASP.NET Core + SQL DB + Vector DB cho AI.
> - Sơ đồ: [`OJT_System_Architecture.drawio`](OJT_System_Architecture.drawio) (mở và sửa bằng draw.io) và [`OJT_System_Architecture.svg`](OJT_System_Architecture.svg). Cả hai sinh từ cùng một mô hình trong `website-present/src/arch_ojt.py` nên không lệch nhau. Chạy `cd website-present/src && python3 -I build.py template.html ../index.html ../diagrams ../site/index.html` để dựng lại trang web, `python3 -I arch_ojt.py "../../plan/5. System Architecture"` để dựng lại file `.drawio`.

![System Architecture SmartOJT](OJT_System_Architecture.svg)

---

## 1. Các layer

| # | Layer | Vai trò | Nối với |
|---|---|---|---|
| 1 | **User Layer** | Người dùng qua trình duyệt web: Sinh viên, Đơn vị tiếp nhận, P. QHDN (Admin) | Frontend qua **HTTPS** |
| 2 | **Frontend Layer** | Giao diện web (SPA) cho 3 vai trò | Backend qua **REST** và **SignalR** (thông báo tức thời) |
| 3 | **Backend Layer** | Web API 3 lớp: API, Business Logic, Data Access, cộng Background Jobs | Third-Party, Data Layer, AI-Service |
| 4 | **Third-Party Layer** | 5 dịch vụ ngoài | Backend (đường nét đứt tím); Gemini nối từ AI-Service |
| 5 | **AI-Service Layer** | Dịch vụ AI tách riêng (Python), Backend gọi bằng **HTTP + internal API key** | Data Layer (**Vector search**), Gemini |
| 6 | **Data Layer** | Lưu trữ quan hệ, cache và vector | Backend (EF Core · SQL), AI-Service |

## 2. Công nghệ theo layer

### 2.1 Frontend

| Công nghệ | Dùng để |
|---|---|
| React 18 | Thư viện giao diện |
| TypeScript | Kiểu dữ liệu tĩnh |
| Vite | Build tool, dev server |
| Tailwind CSS | Style |
| React Router | Điều hướng theo vai trò |
| TanStack Query | Gọi API, cache và đồng bộ dữ liệu server |

### 2.2 Backend

| Thành phần | Nội dung |
|---|---|
| **ASP.NET Core 8 Web API** (C#) | Kiến trúc 3 lớp |
| API | REST · JWT · SignalR hub · phân quyền theo vai trò |
| Business Logic | Máy trạng thái đơn / lịch / offer, BR-01…10, kiểm tra hợp lệ |
| Data Access | EF Core 8, repository, client gọi API ngoài |
| Background Jobs | Tự đóng tin hết hạn, thu hồi offer quá hạn và hoàn chỉ tiêu, nhắc lịch 24h / 1h |

### 2.3 AI-Service

| Công nghệ / module | Dùng để |
|---|---|
| FastAPI · Python · Pydantic | Khung dịch vụ, ngôn ngữ, kiểm tra dữ liệu vào ra |
| CV Coach, Evidence Matching, NL Reschedule | Tính năng AI Must (CV Coach, chấm điểm khớp CV–JD, đổi lịch bằng ngôn ngữ tự nhiên) |
| RAG Chat, Knowledge Base | Chatbot tư vấn quy trình (Should) |
| Interview Assistant | Bộ câu hỏi, rubric, email phản hồi (Should) |
| PII Masking · Embedding | Che thông tin cá nhân trong CV trước khi gửi LLM (BR-08, ràng buộc phạm vi), tạo vector |
| LLM client (Gemini SDK) | Gọi Gemini 3.8 Flash |

### 2.4 Data Layer

| Công nghệ | Lưu gì |
|---|---|
| **SQL Server** | Dữ liệu quan hệ (tài khoản, tin, đơn, lịch, offer, lịch sử trạng thái) |
| **Redis** | Cache kết quả AI, OTP, hàng đợi |
| **Qdrant** | Vector database: tri thức RAG và embedding CV / JD |

### 2.5 Third-Party (5 dịch vụ)

| Dịch vụ | Dùng để | Hướng |
|---|---|---|
| Google OAuth | Đăng nhập, xác thực ID token | Browser direct, Backend xác minh token |
| Cloudinary | Lưu CV PDF, phát file riêng tư qua signed URL | Browser direct, Backend ký URL |
| Gmail SMTP | Email lịch phỏng vấn, offer, nhắc hạn | Backend → dịch vụ |
| FAP (giả lập, nét đứt) | Nhập danh sách SV đủ điều kiện, xuất file kết quả (Excel) | Backend ↔ dịch vụ |
| Gemini 3.8 Flash | LLM và embedding | AI-Service → dịch vụ |

---

## 3. Giữ, đổi, bỏ so với ảnh mẫu VeggieLife

| | Nội dung | Lý do |
|---|---|---|
| **Giữ nguyên** | React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query; ASP.NET Core 8 (3 lớp, JWT, SignalR); FastAPI, Python, Pydantic; Redis, SQL Server, Qdrant; Google OAuth, Gmail SMTP, Cloudinary, Gemini 3.8 Flash; bố cục 6 layer, đường nét đứt tím, nhãn "Browser direct", "HTTP + internal API key", "Vector search" | Ảnh mẫu là ưu tiên, và `4. Data Modeling` đã chọn ASP.NET Core + SQL + Vector DB |
| **Đổi nghiệp vụ** | Backend Jobs (VIP expiry, payment expiry, STT queue) → đóng tin, thu hồi offer, nhắc lịch. Module AI (Meal Planner, Moderation…) → CV Coach, Evidence Matching, NL Reschedule, RAG Chat, Interview Assistant. Cloudinary lưu CV PDF thay vì ảnh. Đường "Vertex AI" → "Gemini API" | Khớp phạm vi SmartOJT |
| **Bỏ** | Goong Maps, payOS (và luồng webhook), OpenFoodFacts; Fridge Vision, Barcode Check, Speech-to-Text (Whisper, FFmpeg) | Ngoài phạm vi OJT |
| **Thêm** | FAP (giả lập, nét đứt) | Có trong context diagram |

## 4. Lưu ý

- **Mọi icon đều lấy từ Iconify** (không tự vẽ): logo công nghệ từ `@iconify-json/logos` và `devicon:microsoftsqlserver` (SQL Server); icon chung từ `mdi` (người dùng, database, shield, file Excel). Iconify không có logo FPT của trường (chỉ có FPT Play, FPT Camera… là sản phẩm khác), nên thẻ FAP dùng logo FPT cắt từ file có sẵn của nhóm `website-present/assets/logo-fpt.png`. SignalR không có logo trên Iconify nên chỉ ghi chữ trên đường nối.
- Gói logo mới thêm vào `website-present/src/logos.json`: .NET, Vite, React Router, TanStack Query, FastAPI, Python, Pydantic, Qdrant, Cloudinary, Gmail (nguồn `@iconify-json/logos`, CC0).
- **Cần nhóm xác nhận:** (a) Cloudinary hay object storage khác cho CV (context diagram chỉ ghi "Object Storage"); (b) có làm thông báo đẩy FCM không (ảnh mẫu không có, đang bỏ); (c) Gemini gọi qua Gemini API hay Vertex AI (ảnh mẫu dùng Vertex AI).
- Hạ tầng triển khai (hosting, CI/CD) không có trong ảnh mẫu nên không vẽ.
