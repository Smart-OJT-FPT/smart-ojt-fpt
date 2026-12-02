# -*- coding: utf-8 -*-
"""Sinh docs/05. Architecture and Deployment.docx (Markdown -> pandoc --reference-doc=<mau> -> A4 ngang).
Nguon: plan/2, plan/4, plan/5, plan/6, .env.example (4 file), docker-compose.yml, master_spec (FN-SYS, route, tich hop), APPX_A.
Chay: python3 generate_05_architecture.py"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from master_spec import catalog as C            # noqa: E402
from master_spec import shared as SH            # noqa: E402

ROOT = SH.ROOT
TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/05. Architecture and Deployment.docx"
OUT = os.path.join(ROOT, "docs", "05. Architecture and Deployment.docx")
SVG = os.path.join(ROOT, "plan", "5. System Architecture", "OJT_System_Architecture.svg")

APPX = {r[0]: r for r in SH.appendix().APPX_A}
FN = C.FN_BY_ID
NOTES = []   # ghi chu ky thuat de bao cao


def cfg(key):
    """Gia tri mac dinh tu Phu luc A (khong go tay)."""
    return APPX[key][3]


def tbl(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("\n", " ") for c in r) + " |")
    return "\n".join(out) + "\n"


def code(text, lang=""):
    return "```%s\n%s\n```\n" % (lang, text.strip("\n"))


# ---------------------------------------------------------------- anh kien truc
def make_png(tmpdir):
    try:
        subprocess.run(["qlmanage", "-t", "-s", "2400", "-o", tmpdir, SVG], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        src = os.path.join(tmpdir, os.path.basename(SVG) + ".png")
        from PIL import Image, ImageChops
        im = Image.open(src).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        box = ImageChops.difference(im, bg).getbbox()
        if box:
            pad = 12
            box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.size[0]), min(box[3] + pad, im.size[1]))
            im = im.crop(box)
        dst = os.path.join(tmpdir, "arch.png")
        im.save(dst)
        return dst, im.size
    except Exception as exc:  # noqa: BLE001
        NOTES.append("Khong chuyen duoc SVG sang PNG: %s" % exc)
        return None, None


# ---------------------------------------------------------------- noi dung
def build_md(png, size):
    md = []
    A = md.append
    A("# Architecture and Deployment: Kiến trúc và triển khai\n")
    A("> **Phiên bản:** 1.0 · 02/12/2026 · Người phụ trách: Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst) · "
      "Nhóm 2 · VETERAN · Môn học: AI Modern — Fall 2026. Ban Thẩm định: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, "
      "Nguyễn Ngọc Anh, Quách Thế Dương. Đã đối chiếu với **Context Diagram** (`plan/2. Scope - Context Diagram/OJT_Context_Diagram.drawio`), "
      "**System Architecture** (`plan/5. System Architecture`) và **cấu trúc mã nguồn** (`plan/6. Sourcecode Structure`). "
      "Đọc cùng tài liệu 01 Business Rules và 04 Nonfunctional Requirements Specification. "
      "Các mục đánh dấu **(đề xuất)** chưa được nhóm chốt, tập hợp ở mục 11.3.\n")

    # ---------------- 1
    A("## 1. Bối cảnh hệ thống\n")
    if png:
        w = 8.4
        h = w * size[1] / size[0]
        A("![Kiến trúc hệ thống SmartOJT](%s){width=%.2fin height=%.2fin}\n" % (png, w, h))
    else:
        A("*[Hình System Architecture chưa chèn được: không chuyển được SVG sang PNG. Nguồn: "
          "`plan/5. System Architecture/OJT_System_Architecture.svg`]*\n")
    A("**Nguyên tắc:** Frontend chỉ gọi **Backend** (REST `/api/v1` và SignalR). Backend là nơi duy nhất ghi SQL Server, "
      "chứa toàn bộ luật nghiệp vụ (BR-01…10, máy trạng thái) và là cổng duy nhất gọi **AI-Service** "
      "(HTTP + khóa nội bộ, BR-AUTH-006). **AI-Service** (FastAPI) không ghi SQL Server; chỉ truy cập Qdrant và Gemini, "
      "và **bắt buộc che PII trước mọi lần gọi LLM** (BR-AI-PII-001). Dịch vụ ngoài không phải AI (Google OAuth, Cloudinary, "
      "Gmail SMTP, FAP giả lập) do Backend gọi qua interface trong `SmartOjt.BLL/Interfaces`.\n")
    A("### 1.1. Đối chiếu với Context Diagram (8 thực thể ngoài)\n")
    A(tbl(["Thực thể ngoài trong Context Diagram", "Trạng thái trong MVP", "Ghi chú triển khai"], [
        ["Student (Sinh viên)", "Có", "Đăng nhập Google hoặc FEID (FN-AUTH-01, FN-AUTH-02); FEID là xác thực nội bộ, không phải hệ thống ngoài (DOC-03)"],
        ["Recruiter (Đơn vị tiếp nhận)", "Có", "Chỉ đăng nhập Google; đăng ký đơn vị chờ Admin duyệt (FN-ORG-01)"],
        ["OJT Office (P. QHDN, Admin)", "Có", "Chỉ đăng nhập Google; Admin đầu tiên được seed (`Seed__AdminEmail`)"],
        ["Google OAuth 2.0", "Có", "Trình duyệt lấy ID token, Backend xác minh qua `IGoogleAuthVerifier` (FN-AUTH-01); chặn miền email ngoài `ALLOWED_STUDENT_EMAIL_DOMAINS`"],
        ["AI Service (Gemini LLM + Embedding)", "Có", "Triển khai thành container `ai-service` (FastAPI); Gemini chỉ được gọi từ đây; Qdrant chỉ AI-Service truy cập"],
        ["Cloudinary", "Có", "Lưu CV PDF ở chế độ riêng tư, phát qua signed URL TTL `SIGNED_URL_TTL_SECONDS` (BR-AUTH-005); qua `IFileStorage`"],
        ["FAP (nét đứt, giả lập)", "Giả lập", "Trao đổi tệp có cấu trúc: nhập danh sách SV đủ điều kiện (FN-ADM-17), xuất kết quả (FN-ADM-26); qua `IFapGateway`; lỗi `ERR_FAP_UNAVAILABLE`"],
        ["Gmail SMTP", "Có", "Email nhắc lịch phỏng vấn, hạn Offer, mật khẩu FEID khởi tạo; qua `IEmailSender` và `NotificationDispatchJob` (FN-SYS-05)"],
    ]))
    A("Không vẽ thành thực thể ngoài (DOC-02, DOC-03): FEID (tài khoản nội bộ), thông báo trong ứng dụng (SignalR, nằm trong hệ thống). "
      "**Đã bỏ** so với phiên bản cũ: FCM, Resend, \"Object Storage\" chung.\n")
    A("### 1.2. Đối chiếu với danh mục công nghệ (`plan/5. System Architecture/README.md`)\n")
    A(tbl(["Hạng mục trong danh mục", "Trạng thái trong MVP", "Ghi chú triển khai"], [
        ["Frontend: React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query", "Có", "Build tĩnh, phục vụ bằng Nginx trong container `frontend`; quy tắc ở mục 2.3"],
        ["Backend: ASP.NET Core 8 Web API (C#), EF Core 8 Code First, JWT, SignalR", "Có", "3 project `SmartOjt.API/BLL/DAL`; Swagger chỉ bật ở môi trường không phải production"],
        ["AI-Service: FastAPI, Python 3.11, Pydantic, Gemini SDK, Qdrant client", "Có", "Một service Python; module CV Coach, Matching, NL Reschedule, RAG Chat, Knowledge Base, Interview Assistant"],
        ["SQL Server 2022", "Có", "28 bảng Logical ERD (`plan/4`), chỉ Backend truy cập"],
        ["Redis", "Có", "Cache kết quả AI, bộ đếm rate limit, refresh token / thu hồi phiên (mục 4)"],
        ["Qdrant (Vector DB)", "Có", "Tri thức RAG và embedding CV/JD; chỉ AI-Service truy cập; không mở cổng ra Internet"],
        ["Google OAuth, Cloudinary, Gmail SMTP, FAP giả lập, Gemini 3.8 Flash", "Có", "Năm dịch vụ Third-Party của sơ đồ; Gemini nối từ AI-Service (xem Open Issue 1)"],
        ["Docker, Docker Compose, Caddy, GitHub Actions", "Có", "Hạ tầng triển khai (DOC-04), không vẽ trong sơ đồ; mục 7–9"],
        ["FCM / thông báo đẩy, Resend, Object Storage chung", "Ngoài phạm vi", "Bỏ theo DOC-02"],
        ["GitHub Verification Agent (Could, UC-26)", "Phase 2", "Ngoài MVP theo DOC-01"],
    ]))

    # ---------------- 2
    A("## 2. Thành phần\n")
    A(tbl(["Thành phần", "Công nghệ", "Trách nhiệm", "Giao tiếp"], [
        ["Caddy", "Caddy 2 (container)", "Reverse proxy, HTTPS tự động (Let's Encrypt), nén, định tuyến `/api`, `/hubs`, `/`", "Công khai cổng 80/443; chuyển tiếp mạng Docker nội bộ"],
        ["Frontend", "React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query; Nginx phục vụ tệp tĩnh", "Giao diện 3 vai trò (student, recruiter, admin)", "REST JSON `/api/v1`, SignalR (qua Caddy, cùng domain)"],
        ["Backend", ".NET 8, ASP.NET Core Web API, EF Core 8, JWT Bearer, SignalR, HostedService", "Toàn bộ nghiệp vụ, phân quyền, giao dịch, tác vụ nền, gọi dịch vụ ngoài và AI-Service", "SQL Server, Redis, AI-Service, Cloudinary, Gmail SMTP, Google OAuth, FAP"],
        ["AI-Service", "Python 3.11, FastAPI, Pydantic, Gemini SDK, Qdrant client", "CV Coach, Matching, NL Reschedule, RAG Chat, Knowledge Base, Interview Assistant, JD review; che PII; giữ khóa Gemini", "Chỉ nhận từ Backend (khóa nội bộ); gọi Gemini và Qdrant"],
        ["SQL Server 2022", "Container `mssql/server:2022-latest`", "Nguồn dữ liệu quan hệ", "EF Core từ Backend"],
        ["Redis", "Container `redis`", "Cache, đếm rate limit, refresh token / thu hồi phiên", "StackExchange.Redis từ Backend"],
        ["Qdrant", "Container `qdrant/qdrant` (ghim phiên bản khi triển khai)", "Kho vector RAG và embedding CV/JD", "AI-Service (mạng Docker nội bộ)"],
    ]))
    A("### 2.1. Phân tầng Backend\n")
    A("`SmartOjt.API` (Controllers, Hubs, Auth, Middlewares, Contracts, `BackgroundJobs/`) → `SmartOjt.BLL` (Services, Rules BR-01…10, "
      "StateMachines, Interfaces, Integrations, Common) → `SmartOjt.DAL` (Entities, Enums, `AppDbContext`, Configurations, Migrations, Seed, "
      "Repositories + Unit of Work, Caching Redis). Phụ thuộc một chiều `API → BLL → DAL`; Controller không dùng `DbContext`; không trả Entity ra JSON; "
      "dịch vụ ngoài đi qua interface (`IAiClient`, `IEmailSender`, `IFileStorage`, `IFapGateway`, `IGoogleAuthVerifier`) để đổi nhà cung cấp chỉ sửa `BLL/Integrations`.\n")
    A("**BackgroundJobs** chạy cùng process API bằng `HostedService`, không thêm project (xem Open Issue 2); "
      "mỗi job thuộc một FN-SYS (mục 4.1), chạy lặp an toàn (idempotent) nhờ `Deduplication_Key` và ghi `ApplicationStatusHistory` với `Changed_By_Account_ID = NULL`.\n")
    A("### 2.2. Middleware pipeline (thứ tự)\n")
    A("**(đề xuất)** `ExceptionHandling` (envelope lỗi `ERR_*`) → `ForwardedHeaders` (tin cậy Caddy) → `CorrelationId` → "
      "`Serilog request logging` → `CORS` → `RateLimiter` (`RATE_LIMIT_API_PER_MINUTE`, Redis) → `Authentication (JWT Bearer)` → "
      "`Authorization (policy theo vai trò STUDENT / RECRUITER / ADMIN, BR-AUTH-002)` → `MustChangePassword` → Controller / Hub.\n")
    A("- **CORS** đặt trước Authentication để preflight `OPTIONS` không bị chặn; danh sách miền lấy từ `Cors__AllowedOrigins`, không dùng `*` khi `AllowCredentials`.\n"
      "- **ExceptionHandling** đặt ngoài cùng để mọi ngoại lệ (kể cả từ middleware phía sau) thành `ERR_INTERNAL` (500) hoặc mã nghiệp vụ tương ứng.\n"
      "- **MustChangePassword** (FEID): nếu claim/tài khoản có `Is_Password_Change_Required = 1`, chặn mọi endpoint nghiệp vụ bằng `ERR_AUTH_PASSWORD_CHANGE_REQUIRED` (403, BR-AUTH-012); "
      "chỉ cho qua `POST /api/v1/auth/change-password`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`, `POST /api/v1/auth/refresh`.\n"
      "- **Tài khoản `LOCKED` / `PENDING`** bị chặn ở bước Authorization (BR-AUTH-002); thu hồi phiên bằng khóa Redis ở mục 4.\n"
      "- **SignalR** (`/api/v1/hubs/notifications`, FN-NOTI-03): trình duyệt không gửi được header cho WebSocket nên token đọc từ query `access_token` ở sự kiện `OnMessageReceived` của JWT Bearer; Caddy chuyển tiếp nâng cấp WebSocket tự động.\n"
      "- **dev-login** chỉ đăng ký khi `ASPNETCORE_ENVIRONMENT=Development` (BR-AUTH-007).\n")
    A("### 2.3. Quy tắc Frontend\n")
    A("- **Tailwind CSS** cho bố cục, khoảng cách, màu, chữ, responsive; màu thương hiệu khai báo một lần trong `tailwind.config.ts`.\n"
      "- **React Router**: route theo vai trò (`student`, `recruiter`, `admin`) với `RequireAuth`, `RequireRole`; chuyển hướng bắt buộc tới màn đổi mật khẩu khi nhận `ERR_AUTH_PASSWORD_CHANGE_REQUIRED`.\n"
      "- **TanStack Query** cho mọi lời gọi API (cache, invalidate, retry); không gọi `fetch` rải rác ngoài `lib/` (Axios client + interceptor JWT: gặp 401 gọi `POST /api/v1/auth/refresh` đúng một lần).\n"
      "- **Kiểu TypeScript sinh từ `08. OpenAPI Specification.yaml`** vào `src/types/` (ví dụ `openapi-typescript`, **đề xuất**); không viết tay kiểu DTO, để không lệch với Backend.\n"
      "- Cấu trúc theo feature: `features/<vai trò>/<nghiệp vụ>/{components, hooks, api.ts, types.ts, pages}`.\n"
      "- Không đưa bí mật phía máy chủ vào biến `VITE_*` (chỉ `VITE_API_URL`, `VITE_GOOGLE_CLIENT_ID`).\n"
      "- Frontend **không bao giờ** gọi trực tiếp AI-Service (BR-AUTH-006).\n")
    A("### 2.4. Công cụ phát triển\n")
    A(tbl(["Mục đích", "Công cụ"], [
        ["Lập trình", "Visual Studio hoặc Rider (Backend), VS Code (Frontend, AI-Service), Claude Code (AI agent, theo skill trong `.agent/skills`)"],
        ["Quản lý mã và CI", "Git, GitHub (monorepo `frontend/`, `backend/`, `ai-service/`), GitHub Actions"],
        ["Container", "Docker, Docker Compose, Caddy"],
        ["Hợp đồng API", "Swagger UI (không production), `docs/08. OpenAPI Specification.yaml`"],
        ["Thiết kế và sơ đồ", "Draw.io (Context Diagram, Use Case, System Architecture, ERD)"],
        ["Quản lý công việc", "GitHub Projects (`plan/7. Github Project CLI`)"],
        ["Kiểm thử", "xUnit (Rules, state machine), pytest + golden set (AI-Service), Vitest (Frontend)"],
    ]))

    # ---------------- 3
    A("## 3. Luồng dữ liệu quan trọng\n")
    A("### 3.1. Đăng nhập Google, đăng nhập FEID, làm mới token\n")
    A("**Google (FN-AUTH-01, `POST /api/v1/auth/google`):** trình duyệt lấy ID token từ Google → Backend `IGoogleAuthVerifier` xác minh chữ ký, "
      "miền email thuộc `ALLOWED_STUDENT_EMAIL_DOMAINS` (SV), tra `Account` → tài khoản `PENDING`/`LOCKED` trả `ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING`; "
      "email chưa có tài khoản trả cờ cần đăng ký đơn vị (FN-ORG-01). Thành công: Access JWT (thời gian sống `JWT_ACCESS_EXPIRY_MINUTES`, trả trong body) + "
      "Refresh token (`JWT_REFRESH_EXPIRY_DAYS`, cookie HttpOnly; chỉ băm SHA-256 lưu `refresh:{tokenHash}` trong Redis).\n")
    A("**FEID (FN-AUTH-02, `POST /api/v1/auth/feid/login`):** tra `Account` theo `Feid_Username` (= MSSV, không JOIN `StudentProfile`) → kiểm tra `Lockout_Ends_At` "
      "(còn hiệu lực: `ERR_AUTH_TEMPORARILY_LOCKED`, 423) → so BCrypt `Password_Hash`; sai thì tăng `Failed_Login_Count`, đạt `LOGIN_MAX_FAILED_ATTEMPTS` thì đặt "
      "`Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES` (không đổi `Account_Status`, BR-AUTH-013); đúng thì đặt lại `Failed_Login_Count = 0`. "
      "Nếu `Is_Password_Change_Required = 1` token vẫn được cấp nhưng middleware `MustChangePassword` chỉ cho gọi FN-AUTH-05 (BR-AUTH-012).\n")
    A("**Refresh (FN-AUTH-03, `POST /api/v1/auth/refresh`):** Frontend gặp 401 gọi một lần; Backend băm cookie, tra `refresh:{tokenHash}`, xoay vòng (xóa khóa cũ, cấp khóa mới); "
      "token đã thu hồi hoặc dùng lại → `ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED` và thu hồi cả họ phiên của tài khoản. **Logout (FN-AUTH-04)** xóa khóa refresh. "
      "Khóa tài khoản (FN-ADM-06) ghi `session_revoked:{accountId}` để Access JWT còn hạn cũng bị từ chối ngay.\n")
    A("### 3.2. Nộp đơn vào tin tuyển dụng (FN-APP-01)\n")
    A("`POST /api/v1/job-postings/{postingId}/applications` → trong **một transaction**: (1) kiểm tra tài khoản có `TermEnrollment` đủ điều kiện (`ERR_STU_NOT_ELIGIBLE_OJT`); "
      "(2) kỳ đang trong cửa sổ đăng ký (`TermMilestone`, `ERR_POS_REGISTRATION_WINDOW_CLOSED`); (3) tin `PUBLISHED`, chưa quá hạn và còn chỉ tiêu "
      "(`ERR_POS_EXPIRED_OR_NO_QUOTA`); (4) chưa nộp tin này (`ERR_APP_DUPLICATE_POSTING`); (5) số đơn đang hoạt động < `MAX_CONCURRENT_APPLICATIONS` "
      "(mặc định %s, `ERR_APP_MAX_CONCURRENT_REACHED`); (6) chưa chốt vị trí (`ERR_APP_ALREADY_PLACED`) → ghi `Application` (`SUBMITTED`) + `ApplicationStatusHistory` "
      "→ commit → tạo `Notification` cho đơn vị. Chỉ tiêu còn lại **không lưu bộ đếm**: `Quota − COUNT(Offer có trạng thái OFFERED hoặc ACCEPTED)` (D1). "
      "Kiểm tra và ghi cùng transaction để hai lần nộp đồng thời không vượt `MAX_CONCURRENT_APPLICATIONS`.\n" % cfg("MAX_CONCURRENT_APPLICATIONS"))
    A("### 3.3. Đặt lịch phỏng vấn với kiểm tra trùng hai chiều (FN-INT-02, FN-INT-01, FN-INT-03)\n")
    A("Recruiter có thể gọi trước `POST /api/v1/interviews/conflict-checks` (FN-INT-02, không ghi dữ liệu). Khi `POST /api/v1/applications/{applicationId}/interviews` (FN-INT-01) "
      "Backend **kiểm tra lại trong transaction** (không tin kết quả pre-check): chiều 1 — cùng **sinh viên** có ca khác chồng khoảng thời gian; chiều 2 — cùng **người phỏng vấn** "
      "(`OrganizationMember` qua `Interview_OrganizationMember`, D4) có ca khác chồng giờ. Trùng thì `ERR_INT_SCHEDULE_CONFLICT` (409, BR-05). Lưu `Interview` ở `PROPOSED`. "
      "SV xác nhận (FN-INT-03) kiểm tra trùng lần nữa rồi chuyển `CONFIRMED`; khi đó đơn chuyển `INTERVIEW_SCHEDULED` (chốt C-07). "
      "Đổi ca (FN-INT-04) bị giới hạn bởi `RESCHEDULE_MIN_HOURS_BEFORE` (%s giờ) và `MAX_RESCHEDULE_PER_APPLICATION` (%s). "
      "Gợi ý ca bằng ngôn ngữ tự nhiên (FN-AI-03) chỉ đề xuất; việc chốt vẫn qua FN-INT-04/01 nên luôn qua kiểm tra trùng.\n" % (cfg("RESCHEDULE_MIN_HOURS_BEFORE"), cfg("MAX_RESCHEDULE_PER_APPLICATION")))
    A("### 3.4. Offer và Accept khóa một vị trí duy nhất (FN-OFR-01, FN-OFR-05)\n")
    A("- **Quyết định D1:** Offer giữ chỗ ngay khi `OFFERED`; `Còn lại = Quota − COUNT(Offer IN (OFFERED, ACCEPTED))`. "
      "FN-OFR-01 khóa dòng `JobPosting` (ví dụ `UPDLOCK, HOLDLOCK` hoặc `SELECT ... FOR UPDATE` tương đương của SQL Server) trước khi đếm và ghi Offer; hết chỗ → `ERR_POS_EXPIRED_OR_NO_QUOTA`.\n"
      "- **Quyết định D2:** `TermEnrollment` có một dòng theo (SV, kỳ) giữ \"đơn đã chốt\" (nullable, `UNIQUE CONSTRAINT`).\n"
      "- **Accept** (`POST /api/v1/offers/{offerId}/accept`): một transaction — khóa `TermEnrollment` của SV → kiểm tra Offer còn `OFFERED` và chưa quá hạn (`ERR_OFR_EXPIRED_OR_INACTIVE`, 410) → "
      "chưa `PLACED` (`ERR_APP_ALREADY_PLACED`) → Offer `ACCEPTED`, đơn `ACCEPTED`, các đơn còn hiệu lực `VOIDED`, Offer khác `WITHDRAWN`, `TermEnrollment` `PLACED` và gán đơn đã chốt → ghi `ApplicationStatusHistory` → commit. "
      "Hai Accept song song chỉ một thành công nhờ khóa và `UNIQUE CONSTRAINT`; bên thua nhận `ERR_APP_ALREADY_PLACED`.\n"
      "- Hết hạn: `ExpireOffersJob` (FN-SYS-02) chuyển `EXPIRED`, tự hoàn chỉ tiêu vì không còn đếm vào công thức D1.\n")
    A("### 3.5. Tải CV lên Cloudinary và phát bằng signed URL (FN-PROF-03, FN-PROF-06)\n")
    A("`POST /api/v1/students/me/cvs` (multipart) → Backend kiểm tra PDF, dung lượng ≤ `MAX_CV_FILE_SIZE_MB`, MIME `ALLOWED_CV_MIME_TYPES`, tên theo `CV_FILENAME_PATTERN` (`ERR_CV_INVALID_FILE_OR_NAME`) → "
      "`IFileStorage` đẩy lên Cloudinary ở chế độ **riêng tư** (`ERR_FILE_STORAGE_UNAVAILABLE` nếu lỗi) → ghi `CV.Storage_Path` → gọi AI-Service `POST /internal/cv-index` để trích kỹ năng và lập chỉ mục vector "
      "(`Vector_Point_ID`, đã che PII, D12). Xem CV: `GET /api/v1/cvs/{cvId}/signed-url` kiểm quyền (SV chỉ CV của mình; Recruiter chỉ CV trong đơn thuộc tin của đơn vị mình, BR-AUTH-003/004) "
      "rồi Backend **ký URL** hết hạn sau `SIGNED_URL_TTL_SECONDS` (mặc định %s giây); trình duyệt tải trực tiếp từ Cloudinary (nhãn \"Browser direct\" trên sơ đồ). "
      "Bản CV bị xóa mềm vẫn được đơn đã nộp tham chiếu (D6).\n" % cfg("SIGNED_URL_TTL_SECONDS"))
    A("### 3.6. CV Coach và Matching qua AI-Service có che PII (FN-AI-01, FN-AI-02)\n")
    A("`POST /api/v1/ai/cv-coach` (SV) hoặc `POST /api/v1/ai/matching` (Recruiter) → Backend: kiểm quyền (BR-AUTH-004/006), kiểm `RATE_LIMIT_AI_PER_DAY` (Redis, `ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED`), "
      "tra cache `ai:result:*` → nếu trượt: `IAiClient` gọi AI-Service `POST /internal/cv-coach` hoặc `/internal/matching` kèm khóa nội bộ, timeout `AI_CALL_TIMEOUT_SECONDS` (%s giây) → "
      "AI-Service: `pdf_parser` (giữ tọa độ) → **`pii_masking`** (họ tên, SĐT, email cá nhân, địa chỉ, ảnh) → `llm.py` gọi Gemini → trả điểm, bằng chứng (trang, offset) → "
      "Backend lưu `AiAnalysis` + `AiAnalysisItem`, ghi cache, trả Frontend (highlight PDF). Quá hạn hoặc lỗi → `ERR_AI_SERVICE_FALLBACK_ACTIVE` và các luồng cốt lõi vẫn chạy (BR-AI-FLB-001); "
      "AI chỉ gợi ý, không tự loại ứng viên (BR-AI-HUM-001). Ngày tháng, ngưỡng điều kiện không do AI sinh (BR-09).\n" % cfg("AI_CALL_TIMEOUT_SECONDS"))
    A("### 3.7. Chat RAG với Qdrant và chuyển câu hỏi rủi ro (FN-AI-05, FN-ADM-22, FN-ADM-24, FN-ADM-25)\n")
    A("`POST /api/v1/chat/sessions/{sessionId}/messages` → Backend kiểm hạn mức, gọi AI-Service `POST /internal/chat` → AI-Service tạo embedding câu hỏi, tìm Qdrant, lọc theo `RAG_MIN_SIMILARITY_SCORE` (%s) "
      "→ ghép ngữ cảnh có nhãn nguồn → Gemini → trả `answer` + nguồn thật → Backend lưu `ChatMessage` + `ChatMessage_KnowledgeDocument` (trích dẫn bắt buộc, BR-AI-RAG-001). "
      "Câu hỏi rủi ro (xin đặc cách tín chỉ, hoãn OJT...) hoặc điểm dưới ngưỡng, hoặc hai nguồn mâu thuẫn: `Is_Escalated = 1`, AI không tự khẳng định (BR-AI-RAG-002); "
      "Admin xem hàng đợi (FN-ADM-24), trả lời (FN-ADM-25) → tạo `Notification` cho SV, tùy chọn lưu thành `KnowledgeDocument`. "
      "**Nạp tri thức:** FN-ADM-22 lưu tệp qua `IFileStorage`, gọi `POST /internal/knowledge/ingest`; AI-Service tách đoạn, embedding, upsert Qdrant, trả `Vector_Point_ID`. "
      "Qdrant lỗi: chat trả `ERR_AI_UNAVAILABLE` (503), không trả lời ngoài tri thức.\n" % cfg("RAG_MIN_SIMILARITY_SCORE"))
    A("### 3.8. FAP giả lập: nhập và xuất (FN-ADM-17, FN-ADM-26)\n")
    A("**Nhập** (`POST /api/v1/admin/terms/{termId}/eligible-students/import`): Admin tải tệp Excel/CSV từ FAP giả lập → `IFapGateway` kiểm định dạng (`ERR_ADM_IMPORT_FORMAT_INVALID`) → trong transaction tạo `StudentProfile`, "
      "`TermEnrollment` (`ELIGIBLE`) và `Account` (`Login_Provider = FEID`, `Feid_Username = MSSV`, BCrypt, `Is_Password_Change_Required = 1`) → gửi mật khẩu khởi tạo tới email trường của từng SV qua Gmail SMTP "
      "(BR-AUTH-010); response chỉ gồm số lượng `imported/issued/skipped`, **không bao giờ trả mật khẩu cho Admin**. "
      "**Xuất** (`POST /api/v1/admin/terms/{termId}/fap-exports`): `IReportService` tổng hợp kết quả (`PLACED`, `AWAITING_ASSIGNMENT`) thành tệp Excel/CSV theo cột FAP giả lập (BR-SYS-FAP-001). "
      "FAP không sẵn sàng: `ERR_FAP_UNAVAILABLE` (502).\n")

    # ---------------- 4
    A("## 4. Khóa Redis (đề xuất danh sách khóa, thêm khóa mới phải qua Tech Lead)\n")
    A("Danh sách dưới đây là **thiết kế đề xuất** nhất quán với `plan/6` (Caching: kết quả AI, bộ đếm, phiên). `plan/6` còn ghi OTP, nhưng DOC-03 không có OTP (Google và FEID mật khẩu) nên **không có khóa OTP**. "
      "Dữ liệu nguồn sự thật vẫn nằm ở SQL Server; Redis mất thì hệ thống chỉ mất cache và buộc đăng nhập lại.\n")
    A(tbl(["Khóa", "Kiểu, TTL", "Mục đích", "FN dùng"], [
        ["`refresh:{tokenHash}`", "STRING (accountId), TTL = `JWT_REFRESH_EXPIRY_DAYS`", "Lưu băm refresh token, xoay vòng mỗi lần refresh", "FN-AUTH-01, FN-AUTH-02, FN-AUTH-03, FN-AUTH-04"],
        ["`refresh_family:{accountId}`", "SET các `tokenHash`", "Thu hồi mọi phiên khi phát hiện dùng lại token cũ, khi khóa tài khoản hoặc đổi mật khẩu", "FN-AUTH-03, FN-AUTH-05, FN-ADM-06, FN-ADM-07"],
        ["`session_revoked:{accountId}`", "STRING (mốc thời gian), TTL = `JWT_ACCESS_EXPIRY_MINUTES`", "JWT cấp trước mốc này bị từ chối ngay (tài khoản `LOCKED`)", "FN-ADM-06, middleware Authentication"],
        ["`ratelimit:api:{ip|accountId}:{phút}`", "INCR, TTL 60 giây", "Đếm theo `RATE_LIMIT_API_PER_MINUTE` (mặc định %s), trả `ERR_RATE_LIMITED`" % cfg("RATE_LIMIT_API_PER_MINUTE"), "Mọi FN (middleware)"],
        ["`ratelimit:ai:{accountId}:{yyyyMMdd}`", "INCR, TTL đến hết ngày", "Đếm theo `RATE_LIMIT_AI_PER_DAY` (mặc định %s), trả `ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED`" % cfg("RATE_LIMIT_AI_PER_DAY"), "FN-AI-01, FN-AI-02, FN-AI-03, FN-AI-05, FN-AI-08, FN-AI-09, FN-AI-10"],
        ["`ai:result:{feature}:{sha256(đầu vào)}`", "STRING JSON, TTL ngắn (đề xuất 24 giờ)", "Cache kết quả AI xác định theo (CV, tin) cho `cv-coach`, `matching`, `jd-review`; không cache chat và NL Reschedule (phụ thuộc lịch)", "FN-AI-01, FN-AI-02, FN-AI-10"],
        ["`login:fail:{feidUsername}`", "INCR, TTL `LOGIN_LOCKOUT_MINUTES` (tùy chọn)", "Giảm tải ghi SQL khi bị dò mật khẩu; nguồn sự thật vẫn là `Failed_Login_Count` và `Lockout_Ends_At`", "FN-AUTH-02"],
        ["`sysconfig:{configCode}`", "STRING, TTL 60 giây (tùy chọn)", "Cache `SystemConfig`; xóa khi cập nhật", "FN-ADM-15, FN-ADM-16"],
        ["`lock:job:{jobName}`", "SET NX PX (tùy chọn)", "Khóa phân tán để một thể hiện chạy job khi nhân bản Backend", "FN-SYS-01…05"],
    ]))
    A("### 4.1. Job nền (FN-SYS-01…05)\n")
    A("Job nền hiện thực bằng `HostedService` (`PeriodicTimer`) trong `SmartOjt.API/BackgroundJobs/`, chạy lặp an toàn, mỗi job thuộc một FN-SYS. "
      "Chu kỳ lấy từ `SystemConfig`/`TermSetting` (Phụ lục A của 01), đọc lại mỗi vòng để Admin đổi không cần khởi động lại.\n")
    sysrows = []
    sched = {
        "FN-SYS-01": "`JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES` = %s phút" % cfg("JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES"),
        "FN-SYS-02": "`JOB_EXPIRE_OFFERS_INTERVAL_MINUTES` = %s phút" % cfg("JOB_EXPIRE_OFFERS_INTERVAL_MINUTES"),
        "FN-SYS-03": "Mốc nhắc `REMINDER_FIRST_HOURS` = %s giờ và `REMINDER_SECOND_HOURS` = %s giờ; chu kỳ quét: **chưa có khóa** (đề xuất 5 phút)" % (cfg("REMINDER_FIRST_HOURS"), cfg("REMINDER_SECOND_HOURS")),
        "FN-SYS-04": "Ngưỡng `NO_RESPONSE_ESCALATION_DAYS` = %s ngày; chu kỳ quét: **chưa có khóa** (đề xuất hằng ngày)" % cfg("NO_RESPONSE_ESCALATION_DAYS"),
        "FN-SYS-05": "Thử lại tối đa `NOTIFICATION_MAX_RETRY_COUNT` = %s lần; chu kỳ quét: **chưa có khóa** (đề xuất 1 phút)" % cfg("NOTIFICATION_MAX_RETRY_COUNT"),
    }
    for f in C.FUNCTIONS:
        if f["module"] != "SYS":
            continue
        sysrows.append(["`%s`" % f["route"], f["id"], f["name_en"], sched[f["id"]],
                        ", ".join("`%s`" % t for t in f["tables"]), ", ".join(f["brs_detailed"])])
    A(tbl(["Job", "FN sở hữu", "Mục đích", "Lịch / khóa cấu hình", "Bảng ghi", "BR"], sysrows))
    A("Ba chu kỳ quét chưa có khóa trong Phụ lục A là việc cần bổ sung vào `appendix_data_01.py` (xem mục 11.3).\n")

    # ---------------- 5
    A("## 5. Môi trường\n")
    A(tbl(["Môi trường", "Mục đích", "Hạ tầng", "Dữ liệu"], [
        ["`local`", "Phát triển", "`docker compose up` dựng SQL Server, Redis, Qdrant; Backend, AI-Service chạy bằng Docker hoặc IDE; Vite dev server; `ASPNETCORE_ENVIRONMENT=Development` (bật dev-login, Swagger)", "Seed danh mục + dữ liệu mẫu (50 đơn vị mẫu), kho tri thức mẫu trong `ai-service/data/knowledge`"],
        ["`staging` (tùy chọn, đề xuất)", "Tích hợp, rà soát trước demo", "Cùng file Compose của production nhưng tên miền phụ riêng (ví dụ `staging.<domain>`) hoặc bật tạm trên cùng VPS; Swagger bật", "Dữ liệu mẫu, không dữ liệu thật"],
        ["`production` (VPS)", "Chạy thật và buổi bảo vệ", "1 VPS + Docker Compose + Caddy (mục 9); `ASPNETCORE_ENVIRONMENT=Production`: tắt dev-login (BR-AUTH-007) và Swagger", "Seed Admin đầu tiên + danh mục; sao lưu mục 10"],
    ]))
    A("Máy chủ gợi ý (theo skill `docker-deploy-caddy`): VM 2 vCPU, RAM ≥ 8 GB (SQL Server chiếm nhiều nhất), ổ SSD ≥ 20 GB (đề xuất 40 GB vì có volume SQL Server và Qdrant), IP tĩnh, mở cổng 80 và 443, "
      "bản ghi DNS `A` trỏ về IP tĩnh, đặt cảnh báo ngân sách.\n")

    # ---------------- 6
    A("## 6. Cấu hình (biến môi trường)\n")
    A("Bốn tệp `.env.example` hiện có: gốc (dùng cho Docker Compose), `backend/`, `frontend/`, `ai-service/`. Cột \"Trạng thái\": **Có** = đã có trong tệp `.env.example` thật; **Mới** = đề xuất bổ sung trong tài liệu này. "
      "Tệp `.env` không commit; chỉ commit `.env.example` (và cập nhật khi thêm biến).\n")
    A("### 6.1. Gốc (`.env.example`, dùng cho Docker Compose)\n")
    A(tbl(["Biến", "Ý nghĩa", "Trạng thái"], [
        ["`SA_PASSWORD`", "Mật khẩu `sa` SQL Server (mặc định mẫu `ChangeMe_123`, đổi ở production)", "Có"],
        ["`REDIS_URL`", "`redis://redis:6379`", "Có"],
        ["`QDRANT_URL`", "`http://qdrant:6333`", "Có"],
        ["`JWT_SECRET`", "Khóa ký JWT (≥ 32 ký tự ngẫu nhiên)", "Có"],
        ["`GOOGLE_CLIENT_ID`", "Google OAuth client id", "Có"],
        ["`AI_SERVICE_URL`", "`http://ai-service:8000`", "Có"],
        ["`INTERNAL_API_KEY`", "Khóa nội bộ Backend ↔ AI-Service", "Có"],
        ["`GEMINI_API_KEY`", "Khóa Gemini (chỉ AI-Service dùng)", "Có"],
        ["`CLOUDINARY_URL`", "`cloudinary://key:secret@cloud`", "Có"],
        ["`SMTP_USER`, `SMTP_PASSWORD`", "Tài khoản Gmail SMTP (mật khẩu ứng dụng)", "Có"],
        ["`DOMAIN`", "Tên miền công khai cho Caddy (ví dụ `ojt.example.com`)", "Mới"],
        ["`ACME_EMAIL`", "Email đăng ký chứng chỉ Let's Encrypt", "Mới"],
        ["`SEED_ADMIN_EMAIL`", "Email Admin đầu tiên (map sang `Seed__AdminEmail`)", "Mới"],
        ["`IMAGE_TAG`, `REGISTRY`", "Phiên bản và registry ảnh Docker (GHCR) cho production", "Mới"],
    ]))
    A("### 6.2. Backend (`backend/.env.example`, dạng ASP.NET Core)\n")
    A(tbl(["Biến", "Ý nghĩa", "Trạng thái"], [
        ["`ConnectionStrings__Default`", "Chuỗi kết nối SQL Server (trong Compose: `Server=sqlserver;...`)", "Có"],
        ["`Jwt__Secret`", "Khóa ký JWT (tương ứng `JWT_SECRET` ở gốc)", "Có"],
        ["`AiService__Url`", "URL AI-Service (`http://ai-service:8000`)", "Có"],
        ["`AiService__InternalApiKey`", "Khóa nội bộ gửi trong header (BR-AUTH-006)", "Có"],
        ["`Cloudinary__Url`", "Kết nối Cloudinary", "Có"],
        ["`Smtp__User`, `Smtp__Password`", "Gmail SMTP", "Có"],
        ["`ASPNETCORE_ENVIRONMENT`", "`Development` hoặc `Production` (điều khiển dev-login, Swagger)", "Mới"],
        ["`Redis__ConnectionString`", "Redis (`redis:6379`)", "Mới"],
        ["`Jwt__Issuer`, `Jwt__Audience`", "Issuer / audience của JWT", "Mới"],
        ["`Google__ClientId`", "Xác minh ID token Google", "Mới"],
        ["`Smtp__Host`, `Smtp__Port`, `Smtp__From`", "`smtp.gmail.com`, 587, địa chỉ gửi", "Mới"],
        ["`Cors__AllowedOrigins`", "Miền Frontend (khi cùng domain qua Caddy: `https://<DOMAIN>`)", "Mới"],
        ["`Seed__AdminEmail`", "Admin đầu tiên (đăng nhập Google)", "Mới"],
    ]))
    A("Không đặt vào biến môi trường các tham số đã có trong `SystemConfig`/`TermSetting` (ví dụ `JWT_ACCESS_EXPIRY_MINUTES`, `RATE_LIMIT_*`, `AI_CALL_TIMEOUT_SECONDS`, `SIGNED_URL_TTL_SECONDS`); chúng do Admin chỉnh (BR-09, BR-ADM-CFG-001).\n")
    A("### 6.3. Frontend (`frontend/.env.example`, biến build của Vite)\n")
    A(tbl(["Biến", "Ý nghĩa", "Trạng thái"], [
        ["`VITE_API_URL`", "Local: `http://localhost:5000/api/v1`; production cùng domain: `/api/v1`", "Có"],
        ["`VITE_GOOGLE_CLIENT_ID`", "Google client id (công khai)", "Có"],
        ["`VITE_HUB_URL`", "Đường dẫn SignalR; production `/api/v1/hubs/notifications`", "Mới"],
    ]))
    A("Biến `VITE_*` được nhúng lúc build: truyền bằng `build.args` của Docker, không phải lúc chạy.\n")
    A("### 6.4. AI-Service (`ai-service/.env.example`)\n")
    A(tbl(["Biến", "Ý nghĩa", "Trạng thái"], [
        ["`GEMINI_API_KEY`", "Khóa Gemini", "Có"],
        ["`QDRANT_URL`", "`http://qdrant:6333` (trong Compose)", "Có"],
        ["`INTERNAL_API_KEY`", "Khóa nội bộ, so khớp header của Backend", "Có"],
        ["`GEMINI_MODEL`", "Mã model Gemini (Gemini 3.8 Flash theo sơ đồ; **mã chính xác cần xác nhận**)", "Mới"],
        ["`EMBEDDING_MODEL`, `EMBEDDING_DIMENSIONS`", "Model và số chiều embedding (cần xác nhận khi code)", "Mới"],
        ["`QDRANT_API_KEY`", "Để trống ở local; đặt khi Qdrant bật khóa", "Mới"],
        ["`QDRANT_COLLECTION`", "Tên collection (đề xuất `smartojt_knowledge`)", "Mới"],
        ["`PORT`", "Cổng lắng nghe (8000)", "Mới"],
    ]))
    A("Ngưỡng và timeout AI (`RAG_MIN_SIMILARITY_SCORE`, `AI_CALL_TIMEOUT_SECONDS`, `NL_RESCHEDULE_TOP_K`) do Backend đọc từ `SystemConfig` và truyền kèm yêu cầu, không đặt ở env của AI-Service.\n")

    # ---------------- 7
    A("## 7. Docker Compose\n")
    A("Mở rộng `docker-compose.yml` thật của repo (hiện có `sqlserver`, `redis`, `qdrant`; ba dịch vụ ứng dụng đang để chú thích) thành bản production có `backend`, `ai-service`, `frontend`, `caddy`. "
      "Chỉ Caddy công khai cổng 80/443; SQL Server, Redis, Qdrant, Backend, AI-Service không publish cổng ra Internet.\n")
    A(code('''
# docker-compose.yml (production, de xuat). Local: giu cac cong 1433/6379/6333 nhu ban hien tai.
services:
  sqlserver:
    image: mcr.microsoft.com/mssql/server:2022-latest
    environment: { ACCEPT_EULA: "Y", MSSQL_SA_PASSWORD: "${SA_PASSWORD}" }
    volumes: [sqldata:/var/opt/mssql]
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "/opt/mssql-tools18/bin/sqlcmd -C -S localhost -U sa -P \\"$$MSSQL_SA_PASSWORD\\" -Q 'SELECT 1' || exit 1"]
      interval: 10s
      retries: 10
  redis:
    image: redis:7
    command: ["redis-server", "--appendonly", "yes"]
    volumes: [redisdata:/data]
    restart: unless-stopped
  qdrant:
    image: qdrant/qdrant:v1.12.0          # ghim phien ban cu the khi trien khai
    volumes: [qdrantdata:/qdrant/storage]
    restart: unless-stopped
  ai-service:
    image: ${REGISTRY}/smartojt-ai-service:${IMAGE_TAG}
    build: ./ai-service
    env_file: .env
    environment: { QDRANT_URL: "http://qdrant:6333", PORT: "8000" }
    depends_on: [qdrant]
    restart: unless-stopped
  backend:
    image: ${REGISTRY}/smartojt-backend:${IMAGE_TAG}
    build: ./backend
    env_file: .env
    environment:
      ASPNETCORE_ENVIRONMENT: Production
      ConnectionStrings__Default: "Server=sqlserver;Database=SmartOjt;User Id=sa;Password=${SA_PASSWORD};TrustServerCertificate=True"
      Redis__ConnectionString: "redis:6379"
      Jwt__Secret: "${JWT_SECRET}"
      Google__ClientId: "${GOOGLE_CLIENT_ID}"
      AiService__Url: "http://ai-service:8000"
      AiService__InternalApiKey: "${INTERNAL_API_KEY}"
      Cloudinary__Url: "${CLOUDINARY_URL}"
      Smtp__User: "${SMTP_USER}"
      Smtp__Password: "${SMTP_PASSWORD}"
      Cors__AllowedOrigins: "https://${DOMAIN}"
      Seed__AdminEmail: "${SEED_ADMIN_EMAIL}"
    depends_on:
      sqlserver: { condition: service_healthy }
      redis: { condition: service_started }
      ai-service: { condition: service_started }
    restart: unless-stopped
  frontend:
    image: ${REGISTRY}/smartojt-frontend:${IMAGE_TAG}
    build:
      context: ./frontend
      args: { VITE_API_URL: "/api/v1", VITE_GOOGLE_CLIENT_ID: "${GOOGLE_CLIENT_ID}" }
    restart: unless-stopped
  caddy:
    image: caddy:2
    ports: ["80:80", "443:443"]
    environment: { DOMAIN: "${DOMAIN}", ACME_EMAIL: "${ACME_EMAIL}" }
    volumes:
      - ./deploy/Caddyfile:/etc/caddy/Caddyfile:ro
      - caddydata:/data
      - caddyconfig:/config
    depends_on: [backend, frontend]
    restart: unless-stopped
volumes: { sqldata: {}, redisdata: {}, qdrantdata: {}, caddydata: {}, caddyconfig: {} }
''', "yaml"))
    A("- Backend: Dockerfile nhiều tầng (`sdk` → `aspnet`), chạy không root, `HEALTHCHECK` gọi `/health` (kiểm SQL Server và Redis; AI-Service lỗi chỉ cảnh báo, không làm sập vì BR-AI-FLB-001). Endpoint `/health` là **đề xuất**, cần có trong `SmartOjt.API`.\n"
      "- AI-Service: `/health` trả 200 khi tiến trình sống và nêu trạng thái Qdrant/Gemini trong thân phản hồi (đề xuất).\n"
      "- Migration EF Core: chạy bằng bước riêng khi deploy (`dotnet ef database update` hoặc lệnh migrate khi khởi động có kiểm soát), **sao lưu trước** mỗi lần migrate.\n"
      "- Nạp kho tri thức lần đầu: Admin tải tài liệu qua FN-ADM-22 hoặc chạy `ai-service/scripts/ingest_knowledge.py`.\n")

    # ---------------- 8
    A("## 8. CI/CD (GitHub Actions)\n")
    A(tbl(["Thành phần", "Khi mở PR", "Khi merge vào `main`", "Khi gắn tag `v*`"], [
        ["Backend", "`dotnet restore/build/test` (xUnit: Rules BR-01…10, state machine), `dotnet format --verify-no-changes`", "Build và đẩy ảnh `smartojt-backend` lên GHCR", "Deploy production qua SSH (duyệt thủ công bằng GitHub Environment)"],
        ["Frontend", "`npm ci`, tạo kiểu từ `08. OpenAPI` rồi kiểm không đổi, `tsc --noEmit`, `eslint`, `vitest`, `npm run build`", "Build và đẩy ảnh `smartojt-frontend`", "Deploy cùng đợt"],
        ["AI-Service", "`ruff`, `pytest -q` (golden set không gọi Gemini thật)", "Build và đẩy ảnh `smartojt-ai-service`", "Deploy cùng đợt"],
    ]))
    A("Bảo vệ nhánh `main`: 1 review và CI xanh. Bí mật ở GitHub Secrets / Environment `production`: `SSH_HOST`, `SSH_USER`, `SSH_KEY`, các biến trong mục 6 chỉ nằm trên VPS (`.env`), không đưa vào workflow.\n")
    A(code('''
# .github/workflows/deploy.yml (de xuat)
name: build-and-deploy
on:
  push: { branches: [main], tags: ["v*"] }
env:
  REGISTRY: ghcr.io/${{ github.repository_owner }}
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with: { dotnet-version: "8.0.x" }
      - run: dotnet test backend/SmartOjt.sln --configuration Release
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: npm ci && npm run build
        working-directory: frontend
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r requirements.txt && pytest -q
        working-directory: ai-service
  push-images:
    needs: test
    runs-on: ubuntu-latest
    permissions: { contents: read, packages: write }
    strategy:
      matrix: { svc: [backend, frontend, ai-service] }
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
      - uses: docker/build-push-action@v6
        with:
          context: ${{ matrix.svc }}
          push: true
          tags: ${{ env.REGISTRY }}/smartojt-${{ matrix.svc }}:${{ github.sha }}
  deploy:
    if: startsWith(github.ref, 'refs/tags/v')
    needs: push-images
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.SSH_HOST }}
          username: ${{ secrets.SSH_USER }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /opt/smartojt
            export IMAGE_TAG=${{ github.sha }}
            docker compose pull
            docker compose up -d
            docker image prune -f
''', "yaml"))

    # ---------------- 9
    A("## 9. Triển khai trên 1 VPS bằng Docker Compose và Caddy\n")
    A("Theo DOC-04 và skill `docker-deploy-caddy`: Caddy nhận HTTPS (cổng 443, chứng chỉ Let's Encrypt tự cấp và gia hạn), chuyển HTTP vào container qua mạng Docker nội bộ.\n")
    A(code('''
 Trinh duyet --HTTPS 443--> CADDY --/api/*, /hubs/*--> backend:8080 --> sqlserver, redis, ai-service --> qdrant
                              \\--- /* -------------> frontend:80 (SPA, rewrite ve index.html)
''', ""))
    A(tbl(["Bước", "Việc", "Kiểm sau triển khai"], [
        ["1", "Tạo VPS, IP tĩnh, mở cổng 80/443, trỏ DNS `A` của `DOMAIN` về VPS; cài Docker và plugin Compose", "`docker compose version`; `dig <DOMAIN>` đúng IP"],
        ["2", "Sao chép `docker-compose.yml`, `deploy/Caddyfile`, tạo `.env` từ `.env.example` (điền khóa thật, đổi `SA_PASSWORD`)", "`docker compose config` không lỗi"],
        ["3", "`docker compose up -d`; migration EF Core; seed Admin đầu tiên (`Seed__AdminEmail`) và danh mục", "28 bảng; `/health` 200"],
        ["4", "Cấu hình Google OAuth: thêm `https://<DOMAIN>` vào Authorized origins", "Đăng nhập Google thật thành công"],
        ["5", "Admin nhập danh sách FAP giả lập để cấp FEID (FN-ADM-17) và nạp tài liệu RAG (FN-ADM-22)", "SV đăng nhập FEID, bị buộc đổi mật khẩu; chat trả nguồn"],
    ]))
    A("**Caddyfile mẫu** (`deploy/Caddyfile`):\n")
    A(code('''
{
    email {$ACME_EMAIL}
}

{$DOMAIN} {
    encode zstd gzip

    handle /api/* {
        reverse_proxy backend:8080
    }

    # Ban ghi chinh thuc cua hub la /api/v1/hubs/notifications (da nam trong /api/*).
    # Giu /hubs/* neu nhom doi sang tien to rieng; Caddy tu nang cap WebSocket.
    handle /hubs/* {
        reverse_proxy backend:8080
    }

    handle {
        reverse_proxy frontend:80
    }

    header {
        Strict-Transport-Security "max-age=31536000"
        X-Content-Type-Options nosniff
    }
}
''', "caddyfile"))
    A("Lệnh quản trị nhanh: nạp lại cấu hình `docker compose exec caddy caddy reload --config /etc/caddy/Caddyfile`; xem log `docker compose logs -f caddy`.\n")
    A("### 9.1. Cookie và CORS (cùng domain qua Caddy)\n")
    A("Frontend, `/api` và `/hubs` cùng một origin `https://<DOMAIN>` nên **không phát sinh CORS** trong production và refresh token dùng cookie `HttpOnly; Secure; SameSite=Lax` (hoặc `Strict`), "
      "Frontend gọi với `withCredentials=true` chỉ cần cho `/api/v1/auth/refresh`. CORS chỉ bật cho môi trường `local` (Vite `http://localhost:5173` gọi Backend `http://localhost:5000`): "
      "`Cors__AllowedOrigins` là danh sách miền cụ thể kèm `AllowCredentials`, cookie `SameSite=Lax` hoạt động vì `localhost` cùng site. Backend cần `ForwardedHeaders` để nhận đúng scheme `https` từ Caddy (cờ `Secure` của cookie).\n")

    # ---------------- 10
    A("## 10. Vận hành\n")
    A("- **Log:** Serilog JSON ra stdout, Docker `json-file` giới hạn `max-size`/`max-file`; có `CorrelationId` xuyên Backend → AI-Service; **không ghi** mật khẩu, token, nội dung CV chưa che PII. Xem log: `docker compose logs -f backend`.\n"
      "- **Sao lưu SQL Server:** `BACKUP DATABASE` hằng ngày (cron trên VPS, `sqlcmd` trong container) vào volume riêng và **sao chép ra ngoài VPS**, giữ 7 bản; sao lưu thêm trước mỗi lần deploy có migration; thử khôi phục một lần trước buổi bảo vệ.\n"
      "- **Qdrant:** snapshot trước demo; kho tri thức tái tạo được từ `KnowledgeDocument` và `ai-service/data/knowledge`. **Redis:** AOF bật nhưng không bắt buộc sao lưu (mất chỉ buộc đăng nhập lại).\n"
      "- **Health check:** Backend `/health` (SQL Server, Redis), AI-Service `/health` (Qdrant, Gemini), Docker `healthcheck` cho SQL Server; kiểm tra uptime ngoài vào `https://<DOMAIN>/health` (đề xuất định tuyến `/health` qua Caddy).\n"
      "- **Sự cố AI/Qdrant:** Backend trả `ERR_AI_UNAVAILABLE` hoặc `ERR_AI_SERVICE_FALLBACK_ACTIVE`, luồng nghiệp vụ lõi không gián đoạn (BR-AI-FLB-001); khởi động lại `ai-service`/`qdrant` rồi kiểm tra chat mẫu.\n"
      "- **Xoay khóa:** đổi `JWT_SECRET` (buộc đăng nhập lại), `INTERNAL_API_KEY` (đổi đồng thời ở Backend và AI-Service), `GEMINI_API_KEY`, mật khẩu ứng dụng Gmail; cập nhật `.env` rồi `docker compose up -d`.\n"
      "- **Phát hành:** đóng băng tính năng → tag `v1.0.0` → deploy → kiểm tra luồng demo → đóng băng.\n")

    # ---------------- 11
    A("## 11. Quyết định kiến trúc đã chốt\n")
    A("### 11.1. Quyết định tài liệu (DOC-01…09)\n")
    A(tbl(["Mã", "Quyết định", "Ảnh hưởng tới kiến trúc"], [
        ["DOC-01", "Phạm vi = Must + Should; Could (UC-26 GitHub Verification) sang Phase 2", "FN-AI-11 ngoài MVP; không dựng hạ tầng riêng"],
        ["DOC-02", "Hạ tầng ngoài theo System Architecture: Google OAuth, Cloudinary, Gmail SMTP, FAP giả lập, Gemini; thông báo in-app qua SignalR; bỏ FCM, Resend, Object Storage chung", "Mục 1.1, 1.2"],
        ["DOC-03", "Đăng nhập Google + FEID nội bộ (Admin cấp, BCrypt, đổi mật khẩu lần đầu, không tự đăng ký)", "Mục 2.2 (`MustChangePassword`), 3.1, 3.8"],
        ["DOC-04", "Triển khai 1 VPS + Docker Compose + Caddy (HTTPS tự động)", "Mục 7, 9"],
        ["DOC-05", "File 06 sinh lại từ `model_data.py`", "Nguồn dữ liệu duy nhất cho tên bảng/cột trong tài liệu này"],
        ["DOC-06", "Làm tuần tự có cổng duyệt, dựng catalog dùng chung trước", "Danh sách FN-SYS, route lấy từ `master_spec`"],
        ["DOC-07", "File 10 tiếng Anh; 02–09 tiếng Việt, ID giữ nguyên", "Tên mã lỗi, route, FN giữ tiếng Anh"],
        ["DOC-08", "Hình mockup UI là khung chữ, thay bằng ảnh thật sau khi code", "Không ảnh hưởng 05"],
        ["DOC-09", "Mã UC giữ số của diagram: `UC-01…UC-43`", "Truy vết FN ↔ UC"],
    ]))
    A("### 11.2. Quy tắc kiến trúc (plan/6) và quyết định dữ liệu (plan/4)\n")
    A(tbl(["Quy tắc / quyết định", "Nội dung", "Hệ quả"], [
        ["plan/6 NT1", "Mỗi layer kiến trúc một thư mục gốc: `frontend/`, `backend/`, `ai-service/`", "Mỗi thư mục có Dockerfile, `.env.example`, README"],
        ["plan/6 NT2", "Tổ chức theo nghiệp vụ (feature), không theo loại file", "Mục 2.3"],
        ["plan/6 NT3", "Backend là nơi duy nhất ghi SQL Server; AI-Service không đụng SQL", "AI-Service chỉ nhận dữ liệu qua yêu cầu, lưu `AiAnalysis` ở Backend"],
        ["plan/6 NT4", "Luật nghiệp vụ nằm ở Backend (BLL: Rules, StateMachines)", "Mục 2.1, 3.2–3.4"],
        ["plan/6 NT5", "Mỗi thư mục chạy, test, deploy độc lập", "Mục 7, 8"],
        ["plan/6 NT6", "Gọn cho nhóm sinh viên: 1 solution .NET, 1 app React, 1 service Python", "Không tách microservice thêm; job nền trong process API"],
        ["plan/6 mục 7", "REST `/api/v1`, OpenAPI `/swagger`; kiểu Frontend sinh từ OpenAPI; AI-Service chỉ nhận từ Backend", "Mục 2.3, 3.6"],
        ["plan/6 mục 9 (Q3)", "Frontend gọi AI qua Backend (một cổng, dễ phân quyền, cache Redis)", "BR-AUTH-006"],
        ["D1 (plan/4)", "Offer giữ chỗ khi OFFERED; chỉ tiêu còn lại tính từ COUNT, không lưu bộ đếm; Accept/Offer khóa dòng `JobPosting`", "Mục 3.4"],
        ["D2 (plan/4)", "`TermEnrollment` giữ đơn đã chốt, duy nhất theo (SV, kỳ)", "Mục 3.4"],
        ["D3 (plan/4)", "Số đơn nộp đồng thời nằm ở `TermSetting`, schema không đổi", "Mục 3.2"],
        ["D4 (plan/4)", "Người phỏng vấn là `OrganizationMember`, nối M:N với `Interview`", "Mục 3.3"],
        ["D6 (plan/4)", "CV xóa mềm, đơn trỏ đúng bản CV đã nộp", "Mục 3.5"],
        ["D8, D9 (plan/4)", "`ChatMessage` có trạng thái chuyển QHDN; `Notification` có kênh và `Deduplication_Key`", "Mục 3.7, 4.1"],
        ["D10 (plan/4)", "Admin duyệt tin mặc định (`POSTING_REQUIRES_ADMIN_APPROVAL = true`)", "Không đổi schema"],
        ["D12 (plan/4)", "Không lưu CV đã che PII trong DB; chỉ lưu `Vector_Point_ID` và kết quả `AiAnalysis`", "Mục 3.5, 3.6"],
        ["D13 (plan/4)", "Tham số toàn cục ở `SystemConfig`, theo kỳ ở `TermSetting`", "Mục 6.2"],
    ]))
    A("### 11.3. Vấn đề còn mở (Open Issues)\n")
    A(tbl(["#", "Vấn đề", "Phương án đề xuất", "Cần chốt với"], [
        ["1", "Gemini gọi qua **Gemini API** (khóa API) hay **Vertex AI** (tài khoản dịch vụ GCP); sơ đồ ghi \"Gemini API\", ảnh mẫu cũ dùng Vertex AI", "Gemini API (đơn giản, một khóa `GEMINI_API_KEY`); chỉ `clients/llm.py` biết nhà cung cấp nên đổi sang Vertex AI chỉ sửa một file", "Nhóm"],
        ["2", "Job nền: `HostedService` thuần hay `Hangfire` (có dashboard, retry, lưu job vào SQL)", "`HostedService` + `PeriodicTimer` (nhẹ, không thêm bảng); các job đã idempotent nhờ `Deduplication_Key`. Dùng `Hangfire` nếu cần dashboard demo hoặc nhân bản Backend", "Nhóm"],
        ["3", "Khóa chu kỳ quét cho FN-SYS-03, FN-SYS-04, FN-SYS-05 chưa có trong Phụ lục A", "Thêm `JOB_REMINDER_INTERVAL_MINUTES`, `JOB_NO_RESPONSE_INTERVAL_HOURS`, `JOB_NOTIFICATION_DISPATCH_INTERVAL_SECONDS` vào `appendix_data_01.py` (cần agent phụ trách 01)", "Tech Lead"],
        ["4", "Tên header khóa nội bộ: BR-AUTH-006 ghi `X-Internal-Key`, `.env.example` đặt tên biến `INTERNAL_API_KEY`", "Dùng header `X-Internal-Key`, giá trị lấy từ `INTERNAL_API_KEY`; thống nhất ở 07/08", "Tech Lead"],
        ["5", "Route SignalR: catalog ghi `/api/v1/hubs/notifications`, yêu cầu triển khai nêu `/hubs`", "Giữ route trong catalog; Caddy vẫn có `handle /hubs/*` dự phòng", "Tech Lead"],
        ["6", "Mã model Gemini 3.8 Flash và model embedding, số chiều vector", "Xác nhận khi code `clients/llm.py` và `embedding.py`", "AI-Service"],
        ["7", "Đường tải CV: FN-PROF-03 nhận multipart qua Backend; sơ đồ ghi \"Browser direct\" cho Cloudinary", "Tải lên qua Backend (kiểm tra và che PII được tập trung); tải xuống trực tiếp bằng signed URL", "Nhóm"],
        ["8", "Cache AI có tính vào hạn mức `RATE_LIMIT_AI_PER_DAY` hay không", "Cache hit không tính hạn mức", "Nhóm, P. QHDN"],
        ["9", "Có dựng `staging` riêng không; dung lượng VPS thực tế", "Bắt đầu 1 VPS, `staging` tùy chọn theo tên miền phụ", "Nhóm"],
    ]))
    A("### 11.4. Nội dung cần bổ sung\n")
    A("- Ảnh hoặc sơ đồ triển khai (deployment diagram) chưa có; mục 9 hiện dùng sơ đồ chữ.\n"
      "- Tên miền thật, IP VPS, nhà cung cấp VPS và dung lượng chưa được nhóm cung cấp (dùng `<DOMAIN>`).\n"
      "- Tệp `deploy/Caddyfile`, `.github/workflows/deploy.yml`, Dockerfile của ba dịch vụ và endpoint `/health` chưa tồn tại trong repo (các khối mã là đề xuất).\n"
      "- Khóa Redis mục 4 và chu kỳ quét job (Open Issue 3) cần Tech Lead chốt trước khi code.\n"
      "- Phiên bản ghim của `qdrant/qdrant` và `caddy` cần xác nhận khi triển khai thật.\n")
    return "\n".join(md)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        png, size = make_png(tmp)
        md_text = build_md(png, size)
        md_path = os.path.join(tmp, "05.md")
        with open(md_path, "w", encoding="utf-8") as fh:
            fh.write(md_text)
        subprocess.run(["pandoc", "-f", "markdown", "-t", "docx", "--reference-doc=" + TEMPLATE, "-o", OUT, md_path],
                       check=True, cwd=tmp)
    fix_page()
    for n in NOTES:
        print("NOTE:", n)
    print("OK ->", OUT)


def fix_page():
    import docx
    from docx.enum.section import WD_ORIENT
    tpl = docx.Document(TEMPLATE).sections[0]
    d = docx.Document(OUT)
    for s in d.sections:
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = tpl.page_width, tpl.page_height
        s.left_margin, s.right_margin = tpl.left_margin, tpl.right_margin
        s.top_margin, s.bottom_margin = tpl.top_margin, tpl.bottom_margin
        s.header_distance, s.footer_distance = tpl.header_distance, tpl.footer_distance
    d.save(OUT)


if __name__ == "__main__":
    main()
