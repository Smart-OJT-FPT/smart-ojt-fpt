# Source Code Structure – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Trạng thái:** ĐỀ XUẤT để trình bày và chốt với nhóm (chưa dựng code).
>
> **Nguồn:**
> - `5. System Architecture/README.md`: 6 layer, công nghệ từng layer (React 18 + Vite, ASP.NET Core 8 3 layer, FastAPI, SQL Server, Redis, Qdrant).
> - `4. Data Modeling/README.md`: 23 thực thể Conceptual, 28 bảng Logical, quy ước đặt tên ISO/IEC 11179.
> - `1. Bussiness Requirement/README.md`: 3 Actor, nghiệp vụ SV-xx / DN-xx / AD-xx / SYS-xx, SV-AI / DN-AI, BR-01…10.
> - `3. Mainflows - Swimplane/README.md`: 4 flow chính.

---

## 1. Nguyên tắc chia

| # | Nguyên tắc | Hệ quả |
|---|---|---|
| 1 | **Mỗi layer kiến trúc = một thư mục gốc** | 3 thư mục: `frontend/`, `backend/`, `ai-service/` (đúng sơ đồ System Architecture) |
| 2 | **Tổ chức theo nghiệp vụ (feature), không theo loại file** | Sửa một tính năng chỉ đụng một thư mục. Tên feature trùng tên module nghiệp vụ (Application, Interview, Offer…) |
| 3 | **Backend là nơi duy nhất ghi SQL Server** | AI-Service không đụng SQL, chỉ đọc/ghi Qdrant và gọi Gemini. Backend gọi AI-Service qua HTTP + internal API key |
| 4 | **Luật nghiệp vụ nằm ở Backend (BLL)** | BR-01…10, máy trạng thái đơn/lịch/offer không viết lại ở Frontend hay AI-Service |
| 5 | **Mỗi thư mục có thể chạy, test và deploy độc lập** | Có `Dockerfile`, `.env.example`, `README.md` riêng |
| 6 | **Giữ gọn cho nhóm sinh viên** | Chỉ 1 solution .NET, 1 app React, 1 service Python. Không tách microservice thêm |

## 2. Cây thư mục tổng

```
smart-ojt/
├── frontend/              # React 18 · TypeScript · Vite · Tailwind  (Layer 2)
├── backend/               # ASP.NET Core 8 Web API, 3 lớp             (Layer 3)
├── ai-service/            # FastAPI · Python · Pydantic               (Layer 5)
├── docs/                  # Tài liệu (trỏ về plan/): ERD, API spec, diagram
├── docker-compose.yml     # SQL Server + Redis + Qdrant + 3 service chạy local
├── .env.example           # Biến môi trường dùng chung
├── .gitignore
└── README.md              # Cách chạy toàn hệ thống
```

```
 Browser ──HTTPS──▶ frontend ──REST / SignalR──▶ backend ──HTTP + API key──▶ ai-service
                                                   │  │                          │  │
                                                   │  └─ Gmail · Cloudinary      │  └─ Gemini
                                                   │     Google OAuth · FAP      │
                                           SQL Server · Redis                  Qdrant
```

---

## 3. `frontend/` – React SPA cho 3 vai trò

Công nghệ: React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query.

```
frontend/
├── public/
├── src/
│   ├── app/                       # Khởi tạo ứng dụng
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── router.tsx             # Route theo vai trò (Student / Recruiter / Admin)
│   │   ├── providers.tsx          # QueryClient, Auth, SignalR
│   │   └── guards/                # RequireAuth, RequireRole
│   │
│   ├── features/                  # MỖI NGHIỆP VỤ MỘT THƯ MỤC
│   │   ├── auth/                  # Đăng nhập Google, đăng ký đơn vị (DN-01)
│   │   ├── student/
│   │   │   ├── profile/           # SV-01, SV-02: hồ sơ, CV
│   │   │   ├── job-search/        # SV-03, SV-04: tìm, lọc, chi tiết vị trí
│   │   │   ├── applications/      # SV-05, SV-06: nộp đơn, dòng thời gian trạng thái
│   │   │   ├── interviews/        # SV-07, SV-08: xem, xác nhận, đổi ca
│   │   │   ├── offers/            # SV-09, SV-10: Offer + đếm ngược TTL
│   │   │   ├── cv-coach/          # SV-AI1
│   │   │   ├── reschedule-ai/     # SV-AI2: đổi lịch bằng ngôn ngữ tự nhiên
│   │   │   └── chatbot/           # SV-AI3: chat RAG, hiển thị nguồn trích dẫn
│   │   ├── recruiter/
│   │   │   ├── postings/          # DN-02, DN-03: tin tuyển dụng, chỉ tiêu, hạn
│   │   │   ├── candidates/        # DN-04, DN-05: danh sách, shortlist
│   │   │   ├── interviews/        # DN-06, DN-07: đề xuất ca, kết quả
│   │   │   ├── offers/            # DN-08…10: gửi, theo dõi, thu hồi
│   │   │   └── ai-assistant/      # DN-AI1…5: matching, câu hỏi, rubric, email
│   │   ├── admin/
│   │   │   ├── organizations/     # AD-01: duyệt đơn vị
│   │   │   ├── users/             # AD-02: khóa, mở khóa, phân quyền
│   │   │   ├── catalogs/          # AD-03: ngành, kỳ OJT, mốc, tham số
│   │   │   ├── dashboard/         # AD-04: thống kê tổng quan
│   │   │   └── skill-gap/         # AD-05: thiếu hụt kỹ năng
│   │   └── notifications/         # SV-11: chuông thông báo, SignalR
│   │
│   │   # Mỗi feature có cùng khuôn:
│   │   #   components/  hooks/  api.ts  types.ts  pages/
│   │
│   ├── components/                # UI dùng chung: Button, Table, Modal, StatusBadge,
│   │   └── layout/                #   CountdownTimer, PdfViewer (highlight); layout 3 vai trò
│   ├── lib/                       # Axios client, interceptor JWT, SignalR client, format
│   ├── hooks/                     # Hook dùng chung
│   ├── types/                     # Kiểu sinh từ OpenAPI của backend
│   └── styles/                    # Tailwind, token màu
│
├── index.html
├── vite.config.ts
├── tailwind.config.ts
├── tsconfig.json
├── package.json
├── Dockerfile
└── .env.example                   # VITE_API_URL, VITE_GOOGLE_CLIENT_ID
```

**Điểm chính:** feature chia theo vai trò (`student/`, `recruiter/`, `admin/`) vì 3 vai trò có màn hình khác hẳn nhau. Kiểu TypeScript sinh từ OpenAPI để khỏi lệch với backend.

---

## 4. `backend/` – ASP.NET Core 8 Web API (3 layer + Entity Framework Core)

Công nghệ: C# / .NET 8, **EF Core 8 (Code First)**, SQL Server, Redis, JWT, SignalR. Đúng 3 layer như sơ đồ System Architecture: **API → Business Logic → Data Access**, mỗi layer một project.

```
backend/
├── src/
│   ├── SmartOjt.API/                  # LỚP 1 · API (Presentation)
│   │   ├── Controllers/               # Auth, Students, Postings, Applications, Interviews,
│   │   │                              #   Offers, Organizations, Admin, Ai, Notifications
│   │   ├── Hubs/                      # SignalR NotificationHub
│   │   ├── Auth/                      # JWT, policy theo vai trò
│   │   ├── Middlewares/               # Xử lý lỗi, logging
│   │   ├── Contracts/                 # Request / Response DTO
│   │   ├── BackgroundJobs/            # HostedService: đóng tin, thu hồi offer, nhắc 24h/1h
│   │   ├── Program.cs
│   │   └── appsettings.json
│   │
│   ├── SmartOjt.BLL/                  # LỚP 2 · Business Logic
│   │   ├── Services/                  # Mỗi nghiệp vụ một service (Posting, Application,
│   │   │                              #   Interview, Offer, Organization, Term, Report, Notification...)
│   │   ├── Rules/                     # BR-01…BR-10, mỗi rule một class, có test
│   │   ├── StateMachines/             # Trạng thái đơn, lịch, offer
│   │   ├── Interfaces/                # IXxxService, IAiClient, IEmailSender, IFileStorage, IFapGateway
│   │   ├── Integrations/              # Cài đặt dịch vụ ngoài: AiServiceClient, GoogleAuthVerifier,
│   │   │                              #   CloudinaryStorage, GmailSmtpSender, FapGateway
│   │   └── Common/                    # Result, exception nghiệp vụ, paging
│   │
│   └── SmartOjt.DAL/                  # LỚP 3 · Data Access (Entity Framework Core)
│       ├── Entities/                  # 23 thực thể (Account, StudentProfile, Organization,
│       │                              #   JobPosting, Application, Interview, Offer, ...)
│       ├── Enums/                     # ApplicationStatus, InterviewStatus, OfferStatus, Role
│       ├── Data/
│       │   ├── AppDbContext.cs
│       │   ├── Configurations/        # EF Fluent API, tên cột theo ISO/IEC 11179
│       │   ├── Migrations/
│       │   └── Seed/                  # Ngành, kỳ, tham số, 50 đơn vị mẫu
│       ├── Repositories/              # Repository + Unit of Work
│       └── Caching/                   # Redis: kết quả AI, OTP
│
├── tests/
│   ├── SmartOjt.UnitTests/            # Rules BR-01…10, state machine
│   └── SmartOjt.IntegrationTests/
├── SmartOjt.sln
├── Dockerfile
└── .env.example
```

**Quy tắc phụ thuộc:** `API → BLL → DAL`, không đi ngược. API không dùng `DbContext` trực tiếp; BLL gọi DAL qua Repository. Entity nằm ở DAL, API trả DTO chứ không trả Entity.

**Điểm chính:**
- EF Core Code First: sửa Entity/Configuration rồi `dotnet ef migrations add` (chạy với `--project SmartOjt.DAL --startup-project SmartOjt.API`).
- Dịch vụ ngoài đi qua interface trong `BLL/Interfaces`, đổi nhà cung cấp chỉ sửa `BLL/Integrations`.
- `Rules/` tách riêng để mỗi Business Rule có test.
- Background Jobs chạy cùng process API bằng `HostedService`, không thêm project.

---

## 5. `ai-service/` – FastAPI (Python)

Công nghệ: FastAPI, Python 3.11, Pydantic, Gemini SDK, Qdrant client.
Backend gọi sang bằng HTTP + internal API key. Service này **không ghi SQL Server**.

```
ai-service/
├── app/
│   ├── main.py                        # Khởi tạo FastAPI, đăng ký router
│   ├── core/
│   │   ├── config.py                  # Đọc env (pydantic-settings)
│   │   ├── security.py                # Kiểm tra internal API key
│   │   └── logging.py
│   │
│   ├── api/                           # Endpoint, mỗi tính năng AI một file
│   │   ├── deps.py
│   │   ├── cv_coach.py                # SV-AI1       (Must)
│   │   ├── matching.py                # DN-AI1       (Must)
│   │   ├── reschedule.py              # SV-AI2       (Must)
│   │   ├── chat.py                    # SV-AI3       (Should)
│   │   ├── interview.py               # DN-AI4, DN-AI5 (Should)
│   │   ├── jd_review.py               # DN-AI2       (Should)
│   │   ├── skill_gap.py               # AD-05        (Should)
│   │   └── github_verify.py           # DN-AI3       (Could)
│   │
│   ├── modules/                       # Logic từng tính năng (tách khỏi endpoint để test)
│   │   ├── cv_coach/                  # prompt, chấm điểm, gợi ý STAR
│   │   ├── evidence_matching/         # chấm điểm CV–JD, trích dẫn vị trí trên PDF
│   │   ├── nl_reschedule/             # hiểu khung giờ bận/rảnh, gợi ý ca
│   │   ├── rag_chat/                  # truy xuất, trả lời, bắt buộc trích nguồn
│   │   ├── interview_assistant/       # câu hỏi, rubric, email phản hồi
│   │   └── knowledge_base/            # nạp và lập chỉ mục tài liệu quy định, FAQ
│   │
│   ├── pipelines/                     # Phần dùng chung giữa các module
│   │   ├── pdf_parser.py              # Đọc CV PDF, giữ tọa độ để highlight
│   │   ├── pii_masking.py             # Che thông tin cá nhân trước khi gửi LLM (BR-08)
│   │   ├── chunker.py
│   │   └── embedding.py               # Tạo vector
│   │
│   ├── clients/
│   │   ├── llm.py                     # Gemini SDK (một chỗ duy nhất gọi LLM)
│   │   └── vector_store.py            # Qdrant
│   │
│   ├── prompts/                       # Prompt dạng file .md / .jinja, có phiên bản
│   ├── schemas/                       # Pydantic: request / response từng tính năng
│   └── evaluation/                    # Bộ ví dụ kiểm thử chất lượng AI (golden set)
│
├── data/
│   └── knowledge/                     # Tài liệu nguồn cho RAG (quy định, FAQ, thông báo)
├── scripts/
│   └── ingest_knowledge.py            # Nạp tài liệu vào Qdrant
├── tests/
├── pyproject.toml                     # hoặc requirements.txt
├── Dockerfile
└── .env.example                       # GEMINI_API_KEY, QDRANT_URL, INTERNAL_API_KEY
```

**Điểm chính:**
- Tách **`api/` (endpoint)** và **`modules/` (logic)** để test logic AI mà không cần chạy server.
- **`pii_masking.py` là bắt buộc trước mọi lần gọi `llm.py`**, đáp ứng BR-08.
- Chỉ `clients/llm.py` biết Gemini, đổi model hay sang Vertex AI chỉ sửa một file.
- `prompts/` tách khỏi code, ghi phiên bản để lưu vào `AiAnalysis` (phiên bản model/prompt, xem Data Modeling).
- Tính năng **Must** (cv_coach, matching, reschedule) làm trước, **Should / Could** thêm sau mà không đụng phần cũ.

---

## 6. Ánh xạ nghiệp vụ → thư mục

| Nghiệp vụ | Frontend | Backend | AI-Service |
|---|---|---|---|
| SV-01, 02 Hồ sơ, CV | `features/student/profile` | `Services/Profile`, `CloudinaryStorage` | `pipelines/pdf_parser` |
| SV-03…06 Tìm, nộp, theo dõi đơn | `student/job-search`, `applications` | `Services/Postings`, `Applications` | – |
| SV-07, 08 / DN-06, 07 Phỏng vấn | `student/interviews`, `recruiter/interviews` | `Services/Interviews` | – |
| SV-09, 10 / DN-08…10 Offer | `student/offers`, `recruiter/offers` | `Services/Offers`, `BackgroundJobs` | – |
| SV-AI1 CV Coach | `student/cv-coach` | `AiController` | `modules/cv_coach` |
| SV-AI2 Đổi lịch NL | `student/reschedule-ai` | `AiController` | `modules/nl_reschedule` |
| SV-AI3 Chatbot RAG | `student/chatbot` | `AiController` | `modules/rag_chat`, `knowledge_base` |
| DN-AI1 Matching | `recruiter/ai-assistant` | `AiController` | `modules/evidence_matching` |
| DN-AI4, 5 Interview Assistant | `recruiter/ai-assistant` | `AiController` | `modules/interview_assistant` |
| DN-01, AD-01, 02 Đơn vị, người dùng | `auth`, `admin/organizations`, `users` | `Services/Organizations`, `Auth` | – |
| AD-03 Danh mục, kỳ | `admin/catalogs` | `Services/Terms` | – |
| AD-04, 05 Thống kê | `admin/dashboard`, `skill-gap` | `Services/Reports` | `skill_gap` |
| SV-11, SYS-01…05 Thông báo, nhắc | `features/notifications` | `BackgroundJobs/*`, `NotificationHub`, `GmailSmtpSender` | – |
| BR-01…10 | – | `BLL/Rules` | – |

## 7. Quy ước chung

| Hạng mục | Quy ước |
|---|---|
| Nhánh Git | `main` (ổn định) ← `develop` ← `feature/<tên>`; đặt tên commit theo Conventional Commits (`feat(backend): ...`) |
| Đặt tên | Frontend: `kebab-case` thư mục, `PascalCase` component. Backend: C# chuẩn .NET, cột DB theo ISO/IEC 11179 (`Created_At`, `Is_Active`). AI-Service: `snake_case` |
| API | REST, tiền tố `/api/v1`, OpenAPI tại `/swagger`; frontend sinh kiểu từ OpenAPI. AI-Service chỉ nhận lời gọi từ backend |
| Bí mật | Không commit `.env`. Chỉ commit `.env.example` |
| Chạy local | `docker compose up` dựng SQL Server, Redis, Qdrant, backend, ai-service, frontend |
| Kiểm thử | Backend: xUnit (Rules, state machine là ưu tiên). AI-Service: pytest + golden set. Frontend: Vitest cho hook và component chính |

## 8. Thứ tự dựng gợi ý

| Bước | Việc | Thư mục |
|---|---|---|
| 1 | Khung 3 dự án + `docker-compose` + CI build | gốc, cả 3 |
| 2 | Entity + EF Core migration theo Logical ERD, seed danh mục | `backend/DAL` |
| 3 | Đăng nhập Google + JWT + phân quyền 3 vai trò | `backend/API/Auth`, `frontend/features/auth` |
| 4 | Luồng chính: tin → đơn → phỏng vấn → offer (Must) + Rules + Jobs | `backend/BLL`, `API/BackgroundJobs`, `frontend/features/*` |
| 5 | AI Must: CV Coach, Matching, NL Reschedule | `ai-service/modules/*`, `backend/AiController` |
| 6 | Thông báo (SignalR, email), thống kê Admin | `backend`, `frontend/notifications`, `admin/dashboard` |
| 7 | AI Should: RAG Chat, Interview Assistant, JD review | `ai-service` |

## 9. Cần nhóm xác nhận

1. **Monorepo hay 3 repo riêng?** Đề xuất **monorepo** (một repo, 3 thư mục) cho dễ trình bày và chạy `docker compose`.
2. **Background Jobs:** `HostedService` thuần (đề xuất, nhẹ) hay `Hangfire` (có dashboard, dễ demo)?
3. **Gọi AI từ Frontend:** đi qua Backend (đề xuất, một cổng, dễ phân quyền và cache Redis) hay gọi thẳng AI-Service?
4. **Phạm vi AI:** chốt tính năng Must nào chắc làm để giữ `modules/` đúng số lượng (xem `1. Bussiness Requirement` §7).
5. **Cloudinary hay object storage khác**, có làm thông báo đẩy FCM không (đã nêu ở `5. System Architecture` §4).
