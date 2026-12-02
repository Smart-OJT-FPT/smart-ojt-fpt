# Kế hoạch sinh bộ tài liệu `docs/` (10 file) – SmartOJT – Đề tài 05

> **Trạng thái:** KẾ HOẠCH đã chốt với nhóm ngày 02/12/2026. File 01 đã xong; 9 file còn lại làm tuần tự, mỗi file có cổng duyệt.
> **Mục tiêu cuối:** `docs/10. SRS: SmartOJT System.docx` và bộ tài liệu đủ chặt để Agent khác code end-to-end **không phải đoán** (mọi ID, route, bảng, cột, mã lỗi, tham số đều tra được về một nguồn).
> **Khuôn mẫu:** `/Users/nguyenvanminhtam/Documents/AI-Modern/docs` (bộ VeggieLife). Tên file, cấu trúc mục, font, cỡ chữ, màu chữ, bảng, header/footer phải **giống mẫu**; chỉ thay nội dung.

---

## 1. Quyết định đã chốt (Decision Log tài liệu)

| Mã | Quyết định | Hệ quả |
|---|---|---|
| DOC-01 | Phạm vi đặc tả = **Must + Should**. Could (UC26 GitHub Verification) chỉ liệt kê ở mục Phase 2 như mẫu | 02, 03, 07, 08, 09 có mục "Phase 2 (ngoài MVP)" |
| DOC-02 | Hạ tầng ngoài **theo System Architecture** (plan/5): Google OAuth, Cloudinary (CV PDF, signed URL), Gmail SMTP, FAP giả lập, Gemini 3.8 Flash; thông báo in-app qua SignalR. **Bỏ FCM, Resend, "Object Storage" chung** | Vẽ lại Context Diagram (plan/2) và Use Case Diagram (plan/9) cho khớp |
| DOC-03 | Đăng nhập **Google OAuth + FEID**. FEID = **mật khẩu nội bộ, tài khoản do Admin cấp**: Admin nhập danh sách SV từ FAP giả lập, hệ thống cấp tài khoản (MSSV + mật khẩu BCrypt), bắt đổi mật khẩu lần đầu. Không có tự đăng ký. Recruiter và Admin đăng nhập bằng Google (Admin đầu tiên được seed) | Sửa `model_data.py` (Account), thêm BR + tham số vào 01, thêm UC cấp tài khoản; FEID không còn là hệ thống ngoài |
| DOC-04 | Triển khai: **1 VPS + Docker Compose + Caddy** (HTTPS tự động) cho FE, BE, AI, SQL Server, Redis, Qdrant | File 05 viết theo skill `docker-deploy-caddy` |
| DOC-05 | File 06 **sinh lại từ `plan/4 .../model_data.py`** theo đúng khuôn 06 (không copy file cũ) | `model_data.py` vẫn là nguồn sự thật duy nhất của dữ liệu |
| DOC-06 | Làm **tuần tự có cổng duyệt**, dựng catalog dùng chung trước | Thứ tự ở mục 6 |
| DOC-07 | File 10 SRS viết **tiếng Anh** như mẫu; 02–09 tiếng Việt, tiêu đề song ngữ như mẫu. ID giữ nguyên ở mọi ngôn ngữ | Catalog lưu cả `name_vi` và `name_en` |
| DOC-08 | Hình mockup màn hình trong 09/10: **khung chữ "Screen mockup will be added after UI implementation"** giữ đúng vị trí Figure | Thay bằng ảnh chụp UI thật sau khi code |
| DOC-09 | Mã Use Case giữ số của Use Case Diagram plan/9 và viết theo dạng mẫu: `UC01` → `UC-01` … `UC39` → `UC-39` (UC16 đã bỏ, không đánh lại số) | Truy vết diagram ↔ tài liệu 1:1 |

---

## 2. Danh mục 10 file đầu ra và định dạng bắt buộc

Mỗi file: **mở chính file mẫu làm gốc** (giữ styles, numbering, section, header/footer), xóa thân, sinh nội dung mới, sao chép (deepcopy) bảng mẫu làm khuôn. Không dựng style từ đầu.

| # | Tên file (đúng từng ký tự) | Mẫu | Khổ giấy | Kiểu tiêu đề | Footer / Header | Font chính |
|---|---|---|---|---|---|---|
| 01 | `01. Business Rules.docx` | đã xong | Letter dọc | Heading 1/2 | `SmartOJT Core Platform \| Business Rules Specification Guide` | TNR 8.5–10.5, Arial tiêu đề |
| 02 | `02. Use Case Specification.docx` | 02 | Letter dọc | Heading 1 + Heading 3 (mỗi UC) | `SmartOJT Core Platform \| Use Case Specification` | TNR 10, bảng 4 cột 15 trường |
| 03 | `03. Functional Requirements.docx` | 03 | Letter dọc | **Đoạn in đậm** (không Heading) | `SmartOJT Core Platform \| Backend Functional Requirements …` | TNR 10, thẻ FN 14 dòng × 4 cột |
| 04 | `04. Nonfunctional Requirements Specification.docx` | 04 | **A4 dọc** | Heading 1/2/3 | Header `Nonfunctional Requirements Specification for SmartOJT`; footer `Copyright © 2026 by Nhóm 2 · VETERAN - SmartOJT Project` | TNR 11, bảng 9.5, Planguage |
| 05 | `05. Architecture and Deployment.docx` | 05 | **A4 ngang** | Heading 2/3 (kiểu pandoc) | không có | TNR 10, code Courier New 9 |
| 06 | `06. Logical Data Model Specification.docx` | 06 | Letter dọc | **Đoạn in đậm** (style Normal) | `SmartOJT Core Platform \| Logical Data Model Specification` | TNR 9.5 bảng, Arial tiêu đề |
| 07 | `07. API Specification.docx` | 07 | Letter dọc | **Đoạn in đậm** | `SmartOJT Core Platform \| RESTful API Specification …` | TNR 10, code Consolas |
| 08 | `08. OpenAPI Specification.yaml` | 08 | – | – | – | OpenAPI **3.0.3** |
| 09 | `9. UI Screen Specification.docx` (**không có số 0 đứng đầu**, như mẫu) | 09 | **A4 ngang** | Heading 2/3 (kiểu pandoc), có TOC | không có | TNR 10, code Courier New 9 |
| 10 | `10. SRS: SmartOJT System.docx` | 10 | **A4 dọc**, lề trái 1417 twips, trên 1132 | Heading 1–4, trang bìa logo FPT | footer ` \| Page` | Theo theme mẫu; tiếng Anh |

Ghi chú:
- Dấu `:` trong tên file 10 hợp lệ trên macOS nhưng **hỏng khi checkout trên Windows**. Giữ đúng mẫu; nếu nhóm có máy Windows thì xuất thêm bản `10. SRS - SmartOJT System.docx`.
- 05 và 09 của mẫu được tạo bằng pandoc (style `Compact`, `First Paragraph`, `Source Code`). Sinh 2 file này bằng: Python tạo Markdown → `pandoc --reference-doc="<mẫu>.docx"` → hậu xử lý khổ ngang. Các file còn lại dùng python-docx.
- Trang bìa, Revision History, dòng "Prepared by…", "Ban Thẩm định Kỹ thuật…", "Căn cứ tiêu chuẩn…" lấy đúng khuôn của file 01 SmartOJT (Nhóm 2 · VETERAN, môn AI Modern Fall 2026).
- Toàn bộ quy tắc văn phong theo skill `fomatdocument`: không emoji, không callout màu, chữ đen, viền bảng 1.5pt ngoài / 0.75pt trong.

---

## 3. Nội dung từng file và nguồn dữ liệu SmartOJT

| # | Cấu trúc (theo mẫu) | Lấy dữ liệu từ |
|---|---|---|
| 02 | 1. Tác nhân và danh mục UC · 2. Ma trận UC ↔ Diagram ↔ FN · 3–5. Đặc tả UC theo nhóm (Common, Student, Recruiter, Admin, System) · Phase 2 | plan/9 (UC, include/extend), plan/3 (bước flow), 01 (BR), catalog FN |
| 03 | 1. Tổng quan · 2. Template thẻ FN · 3. Đặc tả theo module (3.1 AUTH … ) · 4. Phase 2 · 5. Phân công | catalog FN, 01, `model_data.py` (Database Interactions), plan/6 (Controller/Service) |
| 04 | 1. Giới thiệu · 2. Ưu tiên NFR · 3. Ràng buộc · 4. Giao diện ngoại vi · 5. 13 thuộc tính chuẩn + AI Quality + Privacy (Planguage) · 6. Đánh đổi · 7. Kiểm chứng · 8. Truy vết · Phụ lục A–C | plan/0 §6 (harness, guardrails), 01 Phụ lục A (tham số), plan/5 |
| 05 | 1. Bối cảnh (đối chiếu Context Diagram) · 2. Thành phần, middleware · 3. Luồng dữ liệu quan trọng · 4. Khóa Redis, job nền · 5. Môi trường · 6. Biến môi trường · 7. Docker Compose · 8. CI/CD · 9. Triển khai (VPS + Caddy) · 10. Vận hành · 11. Quyết định kiến trúc | plan/5, plan/6, `.env.example`, `docker-compose.yml`, skill `docker-deploy-caddy` |
| 06 | 1–2. Tổng quan, phân nhóm 28 bảng · 3.x Thẻ từng bảng (6 cột Data Dictionary) · ràng buộc, chỉ mục | `model_data.py` (sau khi thêm cột FEID) |
| 07 | Phần 1 Phương pháp luận · Phần 2 Năm quy tắc toàn cục (envelope, routing, paging, Design-First, JWT) · Phần 3 Mã lỗi · Phần 4 Đặc tả theo module · Phase 2 | catalog FN + catalog API (cùng nguồn với 08) |
| 08 | `info`, `servers`, `securitySchemes` (Bearer JWT, internal API key), `components/schemas` (Envelope, ErrorEnvelope, DTO), `tags`, `paths` | **Sinh cùng nguồn với 07**, kiểm tra bằng `openapi-spec-validator` |
| 09 | 1. Quy ước chung + 1.1 Hành vi theo mã lỗi · 2. Danh mục màn hình (Mã, Route, Người làm, FN) · 3. Đặc tả từng SCR | catalog SCR, catalog FN, mã lỗi |
| 10 | Bìa · TOC · I. Overview (1 Introduction, 2 Main Flows, 3 BR, 4 Use Cases, 5 System Functions) · II. High Level Design (Conceptual ERD, Logical ERD, Database Design) · III. Functional Requirements (mỗi nhóm: a. SCR, b. thẻ FN Karl Wiegers) | Tổng hợp 01–09; nhúng ảnh Context, 4 Swimlane, Use Case, Conceptual/Logical ERD, Architecture |

---

## 4. Kiến trúc sinh tài liệu (chống ảo giác)

Mẫu VeggieLife sinh 03/07/08/09 từ một nguồn dữ liệu chung (`scripts/master_spec/data_*.py`). SmartOJT làm tương tự:

```
plan/8. Docs Generators/
├── README.md                     # tài liệu này
├── generate_01_business_rules.py # đã có
├── appendix_data_01.py           # đã có (Phụ lục A: tham số; B: trạng thái; C: câu hỏi; D: lộ trình)
├── master_spec/                  # NGUỒN SỰ THẬT DUY NHẤT cho 02–10
│   ├── catalog.py                # Actor, UC, FN, API route, SCR, module, người phụ trách
│   ├── data_uc.py                # 15 trường cho mỗi UC
│   ├── data_fn_<module>.py       # thẻ FN: route, role, PRE/POST, DTO, steps, response, errors, DB
│   ├── data_screens.py           # SCR: route, guard, trường, validate, hành vi lỗi
│   ├── data_nfr.py               # NFR + Planguage
│   ├── errors.py                 # bảng mã lỗi ERR_* dùng chung 03/07/08/09
│   └── shared.py                 # import BR từ 01, tham số từ appendix_data_01, bảng/cột từ model_data.py
├── docx_kit.py                   # hàm dùng chung: mở mẫu, xóa thân, clone bảng, font, viền
├── generate_02_use_cases.py … generate_10_srs.py
├── export_diagrams.py            # SVG → PNG cho 05 và 10
└── verify_docs.py                # cổng chất lượng (mục 7)
```

Nguyên tắc: generator **chỉ đọc** `master_spec/`, 01 và `model_data.py`; không gõ tay ID, tên bảng, tên cột, mã BR hay tham số trong code sinh. Đổi một chỗ, chạy lại là mọi file khớp.

Chuyển SVG sang PNG (python-docx không nhúng SVG; máy hiện chưa có `rsvg-convert`, `cairosvg`, `drawio`): thử `qlmanage -t -s 2400` có sẵn trên macOS; nếu ảnh xấu thì `brew install cairo && pip3 install cairosvg`.

---

## 5. Catalog dự kiến (bản nháp, chốt ở Bước 0)

### 5.1 Use Case

- Giữ `UC-01` … `UC-39` theo plan/9 (UC-16 bỏ). UC-26 GitHub Verification sang Phase 2.
- **Thêm** (cần vẽ vào plan/9):
  - `UC-40` Import eligible students & issue FEID accounts (Admin, AD-03/BR-10, DOC-03).
  - `UC-41` Change password (User FEID, bắt buộc lần đầu).
  - `UC-42` Answer escalated chatbot questions & manage knowledge base (Admin; FLOW-02 bước 20–24).
  - `UC-43` Export OJT results to FAP (Admin; FLOW-04 bước 24–26).
- UC-39 "Log in with FEID" không nối Actor phụ FEID nữa (FEID là xác thực nội bộ).

### 5.2 Module hàm backend (FN) – khoảng 65 hàm

| Module | Phạm vi | Hàm dự kiến |
|---|---|---|
| AUTH | Google, FEID, refresh, logout, đổi mật khẩu, `me` | FN-AUTH-01…06 |
| PROF | Hồ sơ SV, CV (upload Cloudinary ký URL, danh sách, xóa mềm, xem bản gốc) | FN-PROF-01…05 |
| ORG | Đăng ký đơn vị (chờ duyệt), hồ sơ đơn vị, thành viên/người phỏng vấn | FN-ORG-01…04 |
| POST | Tìm/lọc, chi tiết (chỉ tiêu còn lại), tạo nháp, sửa, gửi duyệt/công bố, đóng, tin của tôi | FN-POST-01…07 |
| APP | Nộp đơn, đơn của tôi, dòng thời gian, rút đơn, ứng viên theo tin, shortlist/reject | FN-APP-01…06 |
| INT | Đề xuất ca (kiểm tra trùng 2 chiều), SV xác nhận, xin đổi ca, hủy, ghi kết quả, lịch | FN-INT-01…06 |
| OFR | Gửi Offer, xem, Accept (khóa vị trí), Decline, danh sách đã xác nhận | FN-OFR-01…05 |
| AI | CV Coach, Matching, NL Reschedule, Chat RAG (hỏi, lịch sử, đánh giá), Interview Q&A + rubric, email phản hồi, JD review | FN-AI-01…09 |
| NOTI | Danh sách, đánh dấu đã đọc, SignalR hub | FN-NOTI-01…03 |
| ADM | Duyệt đơn vị, duyệt tin, người dùng, ngành/kỹ năng, kỳ/mốc/TermSetting, SystemConfig, nhập SV + cấp FEID, thống kê, skill-gap, tri thức RAG + trả lời câu hỏi rủi ro, xuất FAP | FN-ADM-01…12 |
| SYS | Job: tự đóng tin, hết hạn Offer + hoàn chỉ tiêu, nhắc 24h/1h, nhắc DN quá 7 ngày | FN-SYS-01…04 |

Route theo plan/6: tiền tố `/api/v1`, AI-Service chỉ nhận lời gọi từ Backend (`X-Internal-Api-Key`).

### 5.3 Màn hình (SCR) – khoảng 32 màn

Auth (Login, ChangePassword) · Student (Dashboard, Profile, CVs, JobSearch, JobDetail + CV Coach, Applications, ApplicationDetail, Interviews + đổi ca AI, Offers, Chatbot, Notifications) · Recruiter (OrgRegister, OrgProfile, Postings, PostingEditor + JD review, Applicants + Matching, ApplicantDetail + PDF highlight + Interview Assistant, InterviewSchedule, Offers & Confirmed) · Admin (Dashboard, Organizations, PostingApprovals, Users, Catalogs, Terms & Settings, SystemConfig, EligibleImport & FEID, KnowledgeBase & Escalations, SkillGap, FapExport).

### 5.4 Quy ước mã khác

- Mã lỗi: `ERR_<NHÓM>_<TÊN>` (ví dụ `ERR_VALIDATION`, `ERR_QUOTA_EXHAUSTED`, `ERR_POSTING_CLOSED`, `ERR_INTERVIEW_CONFLICT`, `ERR_OFFER_EXPIRED`, `ERR_ALREADY_PLACED`, `ERR_INTERNAL`). Mỗi mã gắn một BR trong 01.
- Tham số: chỉ dùng mã đã có trong 01 Phụ lục A (`SystemConfig`, `TermSetting`). Mã mới phải thêm vào `appendix_data_01.py` trước.
- Trạng thái: chỉ dùng tập trong 01 Phụ lục B (14 trạng thái đơn, `Posting_Status`, `Interview_Status`, `Offer_Status`, `Enrollment_Status`).

---

## 6. Lộ trình tuần tự có cổng duyệt

| Bước | Việc | Đầu ra | Cổng duyệt (nhóm xem gì) |
|---|---|---|---|
| **0a** | Cập nhật dữ liệu theo DOC-03, thêm vào `Account` (tên đặt theo Gate G7 ISO/IEC 11179): `Login_Provider` (GOOGLE \| FEID), `Feid_Username` (MSSV, UNIQUE có lọc NOT NULL; không JOIN sang `StudentProfile` khi đăng nhập), `Password_Hash` (NULL với Google), `Is_Password_Change_Required`, `Failed_Login_Count`, `Lockout_Ends_At`. Khóa tạm do sai mật khẩu chỉ dùng `Lockout_Ends_At`, **không** đổi `Account_Status` sang `LOCKED` (LOCKED vẫn là khóa thủ công của Admin, kèm `Lock_Reason`, BR-ADM-USR-002). Chạy lại `build_logical_erd.py`, `build_data_dictionary.py`, `verify_logical.py` (8/8 PASS), `build_readme.py`; cập nhật Conceptual nếu đổi thực thể | plan/4 đồng bộ | 8 Gate PASS, sơ đồ không vỡ |
| **0b** | Thêm BR FEID (cấp tài khoản, chuẩn mật khẩu, đổi lần đầu, khóa tạm sau N lần sai) và tham số (`FEID_PASSWORD_MIN_LENGTH`, `LOGIN_MAX_FAILED_ATTEMPTS`, `LOGIN_LOCKOUT_MINUTES`…) vào 01 và `appendix_data_01.py`; sinh lại 01. **Giữ nguyên cách trình bày hiện tại của 01** (quyết định 02/12/2026: file và sơ đồ đã có chỉ được thêm/bớt nội dung, không đổi trình bày); Gate F1 của 01 so với chính bản 1.0, không so với mẫu VeggieLife | `docs/01` bản 1.1 | Revision History ghi lý do |
| **0c** | Vẽ lại Context Diagram và Use Case Diagram theo DOC-02, DOC-03, mục 5.1. Script thật: `present/1. website-present-introdcution/src/context_dfd.py` (Context, README plan/2 còn trỏ tới `website-present/` đã xóa) và `.agent/skills/project-analysis-site/scripts/`; Use Case Diagram **chỉ có .drawio, sửa tay** trên draw.io rồi xuất SVG. Sau đó cập nhật trang present (cùng dùng các SVG này) | SVG + drawio mới ở plan/2, plan/9 | Không còn FCM/Resend/Object Storage; có FEID nội bộ, UC-40…43 |
| **0d** | Đánh giá **dùng lại hoặc loại** từng generator có sẵn trong `.agent/skills`: `use-case-generator`, `functional-requirements`, `nfr-specification`, `api-specification`, `logical-data-modeling`, `srs-document` (`generate_srs_docx.py` kèm asset logo FPT). Phần dùng được gom vào `docx_kit.py`. Dựng `master_spec/catalog.py`, `errors.py`, `verify_docs.py`; sửa cột `deliverable` của T-002…T-013 trong `plan/7 .../tasks.csv` trỏ về đúng 10 file `docs/` (hiện trỏ `docs/SRS/*.md`, `docs/api/openapi.yaml`, `docs/design/*`, sẽ sinh file trùng). Cài thêm: `pip3 install openapi-spec-validator` | Catalog UC/FN/API/SCR | **Duyệt danh sách ID** trước khi viết nội dung |
| 1 | File 06 | `docs/06…docx` | 28 bảng khớp `model_data.py` |
| 2 | File 02 | `docs/02…docx` | Mỗi UC có đủ 15 trường, BR tồn tại trong 01 |
| 3 | File 03 | `docs/03…docx` | Mỗi FN có Database Interactions khớp bảng/cột thật |
| 4 | File 07 + 08 (cùng nguồn) | `docs/07…docx`, `docs/08…yaml` | 08 pass validator; route 07 == 08 |
| 5 | File 09 | `docs/9…docx` | Mỗi SCR trỏ FN có thật, route không trùng |
| 6 | File 04 | `docs/04…docx` | Mỗi NFR đo được (Planguage), gắn tham số/test |
| 7 | File 05 | `docs/05…docx` | Biến môi trường, compose, Caddy khớp file thật |
| 7b | Bản tiếng Anh cho phần văn xuôi 10 dùng lại: thêm trường `*_en` trong `master_spec/` (định nghĩa BR, mô tả UC, mô tả FN, bước xử lý, thông báo lỗi). Không dịch tay trong generator 10 | `master_spec/*_en` | Mỗi ID có đủ bản Việt và Anh |
| 8 | File 10 SRS (tiếng Anh) | `docs/10. SRS: SmartOJT System.docx` | Nhúng đủ hình, TOC, mọi ID khớp 01–09 |
| 9 | Rà soát chéo toàn bộ + cập nhật `docs/README.md` | Bộ 10 file | `verify_docs.py` 0 FAIL |

**Khớp lịch `tasks.csv`:** D1 (02/12) = Bước 0 → 4 (ERD, UC, FR, API là đầu vào của code). D2 (03/12) = Bước 5 → 9. **Agent code bắt đầu ngay khi 06, 03, 07/08 qua cổng**, không chờ 10.

**Nếu thiếu thời gian (present 04/12/2026):** 01, 02, 03, 06, 07, 08 và 10 (mục tiêu cuối) bắt buộc hoàn chỉnh. Cắt độ sâu của 05 và 09 trước, rồi 04; các file này được phát hành kèm phụ lục "Open Issues".

**Đã đối chiếu `research/`:** `Assessment_01_Checkpoint_OJT_System.docx` và `Soạn nội dung.docx` chỉ chứa nội dung Checkpoint 1, 2, 6 (đề tài, actor, flow, công nghệ, scope, BR, data model), đã có trong plan/0–5; không đặt thêm yêu cầu cấu trúc cho SRS nên khung SRS theo mẫu VeggieLife.

---

## 7. Cổng chất lượng (`verify_docs.py`, chạy sau mỗi bước)

| Gate | Kiểm tra |
|---|---|
| F1 Định dạng | Khổ giấy, hướng, lề, footer/header, font, cỡ chữ, viền bảng so với file mẫu tương ứng |
| F2 Sạch mẫu | 0 chuỗi `VeggieLife`, `Veggie`, `MoMo`, `payOS`, `Goong`, `Whisper`, `Group 7`, `SWP391`; 0 emoji |
| F3 Tham chiếu | Mọi BR tồn tại trong 01; mọi tham số có trong Phụ lục A; mọi trạng thái có trong Phụ lục B |
| F4 Dữ liệu | Mọi bảng, cột nêu trong 03/07/10 tồn tại trong `model_data.py` |
| F5 Truy vết | UC → FN → API → SCR khép kín; mọi FN có ít nhất một UC; mọi SCR có ít nhất một FN; mọi mã SV/DN/AD/SYS của plan/1 được phủ |
| F6 OpenAPI | `openapi-spec-validator` PASS; tập route 07 == 08 |
| F7 Phạm vi | Could chỉ xuất hiện ở mục Phase 2 |

---

## 8. Vấn đề còn mở (không chặn việc sinh tài liệu, ghi vào Open Issues)

1. C-03 (01): P. QHDN có cho đa nguyện vọng không (`MAX_CONCURRENT_APPLICATIONS` mặc định 1).
2. C-11 (01): hệ thống nhắc DN sau 7 ngày thay SV có được chấp nhận không.
3. C-12 (01): tên miền email SV (`@fpt.edu.vn` hay `@fe.edu.vn`).
4. Gemini gọi qua Gemini API hay Vertex AI (plan/5 §4).
5. Background Jobs: `HostedService` thuần hay Hangfire (plan/6 §9).
6. `CV_COACH` cần cả CV và vị trí nhưng ràng buộc "đúng một đích" của `AiAnalysis` (plan/4 §7).
