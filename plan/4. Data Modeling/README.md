# Data Modeling – Kế hoạch triển khai – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Trạng thái:** KẾ HOẠCH (chưa vẽ sơ đồ). Mục 3 đã được rà soát lại toàn bộ nguồn để hạn chế đổi schema về sau: **22 thực thể Conceptual (30 quan hệ), 27 bảng Logical (35 quan hệ)**. Đã dựng: [1. Conceptual ERD](1.%20Conceptual%20ERD/README.md) và [2. Logical ERD](2.%20Logical%20ERD/README.md). File này chốt cách làm, danh sách thực thể ứng viên và tiêu chí nghiệm thu trước khi sinh `.drawio`, `.svg`, `.docx`.
>
> **Nguồn dữ liệu đã đọc:**
> - `0. Current Bussiness/README.md`: hiện trạng OJT FPTU HCM, pain point P1–P12, dữ liệu 50 file doanh nghiệp (~143 vị trí, ~885 chỉ tiêu).
> - `1. Bussiness Requirement/README.md`: 3 Actor, nghiệp vụ SV-xx / DN-xx / AD-xx / SYS-xx, Business Rules BR-01–BR-10, vòng đời đơn.
> - `2. Scope - Context Diagram/README.md`: phạm vi, 8 thực thể ngoài (Google OAuth, AI Service, Object Storage, FAP giả lập, Email/Push).
> - `3. Mainflows - Swimplane/README.md`: 4 flow, ma trận bao phủ 100% nghiệp vụ, SQL DB + **Vector DB**, Scheduler.
>
> **Skill sử dụng (`.agent/skills`):**
>
> | Skill | Dùng cho giai đoạn |
> |---|---|
> | `conceptual-data-modeling` | Quy tắc Conceptual (Pure Crow's Foot, giữ M:N, 5 Quality Gates) |
> | `conceptual-ERD` | Script `scripts/erd_generator.py` (lớp `ErdDiagram`) sinh `.drawio` + `.svg` |
> | `logical-data-modeling` | Chuyển sang 3NF, tách M:N, 11 điều cấm, ISO/IEC 11179, zero crossing, 8 Quality Gates; script `generate_logical_drawio_template.py`, `generate_logical_docx_template.py` |
> | `datamodel-document` | Tài liệu đặc tả Logical (Data Dictionary 6 cột, chuẩn IEEE 830 / Wiegers) |
> | `data-model-generator` | Kiểm tra: mỗi field phục vụ một requirement/rule, tách nguồn gốc và dữ liệu dẫn xuất |
> | `fomatdocument` | Định dạng Word (được `logical-data-modeling` và `datamodel-document` tham chiếu) |
>
> **Ghi chú:** `conceptual-data-modeling` và `conceptual-ERD` trùng quy tắc. Dùng `conceptual-data-modeling` làm chuẩn quy tắc, `conceptual-ERD` làm bộ sinh sơ đồ. Cấm trộn: hai mức cố ý khác nhau ở chỗ **Conceptual giữ M:N, Logical bắt buộc tách bảng trung gian**.

---

## 1. Mục tiêu và đầu ra

Mô hình hóa dữ liệu cho SmartOJT theo 2 mức, đủ để Backend ASP.NET Core + SQL DB (và Vector DB cho AI) cài đặt mà không phải đoán.

| # | Đầu ra | Thư mục | Định dạng |
|---|---|---|---|
| 1 | Conceptual ERD | `1. Conceptual ERD/` | `.drawio`, `.svg`, `README.md` |
| 2 | Logical ERD (3NF) | `2. Logical ERD/` | `.drawio`, `.svg`, `README.md` |
| 3 | Data Dictionary (6 cột) | `2. Logical ERD/` | `.docx` (và bảng Markdown trong README) |
| 4 | Ma trận truy vết (nghiệp vụ/BR → thực thể/thuộc tính) | `README.md` mỗi mức | Markdown |

Script sinh sơ đồ đặt cùng thư mục (giống cách `3. Mainflows` có `build_swimlanes.py`): `build_conceptual_erd.py`, `build_logical_erd.py`, `build_data_dictionary.py`. Chạy lại là dựng lại toàn bộ.

---

## 2. Quy trình tổng thể

```
Bước 0  Rà soát nguồn → Bước 1 Entity catalogue → Bước 2 Conceptual ERD
   → Bước 3 Chuyển Logical (3NF, tách M:N) → Bước 4 Data Dictionary .docx
   → Bước 5 Truy vết & Quality Gates → Bước 6 Đồng bộ lên website trình bày
```

### Bước 0. Rà soát nguồn và chốt điểm còn mở (xem mục 6)
Trước khi vẽ, chốt các điểm ảnh hưởng thẳng đến cấu trúc bảng (BR-02 số đơn nộp đồng thời, mức làm Admin, tính năng AI nào chắc làm).

### Bước 1. Entity catalogue (skill `data-model-generator`)
Trích danh từ nghiệp vụ từ 4 README, gắn nguồn (mã SV/DN/AD/SYS/BR), loại bỏ bảng kỹ thuật. Mỗi thực thể ghi: mô tả, định danh, vòng đời/trạng thái, chủ sở hữu dữ liệu, mã nghiệp vụ phục vụ. **Không tạo thực thể "theo thói quen kỹ thuật".** Phân biệt nguồn gốc và dữ liệu dẫn xuất (ví dụ "chỉ tiêu còn lại" là dẫn xuất từ `quota` trừ số Offer đã ACCEPTED, không lưu thành cột nếu tính được bằng query).

### Bước 2. Conceptual ERD (skills `conceptual-data-modeling`, `conceptual-ERD`)
- Ký hiệu **Pure Crow's Foot**, không hình thoi Chen, thực thể là hình chữ nhật 1 nét, đường nối trực giao liền nét đen trắng.
- **Giữ nguyên M:N trực tiếp**, không tách bảng trung gian. Nhãn quan hệ là động từ tiếng Anh (`submits`, `posts`, `schedules`, `offers`...). Nhãn trên sơ đồ bằng tiếng Anh, đúng quy ước các sơ đồ trước.
- Bản số Min..Max ở cả hai đầu. Kiểm tra Chasm Trap, Fan Trap (đặc biệt chuỗi `Posting → Application → Interview → Offer`, phải giữ tuần tự, không rẽ nhánh song song gây Fan Trap).
- Dựng bằng `ErdDiagram.add_entity / add_relationship / save`, bố cục lưới 3–4 hàng, khoảng cách ≥ 200px.

### Bước 3. Logical ERD (skill `logical-data-modeling`)
- Chuẩn hóa **3NF**. Mọi M:N thành **bảng trung gian** với khóa chính tổ hợp `PK, FK` và 2 quan hệ 1:N.
- Cấu trúc bảng 2 cột (badge khóa + tên thuộc tính), **gom FK lên đầu**, chỉ dòng PK có viền đáy.
- **Trên sơ đồ chỉ hiện tên thuộc tính, không hiện kiểu dữ liệu.** Kiểu dữ liệu nằm ở Data Dictionary.
- **0% giao cắt đường nối** (matrix grid, hub-and-spoke, routing corridor). Cột Keys chỉ có `PK`, `FK`, `PK, FK` (cấm `UK`, dùng `UNIQUE CONSTRAINT` trong tài liệu).
- Đặt tên theo ISO/IEC 11179: boolean `Is_`/`Has_`/`Can_`, thời điểm hậu tố `_At`, `X_Count`, tính từ trước danh từ, tránh từ khóa SQL (`User`, `Order`, `Timestamp`, `Group`), không gắn tên hãng công nghệ vào tên cột (dùng `Vector_Point_ID`, không dùng `Qdrant_Point_ID`).
- Bộ audit: `Created_At`, `Updated_At`, `Deleted_At` (soft delete) cho bảng nghiệp vụ chính.

### Bước 4. Data Dictionary (skills `datamodel-document`, `fomatdocument`)
Tài liệu `.docx` theo cấu trúc 5 phần chuẩn của skill, mỗi thực thể một bảng **6 cột**: `Attribute Name | Data Type | Keys | Nullability | Default / Check | Business Description`. Kiểu dữ liệu chuẩn SQL Server: `INT/BIGINT`, `NVARCHAR(n)` (tiếng Việt), `DECIMAL`, `BIT`, `DATETIME2(7)`. Không emoji, viền 1.5pt/0.75pt, font Arial (tiêu đề) + Times New Roman (nội dung). Có thêm ma trận toàn vẹn tham chiếu và danh sách `CHECK`/`UNIQUE`.

### Bước 5. Truy vết và nghiệm thu
Chạy bộ Quality Gates (mục 5). Lập ma trận **mã nghiệp vụ / BR → thực thể** để chứng minh mô hình bao phủ 100% Must và Should, giống ma trận ở `3. Mainflows`.

### Bước 6. Đồng bộ trình bày (tuỳ chọn)
Nếu nhóm muốn đưa lên website `website-present/` thì dùng skill `project-analysis-site`. Việc này nằm ngoài phạm vi giai đoạn này, chỉ làm khi được yêu cầu.

---

## 3. Danh sách thực thể (đã rà soát lại toàn bộ nguồn, ưu tiên ít phải sửa schema về sau)

> **Đã đọc lại đầy đủ:** `0. Current Bussiness/README.md` (kể cả §5–§6 về quy tắc và RAG), file nhóm `Business Requirements.docx`, `1. Bussiness Requirement`, `2. Scope`, `3. Mainflows` (README và `build_swimlanes.py` để xem chính xác bước nào ghi gì vào SQL DB, Vector DB).
> Bản này **thay thế** danh sách nháp 16 thực thể trước đó. Con số mới: **23 thực thể Conceptual, 28 bảng Logical** (xem 3.6).

### 3.0 Vì sao schema hay phải sửa, và cách tránh

Nguyên nhân đổi schema thường gặp, đối chiếu với tài liệu của dự án:

| # | Nguyên nhân hay gặp | Bằng chứng trong tài liệu | Cách chặn ngay từ đầu |
|---|---|---|---|
| 1 | Bản số thực tế lớn hơn giả định (1–1 thành 1–N) | Đổi ca (SV-08, F3 bước 26a–26e) thành nhiều lần phỏng vấn cho một đơn; Offer quá hạn rồi gửi lại; BR-02 chưa chốt số đơn | Chốt 1–N ở mọi cặp này, dù luồng hiện tại chỉ dùng 1 |
| 2 | Dữ liệu **theo kỳ** đặt nhầm lên người | Danh sách đủ điều kiện từ FAP, đã dự Orientation, BR-01 "một vị trí **mỗi kỳ**" đều theo kỳ | Thực thể `TermEnrollment` (SV × Kỳ). Kỳ sau chỉ thêm dòng |
| 3 | Thiếu giá trị trạng thái | BR-10 (hủy đơn), BR-01 (vô hiệu các đơn còn lại), doc 0 §5 quy tắc 3 ("chờ trường chỉ định") không có trong sơ đồ trạng thái cũ | Chốt đủ tập trạng thái ở 3.3, `CHECK` lấy từ danh sách này |
| 4 | Mỗi tính năng AI một bảng | AI scope chưa chốt: CV Coach, Matching, JD review, GitHub, câu hỏi/rubric | Một thực thể `AiAnalysis` có `Analysis_Type`. Thêm tính năng AI là thêm giá trị enum, không thêm bảng |
| 5 | Tham số đặt thành cột | BR-02 (số đơn đồng thời), TTL Offer, nhắc 24h/1h, các mốc kỳ; doc 0 §6.3 `get_deadlines(kỳ)` đọc từ bảng có cấu trúc | `TermSetting` và `TermMilestone` lưu **dòng**, không lưu cột |
| 6 | Cột dẫn xuất lưu cứng | "Chỉ tiêu còn lại", số đơn theo trạng thái | Tính bằng query/view, không lưu |
| 7 | Một sự thật lưu ở hai nơi | PASSED/FAILED vừa ở Application vừa ở Interview; OFFERED/ACCEPTED vừa ở Application vừa ở Offer | Quy định chủ sở hữu từng sự thật ở 3.3 |

Nguyên tắc: **thêm một bảng độc lập (không sửa bảng cũ) là rẻ; đổi bản số hoặc tách cột là đắt.** Vì vậy phần cần chốt kỹ là bản số, khóa và quyền sở hữu sự thật. Phần có thể thêm sau không đụng bảng cũ nằm ở 3.5.

### 3.1 Thực thể Conceptual (23)

#### Danh tính và tổ chức
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 1 | `Account` | Tài khoản đăng nhập (Google OAuth). Vai trò Student / Recruiter / Admin, trạng thái Active / Locked / Pending. Chỉ chứa danh tính, **không** chứa dữ liệu riêng của sinh viên hay đơn vị | AD-02, F1 |
| 2 | `StudentProfile` | Thông tin **bền theo người**: MSSV, họ tên, ngành, GPA, giới thiệu. Quan hệ 1–1 với `Account` | SV-02 |
| 3 | `Organization` | Đơn vị tiếp nhận: tên, lĩnh vực, địa chỉ, website, giới thiệu, trạng thái duyệt (Pending / Approved / Rejected / Suspended), người duyệt. Dữ liệu 50 file DN có nhiều trường để trống nên phần lớn thuộc tính cho phép NULL | DN-01, AD-01, BR-07 |
| 4 | `OrganizationMember` | **Người thuộc đơn vị** (Recruiter, người phỏng vấn). `Account` có thể trống (người phỏng vấn không cần đăng nhập). Vai trò Owner / Recruiter / Interviewer. Giải quyết 3 điều chưa chắc: một đơn nhiều recruiter, người phỏng vấn không có tài khoản, một người thuộc nhiều đơn | DN-06, BR-05, BR-06 |
| 5 | `Major` | Danh mục ngành (dùng chung cho SV và vị trí) | AD-03, SV-03 |
| 6 | `Skill` | Danh mục kỹ năng **dùng chung** cho vị trí và CV. Thống kê thiếu hụt (AD-05) chỉ đúng khi hai phía trỏ vào cùng một `Skill` | AD-05, SV-AI1, DN-AI1 |

#### Kỳ OJT
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 7 | `OjtTerm` | Kỳ OJT (ví dụ Spring 2027), ngày bắt đầu/kết thúc, cờ kỳ hiện tại | AD-03, BR-09 |
| 8 | `TermMilestone` | Mốc theo kỳ: loại (Orientation, mở/đóng đăng ký, kỳ phỏng vấn...), `Starts_At`, `Ends_At`. Giải quyết P5 (ngày mâu thuẫn): mọi nơi chỉ đọc từ đây | BR-09, doc 0 §6.5 |
| 9 | `TermSetting` | Tham số theo kỳ dạng dòng (mã, giá trị): số đơn đồng thời (BR-02), TTL Offer mặc định, mốc nhắc 24h/1h, ngưỡng điều kiện. Đổi quyết định không phải đổi schema | BR-02, BR-04, BR-09 |
| 9a | `SystemConfig` | Tham số **toàn cục** dạng dòng (mã, giá trị, kiểu): cờ duyệt tin/duyệt DN, giới hạn CV, đổi ca, rate limit, ngưỡng AI, chu kỳ job nền. Không phụ thuộc kỳ nên không đặt vào `TermSetting` (`Ojt_Term_ID` NOT NULL). Admin chỉnh, không hard-code. Quan hệ `Account` 0..1 – 0..N `SystemConfig` (`Updated_By_Account_ID`: người chỉnh gần nhất, NULL với giá trị seed) | BR-09, AD-03 |
| 10 | `TermEnrollment` | **Sinh viên × Kỳ**: đủ điều kiện (nhận từ FAP), đã dự Orientation, trạng thái (Eligible / Active / Placed / Awaiting_Assignment / Ineligible). `Active` khi SV có ít nhất một đơn đang hoạt động, về `Eligible` khi không còn đơn nào (chốt 02/12/2026). Là nơi giữ BR-01 (xem 3.4) | BR-01, BR-10, SV-02 |

#### Tuyển dụng và ứng tuyển
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 11 | `JobPosting` | Vị trí tuyển: thuộc `Organization` và `OjtTerm`; mô tả, yêu cầu, quyền lợi, `Quota`, `Deadline_At`, hình thức (Onsite/Hybrid/Online), có trợ cấp, mức trợ cấp, yêu cầu tiếng Anh, ngưỡng GPA, giờ/tuần, người liên hệ. Các thuộc tính này lấy từ 50 file PDF. Trạng thái: Draft / Pending_Approval / Published / Closed (Pending_Approval để sẵn nếu sau này Admin duyệt tin) | DN-02, DN-03, SV-03, SV-04, BR-03 |
| 12 | `CV` | File CV thuộc SV: đường dẫn kho lưu trữ, tên file, kích thước, `Vector_Point_ID`. **Xóa mềm** (`Deleted_At`) vì `Application` phải giữ đúng bản CV đã nộp (BR-08: đơn vị luôn thấy CV gốc) | SV-01, BR-08 |
| 13 | `Application` | Đơn ứng tuyển = `TermEnrollment` × `JobPosting` × `CV`. Giữ **giai đoạn hiện tại** của đơn (tập trạng thái ở 3.3) | SV-05, SV-06, DN-04, DN-05 |
| 14 | `ApplicationStatusHistory` | Mỗi lần đổi giai đoạn: từ, sang, ai đổi, lúc nào, lý do. **Bảng bắt buộc**, không phải tuỳ chọn, vì SV-06 cần dòng thời gian từng đơn và BR-01/BR-10 cần truy vết vì sao đơn bị vô hiệu | SV-06, BR-01, BR-10 |

#### Phỏng vấn và Offer
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 15 | `Interview` | Một **vòng** phỏng vấn của một đơn (1 đơn có 0..N). Vòng số, thời gian bắt đầu/kết thúc, hình thức/địa điểm hoặc link, trạng thái (Proposed / Confirmed / Reschedule_Requested / Cancelled / Completed), kết quả (Passed / Failed), điểm, ghi chú. Người phỏng vấn nối qua `OrganizationMember` (M:N) | DN-06, DN-07, SV-07, SV-08, BR-05 |
| 16 | `Offer` | Lời mời cho một đơn (0..N, cho phép gửi lại sau khi hết hạn): điều kiện, `Sent_At`, `Expires_At` (TTL), `Responded_At`, trạng thái (Offered / Accepted / Declined / Expired / Withdrawn) | DN-08, SV-09, SV-10, DN-10, BR-04 |

#### AI và hội thoại
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 17 | `AiAnalysis` | **Mọi kết quả AI** trong một thực thể: `Analysis_Type` (CV_COACH, EVIDENCE_MATCH, JD_REVIEW, GITHUB_VERIFY, INTERVIEW_GUIDE, RESCHEDULE_SUGGEST, SKILL_GAP...), đối tượng đích (đơn, vị trí hoặc CV), điểm, tóm tắt, phiên bản model/prompt, người yêu cầu, **trạng thái duyệt** (Draft / Approved / Rejected, vì BR-08 và DN-AI5 yêu cầu người duyệt rồi mới gửi). AI chỉ gợi ý nên không chứa quyết định | SV-AI1, SV-AI2, DN-AI1–5, AD-05, BR-08 |
| 18 | `AiAnalysisItem` | Dòng con của `AiAnalysis`: `Item_Type` (EVIDENCE_HIGHLIGHT, MISSING_SKILL, QUESTION, RUBRIC_CRITERION, SUGGESTED_SLOT, REWRITE_TIP), nội dung, vị trí trích dẫn trên PDF, thứ tự. Lưu thành **dòng** để đạt 1NF, không lưu JSON | DN-AI1, DN-AI4, DN-AI5 |
| 19 | `KnowledgeDocument` | Tài liệu nguồn của RAG: nguồn, loại (quy định / FAQ / thông báo / DN), kỳ, ngày hiệu lực, mức tin cậy, `Vector_Point_ID`. Các cột này lấy đúng theo doc 0 §6.3 và giải quyết P5 | SV-AI3, BR-09 |
| 20 | `ChatSession` | Phiên hội thoại của một SV (ngữ cảnh: kỳ, ngành) | SV-AI3 |
| 21 | `ChatMessage` | **Từng câu trả lời** là một dòng: vai trò người gửi (Student / Bot / Admin), nội dung, đánh giá hữu ích / chưa đúng, cờ chuyển QHDN, trạng thái xử lý. Trích nguồn nối `ChatMessage` M:N `KnowledgeDocument`. Admin trả lời câu hỏi rủi ro (F2 bước 20–24) cũng là một dòng ở đây, **không cần bảng ticket riêng** | SV-AI3, doc 0 §6.3 lớp 5–6 |

#### Thông báo
| # | Thực thể | Nội dung và lý do thiết kế | Nghiệp vụ / BR |
|---|---|---|---|
| 22 | `Notification` | **Một thực thể cho mọi kênh**: `Channel` (In_App / Email / Push), người nhận, loại, đối tượng liên quan, `Deduplication_Key`, `Scheduled_At`, `Sent_At`, `Read_At`, trạng thái gửi (Pending / Sent / Failed). Không cần bảng outbox email về sau | SV-11, SYS-01–03 |

### 3.2 Quan hệ và bản số cần chốt ngay (Conceptual)

Bản số ghi dạng Min..Max. Mục **in đậm** là chỗ dễ sai nhất, đã chốt theo hướng rộng.

| Quan hệ | Nhãn | Bản số | Ghi chú |
|---|---|---|---|
| `Account` – `StudentProfile` | has | 1 .. 0..1 | Chỉ Account vai trò Student mới có |
| `StudentProfile` – `TermEnrollment` | enrolls in | 1 .. 0..N | Mỗi kỳ một dòng |
| `OjtTerm` – `TermEnrollment` | includes | 1 .. 0..N | |
| `OjtTerm` – `TermMilestone` / `TermSetting` | schedules / configures | 1 .. 0..N | |
| `Organization` – `OrganizationMember` | employs | 1 .. 1..N | |
| `Account` – `OrganizationMember` | acts as | 0..1 .. 0..N | Account có thể trống |
| `Organization` – `JobPosting`, `OjtTerm` – `JobPosting` | posts / opens | 1 .. 0..N | |
| `JobPosting` – `Skill`, `JobPosting` – `Major` | requires / suits | **0..N .. 0..N** (M:N trực tiếp) | Có thuộc tính `Is_Required` cho kỹ năng |
| `StudentProfile` – `CV` | owns | 1 .. 0..N | |
| `CV` – `Skill` | lists | 0..N .. 0..N (M:N trực tiếp) | Kỹ năng trích từ CV, nguồn cho AD-05 |
| `TermEnrollment` – `Application` | submits | 1 .. 0..N | **0..N**, số lượng tối đa do `TermSetting` quyết định |
| `JobPosting` – `Application` | receives | 1 .. 0..N | |
| `CV` – `Application` | attached to | 1 .. 0..N | |
| `Application` – `ApplicationStatusHistory` | logs | 1 .. 1..N | |
| `Application` – `Interview` | schedules | 1 .. 0..N | **Nhiều vòng, nhiều lần đổi ca** |
| `Interview` – `OrganizationMember` | conducted by | 1..N .. 0..N (M:N trực tiếp) | Cho phép hội đồng nhiều người; BR-05 kiểm tra trên quan hệ này |
| `Application` – `Offer` | receives | 1 .. 0..N | **Gửi lại sau EXPIRED** |
| `AiAnalysis` – `Application` / `JobPosting` / `CV` | evaluates | 0..N .. 0..1 mỗi đầu (đúng một đầu được điền) | Ràng buộc "đúng một đích" ghi ở Logical |
| `AiAnalysis` – `AiAnalysisItem` | contains | 1 .. 0..N | |
| `StudentProfile` – `ChatSession` – `ChatMessage` | opens / contains | 1 .. 0..N, 1 .. 1..N | |
| `ChatMessage` – `KnowledgeDocument` | cites | 0..N .. 0..N (M:N trực tiếp) | |
| `Account` – `Notification` | receives | 1 .. 0..N | |

Chuỗi `Student → TermEnrollment → Application → Interview / Offer` là tuần tự bắt buộc ở các đầu 1, nên không có Chasm Trap. `Application` là nhánh cha duy nhất của `Interview` và `Offer`, hai thực thể này không có quan hệ trực tiếp với nhau, nên không phát sinh Fan Trap khi tổng hợp.

### 3.3 Mỗi sự thật chỉ ở một chỗ, và tập trạng thái đầy đủ

| Sự thật | Chủ sở hữu | Ghi chú |
|---|---|---|
| Đơn đang ở giai đoạn nào | `Application.Status` | Do backend cập nhật cùng giao dịch với sự kiện sinh ra nó, và ghi `ApplicationStatusHistory` |
| Kết quả của **một vòng** phỏng vấn | `Interview.Result` | Đơn có nhiều vòng nên kết quả vòng là sự thật riêng, không trùng với giai đoạn đơn |
| Kết quả của **một lời mời** | `Offer.Status` | Đơn có thể có nhiều Offer (gửi lại) |
| Sinh viên đã chốt vị trí kỳ này chưa | `TermEnrollment` (Placed + trỏ tới đơn đã chốt) | Xem BR-01 ở 3.4 |
| Chỉ tiêu còn lại | **Không lưu**, tính bằng query | Xem 3.4 |

**Tập trạng thái `Application.Status` (đầy đủ):**

| Trạng thái | Nguồn |
|---|---|
| SUBMITTED, UNDER_REVIEW, SHORTLISTED, REJECTED | BR README §5 |
| INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, INTERVIEWED_FAILED | BR README §5 (tách PASSED/FAILED thành giá trị rõ) |
| OFFERED, ACCEPTED, DECLINED, EXPIRED | BR README §5 |
| **CANCELLED** | BR-10: không đủ điều kiện thì đơn bị hủy (README cũ thiếu) |
| **VOIDED** | BR-01: Accept một Offer thì các đơn còn lại tự vô hiệu (README cũ thiếu) |
| **WITHDRAWN** | SV chủ động rút đơn (suy ra từ vòng đời; thêm sẵn để không phải đổi `CHECK`) |
| **AWAITING_ASSIGNMENT** | doc 0 §5 quy tắc 3: bị nhiều DN từ chối thì chờ trường chỉ định. Nếu giữ ở cấp kỳ thì dùng `TermEnrollment.Status`, **không** thêm cả hai chỗ |

### 3.4 Nhật ký quyết định thiết kế (quyết định → bằng chứng → lựa chọn)

| # | Vấn đề | Bằng chứng | Chọn |
|---|---|---|---|
| D1 | **Quota mâu thuẫn trong swimlane F4.** Bước 8b/9b *hoàn trả* chỉ tiêu khi Decline/Expire, bước 11b *trừ* chỉ tiêu khi Accept. Hai điều này chỉ nhất quán nếu **Offer đang giữ chỗ** | F4 bước 8a–8b, 9a–9b, 11b | Offer giữ chỗ ngay khi ở trạng thái OFFERED hoặc ACCEPTED. `Còn lại = Quota − COUNT(Offer có Status IN (Offered, Accepted))`. Không lưu bộ đếm. Giao dịch Accept/Offer khóa dòng `JobPosting`. Đây là điểm cần sửa lại câu chữ ở swimlane F4 nếu nhóm đồng ý |
| D2 | BR-01: mỗi SV một vị trí mỗi kỳ | BR README, F4 bước 10–11b | `TermEnrollment` giữ "đơn đã chốt" (nullable, duy nhất). Ràng buộc nằm ở một dòng theo (SV, kỳ), không phải quét toàn bộ đơn. Ghi là `UNIQUE CONSTRAINT`, không dùng badge `UK` |
| D3 | BR-02: số đơn nộp đồng thời chưa chốt | doc 0 §8 câu 1, BR README mục 7 | `Application` luôn 0..N theo `TermEnrollment`. Con số nằm ở `TermSetting`. **Dù nhóm trả lời 1 hay nhiều, schema không đổi** |
| D4 | Người phỏng vấn là ai (BR-05 kiểm tra trùng cùng người phỏng vấn) | DN-06, BR-05 | `OrganizationMember`, `Interview` nối M:N. Không giả định người phỏng vấn có tài khoản |
| D5 | Recruiter thuộc mấy đơn vị | DN-01, BR-06 | Qua `OrganizationMember` nên đã mở được 1–N mà không đổi bảng |
| D6 | Thay đổi CV sau khi nộp | SV-01 (xóa/sửa CV), BR-08 | CV xóa mềm. `Application` trỏ đúng bản CV đã nộp. Sửa CV nghĩa là tạo bản mới |
| D7 | Nhiều tính năng AI, chưa chốt tính năng nào | BR README mục 7 câu 2, Business Requirements.docx liệt kê nhiều AI | Một `AiAnalysis` + `AiAnalysisItem` có kiểu. Thêm AI = thêm giá trị enum và quy ước `Item_Type` |
| D8 | Chatbot cần trích nguồn, phản hồi, chuyển QHDN | doc 0 §6.3 lớp 3, 5, 6; F2 bước 20–24 | `ChatMessage` riêng (đảo lại quyết định gộp ở bản trước), có trạng thái chuyển QHDN. Không tạo bảng ticket |
| D9 | Thông báo email/push/in-app | Context Diagram (Email/Push, trạng thái gửi), SYS-03 | Một `Notification` có `Channel`, trạng thái gửi, `Deduplication_Key` |
| D10 | Admin có duyệt tin không | BR README mục 7 câu 3; F1/F2 | **Cập nhật 02/12/2026:** mặc định **có duyệt tin** (`POSTING_REQUIRES_ADMIN_APPROVAL = true` trong `SystemConfig`), Admin tắt/bật được. `JobPosting.Status` dùng `Pending_Approval`, không đổi schema |
| D11 | Thời gian là Actor hay nền | BR README mục 7 câu 4 | Không ảnh hưởng schema. Cột "ai thực hiện" (`Changed_By`) cho phép NULL = hệ thống |
| D12 | AI và PII | Context Diagram, doc 0 §6.5 | Không lưu CV đã che PII trong DB. Chỉ lưu `Vector_Point_ID` và kết quả `AiAnalysis` |
| D13 | Tham số toàn cục không gắn kỳ (cờ duyệt tin, giới hạn CV, rate limit, ngưỡng AI) | Nguyên tắc không hard-code; `TermSetting.Ojt_Term_ID` NOT NULL | Thêm bảng độc lập `SystemConfig` (mã, giá trị, kiểu). `TermSetting` giữ tham số theo kỳ. Danh mục đầy đủ ở `docs/01. Business Rules.docx`, Phụ lục A |

### 3.5 Thêm sau vẫn an toàn (không sửa bảng cũ)

Các bảng độc lập, chỉ trỏ vào bảng đã có, nên chưa cần đưa vào Conceptual lần này:

| Bảng có thể thêm sau | Khi nào cần |
|---|---|
| `AuditLog` | Nếu nhóm làm Admin đầy đủ hoặc cần dấu vết thao tác nhạy cảm (Accept, thu hồi, duyệt) |
| `StudentCertificate` | Chứng chỉ, ngoại ngữ nhiều dòng (SV-02 mức Should). Hiện có thể dùng `StudentProfile` cho các trường đơn giản |
| `EvaluationForm` (đánh giá cuối kỳ) | Hiện ngoài phạm vi; thêm sau chỉ trỏ vào `Application` |
| `ExternalOrgProposal` (đề xuất DN ngoài) | Hiện ngoài phạm vi (P10) |

### 3.6 Số lượng cuối cùng

| Mức | Số lượng | Cách tính |
|---|---|---|
| **Conceptual** | **23** thực thể | Bảng 3.1. Các M:N không có thuộc tính hoặc thuộc tính nhẹ (`JobPosting`–`Skill`, `JobPosting`–`Major`, `CV`–`Skill`, `Interview`–`OrganizationMember`, `ChatMessage`–`KnowledgeDocument`) giữ nguyên đường nối trực tiếp |
| **Logical** | **28** bảng | 23 + 5 bảng trung gian: `JobPosting_Skill`, `JobPosting_Major`, `CV_Skill`, `Interview_OrganizationMember`, `ChatMessage_KnowledgeDocument` |
| Logical nếu thêm 3.5 | tối đa 32 | `AuditLog`, `StudentCertificate`, `EvaluationForm`, `ExternalOrgProposal` |

So với bản trước (16 thực thể): bỏ `MatchResult`, `InterviewQuestionSet` (gộp vào `AiAnalysis`); thêm `AiAnalysis`, `AiAnalysisItem`, `ChatMessage`, `OrganizationMember`, `TermMilestone`, `TermSetting`, `TermEnrollment`, `ApplicationStatusHistory`. Tăng 6 thực thể nhưng đổi lại ít phải sửa bảng cũ.

## 4. Lộ trình công việc

| # | Việc | Đầu vào | Đầu ra | Skill |
|---|---|---|---|---|
| T0 | Chốt điểm còn mở (mục 6) | 4 README | Quyết định ghi vào mục 6 | – |
| T1 | Entity catalogue + truy vết nghiệp vụ | 4 README | Bảng thực thể chốt, ma trận mã nghiệp vụ → thực thể | `data-model-generator` |
| T2 | Conceptual ERD | T1 | `OJT_Conceptual_ERD.drawio/.svg` + README mức Conceptual | `conceptual-data-modeling`, `conceptual-ERD` |
| T3 | Review Conceptual với nhóm | T2 | Danh sách chỉnh sửa | – |
| T4 | Logical ERD 3NF | T2 đã duyệt | `OJT_Logical_ERD.drawio/.svg` (zero crossing) | `logical-data-modeling` |
| T5 | Data Dictionary 6 cột | T4 | `OJT_Logical_Data_Model_Specification.docx` | `datamodel-document`, `fomatdocument` |
| T6 | Nghiệm thu bằng Quality Gates, ma trận truy vết cuối | T2, T4, T5 | Báo cáo nghiệm thu trong README | cả hai bộ gates |

Mỗi bước kiểm tra Quality Gates xong mới sang bước kế tiếp. Chỉ có 1 người sửa mỗi file sinh ra, chạy lại script thay vì sửa tay `.svg`.

---

## 5. Tiêu chí nghiệm thu (gộp từ skill)

### Conceptual (5 gate – `conceptual-data-modeling`)
1. 0 bảng trung gian: mọi M:N nối trực tiếp.
2. 100% thực thể là hình chữ nhật 1 nét (`rounded=0; strokeWidth=1.3`).
3. 100% đường nối trực giao, liền nét, đen (`dashed=0; strokeColor=#000000`).
4. 0 hình thoi; nhãn quan hệ là động từ tiếng Anh, nền trắng.
5. `.drawio` parse được bằng `xml.etree.ElementTree`; xuất đồng thời `.svg`.

### Logical (8 gate – `logical-data-modeling`)
1. 100% M:N đã tách bảng trung gian, khóa chính tổ hợp `PK, FK`.
2. 0 giao cắt đường nối.
3. 0 badge `UK`.
4. 100% FK gom lên đầu bảng.
5. Template bảng đúng chuẩn; cột tên thuộc tính **không chứa kiểu dữ liệu**.
6. Nhãn quan hệ 13pt đậm, nền trắng viền đen.
7. Đặt tên ISO/IEC 11179, không trùng từ khóa SQL.
8. Đủ bộ ba `.drawio` + `.svg` + `.docx` đồng bộ tên trường, `.docx` mở không lỗi.

### Kiểm tra bổ sung của dự án
- Mỗi thuộc tính phục vụ ít nhất một mã nghiệp vụ hoặc BR (skill `data-model-generator`).
- Mô hình bao phủ toàn bộ Must và Should (SV-01–11, DN-01–10, AD-01–05, SYS-01–05, BR-01–BR-10).
- Nhãn trên sơ đồ bằng tiếng Anh, giải thích trong README bằng tiếng Việt.

---

## 6. Điểm cần xác nhận (chỉ giữ những điểm còn làm đổi schema)

Sau khi áp dụng các quyết định ở 3.4, **phần lớn câu hỏi mở của các bước trước không còn làm đổi cấu trúc bảng**. Gộp lại:

### 6.1 Không còn ảnh hưởng schema (chỉ đổi dữ liệu cấu hình hoặc câu chữ)

| Câu hỏi cũ | Vì sao hết ảnh hưởng |
|---|---|
| BR-02: SV nộp mấy đơn cùng lúc | Con số nằm ở `TermSetting` (D3) |
| Chốt 2–3 tính năng AI | Mọi AI dùng chung `AiAnalysis` (D7) |
| Admin làm đầy đủ hay tối thiểu | Các bảng Admin dùng đều có sẵn; `AuditLog` thêm sau được (3.5) |
| Có Actor "Time/System" không | Chỉ là cột `Changed_By` cho phép NULL (D11) |
| Recruiter thuộc một hay nhiều đơn vị, người phỏng vấn có tài khoản không | `OrganizationMember` đã bao (D4, D5) |
| Admin duyệt tin | Mặc định bật qua `SystemConfig` (D10), dùng giá trị `Pending_Approval` |
| CSDL đích SQL Server hay PostgreSQL | Chỉ đổi kiểu dữ liệu trong Data Dictionary |

### 6.2 Còn cần xác nhận

| # | Câu hỏi | Tác động |
|---|---|---|
| 1 | **Offer có giữ chỗ khi ở trạng thái OFFERED không** (D1)? Cần sửa lại câu chữ F4 bước 8b/9b/11b cho khớp | Không đổi bảng, nhưng đổi công thức "chỉ tiêu còn lại" và đoạn khóa dòng; phải chốt trước khi viết query/view |
| 2 | `AWAITING_ASSIGNMENT` đặt ở cấp đơn hay cấp `TermEnrollment` | Chỉ chọn một nơi để tránh trùng sự thật; ảnh hưởng `CHECK` |
| 3 | Có cần lưu từng tiêu chí rubric của người phỏng vấn **chấm điểm** (không chỉ sinh câu hỏi)? | Nếu có, thêm một cặp `InterviewScore` (Interview × tiêu chí). Hiện chỉ có điểm tổng ở `Interview` |
| 4 | Dùng 50 file DN thật làm dữ liệu mẫu, hay dữ liệu giả lập | Chỉ ảnh hưởng seed. Nếu nhập thật, `Organization` và `JobPosting` đã cho phép nhiều cột NULL |

## 7. Rủi ro và nguyên tắc

- **Trộn mức Conceptual và Logical**: lỗi hay gặp nhất. Conceptual không có FK, kiểu dữ liệu, bảng trung gian.
- **Cột dẫn xuất** (chỉ tiêu còn lại, số đơn theo trạng thái) lưu cứng dễ lệch. Tính bằng query/view.
- **Thiết kế thừa** vì liệt kê quá nhiều AI. Chỉ giữ dữ liệu cho tính năng đã chốt (mục 6, câu 2).
- **Zero crossing** khó đạt khi có hơn ~15 bảng: dùng matrix grid, routing corridor; nếu đồ thị không phẳng, ghi nhận ngoại lệ theo mục 4.5 của skill.
- **Đồng bộ ba file** (`.drawio`, `.svg`, `.docx`): sinh từ cùng một nguồn dữ liệu trong script để không lệch tên trường.
- Không dùng emoji, không văn phong marketing trong tài liệu đặc tả.

---

## 8. Cấu trúc thư mục dự kiến

```
4. Data Modeling/
├── README.md                          ← file này (kế hoạch, sau đó thành tổng quan + truy vết)
├── 1. Conceptual ERD/
│   ├── README.md                      ← entity catalogue, bản số, giải thích
│   ├── build_conceptual_erd.py
│   ├── OJT_Conceptual_ERD.drawio
│   └── OJT_Conceptual_ERD.svg
└── 2. Logical ERD/
    ├── README.md                      ← bảng thuộc tính, ma trận truy vết
    ├── build_logical_erd.py
    ├── build_data_dictionary.py
    ├── OJT_Logical_ERD.drawio
    ├── OJT_Logical_ERD.svg
    └── OJT_Logical_Data_Model_Specification.docx
```
