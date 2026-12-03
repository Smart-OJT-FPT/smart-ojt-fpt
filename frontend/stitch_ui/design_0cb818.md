# SmartOJT — Google Stitch UI Design System & 32-Screen Specification

> **Phiên bản:** 1.0 · **Ngày lập:** 02/12/2026 · **Dự án:** SmartOJT Core Platform (FPTU HCM OJT Management & AI-Assisted Placement System)  
> **Đội ngũ:** Nhóm 2 · VETERAN (AI Modern — Fall 2026)  
> **Nguồn sự thật đồng bộ:** `docs/9. UI Screen Specification.docx` (`SCR-01`..`SCR-32`), `docs/01. Business Rules.docx` (78 BR, Phụ lục A–D), `docs/02. Use Case Specification.docx` (`UC-01`..`UC-43`), `docs/03. Functional Requirements.docx` (`FN-*`), `docs/07. API Specification.docx`, `docs/08. OpenAPI Specification.yaml`, `plan/6. Sourcecode Structure/README.md`.  
> **Tham chiếu thẩm mỹ trực tiếp:** `https://aithucchien.learnharness.org` · `https://voting-veteran.vercel.app` · Hệ thống Header/Login tối giản & Bộ nhận diện chính thức **FPT Education / FPT University**.

---

## MỤC LỤC NHANH

1. [Phần 1 — Hệ thống Thiết kế Google Stitch (`DESIGN.md` Core)](#phần-1--hệ-thống-thiết-kế-google-stitch-designmd-core)
2. [Phần 2 — Kiến trúc Khung Giao diện (App Shells) & Header Chuẩn](#phần-2--kiến-trúc-khung-giao-diện-app-shells--header-chuẩn)
3. [Phần 3 — Quy chuẩn Trạng thái, Responsive & Ma trận Mã lỗi UI](#phần-3--quy-chuẩn-trạng-thái-responsive--ma-trận-mã-lỗi-ui)
4. [Phần 4 — Đặc tả Chi tiết 32 Màn hình & Prompt Stitch (`SCR-01`..`SCR-32`)](#phần-4--đặc-tả-chi-tiết-32-màn-hình--prompt-stitch-scr-01scr-32)
   - [4.1 Nhóm Xác thực & Đăng ký Đơn vị (`SCR-01`, `SCR-02`, `SCR-14`)](#41-nhóm-xác-thực--đăng-ký-đơn-vị-scr-01-scr-02-scr-14)
   - [4.2 Cổng Sinh viên — Student Portal (`SCR-03`..`SCR-13`)](#42-cổng-sinh-viên--student-portal-scr-03scr-13)
   - [4.3 Cổng Đơn vị tiếp nhận — Recruiter Portal (`SCR-15`..`SCR-21`)](#43-cổng-đơn-vị-tiếp-nhận--recruiter-portal-scr-15scr-21)
   - [4.4 Cổng Quản trị viên P. QHDN — Admin Portal (`SCR-22`..`SCR-32`)](#44-cổng-quản-trị-viên-p-qhdn--admin-portal-scr-22scr-32)

---

## PHẦN 1 — HỆ THỐNG THIẾT KẾ GOOGLE STITCH (`DESIGN.md` CORE)

### 1.1. Visual Theme, Atmosphere & Nguyên tắc Vàng

- **Triết lý không gian (Atmosphere):** Giao diện học thuật – doanh nghiệp ấm áp, sáng sủa, sạch sẽ và đáng tin cậy như một cổng dịch vụ sinh viên thế hệ mới của Đại học FPT. Lấy cảm hứng trực tiếp từ nền kem ấm (`#FFFCF9`) của `aithucchien.learnharness.org` kết hợp sự gãy gọn, tương phản cao trên nền trắng tinh (`#FFFFFF`) và cam FPT nhẹ nhàng (`#F37021` / `#F7863B`) của `voting-veteran.vercel.app`.
- **Chỉ số thẩm mỹ (Taste Calibration):**
  - **Density (Mật độ): 4 / 10** — Thoáng đãng, khoảng trắng rộng (`gap: 16px–24px`), ưu tiên khả năng quét mắt trong 3 giây.
  - **Variance (Biến thiên bố cục): 3 / 10** — Có cấu trúc, đối xứng hợp lý cho tác vụ quản trị/ứng tuyển, chia cột rõ ràng (`1/3 – 2/3` hoặc `55% – 45%` chỉ khi cần đối chiếu dữ liệu như `SCR-07`, `SCR-19`).
  - **Motion (Chuyển động): 4 / 10** — Phản hồi xúc giác nhẹ (`150ms–200ms cubic-bezier(0.22, 1, 0.36, 1)`), nhấn nút dịch chuyển nhẹ `-1px`, không hiệu ứng rườm rà.
- **Hai Nguyên tắc Bắt buộc (Hard Rules):**
  1. **KHÔNG nhồi nhét chữ vào UI (Anti-Text-Clutter):**
     - Tiêu đề trang tối đa 1 dòng; phụ đề tối đa 1 câu ngắn (`<= 12 từ`).
     - Mỗi thẻ danh sách (job card, interview card, offer card) chỉ hiển thị tối đa **3–4 mẩu thông tin cốt lõi** (Tiêu đề, Tên đơn vị/Trạng thái, Chỉ tiêu/Thời gian, 1–2 chip kỹ năng).
     - Không đưa đoạn văn bản giải thích dài dòng, không bảng hướng dẫn nhiều dòng, không text trang trí thừa vào màn hình thao tác.
     - Mọi quy tắc nghiệp vụ phức tạp (ví dụ BR-01 khi Accept Offer) chỉ hiển thị ngắn gọn trong Modal xác nhận ngay thời điểm người dùng bấm nút.
  2. **1 Màn hình = 1 Chức năng chính đúng đặc tả (Single-Responsibility Screen):**
     - Mỗi route trong `SCR-01`..`SCR-32` chỉ phục vụ đúng mục tiêu nghiệp vụ được gán trong `docs/9. UI Screen Specification.docx`.
     - Tuyệt đối không ghép chéo chức năng của màn khác (ví dụ: không nhồi form Đổi mật khẩu vào Login `SCR-01`; không nhồi Quản lý tin vào Hồ sơ đơn vị `SCR-15`; ẩn hoàn toàn khối GitHub Verification `FN-AI-11` trên `SCR-19` ở MVP).

---

### 1.2. Bảng màu Chuẩn hóa (Color Palette & Semantic Roles)

Kế thừa trực tiếp các biến CSS từ `aithucchien.learnharness.org` (`--space`, `--orange`, `--ink`, `--line`) và `voting-veteran.vercel.app` (`--bg`, `--surface`, `--accent`, `--fpt-*`, `--ok/warn/err`):

| Nhóm | Tên Token | Mã Hex / RGBA | Vai trò sử dụng |
|---|---|---|---|
| **Nền chính (Canvas)** | Warm Space Canvas | `#FFFCF9` | Nền trang chính (Auth, Student, Public) tạo cảm giác ấm áp, dịu mắt |
| **Nền phụ (App BG)** | Soft Neutral BG | `#FAFAFA` | Nền workspace danh sách/bảng (Recruiter, Admin) |
| **Bề mặt thẻ (Surface)** | Pure White | `#FFFFFF` | Nền Card, Modal, Topbar, Bảng dữ liệu, Ô nhập khi focus |
| **Bề mặt cấp 2** | Cool Tint Surface | `#F6F7F9` | Header bảng (`th`), nền ô tìm kiếm, khối metadata phụ |
| **Viền ấm (Warm Line)** | Warm Stone Border | `#ECE4DC` | Viền thẻ nổi bật, khung form đăng nhập, divider nhẹ |
| **Viền cấu trúc** | Hairline Gray | `#E7E9EE` | Viền bảng, viền Topbar (`1px`), đường phân cách danh sách |
| **Viền nhấn** | Steel Border | `#D8DCE3` | Viền input mặc định, đường kẻ dọc cạnh logo FPT |
| **Chữ chính (Ink)** | Deep Charcoal Ink | `#17141F` | Tiêu đề lớn (`H1`, `H2`), tên màn hình, số liệu KPI |
| **Chữ thân (Body Ink)** | Slate Ink | `#1F2937` | Nội dung văn bản chính, nhãn form, dữ liệu bảng |
| **Chữ phụ (Secondary)** | Slate Gray | `#4B5563` | Mô tả ngắn, nhãn phụ trong card |
| **Chữ mờ (Muted)** | Muted Steel | `#6B7280` | Placeholder, timestamp, nhãn cột bảng, breadcrumb |
| **Màu nhấn chính (Accent)** | **FPT Primary Orange** | `#F37021` | Nút hành động chính (CTA), trạng thái active, vòng focus ring, logo FPT (chữ P) |
| **Màu nhấn mềm** | Soft Warm Orange | `#F7863B` | Gradient đầu nút CTA (`#F9944F` -> `#F7863B`) hoặc hover pill |
| **Hover / Đậm** | Deep Burnt Orange | `#C2410C` | Chữ cam trên nền trắng/nhạt (tương phản `5.2:1` đạt WCAG AA), link |
| **Nền nhấn nhạt** | Warm Orange Tint | `#FFF4EC` | Nền pill menu đang chọn, nền card được chọn, banner AI gợi ý |
| **Nền nhấn vừa** | Soft Peach | `#FFEADB` | Highlight trích dẫn CV trên `PdfViewer`, badge kỹ năng nổi bật |
| **Viền nhấn** | Apricot Line | `#FFD9BF` | Viền thẻ cam nhạt, viền banner thông báo nổi bật |
| **Logo FPT (Cố định)** | FPT Blue / Green | `#0B5FB0` / `#1F9D48` | Chỉ dùng cho 3 dải màu logo FPT (`F` xanh dương, `P` cam, `T` xanh lá) |
| **Thành công (Success)** | Emerald OK | `#15803D` / `#ECFDF3` / `#BBF0CF` | Trạng thái `ACTIVE`, `APPROVED`, `PUBLISHED`, `CONFIRMED`, `ACCEPTED`, `PASSED` |
| **Cảnh báo (Warning)** | Amber Warn | `#92400E` / `#FFFBEB` / `#FDE68A` | Trạng thái `PENDING`, `PENDING_APPROVAL`, `RESCHEDULE_REQUESTED`, đếm ngược `< 24h` |
| **Lỗi / Nguy hiểm (Error)** | Crimson Error | `#B42318` / `#FEF3F2` / `#FECDCA` | Lỗi form Zod, `REJECTED`, `SUSPENDED`, `LOCKED`, `FAILED`, `EXPIRED`, `CANCELLED` |
| **Thông tin / Đang xử lý** | Royal Info | `#2563EB` / `#F1F6FF` / `#DBE7FF` | Trạng thái `SUBMITTED`, `UNDER_REVIEW`, `SHORTLISTED`, `INTERVIEW_SCHEDULED`, `OFFERED` |

> **Cấm tuyệt đối:** Không dùng đen tuyền `#000000`; không dùng tím neon / xanh lam phát sáng kiểu AI slop; không dùng gradient cầu vồng; không đổi sang Dark Mode mặc định.

---

### 1.3. Quy chuẩn Chữ viết (Typography Architecture — Bắt buộc `Arial`)

Theo yêu cầu bắt buộc của hệ thống, toàn bộ giao diện sử dụng font **`Arial`** làm font chủ đạo duy nhất cho UI:

- **Font Stack chính:** `font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;`
- **Font Stack kỹ thuật (chỉ cho mã code/MSSV/mã lỗi/JSON nếu cần):** `font-family: "Courier New", Consolas, monospace;`
- **Thang kích thước & Trọng số (Type Scale):**
  - **Page Title (`H1`):** `24px` – `28px` (`1.5rem–1.75rem`), `font-weight: 700` (Bold), `line-height: 1.2`, `letter-spacing: -0.015em`, màu `#17141F`.
  - **Section Heading (`H2`):** `18px` – `20px`, `font-weight: 700`, `line-height: 1.3`, màu `#17141F`.
  - **Card / Modal Title (`H3`):** `15px` – `16px`, `font-weight: 700`, `line-height: 1.35`, màu `#1F2937`.
  - **Body Text:** `14px` (table/dense form) đến `15px` (nội dung đọc), `font-weight: 400`, `line-height: 1.5`, tối đa `65ch`, màu `#1F2937` / `#4B5563`.
  - **Label & Table Header:** `12px` – `13px`, `font-weight: 700`, `line-height: 1.3`. Header bảng dùng chữ in hoa nhẹ (`text-transform: uppercase; letter-spacing: 0.04em; color: #6B7280`).
  - **Số liệu / Đồng hồ đếm ngược / Chỉ tiêu:** `Arial` với `font-variant-numeric: tabular-nums` để số không bị nhảy khi đếm ngược từng giây.
- **Cấm tuyệt đối:** Không dùng `Inter`, `Times New Roman`, `Georgia`, `Roboto` hay font viết tay/serif.

---

### 1.4. Logo & Nhận diện Thương hiệu FPT

- **Logo chính ở góc trái mọi Header và đầu thẻ Đăng nhập:**
  - Sử dụng file logo chính thức của trường từ repo (`present/1. website-present-introdcution/assets/logo-fpt.png` / đặt tại `frontend/public/logo-fpt.png`), gồm biểu tượng 3 khối nghiêng **F** (`#0B5FB0`), **P** (`#F37021`), **T** (`#1F9D48`) kèm chữ **FPT Education** / **FPT UNIVERSITY**.
  - Kích thước hiển thị:
    - Trong **Topbar**: chiều cao `34px–38px`, `object-fit: contain`, đi kèm vạch chia dọc `1px solid #D8DCE3` (cao `24px`) và tên nền tảng **`SmartOJT`** (`Arial Bold 16px`, màu `#17141F`, chữ `OJT` màu `#F37021`).
    - Trong **Card Đăng nhập (`SCR-01`) / Đổi mật khẩu (`SCR-02`)**: đặt logo FPT ở chính giữa phía trên tiêu đề (cao `42px`).
  - **Fallback SVG/CSS (theo `voting-veteran.vercel.app`):** Khi ảnh chưa tải, hiển thị 3 ô chữ nghiêng `-8deg` (`F` `#0B5FB0`, `P` `#F37021` nhô cao `-2px`, `T` `#1F9D48`) bằng `Arial Black / Arial Bold`.

---

### 1.5. Thành phần Giao diện Dùng chung (Core Components)

1. **Buttons (`Button`):**
   - Chiều cao chuẩn: `40px` (form/table action), `44px` (nút chính Auth/Mobile tap target), `34px` (nút nhỏ trong hàng bảng). Bo góc `10px` (hoặc `999px` pill cho nút Sign in ở header public).
   - **Primary:** Nền cam FPT `#F37021` (hover `#EF7424`), chữ trắng `#FFFFFF` (`Arial Bold 14px`), đổ bóng nhẹ `0 4px 12px -4px rgba(243, 112, 33, 0.45)`. Khi nhấn dịch `-1px` (`active:translate-y-[1px]`).
   - **Soft Accent:** Nền `#FFF4EC`, viền `1px solid #FFD9BF`, chữ `#C2410C` (`Arial Bold`). Dùng cho thao tác phụ quan trọng (ví dụ: `"Soát CV với AI"`).
   - **Outline / Ghost:** Nền `#FFFFFF`, viền `1px solid #D8DCE3`, chữ `#1F2937` (hover nền `#F6F7F9`).
   - **Google OAuth Button:** Nền `#FFFFFF`, viền `1px solid #D8DCE3`, cao `44px`, bo góc `10px`, logo Google G 4 màu căn trái icon + chữ `"Tiếp tục với Google"` (`Arial Bold 14px`, `#1F2937`).
   - **Danger:** Nền `#B42318` (cho xác nhận xóa/hủy/từ chối) hoặc Outline chữ `#B42318` viền `#FECDCA`.
2. **Cards (`Card`):**
   - Nền `#FFFFFF`, viền `1px solid #ECE4DC`, bo góc `16px`, padding `20px–24px`, đổ bóng khuếch tán `0 1px 2px rgba(16,24,40,0.04), 0 8px 24px -6px rgba(16,24,40,0.06)`.
   - Khi chọn card (ví dụ chọn CV, chọn nhóm/lựa chọn): viền `1.5px solid #F37021`, nền `#FFF4EC`, shadow `0 0 0 3px rgba(243,112,33,0.14)`.
3. **Inputs & Forms (`React Hook Form + Zod`):**
   - Nhãn (`label`) luôn nằm **trên** ô nhập (`Arial Bold 13px`, `#1F2937`), dấu sao đỏ `#B42318` cho trường bắt buộc.
   - Ô nhập cao `42px`, nền `#FFFFFF` (hoặc `#FCFAF8`), viền `1px solid #D8DCE3`, bo góc `10px`. Focus: viền `#F37021` + ring `0 0 0 3px #FFEADB`.
   - Lỗi Zod (`ERR_VALIDATION`): viền `#B42318`, thông báo lỗi nằm ngay dưới ô nhập (`12.5px`, `#B42318`), giữ nguyên dữ liệu người dùng đã gõ.
4. **Tables (`Table`):**
   - Bao bọc trong khung bo góc `14px`, viền `1px solid #E7E9EE`, nền `#FFFFFF`.
   - Header hàng đầu (`thead`): nền `#F6F7F9`, chữ `12px Arial Bold`, viết hoa, `#6B7280`, padding `12px 16px`.
   - Thân bảng (`tbody`): padding `12px 16px`, chỉ kẻ đường ngang `1px solid #E7E9EE`, không kẻ dọc; hover hàng đổi sang `#FFFCF9`.
5. **`StatusBadge`:**
   - Dạng pill bo tròn `999px`, padding `3px 10px`, `12px Arial Bold`, viền `1px solid`.
   - Ánh xạ màu đồng bộ 100% với Phụ lục B (`01. Business Rules.docx`):
     - **Xanh lá (`#15803D` / `#ECFDF3`):** `ACTIVE`, `APPROVED`, `PUBLISHED`, `CONFIRMED`, `ACCEPTED`, `INTERVIEWED_PASSED`, `PASSED`, `PLACED`, `COMPLETED`, `ANSWERED`, `HELPFUL`.
     - **Xanh dương (`#2563EB` / `#F1F6FF`):** `SUBMITTED`, `UNDER_REVIEW`, `SHORTLISTED`, `INTERVIEW_SCHEDULED`, `OFFERED`, `ELIGIBLE`, `PROPOSED`.
     - **Vàng hổ phách (`#92400E` / `#FFFBEB`):** `PENDING`, `PENDING_APPROVAL`, `RESCHEDULE_REQUESTED`, `AWAITING_ASSIGNMENT`.
     - **Đỏ (`#B42318` / `#FEF3F2`):** `REJECTED`, `SUSPENDED`, `LOCKED`, `INTERVIEWED_FAILED`, `FAILED`, `EXPIRED`, `CANCELLED`, `INELIGIBLE`, `NOT_CORRECT`.
     - **Xám trung tính (`#4B5563` / `#F6F7F9`):** `DRAFT`, `CLOSED`, `WITHDRAWN`, `VOIDED`, `DECLINED`.
6. **`CountdownTimer`:**
   - Hiển thị dạng pill (`12px–13px Arial Bold`, `tabular-nums`), kèm icon đồng hồ tối giản.
   - `> 24h`: nền `#F6F7F9`, chữ `#1F2937`. `<= 24h`: nền `#FFFBEB`, chữ `#92400E`. `<= 1h`: nền `#FEF3F2`, chữ `#B42318`. Hết hạn (`<= 0`): nhãn `"Đã hết hạn"` màu `#B42318`, vô hiệu nút thao tác.
7. **`PdfViewer` (trên `SCR-19`, xem nhanh trên `SCR-05`):**
   - Nhúng trình xem PDF theo `signedUrl` (`SIGNED_URL_TTL_SECONDS = 300s`). Hỗ trợ cuộn trang và tô sáng (`#FFEADB` viền `#F37021`) đoạn văn bản trích dẫn theo `Source_Page_Number` / offset từ AI Matching.
8. **Nhãn cảnh báo AI (BR-08 / BR-AI-HUM-001):**
   - Mọi màn hình có khối AI (`SCR-07`, `SCR-10`, `SCR-12`, `SCR-17`, `SCR-18`, `SCR-19`, `SCR-31`) hiển thị 1 dải pill/banner nhỏ gọn (tối đa 1 dòng): `"Gợi ý từ AI — Quyết định cuối cùng thuộc về con người"`. Khi AI lỗi `503`, đổi sang banner vàng nhạt: `"Trợ lý AI tạm gián đoạn — Bạn vẫn có thể thao tác thủ công bình thường"`.

---

## PHẦN 2 — KIẾN TRÚC KHUNG GIAO DIỆN (APP SHELLS) & HEADER CHUẨN

Lấy cảm hứng từ **Header trong suốt mờ của `voting-veteran.vercel.app`**, **Nút pill cam gọn gàng của `aithucchien.learnharness.org`** và **Thanh điều hướng 1 hàng phẳng của VeggieLife**, toàn bộ 32 màn hình chỉ dùng **2 loại khung (Shell)** thống nhất:

### 2.1. Auth / Public Shell (Áp dụng cho `SCR-01`, `SCR-02`, `SCR-14`)

- **Header tối giản (cao `64px`, nền `#FFFFFF`, viền dưới `1px solid #E7E9EE`):**
  - **Trái:** Logo FPT (`34px`) + dấu gạch dọc + chữ **`SmartOJT`**.
  - **Phải:** Tối đa 2 nút gọn:
    - Trên `SCR-01`: nút pill chuyển ngôn ngữ `VI / EN` (tùy chọn) hoặc link `"Hướng dẫn OJT"` (hoặc trống như `/lich/` của `aithucchien`).
    - Trên `SCR-02`: nút `"Đăng xuất"` (`FN-AUTH-04`).
    - Trên `SCR-14`: link `"Quay lại đăng nhập"` (`/login`).
- **Thân trang:** Nền `#FFFCF9` có quầng sáng cam rất nhẹ ở góc trên (`radial-gradient(900px 300px at 50% -10%, #FFF4EC, transparent 70%)`). Card chính căn giữa màn hình (`margin: 48px auto`).
- **Footer:** 1 dòng tối giản căn giữa: `© 2026 SmartOJT · FPT University HCM · Nhóm 2 VETERAN`.

### 2.2. Authenticated Workspace Shell (Áp dụng cho `STUDENT`, `RECRUITER`, `ADMIN`)

- **Sticky Topbar (cao `68px`, `position: sticky; top: 0; z-index: 30`):**
  - Nền `rgba(255, 255, 255, 0.88)` + `backdrop-filter: saturate(180%) blur(12px)` + viền dưới `1px solid #E7E9EE`.
  - Chứa trong container `max-width: 1280px` (Admin/Workspace rộng `1360px`), padding ngang `20px`.
  - **Cụm Trái (Brand):** Logo FPT (`34px`) + gạch dọc + **`SmartOJT`** + 1 pill vai trò nhỏ (`Sinh viên` / `Doanh nghiệp` / `P. QHDN`).
  - **Cụm Giữa (Single-Row Flat Pill Nav — học từ VeggieLife & `voting-veteran`):**
    - Tối đa **5–6 mục**, chữ `Arial 14px Semibold/Bold`, không icon rườm rà trên thanh menu chính.
    - Mục đang chọn (`active`): nền `#FFF4EC`, chữ `#C2410C`, bo góc `10px` (hoặc nền `#F37021`, chữ `#FFFFFF` nếu muốn nổi bật mạnh như VeggieLife; khuyến nghị `#FFF4EC` chữ `#C2410C` viền `#FFD9BF` để không tranh chấp với nút CTA chính trên trang).
    - Cấu trúc menu theo từng vai trò:
      - **Student (`STUDENT`):**
        1. `Tổng quan` (`/student` — `SCR-03`)
        2. `Tìm vị trí` (`/student/jobs` — `SCR-06`)
        3. `Đơn ứng tuyển` (`/student/applications` — `SCR-08`)
        4. `Phỏng vấn & Offer` (Dropdown gọn gồm `Lịch phỏng vấn` `/student/interviews` `SCR-10` và `Lời mời Offer` `/student/offers` `SCR-11`)
        5. `Hồ sơ & CV` (Dropdown gọn gồm `Hồ sơ cá nhân` `/student/profile` `SCR-04` và `Quản lý CV` `/student/cvs` `SCR-05`)
        6. `Chatbot OJT` (`/student/chatbot` — `SCR-12`)
      - **Recruiter (`RECRUITER`):**
        1. `Tin tuyển dụng` (`/recruiter/postings` — `SCR-16`)
        2. `Lịch phỏng vấn` (`/recruiter/interviews` — `SCR-20`)
        3. `Offer & Đã chốt` (`/recruiter/offers` — `SCR-21`)
        4. `Hồ sơ đơn vị` (`/recruiter/organization` — `SCR-15`)
      - **Admin (`ADMIN`):**
        1. `Tổng quan` (`/admin` — `SCR-22`)
        2. `Phê duyệt` (Dropdown: `Duyệt đơn vị` `/admin/organizations` `SCR-23` · `Duyệt tin tuyển dụng` `/admin/postings` `SCR-24`)
        3. `Kỳ & Sinh viên` (Dropdown: `Kỳ OJT & Tham số` `/admin/terms` `SCR-27` · `Nhập SV & Cấp FEID` `/admin/terms/:termId/eligible-students` `SCR-29` · `Xuất kết quả FAP` `/admin/terms/:termId/fap-exports` `SCR-32`)
        4. `AI & Thống kê` (Dropdown: `Tri thức RAG & Hỏi đáp` `/admin/knowledge-base` `SCR-30` · `Thiếu hụt kỹ năng` `/admin/skill-gap` `SCR-31`)
        5. `Hệ thống` (Dropdown: `Người dùng` `/admin/users` `SCR-25` · `Ngành & Kỹ năng` `/admin/catalogs` `SCR-26` · `Cấu hình` `/admin/system-config` `SCR-28`)
  - **Cụm Phải (Actions):**
    - Nút chuông thông báo (`SCR-13`, có chấm/số đỏ `#B42318` cập nhật real-time qua SignalR `FN-NOTI-03`; bấm mở popover 5 thông báo mới nhất + link `"Xem tất cả"` sang `/student/notifications` hoặc trang thông báo tương ứng).
    - Pill tài khoản: Avatar chữ cái đầu (nền `#FFF4EC`, chữ `#C2410C`) + tên hiển thị ngắn (`displayName`) + nút `"Đăng xuất"` trong menu thả xuống.
  - **Responsive Mobile (`< 768px`):** Cụm giữa thu gọn thành nút Hamburger mở Drawer trượt gọn từ bên phải, vẫn giữ Logo FPT ở trái và Chuông thông báo ở phải.

---

## PHẦN 3 — QUY CHUẨN TRẠNG THÁI, RESPONSIVE & MA TRẬN MÃ LỖI UI

### 3.1. Bốn Trạng thái Bắt buộc của Mọi Màn hình

1. **Loading State:** Dùng Skeleton shimmer màu `#F6F7F9` -> `#ECE4DC` khớp đúng hình dạng card/bảng/form (không dùng vòng xoay loading toàn trang che mất bố cục).
2. **Empty State:** Khung viền nét đứt `1px dashed #D8DCE3`, icon vector đơn sắc tối giản (`32px`, `#6B7280`), 1 tiêu đề ngắn + 1 nút CTA điều hướng (nếu có).
3. **Error State (Đồng bộ 100% mục 1.1 của `docs/9. UI Screen Specification.docx`):**

| Nhóm HTTP / Mã lỗi | Hành vi UI Bắt buộc |
|---|---|
| `400 ERR_VALIDATION` | Hiện lỗi đỏ `#B42318` ngay dưới từng trường từ `details[]`; giữ nguyên toàn bộ dữ liệu đã nhập. |
| `401 ERR_UNAUTHORIZED` / `ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED` | Interceptor tự gọi `POST /api/v1/auth/refresh` (`FN-AUTH-03`) đúng 1 lần; thất bại -> xóa phiên, về `/login`. Tại `/login`, hiện khung lỗi trực tiếp dưới form. |
| `403 ERR_AUTH_PASSWORD_CHANGE_REQUIRED` | Guard chuyển hướng lập tức sang `/change-password` (`SCR-02`). |
| `403 ERR_FORBIDDEN` / `ERR_AUTH_CROSS_TENANT_ACCESS` / `ERR_ORG_NOT_APPROVED` / `ERR_STU_NOT_ELIGIBLE_OJT` | Banner cảnh báo hoặc Toast với `message` từ server; vô hiệu nút bị khóa (ví dụ khóa nút Nộp đơn / Tạo tin), không tự chuyển trang. |
| `404 ERR_NOT_FOUND` | Khối trạng thái `"Không tìm thấy dữ liệu"` kèm nút quay lại danh sách. |
| `409` / `410` / `422` / `423` | `409`: Modal giải thích xung đột; `410` (`ERR_OFR_EXPIRED_OR_INACTIVE`): vô hiệu nút Accept/Decline, gắn badge `"Đã hết hạn"`; `422`/`423`: khung cảnh báo nổi bật `#FEF3F2` viền `#FECDCA`, khóa tạm nút gửi khi bị `423` kèm thời gian chờ. |
| `429 ERR_RATE_LIMITED` / `ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED` | Toast cảnh báo giới hạn tần suất / hết lượt AI trong ngày; tạm khóa nút gửi. |
| `500` / `502` / `503` | `500`: Toast `"Lỗi hệ thống, vui lòng thử lại"` + ghi `correlationId` vào console. `502`: Banner dịch vụ ngoài (Cloudinary/FAP) tạm gián đoạn + nút thử lại. `503` (AI): Banner vàng nhạt `"Trợ lý AI tạm gián đoạn"` + cho phép tiếp tục thao tác thủ công (`BR-AI-FLB-001`). |

### 3.2. Breakpoint Responsive Chuẩn

- **Desktop (`>= 1280px`):** Container `1280px`, grid 2–4 cột tùy màn hình, không cuộn ngang.
- **Tablet (`768px`–`1279px`):** Layout 2 cột thu gọn thành `1fr 1fr` hoặc xếp dọc cho các khối split (`SCR-07`, `SCR-19`), bảng nằm trong `.tbl-wrap { overflow-x: auto }`.
- **Mobile (`360px`–`767px`):** Toàn bộ grid sập về 1 cột (`1fr`), vùng chạm mọi nút/input tối thiểu `44px × 44px`, tuyệt đối không tràn ngang (`overflow-x: hidden`).

---

## PHẦN 4 — ĐẶC TẢ CHI TIẾT 32 MÀN HÌNH & PROMPT STITCH (`SCR-01`..`SCR-32`)

> **Cách dùng phần này với Google Stitch (`labs.google/stitch`):**  
> Bước 1: Nạp **Phần 1, 2, 3** làm ngữ cảnh thiết kế chung (`DESIGN.md`).  
> Bước 2: Copy khối **`Stitch Prompt`** của từng màn hình `SCR-XX` để sinh giao diện chuẩn xác từng trường dữ liệu, đúng 1 chức năng chính, không thừa chữ, font `Arial` và logo FPT.

---

### 4.1. Nhóm Xác thực & Đăng ký Đơn vị (`SCR-01`, `SCR-02`, `SCR-14`)

#### `SCR-01` — `auth/Login` (Đăng nhập)
- **Route:** `/login` · **Guard:** `PublicOnly` · **Use Cases:** `UC-01`, `UC-38`, `UC-39` · **APIs:** `POST /api/v1/auth/google` (`FN-AUTH-01`), `POST /api/v1/auth/feid/login` (`FN-AUTH-02`), `GET /api/v1/auth/me` (`FN-AUTH-06`).
- **1 Chức năng chính:** Xác thực người dùng vào hệ thống qua **2 chế độ tách biệt**: Google OAuth (cho Recruiter, Admin, Sinh viên `@fpt.edu.vn`) và FEID nội bộ (cho Sinh viên dùng MSSV + mật khẩu được cấp).
- **Bố cục không gian (học từ VeggieLife Login Screenshot 3 & `aithucchien.learnharness.org`):**
  - Auth Header tối giản: Logo FPT + `SmartOJT` ở trái, nút `VI / EN` ở phải.
  - Thân trang nền `#FFFCF9`: 1 Card trắng trung tâm (`max-width: 440px`, `padding: 32px`, `border-radius: 20px`, `border: 1px solid #ECE4DC`).
  - Đỉnh Card: Logo FPT (`40px`) căn giữa + tiêu đề `Đăng nhập SmartOJT` (`Arial Bold 22px`) + 1 dòng phụ mờ `"Cổng quản lý thực tập OJT — ĐH FPT"` (`13px`, `#6B7280`).
  - **Bộ chuyển Tab 2 lựa chọn (Segmented Control bo tròn `10px`, nền `#F6F7F9`):**
    - Tab 1: **`Google`** (Mặc định hoặc chuyển qua lại mượt) — 1 nút trắng nổi bật viền `#D8DCE3` có icon Google G 4 màu: `"Tiếp tục với Google"`, kèm 1 dòng gợi ý nhỏ `"Dành cho Doanh nghiệp, P. QHDN và Sinh viên (@fpt.edu.vn)"`.
    - Tab 2: **`FEID (Sinh viên)`** — Form Zod gồm 2 trường:
      - `username` (Label: `"Mã số sinh viên (MSSV)"`, placeholder `"VD: SE180001"`, bắt buộc `1..50` ký tự)
      - `password` (Label: `"Mật khẩu"`, input ẩn/hiện con mắt, bắt buộc)
      - Nút CTA cam FPT full-width: `"Đăng nhập"` (`44px`).
      - 1 dòng ghi chú mờ dưới nút: `"Tài khoản FEID do P. QHDN cấp qua email trường. Không hỗ trợ tự đăng ký."` (Cấm có link "Đăng ký" hoặc "Quên mật khẩu" tự phục vụ).
  - Khung lỗi inline ngay dưới form (`#FEF3F2`, `#B42318`) cho `401`, `403`, `423` (hiển thị bộ đếm thời gian khóa tạm khi sai quá `5` lần), `429`.
- **Điều hướng sau thành công:** `registrationRequired = true` -> `/register-organization` (`SCR-14`); `isPasswordChangeRequired = true` -> `/change-password` (`SCR-02`); còn lại -> `/student`, `/recruiter/postings`, `/admin`.
- **Stitch Prompt (`SCR-01`):**
```text
Design a clean, minimalist web login screen for "SmartOJT — FPT University OJT Portal" using Arial font throughout.
Canvas background: warm off-white #FFFCF9 with subtle top radial warm glow #FFF4EC.
Minimalist top bar (64px height, #FFFFFF, 1px bottom border #E7E9EE): left shows the official tri-color FPT Education logo (blue #0B5FB0, orange #F37021, green #1F9D48) + vertical divider + "SmartOJT" text; right shows a subtle "VI / EN" toggle pill.
Center of screen: single elevated white card (max-width 440px, 20px radius, 1px solid #ECE4DC, soft diffused shadow, 32px padding).
Inside card top: centered FPT logo (40px height), bold Arial heading "Đăng nhập SmartOJT" (#17141F), and one short muted subtitle "Cổng ứng tuyển & xác nhận vị trí OJT".
Below title: a clean 2-tab segmented switcher (#F6F7F9 background, active tab #FFFFFF pill with #17141F bold text):
- Tab 1 "Google": One full-width white button (44px height, 1px solid #D8DCE3, 10px radius) with Google G multicolor icon and label "Tiếp tục với Google", plus one concise muted helper line "Dành cho Doanh nghiệp, P. QHDN và Sinh viên (@fpt.edu.vn)".
- Tab 2 "FEID (Sinh viên)": Clean form with label above input — "Mã số sinh viên (MSSV)" (placeholder "VD: SE180001") and "Mật khẩu" (with eye toggle), followed by a full-width solid FPT Orange button (#F37021, white bold text "Đăng nhập", 44px height, 10px radius), and one quiet muted note below "Tài khoản FEID do P. QHDN cấp qua email trường". Do NOT add self-registration or forgot-password links.
Footer: single centered muted line "© 2026 SmartOJT · FPT University HCM". No text clutter, no emojis, no decorative illustrations covering text.
```

---

#### `SCR-02` — `auth/ChangePassword` (Đổi mật khẩu)
- **Route:** `/change-password` · **Guard:** `RequireAuth` (bắt buộc khi `isPasswordChangeRequired = true`) · **Use Cases:** `UC-41` · **APIs:** `POST /api/v1/auth/change-password` (`FN-AUTH-05`).
- **1 Chức năng chính:** Bắt buộc sinh viên FEID đổi mật khẩu khởi tạo sang mật khẩu mới đạt chuẩn `BR-AUTH-011` trước khi vào hệ thống.
- **Bố cục & Trường dữ liệu:**
  - Auth Header tối giản: Logo FPT + `"SmartOJT"` bên trái; nút `"Đăng xuất"` bên phải.
  - Card trung tâm (`max-width: 440px`) trên nền `#FFFCF9`:
    - Banner thông báo nhỏ màu cam nhạt `#FFF4EC` viền `#FFD9BF`: `"Vui lòng đổi mật khẩu lần đầu để tiếp tục."`
    - 3 trường form (nhãn trên, validate Zod dưới từng ô):
      1. `currentPassword` (`"Mật khẩu hiện tại"`)
      2. `newPassword` (`"Mật khẩu mới"`, gợi ý 1 dòng: `"Tối thiểu 8 ký tự, gồm ít nhất 1 chữ cái và 1 chữ số"`)
      3. `confirmNewPassword` (`"Xác nhận mật khẩu mới"`)
    - 1 nút CTA chính cam FPT `#F37021`: `"Cập nhật mật khẩu"`.
  - Lỗi riêng: `ERR_AUTH_CURRENT_PASSWORD_INCORRECT` (dưới `currentPassword`), `ERR_AUTH_WEAK_PASSWORD` (dưới `newPassword`), `ERR_FORBIDDEN` (tài khoản Google). Thành công: cập nhật JWT mới và chuyển về `/student`.
- **Stitch Prompt (`SCR-02`):**
```text
Design the mandatory first-time Change Password screen for SmartOJT using Arial font on warm canvas #FFFCF9.
Minimalist header (64px, #FFFFFF, 1px border #E7E9EE) with official FPT logo + "SmartOJT" on the left and a subtle outline "Đăng xuất" button on the right.
Centered single white card (440px width, 20px radius, 1px solid #ECE4DC, 32px padding):
- Top compact amber-orange notice pill (#FFF4EC, border #FFD9BF, text #C2410C): "Đổi mật khẩu lần đầu để kích hoạt tài khoản FEID".
- Heading "Đổi mật khẩu" (#17141F, 22px Arial Bold).
- 3 stacked password fields with eye-visibility icons and labels above: "Mật khẩu hiện tại", "Mật khẩu mới" (1-line hint: "Tối thiểu 8 ký tự, gồm chữ cái và chữ số"), "Xác nhận mật khẩu mới".
- One full-width FPT Orange primary CTA button (#F37021, 44px height): "Xác nhận đổi mật khẩu".
Keep layout airy, zero text walls, no emojis.
```

---

#### `SCR-14` — `recruiter/OrgRegister` (Đăng ký đơn vị tiếp nhận)
- **Route:** `/register-organization` · **Guard:** `PublicOnly` · **Use Cases:** `UC-38` · **APIs:** `POST /api/v1/organizations/registrations` (`FN-ORG-01`).
- **1 Chức năng chính:** Doanh nghiệp đăng nhập Google lần đầu điền hồ sơ đơn vị tiếp nhận để gửi yêu cầu Admin (`P. QHDN`) phê duyệt.
- **Bố cục & Trường dữ liệu:**
  - Auth Header tối giản + nút `"Quay lại đăng nhập"` bên phải.
  - Card trung tâm (`max-width: 640px`) trên nền `#FFFCF9`:
    - Chip thông tin email Google đã xác thực (chỉ đọc, nền `#F6F7F9`, vd: `hr@techcorp.vn`).
    - Form 2 cột gọn (mobile 1 cột):
      - `organizationName` (full-width, bắt buộc `2..200`)
      - `industryField` (`2..100`) | `websiteUrl` (tùy chọn, URL)
      - `addressText` (full-width, `5..300`)
      - `contactName` (`2..100`) | `jobTitle` (tùy chọn, `<= 100`)
      - `introductionText` (textarea 3 dòng gọn, tối đa `2000`)
    - Nút CTA cam FPT: `"Gửi đăng ký đơn vị"`.
    - Trạng thái sau khi gửi thành công: thay form bằng 1 thẻ xác nhận gọn (badge vàng `"Chờ phê duyệt — PENDING"`, 1 câu ngắn thông báo chờ Admin duyệt và nút `"Về trang đăng nhập"`).
- **Stitch Prompt (`SCR-14`):**
```text
Design the Organization Registration screen for SmartOJT (after first-time Google OAuth) using Arial font on #FFFCF9 canvas.
Minimalist header with FPT logo + "SmartOJT" left, "Quay lại đăng nhập" link right.
Centered white card (max-width 640px, 20px radius, 1px solid #ECE4DC, 32px padding):
- Header: "Đăng ký đơn vị tiếp nhận" (22px Arial Bold) + verified Google email pill (#F6F7F9, e.g., "Email Google: hr@company.vn").
- Clean 2-column form grid (16px gap, labels above inputs, required asterisks in #B42318):
  Row 1 (full): "Tên đơn vị tiếp nhận *"
  Row 2 (2 cols): "Lĩnh vực hoạt động *" | "Website (tùy chọn)"
  Row 3 (full): "Địa chỉ làm việc *"
  Row 4 (2 cols): "Người phụ trách *" | "Chức vụ"
  Row 5 (full): "Giới thiệu ngắn" (compact 3-row textarea)
- Bottom right primary FPT Orange button (#F37021, 44px): "Gửi đăng ký đơn vị".
Clean whitespace, zero dense instructions, no emojis.
```

---

### 4.2. Cổng Sinh viên — Student Portal (`SCR-03`..`SCR-13`)

#### `SCR-03` — `student/Dashboard` (Trang chủ sinh viên)
- **Route:** `/student` · **Guard:** `STUDENT` · **Use Cases:** `UC-07`, `UC-08`, `UC-09` · **APIs:** `FN-PROF-01`, `FN-APP-02`, `FN-INT-07`, `FN-OFR-03`.
- **1 Chức năng chính:** Tóm tắt nhanh 4 trạng thái cốt lõi trong kỳ OJT hiện tại của sinh viên để điều hướng đúng bước tiếp theo.
- **Bố cục không gian (`max-width: 1280px`):**
  - Header Workspace Sinh viên (Logo FPT + `SmartOJT`, menu phẳng `Tổng quan` đang active, chuông thông báo, avatar `MSSV`).
  - Dải tiêu đề gọn (1 dòng): `"Xin chào, Nguyễn Văn Minh Tâm (SE180001)"` + nút phụ `"Tìm vị trí OJT"` (`/student/jobs`).
  - **Hàng 1 — 4 Thẻ Tóm tắt (Grid 4 cột trên Desktop, 2 cột Tablet, 1 cột Mobile):**
    1. **Điều kiện OJT:** `StatusBadge` (`ELIGIBLE`/`ACTIVE`/`PLACED`/`INELIGIBLE`) + 1 dòng trạng thái Orientation (`Đã tham dự Orientation`).
    2. **Đơn đang xét:** Số lượng đơn (`tabular-nums`) + trạng thái đơn gần nhất + link `"Xem đơn"`.
    3. **Phỏng vấn sắp tới:** Ngày giờ `startsAt` + `interviewStatus` (`PROPOSED`/`CONFIRMED`) + link `"Chi tiết lịch"`.
    4. **Offer đang chờ:** Số Offer hiệu lực + `CountdownTimer` (`remainingSeconds`) + link `"Phản hồi ngay"`.
  - **Hàng 2 — Danh sách tóm tắt "Đơn ứng tuyển gần đây" (1 bảng gọn tối đa 5 dòng hoặc Empty State mời sang `/student/jobs`).**
- **Stitch Prompt (`SCR-03`):**
```text
Design the Student Dashboard screen for SmartOJT using Arial font and warm minimal palette (#FFFCF9 canvas, #FFFFFF cards, #F37021 FPT Orange accent).
Sticky translucent topbar (68px height, #FFFFFFE6, 1px bottom border #E7E9EE): left FPT logo + "SmartOJT"; center flat nav pills ("Tổng quan" active with #FFF4EC fill and #C2410C text, "Tìm vị trí", "Đơn ứng tuyển", "Phỏng vấn & Offer", "Hồ sơ & CV", "Chatbot OJT"); right Notification Bell with badge "2" and Student pill "SE180001".
Main area (max-width 1280px):
- Compact page header: H1 "Tổng quan kỳ OJT — FA26" on left, primary FPT Orange button "Tìm vị trí OJT" (#F37021) on right.
- 4-column summary KPI card grid (16px gap, white cards with 16px radius and 1px #ECE4DC border, max 3 data points per card):
  1. "Điều kiện OJT": Blue/Green StatusBadge "ELIGIBLE", text "Đã dự Orientation".
  2. "Đơn ứng tuyển": Big tabular number "1", badge "INTERVIEW_SCHEDULED", subtle link "Xem chi tiết".
  3. "Phỏng vấn sắp tới": Date "15/12 · 09:30", badge "CONFIRMED", company name.
  4. "Lời mời (Offer)": Tabular CountdownTimer pill "47:15:20", badge "OFFERED", link "Phản hồi ngay".
- Below: 1 clean recent-applications table card (max 4 columns: Vị trí, Đơn vị, Trạng thái, Cập nhật). Zero paragraphs, airy spacing, no emojis.
```

---

#### `SCR-04` — `student/Profile` (Hồ sơ cá nhân)
- **Route:** `/student/profile` · **Guard:** `STUDENT` · **Use Cases:** `UC-03` · **APIs:** `FN-PROF-01`, `FN-PROF-02`, `FN-ADM-08` (`majors`).
- **1 Chức năng chính:** Xem điều kiện OJT đồng bộ từ FAP (chỉ đọc) và cập nhật thông tin hồ sơ ứng tuyển cá nhân.
- **Bố cục & Trường dữ liệu (`max-width: 1040px`, 2 cột `1fr 2fr`):**
  - **Cột trái (Chỉ đọc từ FAP):** Thẻ thông tin định danh (`studentCode`, `fullName`, `email`, `enrollmentStatus` badge, `hasAttendedOrientation`, `eligibilityNote`, `eligibilitySyncedAt`). Có nhãn nhỏ `"Dữ liệu đồng bộ từ FAP — Chỉ đọc"`.
  - **Cột phải (Biểu mẫu cập nhật):**
    - `majorId` (Select danh mục ngành `Major` đang hoạt động, bắt buộc)
    - `gpaValue` (Số `0.00..4.00`) | `phoneNumber` (SĐT `<= 20` ký tự)
    - `languageProficiencyText` (VD: `IELTS 6.5 / JLPT N3`, `<= 200` ký tự)
    - `summaryText` (Textarea giới thiệu mục tiêu/năng lực, `<= 1000` ký tự)
    - 1 nút CTA cam FPT căn phải: `"Lưu hồ sơ"`.
- **Stitch Prompt (`SCR-04`):**
```text
Design the Student Profile screen for SmartOJT using Arial font and the unified Student topbar.
Container (max-width 1040px) on #FFFCF9 canvas with page title "Hồ sơ cá nhân".
2-column asymmetric grid (1fr left / 2fr right, 24px gap):
- Left read-only card (#FFFFFF, 16px radius, 1px #ECE4DC): Header "Điều kiện OJT (FAP)" with subtle lock tag "Chỉ đọc". Clean key-value rows: MSSV "SE180001", Họ tên, Email trường, Trạng thái kỳ (Green StatusBadge "ELIGIBLE"), Orientation ("Đã tham dự"), Đồng bộ lúc.
- Right editable form card (#FFFFFF, 16px radius): 2-column form fields with labels above:
  * "Ngành học *" (Select dropdown)
  * "GPA (Thang 4.0)" | "Số điện thoại"
  * "Trình độ ngoại ngữ" (full-width, placeholder "VD: IELTS 6.5 / JLPT N3")
  * "Tóm tắt mục tiêu & năng lực" (3-row textarea)
  * Bottom-right solid FPT Orange button "Lưu hồ sơ".
Clean whitespace, no clutter.
```

---

#### `SCR-05` — `student/CVs` (Quản lý CV)
- **Route:** `/student/cvs` · **Guard:** `STUDENT` · **Use Cases:** `UC-02` · **APIs:** `FN-PROF-03`, `FN-PROF-04`, `FN-PROF-05`, `FN-PROF-06`.
- **1 Chức năng chính:** Tải lên CV PDF đúng chuẩn (`<= 10MB`, tên tệp `MSSV_HỌ VÀ TÊN`), xem lại qua signed URL hoặc xóa mềm CV.
- **Bố cục (`max-width: 1080px`):**
  - **Khối 1 — Dropzone Tải CV gọn (cao ~140px):** Viền nét đứt `1.5px dashed #D8DCE3`, nền `#FFFFFF` (hover `#FFF4EC` viền `#F37021`), nút `"Chọn tệp PDF"`, 1 dòng quy ước rõ ràng: `"Chỉ nhận PDF <= 10 MB · Tên tệp chuẩn: MSSV_HỌ VÀ TÊN.pdf"` (`BR-STU-CV-001`, `BR-STU-CV-002`). Hiển thị khung lỗi `#FEF3F2` ngay dưới dropzone nếu sai `ERR_CV_INVALID_FILE_OR_NAME` (`422`).
  - **Khối 2 — Bảng danh sách CV đã tải (`items[]`):** Cột gọn: `Tên tệp CV` | `Dung lượng` | `Trạng thái chỉ mục AI` (`indexStatus`) | `Kỹ năng trích xuất` (`skills` chips, tối đa 3 chip + `+N`) | `Ngày tải` | `Thao tác` (`Xem PDF` mở tab mới qua signed URL, `Xóa` kèm modal xác nhận không ảnh hưởng đơn đã nộp).
- **Stitch Prompt (`SCR-05`):**
```text
Design the Student CV Management screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1080px) on #FFFCF9 canvas, page header "Quản lý CV".
Top block: Clean file upload dropzone card (#FFFFFF, 16px radius, 1.5px dashed #D8DCE3 border, 28px padding), centered upload icon, bold label "Kéo thả hoặc chọn tệp CV (PDF)", and one crisp muted rule line "Tối đa 10 MB · Tên tệp bắt buộc: MSSV_HỌ VÀ TÊN.pdf" + soft orange button "Chọn tệp".
Bottom block: White table card (#FFFFFF, 1px solid #E7E9EE, 14px radius) with columns: "Tên tệp", "Dung lượng", "Chỉ mục AI" (StatusBadge), "Kỹ năng trích xuất" (max 3 small neutral chips), "Ngày tải", "Thao tác" ("Xem PDF" outline button + "Xóa" subtle red text button).
Clean rows, 52px row height, zero clutter.
```

---

#### `SCR-06` — `student/JobSearch` (Tìm kiếm vị trí)
- **Route:** `/student/jobs` · **Guard:** `STUDENT` · **Use Cases:** `UC-04` · **APIs:** `FN-POST-01`, `FN-ADM-08` (`majors`, `skills`).
- **1 Chức năng chính:** Tìm kiếm và lọc danh sách vị trí tuyển dụng OJT đang mở trong kỳ, nhìn rõ chỉ tiêu còn lại và hạn nộp.
- **Bố cục (`max-width: 1280px`):**
  - **Thanh bộ lọc ngang 1 hàng gọn (Sticky hoặc đầu trang, nền `#FFFFFF`, viền `#ECE4DC`, bo `14px`):**
    - Input tìm kiếm `keyword` (tối đa `100` ký tự)
    - Select `majorId` (Ngành) | Select `skillId` (Kỹ năng) | Select `workMode` (`ONSITE | HYBRID | ONLINE`)
    - 2 chip toggle gọn: `Có trợ cấp` (`hasAllowance`) · `Còn chỉ tiêu` (`onlyRemainingQuota`) + nút `"Xóa lọc"`.
  - **Lưới thẻ vị trí 2 cột (`grid-template-columns: repeat(2, 1fr)`, gap `16px`, mobile 1 cột):**
    - Mỗi thẻ chỉ chứa tối đa 4 điểm nhìn sạch:
      1. Hàng đầu: `postingTitle` (16px Arial Bold) + `workMode` pill (`ONSITE`/`HYBRID`/`ONLINE`).
      2. Hàng 2: `organizationName` + `workLocationText` (1 dòng mờ).
      3. Hàng 3: Tối đa 3 chip kỹ năng (`skills`).
      4. Chân thẻ (phân cách 1px): **Chỉ tiêu còn lại** (`remainingQuota / quotaCount` màu cam `#C2410C` nếu sắp hết) · **Trợ cấp** (`allowanceAmount` hoặc `"Không trợ cấp"`) · **Hạn nộp** (`deadlineAt`) + link `"Xem chi tiết ->"` sang `SCR-07`.
  - Pagination gọn cuối trang (`page`, `totalPages`).
- **Stitch Prompt (`SCR-06`):**
```text
Design the Student Job Search screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1280px) on #FFFCF9 canvas, page header "Tìm kiếm vị trí OJT" with total count badge "143 vị trí".
Filter bar card (#FFFFFF, 14px radius, 1px solid #ECE4DC, 14px padding): Search input "Tìm theo vị trí hoặc công ty", 3 compact selects ("Ngành học", "Kỹ năng", "Hình thức"), 2 toggle chips ("Có trợ cấp", "Còn chỉ tiêu"), and subtle "Xóa lọc" button.
2-column job card grid (16px gap, each card #FFFFFF, 16px radius, 1px solid #ECE4DC, 20px padding):
- Top row: Bold title "Backend Developer Intern (.NET)" + neutral pill "HYBRID".
- Sub-row: Company name "FPT Software HCM · Quận 9".
- Tags row: max 3 compact skill chips ("C#", ".NET 8", "SQL Server").
- Card footer (top border 1px #E7E9EE): Remaining quota pill "Còn 4/10 chỉ tiêu" (#FFF4EC, #C2410C), Allowance "4.000.000đ", Deadline "Hạn 23/11", and soft arrow action "Xem chi tiết".
Strictly minimal text per card, clean whitespace, pagination bar at bottom.
```

---

#### `SCR-07` — `student/JobDetail` (Chi tiết vị trí và CV Coach)
- **Route:** `/student/jobs/:postingId` · **Guard:** `STUDENT` · **Use Cases:** `UC-05`, `UC-06`, `UC-12`, `UC-13` · **APIs:** `FN-POST-02`, `FN-APP-01`, `FN-PROF-04`, `FN-AI-01`.
- **1 Chức năng chính:** Xem đầy đủ yêu cầu vị trí OJT, chạy **Pre-Apply CV Coach** (nếu muốn) để soát điểm khớp trước khi bấm nộp đơn.
- **Bố cục 2 cột (`2fr 1fr`, `max-width: 1280px`, gap `24px`):**
  - **Cột trái (Nội dung JD):**
    - Breadcrumb `"<- Danh sách vị trí"`, H1 `postingTitle`, tên `organization`, các pill `workMode`, `allowanceAmount`, `majors`, `skills`.
    - 3 khối văn bản rõ ràng có divider ngang (không card lồng card): `Mô tả công việc`, `Yêu cầu ứng viên`, `Quyền lợi thực tập`.
  - **Cột phải (Sticky Action Panel `top: 88px`):**
    - Khối thông số: Chỉ tiêu còn lại (`remainingQuota / quotaCount`) + `CountdownTimer` hạn nộp (`deadlineAt`).
    - Banner khóa thao tác nếu chưa đủ điều kiện (`ERR_STU_NOT_ELIGIBLE_OJT`) hoặc tin đóng/hết chỉ tiêu (`ERR_POS_EXPIRED_OR_NO_QUOTA`).
    - Select chọn CV (`cvId` từ `FN-PROF-04`).
    - **2 nút rõ vai trò:**
      - Nút phụ nổi (`#FFF4EC`, viền `#FFD9BF`, chữ `#C2410C`): `"Soát CV với AI (CV Coach)"` (kèm link nhỏ `"Chạy lại"` cho `refresh = true`).
      - Nút chính cam FPT (`#F37021`): `"Nộp đơn ứng tuyển"` (đổi thành badge `"Đã nộp đơn"` + link tới `SCR-09` nếu `hasApplied = true`).
    - **Khối kết quả CV Coach (chỉ hiện sau khi chạy `FN-AI-01`):**
      - Nhãn bắt buộc BR-08: `"AI chỉ mang tính gợi ý"`.
      - Vòng/thanh điểm khớp (`score` / 100), tóm tắt 2 dòng (`summary`), chip `missingSkills[]`, danh sách rút gọn `evidences[]` và `rewriteTips[]` chuẩn STAR.
- **Stitch Prompt (`SCR-07`):**
```text
Design the Student Job Detail & Pre-Apply CV Coach screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1280px) on #FFFCF9 canvas. Breadcrumb "← Quay lại tìm kiếm".
2-column layout (2fr left / 1fr right, 24px gap):
- Left white card (#FFFFFF, 16px radius, 28px padding): H1 posting title, organization name, workMode & allowance pills, skill tags, and 3 clean divider-separated sections: "Mô tả công việc", "Yêu cầu ứng viên", "Quyền lợi".
- Right sticky action card (#FFFFFF, 16px radius, 1px solid #ECE4DC, 24px padding):
  * Top metrics row: "Chỉ tiêu còn: 4/10" (#C2410C bold) and CountdownTimer pill "Còn 3 ngày 12 giờ".
  * Select dropdown: "Chọn CV của bạn *" (e.g., "SE180001_NGUYEN VAN MINH TAM.pdf").
  * Secondary soft-orange button: "Soát CV với AI (CV Coach)".
  * Primary solid FPT Orange button (#F37021, 44px): "Nộp đơn ứng tuyển".
  * Below buttons (collapsible AI Coach result block): compact advisory tag "AI chỉ mang tính gợi ý", circular/bar match score "78/100", red/amber chips for "Kỹ năng còn thiếu", and 2 concise bullet rewrite tips (STAR).
No overlapping elements, crisp Arial typography.
```

---

#### `SCR-08` — `student/Applications` (Đơn ứng tuyển của tôi)
- **Route:** `/student/applications` · **Guard:** `STUDENT` · **Use Cases:** `UC-07` · **APIs:** `FN-APP-02`.
- **1 Chức năng chính:** Theo dõi trạng thái hiện tại của toàn bộ đơn ứng tuyển trong kỳ (`14` trạng thái).
- **Bố cục (`max-width: 1200px`):**
  - Header: `"Đơn ứng tuyển của tôi"` + Bộ lọc gọn (`Select Kỳ OJT termId`, `Select Trạng thái status` theo 14 giá trị Phụ lục B).
  - Bảng 5 cột sạch sẽ: `Vị trí ứng tuyển` | `Đơn vị tiếp nhận` | `Trạng thái` (`StatusBadge`) | `Ngày nộp` | `Cập nhật & Chi tiết ->` (trỏ tới `/student/applications/:applicationId`).
  - Empty State: `"Bạn chưa nộp đơn nào trong kỳ này"` + nút cam `"Tìm vị trí ngay"`.
- **Stitch Prompt (`SCR-08`):**
```text
Design the Student My Applications screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1200px) on #FFFCF9 canvas.
Page header with H1 "Đơn ứng tuyển của tôi" on left and two compact filter selects on right ("Kỳ OJT: FA26", "Trạng thái: Tất cả").
Single white table card (#FFFFFF, 14px radius, 1px solid #E7E9EE) with 5 columns:
"Vị trí ứng tuyển", "Đơn vị tiếp nhận", "Trạng thái" (semantic StatusBadge pills like SUBMITTED, SHORTLISTED, OFFERED, VOIDED), "Ngày nộp", and "Chi tiết →" outline button.
52px row height, subtle hover #FFFCF9, pagination footer. Zero extra clutter.
```

---

#### `SCR-09` — `student/ApplicationDetail` (Chi tiết đơn)
- **Route:** `/student/applications/:applicationId` · **Guard:** `STUDENT` · **Use Cases:** `UC-07` · **APIs:** `FN-APP-03`, `FN-APP-06`, `FN-APP-04`.
- **1 Chức năng chính:** Xem dòng thời gian chuyển trạng thái bất biến (`ApplicationStatusHistory`) của một đơn và rút đơn nếu đang còn hiệu lực.
- **Bố cục (`max-width: 1080px`, 2 cột `1.4fr 1fr`):**
  - **Header thẻ đơn:** Tên vị trí + đơn vị + `StatusBadge` hiện tại + nút outline đỏ `"Rút đơn ứng tuyển"` (ẩn nếu đã kết thúc; bấm mở Modal xác nhận nhập `reason` tùy chọn `<= 500` ký tự).
  - **Cột trái:** Dòng thời gian dọc (`events[]`: chấm tròn nối đường thẳng, thời điểm `changedAt`, chuyển từ `fromStatus -> toStatus`, `actorType`, `changeReason` nếu có).
  - **Cột phải:** 2 thẻ tóm tắt ngắn: CV đã đính kèm (nút `"Xem bản CV đã nộp"`) + tóm tắt lịch phỏng vấn / Offer liên quan (link sang `SCR-10`/`SCR-11`).
- **Stitch Prompt (`SCR-09`):**
```text
Design the Student Application Detail & Status Timeline screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1080px) on #FFFCF9 canvas. Breadcrumb "← Đơn ứng tuyển của tôi".
Top summary card (#FFFFFF, 16px radius, 1px #ECE4DC): Position title, organization name, current StatusBadge ("INTERVIEW_SCHEDULED"), submission timestamp, and right outline danger button "Rút đơn" (#B42318 border #FECDCA).
Below: 2-column grid (1.4fr left / 1fr right, 24px gap):
- Left card "Dòng thời gian trạng thái": Clean vertical timeline showing immutable transitions (e.g., SUBMITTED → UNDER_REVIEW → SHORTLISTED → INTERVIEW_SCHEDULED) with timestamp, actor badge, and optional reason.
- Right stack: Card 1 "CV đã nộp" with file name & "Xem PDF" button; Card 2 "Lịch phỏng vấn / Offer liên kết" with concise date/status and quick link.
Clean Arial typography, no clutter.
```

---

#### `SCR-10` — `student/Interviews` (Lịch phỏng vấn và đổi ca với AI)
- **Route:** `/student/interviews` · **Guard:** `STUDENT` · **Use Cases:** `UC-08`, `UC-14` · **APIs:** `FN-INT-07`, `FN-INT-03`, `FN-INT-04`, `FN-AI-03`.
- **1 Chức năng chính:** Xem các ca phỏng vấn được đề xuất, xác nhận tham gia hoặc nhờ AI gợi ý ca thay thế khi bị trùng/bận.
- **Bố cục (`max-width: 1120px`):**
  - Header + bộ lọc (`status`: `PROPOSED | CONFIRMED | RESCHEDULE_REQUESTED | COMPLETED | CANCELLED`, khoảng ngày `from`–`to`).
  - Danh sách thẻ ca phỏng vấn (1 cột dọc gọn, mỗi thẻ hiển thị: Tên vị trí, Vòng số, Thời gian `startsAt - endsAt` nổi bật, Hình thức `ONLINE`/`ONSITE` + link họp/địa điểm, `StatusBadge`).
  - Với ca `PROPOSED`: 2 nút ngay bên phải thẻ:
    - Primary cam FPT: `"Xác nhận ca"` (`FN-INT-03`)
    - Soft outline: `"Xin đổi ca"` (`FN-INT-04` + `FN-AI-03`)
  - **Modal Xin đổi ca + Trợ lý AI (`SCR-10` Modal):**
    - Nhập `availabilityText` (`"Em bận sáng thứ 4 từ 8h–11h, rảnh chiều thứ 5"`) -> bấm `"AI gợi ý ca rảnh"` -> hiện tối đa `3` (`NL_RESCHEDULE_TOP_K`) khung giờ gợi ý đã kiểm trùng 2 chiều + nhãn `"AI chỉ gợi ý"`. Chọn khung giờ để điền vào `reason` (`5..500` ký tự) và bấm `"Gửi yêu cầu đổi ca"`. Cảnh báo đỏ nếu vi phạm `< 12h` hoặc vượt `2` lần (`ERR_INT_RESCHEDULE_POLICY_VIOLATION`).
- **Stitch Prompt (`SCR-10`):**
```text
Design the Student Interviews & AI Reschedule screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1120px) on #FFFCF9 canvas. Page header "Lịch phỏng vấn" with status filter select and date range inputs.
Vertical list of clean interview cards (#FFFFFF, 16px radius, 1px #ECE4DC, 20px padding):
- Left side: Date/time block in bold tabular Arial ("Thứ 5, 18/12 · 14:00 – 14:45"), position title, organization, format pill ("ONLINE" with meeting link or "ONSITE" with address), StatusBadge ("PROPOSED").
- Right side actions: Primary FPT Orange button "Xác nhận ca" and outline button "Xin đổi ca".
Also design the focused "Xin đổi ca phỏng vấn" modal overlay: input "Mô tả giờ rảnh/bận" + soft-orange button "AI gợi ý ca trống", 3 clickable conflict-checked suggested slot chips (with tiny label "Gợi ý từ AI"), textarea "Lý do đổi ca *", and primary submit button "Gửi yêu cầu". Clean, zero clutter.
```

---

#### `SCR-11` — `student/Offers` (Lời mời OJT — Offer)
- **Route:** `/student/offers` · **Guard:** `STUDENT` · **Use Cases:** `UC-09`, `UC-15` · **APIs:** `FN-OFR-03`, `FN-OFR-04`, `FN-OFR-05`, `FN-OFR-06`.
- **1 Chức năng chính:** Xem điều kiện lời mời thực tập kèm đồng hồ đếm ngược TTL và ra quyết định **Accept** (chốt 1 vị trí duy nhất) hoặc **Decline**.
- **Bố cục (`max-width: 1040px`):**
  - Header `"Lời mời thực tập (Offer)"`.
  - Danh sách thẻ Offer nổi bật (`border: 1px solid #ECE4DC`):
    - Đầu thẻ: Tên vị trí + Tên đơn vị + `StatusBadge` (`OFFERED`, `ACCEPTED`, `DECLINED`, `EXPIRED`, `WITHDRAWN`) + **`CountdownTimer` nổi bật** (`remainingSeconds`).
    - Thân thẻ: Điều kiện Offer (`offerConditionText`), ngày gửi `sentAt`, hạn chót `expiresAt`.
    - Chân thẻ (khi `offerStatus = OFFERED` và chưa hết hạn): Nút outline `"Từ chối"` (`FN-OFR-06` -> modal nhập `reason` tùy chọn) và nút chính cam FPT `"Chấp nhận Offer"` (`FN-OFR-05`).
  - **Modal xác nhận Accept (Bắt buộc theo BR-01):** Cảnh báo nền `#FFF4EC` viền `#FFD9BF`: `"Chấp nhận Offer này sẽ chốt vị trí OJT duy nhất trong kỳ và tự động vô hiệu (VOIDED/WITHDRAWN) toàn bộ đơn và Offer khác."` + 2 nút `"Hủy"` / `"Xác nhận chốt vị trí"`.
- **Stitch Prompt (`SCR-11`):**
```text
Design the Student Offers screen for SmartOJT using Arial font and unified Student topbar.
Container (max-width 1040px) on #FFFCF9 canvas. Page title "Lời mời thực tập (Offer)".
Offer card (#FFFFFF, 16px radius, 1px solid #ECE4DC, 24px padding):
- Header row: Position title & organization on left; Blue StatusBadge "OFFERED" + prominent CountdownTimer pill ("Hết hạn sau 46:12:08", #FFFBEB / #92400E) on right.
- Body: Clean condition summary ("Trợ cấp 5.000.000đ/tháng · Làm việc Hybrid 40h/tuần · Mentor hướng dẫn 1-1"), sent date & deadline metadata.
- Footer right: Outline button "Từ chối" and primary FPT Orange button "Chấp nhận Offer" (#F37021).
Include a small inset preview of the BR-01 confirmation modal: warning banner (#FFF4EC, border #FFD9BF) stating "Chốt 01 vị trí duy nhất; các đơn và Offer khác sẽ tự động vô hiệu", with "Hủy" and "Xác nhận chốt vị trí" buttons. Clean Arial typography.
```

---

#### `SCR-12` — `student/Chatbot` (Chatbot OJT RAG)
- **Route:** `/student/chatbot` · **Guard:** `STUDENT` · **Use Cases:** `UC-11` · **APIs:** `FN-AI-04`, `FN-AI-05`, `FN-AI-06`, `FN-AI-07`.
- **1 Chức năng chính:** Hỏi đáp quy trình/quy chế OJT dựa trên tài liệu RAG có trích dẫn nguồn, đánh giá câu trả lời và theo dõi câu hỏi được chuyển lên P. QHDN.
- **Bố cục 2 vùng (`280px` sidebar trái + vùng chat chính bên phải, `height: calc(100vh - 108px)`):**
  - **Cột trái:** Nút cam `"Phiên chat mới"` (`FN-AI-04`) + danh sách các phiên chat gần đây (`contextTermCode`, trạng thái đóng/mở).
  - **Khung chat chính (`#FFFFFF`, bo `16px`, viền `#ECE4DC`):**
    - Empty State: 3 chip câu hỏi quy chế mẫu bấm vào gửi ngay (VD: `"Điều kiện tín chỉ để đi OJT là bao nhiêu?"`, `"Quy tắc đặt tên file CV?"`, `"Chốt Offer rồi có đổi công ty được không?"`).
    - Tin nhắn của Bot: Nền `#F6F7F9`, hiển thị câu trả lời + danh sách chip nguồn trích dẫn `citations[]` (`KnowledgeDocument`: tên văn bản + trang) + nút đánh giá nhỏ `Hữu ích` / `Chưa đúng` (`HELPFUL | NOT_CORRECT`). Nếu `isEscalated = true`, gắn badge vàng `"Đã chuyển P. QHDN xử lý"` (`handlingStatus`).
    - Thanh nhập dưới cùng: Input `1..1000` ký tự + nút gửi cam FPT. Nếu phiên `isClosed`, hiện thông báo tạo phiên mới.
- **Stitch Prompt (`SCR-12`):**
```text
Design the Student OJT RAG Chatbot screen for SmartOJT using Arial font and unified Student topbar.
Split layout inside container (max-width 1280px, height filling viewport cleanly):
- Left sidebar (280px, #FFFFFF, 16px radius, 1px #ECE4DC): Primary FPT Orange button "+ Phiên chat mới" and clean list of past sessions showing term code "FA26" and date.
- Right main chat panel (#FFFFFF, 16px radius, 1px #ECE4DC):
  * Top compact header: "Trợ lý quy chế OJT (RAG)" + subtle note "Trả lời kèm trích dẫn tài liệu chính thức".
  * Scrollable message area: Student bubble right-aligned (#FFF4EC, text #17141F); Bot bubble left-aligned (#F6F7F9) with clean answer text, 2 clickable source citation chips ("Sổ tay OJT FA26 · Trang 4"), subtle feedback buttons ("Hữu ích" / "Chưa đúng"), and an amber escalation badge "Đã chuyển P. QHDN xử lý" when escalated.
  * Empty-state quick-prompt chips above input when chat is empty.
  * Bottom input bar: single-line/auto-grow input "Đặt câu hỏi về quy trình OJT..." + solid orange Send button. Zero text bloat, no emojis.
```

---

#### `SCR-13` — `student/Notifications` (Thông báo)
- **Route:** `/student/notifications` · **Guard:** `STUDENT` · **Use Cases:** `UC-10` · **APIs:** `FN-NOTI-01`, `FN-NOTI-02`, SignalR `FN-NOTI-03` (`/api/v1/hubs/notifications`).
- **1 Chức năng chính:** Xem danh sách thông báo thời gian thực (nhắc lịch phỏng vấn, hạn Offer, kết quả duyệt, phản hồi QHDN) và đánh dấu đã đọc.
- **Bố cục (`max-width: 900px`):**
  - Header `"Thông báo"` + Tab lọc nhanh (`Tất cả` | `Chưa đọc` với số `unreadCount`).
  - Danh sách thông báo (mỗi dòng: chấm cam `#F37021` nếu `isRead = false`, `titleText` đậm, `bodyText` 1 dòng ngắn, badge `notificationType`, thời gian `createdAt`). Bấm vào dòng gọi `PATCH read` và điều hướng đúng đối tượng liên quan.
- **Stitch Prompt (`SCR-13`):**
```text
Design the Student Notifications screen for SmartOJT using Arial font and unified Student topbar.
Centered container (max-width 900px) on #FFFCF9 canvas.
Header row: H1 "Thông báo" on left, segmented filter pill "Tất cả | Chưa đọc (3)" on right.
Single white list card (#FFFFFF, 16px radius, 1px solid #E7E9EE): clean rows separated by 1px horizontal lines. Unread items have subtle #FFFCF9 tint and an 8px FPT Orange dot (#F37021) on the left; title in bold Arial, 1-line summary in #4B5563, category pill ("Lịch phỏng vấn", "Offer", "Hệ thống"), and relative timestamp on right. Pagination at bottom.
```

---

### 4.3. Cổng Đơn vị tiếp nhận — Recruiter Portal (`SCR-15`..`SCR-21`)

#### `SCR-15` — `recruiter/OrgProfile` (Hồ sơ đơn vị)
- **Route:** `/recruiter/organization` · **Guard:** `RECRUITER` · **Use Cases:** `UC-17`, `UC-20` · **APIs:** `FN-ORG-02`, `FN-ORG-03`, `FN-ORG-04`, `FN-ORG-05`, `FN-ORG-06`.
- **1 Chức năng chính:** Quản lý thông tin hồ sơ doanh nghiệp và danh sách thành viên / người phỏng vấn của đơn vị.
- **Bố cục (`max-width: 1120px`):**
  - Banner cảnh báo nếu `approvalStatus != APPROVED` (`PENDING`/`REJECTED`/`SUSPENDED`).
  - 2 Tab gọn:
    - **Tab 1 — Thông tin đơn vị:** Form chỉnh sửa (`organizationName`, `industryField`, `addressText`, `websiteUrl`, `introductionText`) + `approvalStatus` badge + nút `"Lưu thay đổi"`.
    - **Tab 2 — Thành viên & Người phỏng vấn:** Nút `"Thêm thành viên"` (`Modal`: `fullName`, `email`, `jobTitle`, `memberRole` `RECRUITER|INTERVIEWER`) + bảng thành viên (`fullName`, `email`, `jobTitle`, `memberRole` badge, trạng thái `isActive` toggle, nút Sửa).
- **Stitch Prompt (`SCR-15`):**
```text
Design the Recruiter Organization Profile & Members screen for SmartOJT using Arial font and the Recruiter topbar (FPT logo + "SmartOJT", nav: "Tin tuyển dụng", "Lịch phỏng vấn", "Offer & Đã chốt", "Hồ sơ đơn vị" active).
Container (max-width 1120px) on #FAFAFA canvas.
Page header: H1 "Hồ sơ đơn vị" + Green StatusBadge "APPROVED".
2-tab underline/pill switcher: "Thông tin đơn vị" | "Thành viên & Người phỏng vấn".
- Tab 1 card: Clean 2-column form (Tên đơn vị, Lĩnh vực, Địa chỉ, Website, Giới thiệu) + right-aligned FPT Orange "Lưu thay đổi" button.
- Tab 2 preview/panel: Filter "Đang hoạt động" + "+ Thêm thành viên" orange button, clean 5-column table (Họ tên, Email, Chức danh, Vai trò: OWNER/RECRUITER/INTERVIEWER, Trạng thái & Sửa).
```

---

#### `SCR-16` — `recruiter/Postings` (Tin tuyển dụng của đơn vị)
- **Route:** `/recruiter/postings` · **Guard:** `RECRUITER` · **Use Cases:** `UC-17` · **APIs:** `FN-POST-07`, `FN-POST-05`, `FN-POST-06`.
- **1 Chức năng chính:** Quản lý danh sách tin tuyển dụng của đơn vị theo trạng thái (`DRAFT`, `PENDING_APPROVAL`, `PUBLISHED`, `CLOSED`) và điều hướng xem ứng viên.
- **Bố cục (`max-width: 1280px`):**
  - Header: `"Tin tuyển dụng của đơn vị"` + bộ lọc trạng thái (`status`) + nút chính cam FPT `"+ Tạo tin mới"` (`/recruiter/postings/new`).
  - Bảng 6 cột: `Tiêu đề vị trí` | `Trạng thái` (`StatusBadge`) | `Chỉ tiêu (Còn/Tổng)` | `Ứng viên` (link số lượng tới `SCR-18`) | `Hạn nộp` (`deadlineAt`) | `Thao tác` (`Sửa`, `Gửi duyệt / Công bố`, `Đóng tin`).
  - Nếu đơn vị chưa `APPROVED`: hiển thị banner `ERR_ORG_NOT_APPROVED` và khóa nút tạo/công bố tin.
- **Stitch Prompt (`SCR-16`):**
```text
Design the Recruiter Job Postings Management screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1280px) on #FAFAFA canvas.
Header row: H1 "Tin tuyển dụng của đơn vị" left; status filter tabs ("Tất cả", "DRAFT", "PENDING_APPROVAL", "PUBLISHED", "CLOSED") and solid FPT Orange CTA "+ Tạo tin tuyển dụng" right.
White table card (#FFFFFF, 14px radius, 1px #E7E9EE) with 6 columns: "Tiêu đề vị trí", "Trạng thái" (StatusBadge), "Chỉ tiêu còn/tổng" (e.g., "4 / 10"), "Ứng viên" (clickable badge "12 hồ sơ" linking to applicants), "Hạn nộp", and "Thao tác" ("Sửa", "Công bố", "Đóng tin"). Clean, spacious rows.
```

---

#### `SCR-17` — `recruiter/PostingEditor` (Soạn tin và đánh giá JD)
- **Route:** `/recruiter/postings/new` · **Extra Route:** `/recruiter/postings/:postingId/edit` · **Guard:** `RECRUITER` · **Use Cases:** `UC-17`, `UC-24` · **APIs:** `FN-POST-03`, `FN-POST-04`, `FN-POST-02`, `FN-ADM-08`, `FN-AI-10`.
- **1 Chức năng chính:** Tạo mới hoặc chỉnh sửa tin tuyển dụng đầy đủ trường dữ liệu và dùng AI Đánh giá JD so với mặt bằng sinh viên trước khi lưu/gửi duyệt.
- **Bố cục 2 cột (`2fr 1fr`, `max-width: 1280px`):**
  - **Cột trái (Form soạn tin chia 3 phần gọn):**
    1. *Thông tin vị trí:* `ojtTermId` (khi tạo), `postingTitle`, `workMode` (`ONSITE|HYBRID|ONLINE`), `workLocationText`, `weeklyHourCount` (`20..48`), `majorIds` (multi-select), `skills` (chọn kỹ năng + cờ Bắt buộc/Ưu tiên `isRequired`), `jobDescriptionText`, `requirementText`, `benefitText`.
    2. *Chỉ tiêu & Điều kiện:* `quotaCount`, `deadlineAt`, `hasAllowance` switch + `allowanceAmount`, `minimumGpa` (`0.0..4.0`), `englishRequirementText`.
    3. *Liên hệ:* `contactName`, `contactEmail`, `contactPhone`.
  - **Cột phải (Sticky Panel Hành động & AI Đánh giá JD):**
    - 2 nút chính: `"Lưu nháp"` (outline) và `"Gửi duyệt / Công bố"` (cam FPT `#F37021`).
    - Thẻ **AI Đánh giá JD (`FN-AI-10`)**: Nút soft orange `"Đánh giá JD với AI"` (`refresh` option) -> hiển thị thống kê mặt bằng ứng viên (`poolStats`), danh sách `scarceSkills[]`, và `rewriteTips[]` kèm nhãn `"AI chỉ mang tính tham khảo"`.
- **Stitch Prompt (`SCR-17`):**
```text
Design the Recruiter Job Posting Editor & AI JD Review screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1280px) on #FAFAFA canvas. Breadcrumb "← Tin tuyển dụng", H1 "Soạn tin tuyển dụng".
2-column layout (2fr left / 1fr right, 24px gap):
- Left white form card (#FFFFFF, 16px radius, 24px padding) cleanly divided into 3 labeled groups with 1px horizontal dividers:
  1. "Thông tin cơ bản": Kỳ OJT, Tiêu đề vị trí *, Hình thức làm việc (ONSITE/HYBRID/ONLINE), Địa điểm *, Giờ/tuần *, Ngành học *, Kỹ năng * (chips with Required toggle), Mô tả công việc *, Yêu cầu *, Quyền lợi.
  2. "Chỉ tiêu & Điều kiện": Chỉ tiêu *, Hạn nộp *, Có trợ cấp toggle + Số tiền, GPA tối thiểu, Yêu cầu tiếng Anh.
  3. "Thông tin liên hệ": Người liên hệ *, Email *, SĐT.
- Right sticky panel (#FFFFFF, 16px radius, 20px padding):
  * Action buttons: Outline "Lưu nháp" and Primary FPT Orange "Gửi duyệt / Công bố".
  * Divider + "AI Đánh giá JD" section: Soft orange button "Phân tích JD so với sinh viên", advisory label "Chỉ mang tính tham khảo", pool match summary numbers, scarce skill warning chips, and 2 concise improvement tips.
```

---

#### `SCR-18` — `recruiter/Applicants` (Ứng viên theo tin và Matching)
- **Route:** `/recruiter/postings/:postingId/applicants` · **Guard:** `RECRUITER` · **Use Cases:** `UC-18`, `UC-25` · **APIs:** `FN-APP-05`, `FN-AI-02`.
- **1 Chức năng chính:** Xem danh sách ứng viên đã nộp vào một tin tuyển dụng và chạy **AI Evidence-Grounded Matching** để xếp hạng tham khảo trước khi mở hồ sơ chi tiết.
- **Bố cục (`max-width: 1280px`):**
  - Header: Tên vị trí tuyển dụng + bộ lọc `status` (`Application_Status`) + dải cảnh báo nhỏ BR-08: `"AI chỉ gợi ý điểm khớp — Hệ thống không tự động loại ứng viên"`.
  - Bảng 7 cột gọn: `Ứng viên` (`fullName` + `studentCode`) | `GPA` | `Trạng thái` (`StatusBadge`) | `Điểm Matching AI` (`score` / 100, màu cam/xanh nếu đã chấm, nút `"Chấm điểm AI"` nếu chưa) | `Kỹ năng thiếu` (`missingSkills[]` tối đa 2 chip + `+N`) | `Ngày nộp` | `Xem hồ sơ ->` (mở `SCR-19`).
- **Stitch Prompt (`SCR-18`):**
```text
Design the Recruiter Applicants List & AI Matching screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1280px) on #FAFAFA canvas. Breadcrumb "← Tin tuyển dụng".
Header row: H1 "Ứng viên: Backend Developer Intern" + compact status filter select on right.
Below header: thin warm advisory strip (#FFF4EC, border #FFD9BF, text #C2410C): "AI chỉ gợi ý điểm khớp — Quyết định sàng lọc hoàn toàn thuộc về đơn vị".
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Ứng viên" (Name + MSSV), "GPA", "Trạng thái" (StatusBadge), "Điểm AI Matching" (tabular progress pill "86/100" or soft-orange "Chấm điểm AI" button), "Kỹ năng thiếu" (compact chips), "Ngày nộp", and "Chi tiết hồ sơ →" button. Clean rows, pagination below.
```

---

#### `SCR-19` — `recruiter/ApplicantDetail` (Chi tiết ứng viên)
- **Route:** `/recruiter/applications/:applicationId` · **Guard:** `RECRUITER` · **Use Cases:** `UC-18`, `UC-19`, `UC-28`, `UC-29` (ẩn `UC-26` ở MVP) · **APIs:** `FN-APP-06`, `FN-APP-07`, `FN-PROF-06`, `FN-AI-08`, `FN-AI-09`. *(Ẩn `FN-AI-11` GitHub Verification ở MVP theo DOC-01)*.
- **1 Chức năng chính:** Đối chiếu trực tiếp CV PDF gốc (có highlight trích dẫn từ AI) để ra quyết định **Shortlist** hoặc **Reject**, và dùng Trợ lý phỏng vấn (câu hỏi xoáy + rubric/email nháp).
- **Bố cục Split 2 cột (`55% / 45%`, `max-width: 1360px`):**
  - **Cột trái (`55%`):** `PdfViewer` hiển thị CV gốc qua signed URL (`FN-PROF-06`), có nút điều hướng trang và khối highlight trích dẫn bằng chứng AI (`evidences[]` theo `Source_Page_Number`/offset, màu tô `#FFEADB`).
  - **Cột phải (`45%`):**
    - Thẻ tóm tắt ứng viên (Họ tên, MSSV, GPA, Ngành, `StatusBadge`, tự chuyển `SUBMITTED -> UNDER_REVIEW` khi mở lần đầu).
    - **Khối Quyết định xét duyệt (`FN-APP-07`):** 2 nút rõ ràng: Xanh/Cam `"Đưa vào Shortlist"` (`SHORTLISTED`) và Outline đỏ `"Từ chối hồ sơ"` (`REJECTED` -> mở modal nhập `reason` khuyến nghị).
    - **3 Tab gọn bên dưới (không chồng chữ):**
      1. `Dẫn chứng & Lịch sử`: điểm AI Matching, `missingSkills[]`, `history[]`.
      2. `Câu hỏi phỏng vấn AI` (`FN-AI-08`): nút `"Sinh câu hỏi xoáy CV"` -> danh sách câu hỏi (`questions[]`).
      3. `Rubric & Email nháp` (`FN-AI-09`): chọn `replyIntent` (`NEXT_STEP | NOT_SELECTED | REQUEST_MORE_INFO`) + `locale` (`vi | en`) -> hiển thị `rubric[]` và bản nháp `emailSubject`/`emailBody` (kèm nhãn bắt buộc `"Duyệt nội dung trước khi gửi"`).
    - **Lưu ý MVP:** TUYỆT ĐỐI KHÔNG hiển thị nút hoặc khối `"Đối chiếu GitHub"` (`FN-AI-11` — Phase 2).
- **Stitch Prompt (`SCR-19`):**
```text
Design the Recruiter Applicant Detail Split-Workspace screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1360px) on #FAFAFA canvas. Breadcrumb "← Danh sách ứng viên".
2-column split view (55% left / 45% right, 20px gap):
- Left column (#FFFFFF, 16px radius, 1px #E7E9EE): Embedded PDF Viewer toolbar (filename, page indicator "Trang 1/2", zoom, download) + CV document page showing highlighted evidence excerpt in warm peach #FFEADB with #F37021 border.
- Right column (#FFFFFF, 16px radius, 1px #ECE4DC, 20px padding):
  * Top candidate summary: Name, MSSV "SE180001", GPA "3.45", StatusBadge "UNDER_REVIEW".
  * Primary decision action row: Solid FPT Orange/Green button "Shortlist ứng viên" and Outline red button "Từ chối".
  * Clean 3-tab bar below: "Dẫn chứng & Lịch sử" | "Câu hỏi AI" | "Rubric & Email".
  * Active tab content shows concise structured list (e.g., AI score "86/100", clickable evidence jump chips, or generated interview questions with advisory tag "AI chỉ gợi ý").
Do NOT include any GitHub verification button or panel (Phase 2 hidden).
```

---

#### `SCR-20` — `recruiter/InterviewSchedule` (Lịch phỏng vấn của đơn vị)
- **Route:** `/recruiter/interviews` · **Guard:** `RECRUITER` · **Use Cases:** `UC-20`, `UC-21`, `UC-27` · **APIs:** `FN-INT-07`, `FN-INT-01`, `FN-INT-02`, `FN-INT-05`, `FN-INT-06`, `FN-ORG-04`.
- **1 Chức năng chính:** Quản lý các ca phỏng vấn của đơn vị, đề xuất ca mới (kiểm tra trùng lịch 2 chiều) và ghi kết quả `PASSED / FAILED`.
- **Bố cục (`max-width: 1280px`):**
  - Header: `"Lịch phỏng vấn của đơn vị"` + bộ lọc (`status`, `from`, `to`) + nút cam FPT `"+ Đề xuất ca phỏng vấn"`.
  - Bảng / Danh sách ca phỏng vấn: `Ứng viên & Vị trí` | `Vòng` | `Thời gian` | `Hình thức & Người PV` | `Trạng thái` (`StatusBadge`) | `Kết quả` (`PASSED`/`FAILED` hoặc `"Chưa ghi"`) | `Thao tác` (`Ghi kết quả`, `Hủy ca`).
  - **Modal Đề xuất ca (`FN-INT-01` + `FN-INT-02`):** Chọn `applicationId` (đang `SHORTLISTED`), `startsAt`, `endsAt`, `interviewFormat` (`ONLINE | ONSITE`), `locationText`/`meetingUrl`, multi-select `interviewerMemberIds`. Tự động/nhấn `"Kiểm tra trùng lịch"` -> hiện hộp cảnh báo đỏ nếu có `studentConflicts` hoặc `interviewerConflicts` (`BR-05`).
  - **Modal Ghi kết quả (`FN-INT-06`):** Radio `PASSED` / `FAILED`, `scoreValue` (`0..10`), `resultNote` (`5..2000` ký tự).
- **Stitch Prompt (`SCR-20`):**
```text
Design the Recruiter Interview Schedule & Conflict-Check screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1280px) on #FAFAFA canvas.
Header row: H1 "Lịch phỏng vấn" left; status filter + date range + solid FPT Orange button "+ Đề xuất ca phỏng vấn" right.
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Ứng viên & Vị trí", "Vòng", "Thời gian", "Hình thức & Hội đồng", "Trạng thái" (StatusBadge), "Kết quả" (PASSED/FAILED pill), "Thao tác" ("Ghi kết quả", "Hủy ca").
Include a clean modal preview for "Đề xuất ca phỏng vấn": Select shortlisted candidate, start/end datetime, ONLINE/ONSITE toggle + link/address, interviewer multi-select, and a prominent 2-way conflict-check banner (green "Không trùng lịch" or red #FEF3F2 "Cảnh báo trùng lịch hai chiều với SV/Người phỏng vấn").
```

---

#### `SCR-21` — `recruiter/Offers` (Offer và sinh viên đã xác nhận)
- **Route:** `/recruiter/offers` · **Guard:** `RECRUITER` · **Use Cases:** `UC-22`, `UC-23` · **APIs:** `FN-OFR-01`, `FN-OFR-02`, `FN-OFR-04`, `FN-OFR-07`.
- **1 Chức năng chính:** Gửi Offer có hạn phản hồi (TTL) cho ứng viên `INTERVIEWED_PASSED`, theo dõi Offer chờ phản hồi và danh sách sinh viên đã chốt vị trí.
- **Bố cục (`max-width: 1280px`):**
  - Header: `"Offer & Sinh viên đã xác nhận"` + nút cam FPT `"+ Gửi Offer mới"`.
  - **2 Tab rõ ràng:**
    - **Tab 1 — Offer đã gửi:** Bảng `Ứng viên` | `Vị trí` | `Điều kiện tóm tắt` | `Hạn phản hồi` (`CountdownTimer`) | `Trạng thái` (`StatusBadge`) | `Thao tác` (`Xem chi tiết`, `Thu hồi Offer`).
    - **Tab 2 — Sinh viên đã xác nhận (`FN-OFR-07`):** Bộ lọc `termId` + Bảng `MSSV` | `Họ tên` | `Vị trí chốt` | `Thời điểm chốt (placedAt)`.
  - **Modal Gửi Offer (`FN-OFR-01`):** Chọn `applicationId` (`INTERVIEWED_PASSED`), `expiresInHours` (`>= 24`, mặc định `72`), `offerConditionText` (`10..2000` ký tự).
- **Stitch Prompt (`SCR-21`):**
```text
Design the Recruiter Offers & Confirmed Students screen for SmartOJT using Arial font and Recruiter topbar.
Container (max-width 1280px) on #FAFAFA canvas.
Header: H1 "Offer & Sinh viên đã xác nhận" + primary FPT Orange CTA "+ Gửi Offer mới".
2-tab switcher: "Offer đã gửi" | "Sinh viên đã xác nhận".
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Tab 1 columns: "Ứng viên", "Vị trí", "Trạng thái" (OFFERED/ACCEPTED/DECLINED/EXPIRED/WITHDRAWN), "Đếm ngược TTL" (tabular CountdownTimer pill), "Ngày gửi", and "Thu hồi" outline button.
Tab 2 includes Term selector and clean table: "MSSV", "Họ và tên", "Vị trí OJT", "Thời điểm xác nhận". Clean Arial typography.
```

---

### 4.4. Cổng Quản trị viên P. QHDN — Admin Portal (`SCR-22`..`SCR-32`)

#### `SCR-22` — `admin/Dashboard` (Bảng điều khiển Admin)
- **Route:** `/admin` · **Guard:** `ADMIN` · **Use Cases:** `UC-33` · **APIs:** `FN-ADM-19`.
- **1 Chức năng chính:** Cung cấp bức tranh toàn cục về số liệu sinh viên, vị trí, tỷ lệ chốt chỗ và danh sách vị trí còn thiếu chỉ tiêu trong kỳ OJT.
- **Bố cục (`max-width: 1360px`):**
  - Header: `"Bảng điều khiển Quản trị OJT"` + Select chọn kỳ (`termId`, mặc định `Is_Current = 1`) + 2 nút điều hướng nhanh (`"Duyệt chờ xử lý"` · `"Xuất kết quả FAP"`).
  - **4 Thẻ KPI (Grid 4 cột, số lớn `28px Arial Bold tabular-nums`):**
    1. `Tổng SV đủ điều kiện` (`enrollments`)
    2. `Tin tuyển dụng đang mở` (`postings`)
    3. `Tổng đơn ứng tuyển` (`applications`)
    4. `SV đã chốt vị trí (PLACED)` + tỷ lệ `%`
  - **2 Khối bên dưới (`1fr 1fr`):**
    - Trái: Biểu đồ thanh ngang tối giản phân bố trạng thái sinh viên trong kỳ (`ELIGIBLE`, `ACTIVE`, `PLACED`, `AWAITING_ASSIGNMENT`).
    - Phải: Bảng vị trí còn thiếu chỉ tiêu (`remainingQuota > 0`) để P. QHDN theo dõi phân bổ.
- **Stitch Prompt (`SCR-22`):**
```text
Design the Admin (OJT Office) Overview Dashboard screen for SmartOJT using Arial font and the Admin topbar (FPT logo + "SmartOJT", nav: "Tổng quan" active, "Phê duyệt", "Kỳ & Sinh viên", "AI & Thống kê", "Hệ thống").
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Bảng điều khiển OJT" left; Term select "Kỳ FA26 (Hiện tại)" + soft-orange link "Xuất FAP" right.
4-column KPI grid (white cards, 16px radius, 1px #ECE4DC, 20px padding):
1. "SV đủ điều kiện" (tabular big number "840")
2. "Tin đang mở / Chỉ tiêu" ("143 tin · 885 chỗ")
3. "Đơn ứng tuyển" ("1,240")
4. "SV đã chốt chỗ (PLACED)" ("612 · 72.8%", orange accent highlight).
Bottom 2-column grid (1fr / 1fr, 20px gap): Left card "Phân bố trạng thái SV" with clean horizontal progress bars; Right card "Vị trí còn thiếu chỉ tiêu" with compact 4-column table. Clean, zero clutter.
```

---

#### `SCR-23` — `admin/Organizations` (Duyệt đơn vị)
- **Route:** `/admin/organizations` · **Guard:** `ADMIN` · **Use Cases:** `UC-30` · **APIs:** `FN-ADM-01`, `FN-ADM-02`.
- **1 Chức năng chính:** Xem danh sách đơn vị tiếp nhận đăng ký và thực hiện **Phê duyệt**, **Từ chối**, hoặc **Đình chỉ** kèm lý do bắt buộc.
- **Bố cục (`max-width: 1360px`):**
  - Header + Filter (`status` tabs: `Tất cả | PENDING | APPROVED | REJECTED | SUSPENDED` + ô tìm `keyword`).
  - Bảng 6 cột: `Tên đơn vị` | `Lĩnh vực` | `Email chủ sở hữu` | `Số thành viên` | `Trạng thái` (`StatusBadge`) | `Thao tác` (`Duyệt`, `Từ chối`, `Đình chỉ`).
  - Modal Từ chối / Đình chỉ: Bắt buộc nhập `reason` (`1..500` ký tự); riêng Đình chỉ (`SUSPENDED`) hiện cảnh báo đóng tự động các tin đang mở của đơn vị (`BR-ADM-ORG-002`).
- **Stitch Prompt (`SCR-23`):**
```text
Design the Admin Organization Approvals screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Phê duyệt đơn vị tiếp nhận" + status filter tabs ("Chờ duyệt (PENDING)" active, "Đã duyệt", "Từ chối", "Đình chỉ") + keyword search input.
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Tên đơn vị", "Lĩnh vực", "Email quản trị", "Thành viên", "Trạng thái" (StatusBadge), "Thao tác" (Green/Orange "Phê duyệt" button + Red outline "Từ chối" / "Đình chỉ").
Include compact modal note: rejecting/suspending requires mandatory reason input. Clean 52px rows.
```

---

#### `SCR-24` — `admin/PostingApprovals` (Duyệt tin tuyển dụng)
- **Route:** `/admin/postings` · **Guard:** `ADMIN` · **Use Cases:** `UC-30` · **APIs:** `FN-ADM-03`, `FN-ADM-04`, `FN-POST-02`.
- **1 Chức năng chính:** Kiểm duyệt nội dung tin tuyển dụng ở trạng thái `PENDING_APPROVAL` trước khi cho phép `PUBLISHED`.
- **Bố cục (`max-width: 1360px`):**
  - Header + pill trạng thái cờ `POSTING_REQUIRES_ADMIN_APPROVAL` (`Bật` / `Tắt`) + Bộ lọc (`status` mặc định `PENDING_APPROVAL`, `organizationId`, `termId`, `keyword`).
  - Bảng hàng chờ: `Tiêu đề tin` | `Đơn vị` (kèm `organizationApprovalStatus`) | `Chỉ tiêu` | `Hạn nộp` | `Trạng thái` | `Thao tác` (`Xem chi tiết`, `Duyệt`, `Từ chối`).
  - Drawer trượt bên phải (khi bấm `Xem chi tiết`): Hiện JD, yêu cầu, kỹ năng, ngành từ `FN-POST-02` và 2 nút `Duyệt` / `Từ chối` (bắt buộc `reason` khi `REJECT`).
- **Stitch Prompt (`SCR-24`):**
```text
Design the Admin Job Posting Approvals screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Duyệt tin tuyển dụng" + system flag pill "Duyệt tin: Đang bật" (#FFF4EC).
Filter bar: status select (default "PENDING_APPROVAL"), Organization select, Term select, keyword search.
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Tiêu đề tin", "Đơn vị tiếp nhận", "Chỉ tiêu", "Hạn nộp", "Trạng thái" (StatusBadge), "Thao tác" ("Xem JD", FPT Orange "Duyệt", Red outline "Từ chối").
Clean spacious rows, slide-over drawer preview concept for reviewing JD details before deciding.
```

---

#### `SCR-25` — `admin/Users` (Quản lý người dùng)
- **Route:** `/admin/users` · **Guard:** `ADMIN` · **Use Cases:** `UC-31` · **APIs:** `FN-ADM-05`, `FN-ADM-06`, `FN-ADM-07`.
- **1 Chức năng chính:** Tra cứu tài khoản toàn hệ thống, khóa/mở khóa, đổi vai trò hoặc cấp lại mật khẩu FEID gửi qua email sinh viên.
- **Bố cục (`max-width: 1360px`):**
  - Filter bar: `role` (`STUDENT|RECRUITER|ADMIN`), `status` (`PENDING|ACTIVE|LOCKED`), `loginProvider` (`GOOGLE|FEID`), `keyword` (`Email` / `Display_Name` / `Feid_Username`).
  - Bảng 7 cột: `Tài khoản` (`displayName` + `email`) | `Loại đăng nhập` (`GOOGLE`/`FEID` + `feidUsername`) | `Vai trò` | `Trạng thái` (`StatusBadge` + cảnh báo nếu đang `lockoutEndsAt`) | `Đăng nhập cuối` | `Thao tác` (`Khóa/Mở`, `Đổi vai trò`, `Reset mật khẩu FEID` chỉ hiện khi `loginProvider = FEID`).
  - Modal khóa tài khoản bắt buộc nhập `lockReason`; Modal Reset FEID khẳng định mật khẩu mới gửi trực tiếp qua Gmail SMTP (không hiện trên UI).
- **Stitch Prompt (`SCR-25`):**
```text
Design the Admin User Management screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Quản lý người dùng" + filter row (Role select, Status select, Provider select GOOGLE/FEID, search input).
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Người dùng" (Display name + email), "Xác thực" (GOOGLE or FEID badge + MSSV), "Vai trò" (STUDENT/RECRUITER/ADMIN), "Trạng thái" (ACTIVE/LOCKED/PENDING StatusBadge), "Đăng nhập cuối", and "Thao tác" ("Khóa/Mở", "Đổi quyền", and conditional "Cấp lại MK FEID" button for FEID accounts only). Clean typography, zero clutter.
```

---

#### `SCR-26` — `admin/Catalogs` (Danh mục ngành và kỹ năng)
- **Route:** `/admin/catalogs` · **Guard:** `ADMIN` · **Use Cases:** `UC-32` · **APIs:** `FN-ADM-08`, `FN-ADM-09`, `FN-ADM-10`.
- **1 Chức năng chính:** Quản lý danh mục chuẩn dùng chung toàn hệ thống gồm **Ngành học (`Major`)** và **Kỹ năng (`Skill`)**.
- **Bố cục (`max-width: 1120px`):**
  - 2 Tab: `Ngành học (Majors)` | `Kỹ năng (Skills)`.
  - Thanh công cụ: ô tìm `keyword`, filter `category` (tab Skills), toggle `Hiện mục đã ẩn` (`includeInactive`), nút cam `"+ Thêm mới"`.
  - Bảng 5 cột: `Mã` (tab Majors) / `Nhóm` (tab Skills) | `Tên hiển thị` | `Trạng thái` (`Hoạt động` / `Đã ẩn`) | `Thao tác` (`Sửa / Bật-Tắt`).
- **Stitch Prompt (`SCR-26`):**
```text
Design the Admin Catalogs (Majors & Skills) screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1120px) on #FAFAFA canvas.
Header: H1 "Danh mục Ngành & Kỹ năng" + primary FPT Orange button "+ Thêm mục mới".
2-tab switcher ("Ngành học (Majors)" | "Kỹ năng (Skills)"), search bar, category filter (for Skills), and "Hiện mục đã ẩn" toggle.
Clean white table card (#FFFFFF, 14px radius, 1px #E7E9EE) with columns: "Mã / Nhóm" (e.g., SE / FRAMEWORK), "Tên hiển thị", "Trạng thái" (Active/Inactive pill), and "Sửa" action.
```

---

#### `SCR-27` — `admin/Terms` (Kỳ OJT và tham số kỳ)
- **Route:** `/admin/terms` · **Guard:** `ADMIN` · **Use Cases:** `UC-32` · **APIs:** `FN-ADM-11`, `FN-ADM-12`, `FN-ADM-13`, `FN-ADM-14`.
- **1 Chức năng chính:** Khởi tạo kỳ OJT, đặt kỳ hiện tại (`isCurrent`), cấu hình 7 mốc thời gian (`TermMilestone`) và các tham số vận hành theo kỳ (`TermSetting`).
- **Bố cục (`max-width: 1280px`):**
  - Header: `"Kỳ OJT & Tham số kỳ"` + nút `"+ Tạo kỳ OJT mới"`.
  - Danh sách kỳ bên trái / trên (`termCode`, `termName`, `startsAt - endsAt`, badge `"Kỳ hiện tại"`).
  - 2 Tab chi tiết cho kỳ đang chọn:
    - **Tab Mốc thời gian (`TermMilestone`):** 7 dòng tương ứng 7 loại mốc (`ORIENTATION`, `REGISTRATION_OPEN`, `REGISTRATION_CLOSE`, `INTERVIEW_PERIOD`, `OFFER_DEADLINE`, `OJT_START`, `OJT_END`) kèm `startsAt`, `endsAt`.
    - **Tab Tham số kỳ (`TermSetting`):** Bảng khóa-giá trị (`MAX_CONCURRENT_APPLICATIONS`, `OFFER_DEFAULT_TTL_HOURS`, `REMINDER_FIRST_HOURS`, ...) cho phép sửa và lưu (`FN-ADM-14`).
- **Stitch Prompt (`SCR-27`):**
```text
Design the Admin OJT Terms, Milestones & Term Settings screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1280px) on #FAFAFA canvas.
Header: H1 "Kỳ OJT & Tham số kỳ" + primary FPT Orange button "+ Tạo kỳ OJT mới".
Top horizontal term selector cards (e.g., "FA26 · Kỳ hiện tại" highlighted with #FFF4EC and #F37021 border, "SU26", "SP27").
Below: White card with 2 tabs ("7 Mốc thời gian (Milestones)" | "Tham số kỳ (TermSetting)"):
- Milestones view: clean 4-column table (Loại mốc, Bắt đầu, Kết thúc, Ghi chú) + "Lưu mốc thời gian" button.
- TermSettings view: structured key-value rows (Mã tham số, Giá trị nhập theo kiểu INT/DECIMAL/TEXT, Mô tả) + "Cập nhật tham số" button.
```

---

#### `SCR-28` — `admin/SystemConfig` (Cấu hình hệ thống)
- **Route:** `/admin/system-config` · **Guard:** `ADMIN` · **Use Cases:** `UC-32` · **APIs:** `FN-ADM-15`, `FN-ADM-16`.
- **1 Chức năng chính:** Chỉnh sửa các tham số toàn cục trong `SystemConfig` đúng kiểu dữ liệu (`BOOL`, `INT`, `DECIMAL`, `TEXT`) mà không cần sửa code.
- **Bố cục (`max-width: 1200px`):**
  - Header + ô tìm kiếm `configCode` + 1 dòng chú thích `"Thay đổi cấu hình chỉ áp dụng cho giao dịch mới (BR-ADM-CFG-002)"`.
  - Bảng 5 cột: `Mã tham số (Config_Code)` | `Giá trị hiện tại` (Switch nếu `BOOL`, input số nếu `INT`/`DECIMAL`, input chữ nếu `TEXT`) | `Kiểu` | `Mô tả` | `Cập nhật & Lưu` (hiển thị `updatedByDisplayName` + nút `"Lưu"` khi dòng thay đổi).
- **Stitch Prompt (`SCR-28`):**
```text
Design the Admin Global System Config screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1200px) on #FAFAFA canvas.
Header: H1 "Cấu hình hệ thống (SystemConfig)" + search input "Lọc theo mã cấu hình..." + 1-line subtle info pill "Áp dụng cho các giao dịch mới".
White table card (#FFFFFF, 14px radius, 1px #E7E9EE):
Columns: "Mã cấu hình" (monospace e.g. POSTING_REQUIRES_ADMIN_APPROVAL, FEID_PASSWORD_MIN_LENGTH), "Giá trị" (clean toggle switch for BOOL, compact numeric input for INT/DECIMAL), "Kiểu", "Mô tả ngắn", and "Cập nhật" (last updated user + soft-orange "Lưu" button). Clean 56px rows.
```

---

#### `SCR-29` — `admin/EligibleImport` (Nhập SV đủ điều kiện và cấp FEID)
- **Route:** `/admin/terms/:termId/eligible-students` · **Guard:** `ADMIN` · **Use Cases:** `UC-40` · **APIs:** `FN-ADM-17`, `FN-ADM-18`, `FN-ADM-07`, `FN-ADM-11`.
- **1 Chức năng chính:** Nhập danh sách sinh viên đủ điều kiện OJT theo kỳ (từ tệp Excel/CSV hoặc FAP giả lập), tự động cấp tài khoản FEID gửi qua email trường và theo dõi trạng thái `TermEnrollment`.
- **Bố cục (`max-width: 1360px`):**
  - Header + Select chọn kỳ (`termId`).
  - **Khối Import gọn (trên cùng):** Chọn nguồn (`Tải tệp .xlsx / .csv` | `Đồng bộ FAP giả lập`), checkbox `"Tự động cấp tài khoản FEID cho SV chưa có"` (`issueFeidAccounts` mặc định bật), nút cam `"Thực hiện nhập"`. Sau khi chạy xong hiển thị 4 badge tổng kết (`importedCount`, `issuedFeidCount`, `ineligibleCount`, `skippedCount` + danh sách lỗi dòng nếu có). Nhắc rõ: *"Mật khẩu khởi tạo gửi thẳng về email SV, không hiển thị tại đây."*
  - **Bảng danh sách `TermEnrollment` bên dưới:** Bộ lọc (`status`, `majorId`, `keyword`) + bảng `MSSV` | `Họ tên` | `Email` | `Ngành` | `Trạng thái kỳ` (`StatusBadge`) | `Orientation` | `Thao tác` (`Cấp lại MK FEID`).
- **Stitch Prompt (`SCR-29`):**
```text
Design the Admin Eligible Student Import & FEID Provisioning screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Nhập SV đủ điều kiện & Cấp FEID" + Term select "Kỳ FA26".
Top import card (#FFFFFF, 16px radius, 1px #ECE4DC, 20px padding): radio source toggle ("Tải tệp Excel/CSV" | "Đồng bộ từ FAP giả lập"), file picker, checkbox "Cấp tài khoản FEID và gửi mật khẩu qua Gmail SMTP", and primary FPT Orange CTA "Nhập danh sách". Also show compact 4-chip import result summary ("Đã nhập: 120 · Cấp FEID: 95 · Không đủ ĐK: 8 · Bỏ qua: 2").
Bottom table card: filters (Status, Major, Keyword) + clean table (MSSV, Họ tên, Email, Ngành, Trạng thái TermEnrollment, Orientation, "Cấp lại MK FEID" outline button).
```

---

#### `SCR-30` — `admin/KnowledgeBase` (Tri thức RAG và câu hỏi chuyển lên)
- **Route:** `/admin/knowledge-base` · **Guard:** `ADMIN` · **Use Cases:** `UC-42` · **APIs:** `FN-ADM-21`, `FN-ADM-22`, `FN-ADM-23`, `FN-ADM-24`, `FN-ADM-25`.
- **1 Chức năng chính:** Quản lý kho tài liệu tri thức RAG nạp vào Qdrant và trả lời các câu hỏi rủi ro do Chatbot chuyển lên Phòng QHDN.
- **Bố cục (`max-width: 1360px`):**
  - 2 Tab rõ ràng:
    - **Tab 1 — Kho tri thức RAG:** Bộ lọc (`documentType`, `isActive`, `applicableTermCode`, `keyword`) + nút `"+ Nạp tài liệu mới"` (`Modal`: upload PDF/DOCX/TXT/MD <= 20MB, `documentTitle`, `sourceName`, `documentType`, `applicableTermCode`, `effectiveFromAt`, `effectiveToAt`, `confidenceLevel`) + bảng tài liệu (`documentTitle`, `sourceName`, `documentType`, `applicableTermCode`, hiệu lực, trạng thái `isIndexed` Qdrant, nút `"Vô hiệu hóa"`).
    - **Tab 2 — Câu hỏi chuyển lên QHDN:** Bộ lọc (`handlingStatus` mặc định `PENDING`, `termCode`) + bảng câu hỏi (`studentCode` + `studentName`, `questionText`, `contextTermCode`, `escalatedAt`, `StatusBadge`, nút `"Trả lời"` mở Modal nhập `answerText`, chọn `ANSWERED|CLOSED`, checkbox `"Lưu thành tài liệu tri thức mới"` + `knowledgeTitle`).
- **Stitch Prompt (`SCR-30`):**
```text
Design the Admin RAG Knowledge Base & Escalated Questions screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1360px) on #FAFAFA canvas.
Header: H1 "Tri thức RAG & Câu hỏi chuyển lên" + 2-tab switcher ("Kho tài liệu RAG" | "Câu hỏi chờ P. QHDN (4)").
- Tab 1: Filter bar (Loại tài liệu, Kỳ, Trạng thái) + FPT Orange "+ Tải lên tài liệu" button, clean table (Tiêu đề, Nguồn, Loại, Kỳ áp dụng, Hiệu lực, Chỉ mục Qdrant badge, "Vô hiệu hóa").
- Tab 2: Filter (PENDING/ANSWERED/CLOSED) + clean table (Sinh viên, Nội dung câu hỏi, Kỳ, Ngày chuyển, Trạng thái, FPT Orange "Trả lời" button opening a concise reply modal with toggle "Lưu làm tri thức RAG mới").
```

---

#### `SCR-31` — `admin/SkillGap` (Thiếu hụt kỹ năng)
- **Route:** `/admin/skill-gap` · **Guard:** `ADMIN` · **Use Cases:** `UC-34` · **APIs:** `FN-ADM-20`.
- **1 Chức năng chính:** Đối chiếu cung–cầu kỹ năng giữa nhu cầu doanh nghiệp (`JobPosting_Skill`) và hồ sơ CV sinh viên (`CV_Skill`) để phát hiện kỹ năng thiếu hụt theo kỳ/ngành.
- **Bố cục (`max-width: 1280px`):**
  - Header + Bộ lọc (`termId`, `majorId`, checkbox `includeAiSummary`).
  - Banner cảnh báo vàng nhạt nếu cỡ mẫu `< SKILL_GAP_MIN_SAMPLE_SIZE` (`5`) theo `BR-ADM-REP-002`.
  - **2 Khối chính:**
    - Khối trên: Biểu đồ cột ghép ngang trực quan (Nhu cầu DN màu cam `#F37021` vs Nguồn cung CV sinh viên màu xanh dương `#2563EB`) + bảng số liệu chi tiết từng kỹ năng (`skillName`, `demandCount`, `supplyCount`, `gapRate %`).
    - Khối dưới/bên: Thẻ `"Tóm tắt nhận xét AI"` (`aiSummary`, có nhãn `"AI chỉ mang tính tham khảo"`; ẩn/fallback nếu `fallbackActive = true` mà vẫn giữ nguyên số liệu SQL).
- **Stitch Prompt (`SCR-31`):**
```text
Design the Admin Skill-Gap Analytics screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1280px) on #FAFAFA canvas.
Header: H1 "Phân tích thiếu hụt kỹ năng" + Term select, Major select, and toggle "Kèm nhận xét AI".
2-row clean analytics layout:
- Main card (#FFFFFF, 16px radius, 1px #ECE4DC, 24px padding): Grouped horizontal bar chart comparing "Nhu cầu Doanh nghiệp" (#F37021) vs "Kỹ năng trên CV Sinh viên" (#2563EB) for top 10 skills, paired with a clean 4-column data table (Kỹ năng, Nhu cầu DN, Nguồn cung SV, Mức thiếu hụt %).
- Bottom compact AI summary card (#FFF4EC tint, border #FFD9BF): advisory tag "AI chỉ mang tính tham khảo", 3 concise bullet insights on curriculum gaps.
```

---

#### `SCR-32` — `admin/FapExport` (Xuất kết quả sang FAP)
- **Route:** `/admin/terms/:termId/fap-exports` · **Guard:** `ADMIN` · **Use Cases:** `UC-43` · **APIs:** `FN-ADM-26`, `FN-ADM-11`.
- **1 Chức năng chính:** Tổng hợp kết quả chốt vị trí OJT cuối kỳ (kể cả sinh viên `AWAITING_ASSIGNMENT`) để tải tệp `XLSX`/`CSV` hoặc đẩy sang hệ thống FAP giả lập.
- **Bố cục (`max-width: 1200px`):**
  - Header: `"Xuất kết quả OJT sang FAP"` + Select chọn kỳ (`termId`).
  - **Khối cấu hình xuất & KPI tóm tắt (`1fr 1fr`):**
    - Trái: 3 thẻ số nhỏ (`totalRecords`, `placedCount`, `awaitingAssignmentCount`).
    - Phải: Form xuất gọn (`mode`: Radio `Tải tệp về máy (DOWNLOAD_FILE)` | `Đẩy sang FAP giả lập (PUSH_FAP)`, `format`: `XLSX | CSV`, checkbox `includeAwaitingAssignment` mặc định bật) + nút chính cam FPT `"Xuất kết quả"`.
  - **Bảng xem trước kết quả chốt vị trí bên dưới:** `MSSV` | `Họ tên` | `Trạng thái chốt` | `Đơn vị tiếp nhận` | `Vị trí` | `Thời điểm chốt`.
- **Stitch Prompt (`SCR-32`):**
```text
Design the Admin FAP Result Export screen for SmartOJT using Arial font and Admin topbar.
Container (max-width 1200px) on #FAFAFA canvas.
Header: H1 "Xuất kết quả OJT sang FAP" + Term select "Kỳ FA26".
Top 2-column summary & export card (#FFFFFF, 16px radius, 1px #ECE4DC, 24px padding):
- Left: 3 compact KPI pills ("Tổng hồ sơ: 840", "Đã chốt (PLACED): 612", "Chờ trường phân bổ: 18").
- Right: Clean export controls — Mode radio ("Tải tệp về máy" | "Đẩy sang FAP giả lập"), Format select ("XLSX" | "CSV"), checkbox "Bao gồm SV AWAITING_ASSIGNMENT", and primary FPT Orange CTA button "Xuất kết quả".
Bottom card: Clean preview table (MSSV, Họ tên, Trạng thái, Đơn vị tiếp nhận, Vị trí, Ngày chốt) with pagination.
```

---

## PHỤ LỤC — CHECKLIST NGHIỆM THU GIAO DIỆN STITCH

- [ ] **100% Font `Arial`** trên mọi thành phần UI (không `Inter`, không serif).
- [ ] **Logo FPT Education / FPT University** hiện diện chuẩn xác trên Topbar mọi màn hình và đầu Card Đăng nhập (`SCR-01`), Đổi mật khẩu (`SCR-02`), Đăng ký đơn vị (`SCR-14`).
- [ ] **Bảng màu đồng nhất** lấy từ `aithucchien.learnharness.org` + `voting-veteran.vercel.app` (`#FFFCF9` / `#FAFAFA` / `#FFFFFF` / `#F37021` / `#17141F`, tuyệt đối không tím neon, không đen `#000000`).
- [ ] **Header 1 hàng thoáng, sạch**, menu phẳng theo vai trò (tối đa 6 mục), có chuông thông báo real-time (`SCR-13`) và pill tài khoản.
- [ ] **Đăng nhập `SCR-01` đúng 2 tab `Google` và `FEID`**; không có tự đăng ký, không có quên mật khẩu tự phục vụ.
- [ ] **Không nhồi nhét chữ**: mỗi card tối đa 3–4 điểm dữ liệu, tiêu đề ngắn, không đoạn văn dài trên giao diện thao tác.
- [ ] **1 màn hình = 1 chức năng chính**, bao phủ trọn vẹn 32 màn hình `SCR-01`..`SCR-32` và ẩn khối Phase 2 (`FN-AI-11` trên `SCR-19`).
