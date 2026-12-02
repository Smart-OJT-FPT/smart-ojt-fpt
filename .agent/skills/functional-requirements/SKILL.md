---
name: functional-requirements
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, cấu trúc và định dạng tài liệu Đặc tả Yêu cầu Chức năng Hàm Backend (Backend Functional Requirements Specification Handbook) theo chuẩn học thuật của Karl Wiegers (Process Impact), IEEE 830, ISO/IEC/IEEE 29148:2018 và khuôn mẫu kỹ thuật thực tế từ "Template_ Functional Requirements.docx" của Nguyễn Văn Minh Tâm. Kỹ năng bao gồm: hệ thống bảng chuẩn 14 dòng x 4 cột (Function Identification, Authorship & Review, HTTP Route, Security & Role, Preconditions, Request DTO Input, Step-by-Step Processing Logic, Success Response DTO 200/201 Envelope, Error Matrix 4xx/5xx, Business Rules Applied, Database Interactions, Performance Constraints), bộ quy tắc bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.75pt, typography Arial/Times New Roman), và mã Python tự động xuất tài liệu Word (.docx) chuyên nghiệp 100% đồng bộ với Use Case và API Contract. Kích hoạt khi cần bóc tách kịch bản Use Case sang hàm backend, viết đặc tả FR, hoàn thiện tài liệu SRS hoặc kiểm soát chất lượng kỹ thuật đồ án phần mềm (SWP391/Capstone).
---

# Backend Functional Requirements Specification: Academic & Industry Engineering Standard (Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn bộ phương pháp luận, cấu trúc tài liệu, ma trận phân quyền, dữ liệu đầu vào/ra và quy chuẩn định dạng cho **Tài liệu Đặc tả Yêu cầu Chức năng Hàm Backend (Backend Functional Requirements Specification / Detailed Function Specification Handbook)** theo chuẩn học thuật kinh điển của **Karl Wiegers (Process Impact - *Software Requirements, 3rd Edition*)**, **IEEE 830** và **ISO/IEC/IEEE 29148:2018**, lấy khuôn mẫu kỹ thuật thực tế từ tài liệu gốc **`Template_ Functional Requirements.docx`** do Technical Lead & Lead Business Analyst **Nguyễn Văn Minh Tâm** biên soạn.

---

## 1. Bản Chất Của Functional Requirement & Vị Trí Trong Kiến Trúc 2 Tầng

Trong kỹ nghệ phần mềm chuyên nghiệp, tài liệu yêu cầu thường gặp phải một "khoảng trống kỹ thuật" (Engineering Gap) rất lớn giữa bản vẽ kịch bản nghiệp vụ cấp cao (Use Case / User Story) và mã nguồn lập trình thực tế (Source Code / API Controller). Để thu hẹp khoảng trống này, nhóm kỹ nghệ áp dụng **Mô hình Đặc tả Hai Tầng (Two-Tier Specification Model)**:

```
[ TẦNG 1: NGHIỆP VỤ & KỊCH BẢN NGƯỜI DÙNG ] (User & Business Tier)
  • Use Case Specification (Karl Wiegers 15 Fields: Actor, Pre/Post-conditions, Normal Flow, Alt Flows, Exceptions)
  • Business Rules Catalog (Fact, Constraint, Action Enabler, Inference, Computation)
                 │
                 ▼ (Bóc tách kỹ thuật & Chuyển hóa kiến trúc)
[ TẦNG 2: ĐẶC TẢ HÀM BACKEND & KHẾ ƯỚC DỮ LIỆU ] (Technical & Implementation Tier)
  • Functional Requirements (FR Specification - Khung bảng 14 dòng):
    1. Đầu vào (Inputs / Request Payload DTO): Header, Path, Query, Body, Data Types, Validation Regex.
    2. Logic xử lý nội bộ (Internal Processing Logic): Các bước tuần tự qua Controller -> Service -> Repository.
    3. Đầu ra (Outputs / Response Payload DTO): HTTP 200/201 JSON Envelope, Error Matrix 4xx/5xx, DB Interactions.
                 │
                 ▼
[ TẦNG 3: MÃ NGUỒN THỰC THI & KHẾ ƯỚC KỸ THUẬT ] (Code & Deployment Tier)
  • ASP.NET Core 8 Web API / FastAPI Microservice Controllers
  • OpenAPI 3.0 / Swagger Contract (`openapi.yaml`)
  • Entity Framework Core / SQL Server Database Transactions
```

### Ba Câu Hỏi Sống Còn Mỗi Bản Đặc Tả Phải Trả Lời:
1. **Đầu vào (Inputs / Request Payload):** Hàm nhận những tham số gì từ Client? Kiểu dữ liệu nào? Bắt buộc hay tùy chọn? Ràng buộc validation (độ dài, regex, min/max) là gì?
2. **Logic xử lý nội bộ (Internal Processing Logic):** Hàm thực thi các bước tuần tự nào bên trong Controller, Service, Repository? Áp dụng Business Rules nào? Đọc/ghi bảng CSDL nào? Khi nào gọi dịch vụ AI/ngoại vi? Có cần Transaction Scope không?
3. **Đầu ra (Outputs / Response Payload):** Thành công trả về mã HTTP nào và JSON Envelope cấu trúc ra sao? Thất bại trả về mã lỗi HTTP nào (400, 401, 403, 404, 422, 500), mã lỗi nghiệp vụ nội bộ (`ERR_XXX`) và thông điệp lỗi cụ thể gì?

---

## 2. Bộ Quy Tắc Bài Trừ "Văn Phong AI" & Chuẩn Trình Bày Học Thuật (Anti-AI Slop)

Kế thừa trực tiếp từ thiết kế của **`Template_ Functional Requirements.docx`**, toàn bộ tài liệu Functional Requirements phải tuân thủ nghiêm ngặt phong cách khoa học, chuyên nghiệp, tối giản đen-trắng của tài liệu đặc tả công nghiệp:

### 2.1. Cấm Tuyệt Đối Emoji & Biểu Tượng Cảm Xúc
- **Cấm 100%:** 📌, ⚠️, ❌, ✅, 🟢, 🟡, 🔴, 💡, 🚀, ⚡, 📋... trong toàn bộ tiêu đề, nhãn bảng hay nội dung.
- **Thay thế bằng:** Thuật ngữ kỹ thuật và mã định danh chuẩn học thuật: `[PASS]`, `[FAIL]`, `[REQUIRED]`, `[OPTIONAL]`, `PRE-1`, `BR-AUTH-01`, `ERR_VALIDATION`.

### 2.1b. Ngoại lệ có kiểm soát: Đánh Dấu Duyệt (Review Markup) — cập nhật 05/10/2026
Chữ đen `#000000` vẫn là mặc định cho mọi nội dung chuẩn. Riêng trong giai đoạn **Draft** (trước buổi duyệt nhóm) được phép dùng đúng 2 kiểu đánh dấu màu đỏ `#FF0000`, nhằm giúp nhóm thấy nhanh phần thay đổi so với bản gốc của thành viên:
- **Thêm / sửa / hàm mới:** chữ ĐỎ IN ĐẬM (`color=FF0000` + `bold`). Hàm hoàn toàn mới có thêm nhãn `[NEW]` ở cuối Function ID & Name (thay cho mọi ký hiệu đặc biệt).
- **Bỏ nội dung:** chữ GẠCH NGANG ĐỎ (`strike` + `color=FF0000`), kèm lý do trong ngoặc vuông.
- Chỉ áp dụng ở cấp ô hoặc dòng; không tô nền, không viền màu, không icon. Sau khi nhóm duyệt, xóa phần gạch ngang và đưa chữ đỏ về đen; `Approval Status` đổi từ `Draft` sang `Approved`.
- Đoạn chú thích quy ước này phải nằm ở đầu Phần 3 của tài liệu.

### 2.2. Bài Trừ Callout Card Lòe Loẹt
- Tuyệt đối không sử dụng khung viền bo tròn màu mè (xanh, đỏ, vàng) kiểu web-marketing.
- Mọi thông tin ghi chú, ràng buộc hoặc lưu ý được trình bày trực tiếp bên trong các hàng của bảng hoặc đoạn văn bản in nghiêng chuẩn mực.

### 2.3. Quy Chuẩn Typography & Bố Cục Trang
- **Lề trang (Page Margins):** Chuẩn 1.0 inch (72 pt = 1440 dxa) trên cả 4 cạnh (Top, Bottom, Left, Right). Khổ giấy Portrait (A4 hoặc Letter: 8.5 x 11.0 inch). Chiều rộng khả dụng cho nội dung: `8.5 - 2*1.0 = 6.5 inch` (9360 dxa).
- **Hệ thống phông chữ kép (Dual-Font Typography):**
  - **Phông Tiêu đề (Document Title & Headings):** `Arial`.
    - Document Main Title: 18 - 20 pt, Đậm (Bold), Căn giữa hoặc Căn trái.
    - Document Subtitle: 12 - 13 pt, In nghiêng (Italic), Đậm (Bold).
    - Heading 1: 13 - 14 pt, Đậm (Bold), Space before 12 pt, Space after 4 pt, `keep_with_next = True`.
    - Heading 2: 11 - 12 pt, Đậm (Bold), Space before 10 pt, Space after 3 pt, `keep_with_next = True`.
  - **Phông Nội dung & Bảng biểu (Body Text & Table Cells):** `Times New Roman`.
    - Đoạn văn mô tả (Normal): 11 pt Regular, màu đen tự động (`#000000`), giãn dòng 1.15, Space after 4 pt.
    - Nội dung trong ô bảng (Table Cell Text): **10.0 pt** Regular, màu đen (`#000000`), giãn dòng đơn (1.0) hoặc 1.12.

### 2.4. Quy Chuẩn Đường Viền & Căn Lề Bảng (Table Specifications)
Dựa trên phân tích mã XML gốc của tài liệu mẫu:
- **Đường viền bao ngoài (Outer Borders - top, bottom, left, right):** Nét đơn đậm **1.5 pt** (`w:val="single" w:sz="12" w:color="000000"`).
- **Đường viền phân cách trong (Inner Grid - insideH, insideV):** Nét đơn mảnh **0.75 pt** (`w:val="single" w:sz="6" w:color="000000"`).
- **Thuộc tính bắt buộc cho mọi dòng bảng:**
  - `w:cantSplit`: Chống gãy dòng ngang trang.
  - `w:tblHeader`: Gắn cho hàng tiêu đề của các bảng danh mục để tự động lặp lại khi bảng tràn trang.
- **Căn lề ô trong bảng 14 dòng:**
  - **Ô nhãn thuộc tính (Cột 0 và Cột 2):** Căn lề phải (**Right-aligned**), Regular, phông `Times New Roman`, cỡ chữ 10pt.
  - **Ô nội dung dữ liệu (Cột 1 và Cột 3):** Căn lề trái (**Left-aligned**), Regular (trừ Function ID và HTTP Route in đậm), phông `Times New Roman`, cỡ chữ 10pt.

---

## 3. Kiến Trúc Khung Bảng Mẫu Chuẩn 14 Dòng (The 14-Row Standard Table Schema)

Mỗi hàm backend hoặc endpoint API được đặc tả bằng đúng **1 bảng gồm 14 dòng x 4 cột** với tổng chiều rộng bảng là **6.5 inch (9360 dxa)** chia thành 4 cột cơ sở có độ rộng bằng nhau: **1.625 inch (2340 dxa)**.

### Chi Tiết Cấu Trúc 14 Dòng:

| Dòng | Nhãn Cột 0 (Right, w=1.625") | Nội Dung Cột 1 (Left, w=1.625") | Nhãn Cột 2 (Right, w=1.625") | Nội Dung Cột 3 (Left, w=1.625") | Quy Cách Trộn Ô (gridSpan) |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **0** | `Function ID & Name:` | `[Mã hàm & Tên kỹ thuật của hàm]` *(In đậm)* | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** (w=4.875") |
| **1** | `Created By:` | `[Họ tên thành viên biên soạn + Vai trò]` | `Date Created:` | `[DD/MM/YYYY]` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **2** | `Reviewed By:` | `[Họ tên người kiểm duyệt / Tech Lead]` | `Approval Status:` | `Approved` / `Under Review` / `Draft` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **3** | `HTTP Method & Route:` | `[GET/POST/PUT/DELETE /api/v1/...]` *(In đậm)* | `Module / Controller:` | `[ControllerName -> IServiceName]` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **4** | `Authorization Role:` | `Public` / `Bearer JWT (Member)` / `Admin` | `Related Use Case:` | `[Mã Use Case, ví dụ: UC-G-05 / UC-M-01]` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **5** | `Function Description:` | `[Mô tả tóm tắt mục đích nghiệp vụ của hàm, tác vụ chính hàm thực hiện]` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **6** | `Preconditions:` | `PRE-1. [Tiền điều kiện 1]`<br>`PRE-2. [Tiền điều kiện 2]` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **7** | `Input Parameters (Request DTO):` | • `Format:` `application/json` hoặc `multipart/form-data`<br>• Danh sách trường nhận vào (tên, kiểu dữ liệu, required/optional, validation regex, ràng buộc min/max, mô tả).<br>• Khung JSON Request Body minh họa đầy đủ. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **8** | `Processing Logic (Internal Steps):` | Mô tả tuần tự từ 5 đến 8 bước xử lý logic bên trong Controller, Service và Repository:<br>1. Input Validation<br>2. CSDL Query / Existence Check<br>3. Business Rules Verification<br>4. Xử lý nghiệp vụ chính / Mã hóa / Dịch vụ ngoài (AI, Maps, OFF)<br>5. CSDL Persistence & Ghi Audit Log<br>6. Đóng gói Response DTO | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **9** | `Success Response (200/201 DTO):` | • `Mã phản hồi:` HTTP 200 OK (hoặc 201 Created)<br>• Cấu trúc JSON Envelope chuẩn:<br>`{`<br>&nbsp;&nbsp;`"statusCode": 200,`<br>&nbsp;&nbsp;`"message": "...",`<br>&nbsp;&nbsp;`"data": { ... }`<br>`}`<br>• Diễn giải ý nghĩa các trường dữ liệu trả về. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **10** | `Error Responses Matrix:` | Liệt kê chi tiết tất cả các kịch bản lỗi có thể xảy ra theo chuẩn:<br>• `HTTP 400 Bad Request`: Mã lỗi `ERR_XXX` -> Điều kiện nảy sinh + JSON payload.<br>• `HTTP 401 Unauthorized`: Mã lỗi `ERR_XXX` -> Token không hợp lệ / hết hạn.<br>• `HTTP 403 Forbidden`: Mã lỗi `ERR_XXX` -> Không đủ quyền hạn / vượt hạn mức.<br>• `HTTP 404 Not Found`: Mã lỗi `ERR_XXX` -> Bản ghi không tồn tại.<br>• `HTTP 422 Unprocessable Entity`: Mã lỗi `ERR_XXX` -> Vi phạm quy tắc nghiệp vụ.<br>• `HTTP 500 Internal Server Error`: Mã lỗi `ERR_INTERNAL` -> Lỗi hệ thống/CSDL. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **11** | `Business Rules Applied:` | Danh sách mã quy tắc nghiệp vụ liên quan trực tiếp đến hàm:<br>`• BR-AUTH-01: ...`<br>`• BR-AUTH-02: ...` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **12** | `Database Interaction:` | • `Bảng đọc (Read):` [Tên bảng CSDL] (SELECT)<br>• `Bảng ghi (Write):` [Tên bảng CSDL] (INSERT / UPDATE / DELETE)<br>• `Giao dịch (Transaction):` [Bắt buộc Transaction Scope Rollback khi xảy ra lỗi / Không] | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **13** | `Notes & Performance Constraint:` | • `Ràng buộc hiệu năng (Latency SLA):` Thời gian phản hồi API (ví dụ: `<= 350ms`, tác vụ AI `<= 3500ms`).<br>• `Ghi chú cho Frontend:` Hướng dẫn lưu trữ token (Memory/Header), xử lý popup khi gặp lỗi.<br>• `Ghi chú Bảo mật / Lưu trữ:` Ví dụ: Không lưu ảnh nhị phân vào CSDL SQL Server. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |

---

## 4. Cấu Trúc Tổng Thể Của Tài Liệu Đặc Tả (Handbook Outline)

Một tài liệu sổ tay đặc tả hàm backend hoàn chỉnh bao gồm 6 phần nội dung được tổ chức chặt chẽ:

```
[ BÌA TÀI LIỆU & TIÊU ĐỀ HỌC THUẬT ]
  - Document Title (Arial 18-20pt Bold): BACKEND FUNCTIONAL REQUIREMENTS SPECIFICATION HANDBOOK
  - Subtitle (Arial 12pt Italic Bold): Quy Chuẩn Kỹ Thuật Đặc Tả Hàm Backend, Cấu Trúc DTO và Ma Trận Ngoại Lệ
  - Metadata Project Block: Hệ Thống, Nhóm Thực Hiện, Tech Lead, Ngày Ban Hành, Trạng Thái Duyệt
  - Table 1: Document Revision History (Name, Date, Reason For Changes, Version)

[ PHẦN 1: YÊU CẦU KỸ THUẬT & PHƯƠNG PHÁP LUẬN ]
  - 1.1 Khắc Phục Khoảng Trống Giữa Use Case Và Mã Nguồn Backend (Ba câu hỏi sống còn)
  - 1.2 Chuẩn Hóa Cấu Trúc Bảy Thành Phần Kèm Kiểm Soát Phiên Bản

[ PHẦN 2: KHUNG BẢNG MẪU CHUẨN 14 DÒNG (THE OFFICIAL STANDARD TEMPLATE) ]
  - Bảng mẫu Table 2 rỗng với các chỉ dẫn chi tiết [Placeholder]

[ PHẦN 3: BẢN ĐẶC TẢ THAM CHIẾU 1 - XÁC THỰC NGƯỜI DÙNG (REFERENCE 1: FN-AUTH-01) ]
  - Bảng Table 3: Đặc tả chi tiết hàm Đăng nhập, băm BCrypt, cấp phát JWT & Refresh Token

[ PHẦN 4: BẢN ĐẶC TẢ THAM CHIẾU 2 - TRÍ TUỆ NHÂN TẠO VISION (REFERENCE 2: FN-VIS-01) ]
  - Bảng Table 4: Đặc tả chi tiết hàm đa phương thức Multipart/Form-Data, gọi Gemini Vision

[ PHẦN 5: BẢN ĐẶC TẢ THAM CHIẾU 3 - QUÉT MÃ VẠCH & PHỤ GIA (REFERENCE 3: FN-BAR-01) ]
  - Bảng Table 5: Đặc tả hàm tra cứu mã vạch, tích hợp Open Food Facts API & Từ điển E-Numbers

[ PHẦN 6: PHÂN RÃ CÔNG VIỆC NHÓM & CHIẾN LƯỢC ƯU TIÊN MVP ]
  - 6.1 Nguyên Tắc Phân Rã & Chiến Lược Ưu Tiên MVP (Giai đoạn 1 MVP vs Giai đoạn 2 Mở rộng AI)
  - 6.2 Ma Trận Phân Công Nhiệm Vụ Kỹ Thuật (Table 6 - Jira WBS Matrix)
  - Khung Ký Tên Phê Duyệt Kỹ Thuật (Sign-off Block: Tech Lead & Lead Business Analyst)
```

---

## 5. Quy Chuẩn Đặt Tên & Định Danh (Naming Conventions)

Để đảm bảo tính nhất quán tuyệt đối giữa Use Case, Functional Requirement, Database Model và API Contract:

1. **Quy tắc đặt mã hàm (Function ID):**
   - Định dạng: `FN-<MODULE>-<NUMBER>` (đã chốt thay cho `FR-`, Decision Log D84)
   - Các tiền tố phân hệ chuẩn hóa:
     - `FN-AUTH-xx`: Xác thực, đăng ký, đăng nhập, OTP, phân quyền.
     - `FN-PROF-xx`: Quản lý hồ sơ cá nhân, chỉ số thể trạng BMI/TDEE.
     - `FN-POST-xx`: Quản lý bài đăng chia sẻ, công thức món ăn, video.
     - `FN-COMM-xx`: Tương tác cộng đồng, bình luận nhiều tầng, thả tim, báo cáo.
     - `FN-MEAL-xx`: Lập thực đơn tuần dinh dưỡng, shopping list.
     - `FN-BAR-xx`: Quét mã vạch sản phẩm, tra cứu phụ gia E-numbers.
     - `FN-VIS-xx`: Nhận diện nguyên liệu rau củ tủ lạnh qua ảnh chụp (AI Vision).
     - `FN-CHAT-xx`: Trợ lý AI Nutrition Chatbot, hỏi đáp dinh dưỡng.
     - `FN-MAP-xx` / `FN-VEN-xx`: Bản đồ quán chay lân cận, đồng bộ thực đơn.
     - `FN-SUB-xx`: Gói thành viên VIP, giao dịch thanh toán MoMo / VietQR.
     - Ánh xạ module dự án VeggieLife: AUTH→FN-AUTH, PROF→FN-PROF, CONT→FN-POST, INT→FN-COMM, MEAL→FN-MEAL, FRID→FN-VIS, SCAN→FN-BAR, VENU→FN-MAP, CHAT→FN-CHAT, PAY→FN-SUB, ADM→FN-ADM.
     - `FN-ADM-xx`: Quản trị hệ thống, kiểm duyệt nội dung, giám sát Token AI LLMOps.
     - `FN-REV-xx`: Rà soát chuẩn hóa ma trận toàn hệ thống.

2. **Quy tắc đặt tên Endpoint RESTful:**
   - Base Path: `/api/v1`
   - Tài nguyên dùng danh từ số nhiều ở dạng `kebab-case` hoặc `lowercase`: `/recipes`, `/meal-plans`, `/users`, `/vegan-venues`.
   - Hành động chuyên biệt: Dùng động từ ở cuối: `/auth/login`, `/fridge/detect-ingredients`, `/videos/{id}/transcript`.

3. **Quy tắc đặt tên DTO & Thuộc tính:**
   - Lớp DTO Backend: `PascalCase`, kết thúc bằng hậu tố `RequestDto` hoặc `ResponseDto` (ví dụ: `LoginRequestDto`, `RecipeDetailResponseDto`).
   - Thuộc tính JSON trao đổi với Client: Bắt buộc viết ở dạng `camelCase` (ví dụ: `email`, `fullName`, `tokenType`, `expiresIn`).
   - Cột CSDL SQL Server: Bắt buộc viết ở dạng `Pascal_Snake` hoặc `PascalCase` (ví dụ: `User_ID`, `Created_At`).

4. **Quy tắc đặt mã lỗi hệ thống (`errorCode`):**
   - Định dạng: `ERR_<MODULE>_<NGUYÊN_NHÂN>`
   - Ví dụ: `ERR_AUTH_INVALID_CREDENTIALS`, `ERR_VIS_INVALID_IMAGE`, `ERR_BAR_NOT_FOUND`, `ERR_GUEST_QUOTA_EXCEEDED`.

---

## 6. Mã Nguồn Python Tự Động Hóa Xuất File Word (.docx) Chuẩn Xác 100%

> **Bộ sinh dùng thực tế của dự án VeggieLife:** `scripts/master_spec/build_fr_template.py` (mở chính file `Template_ Functional Requirements.docx` làm gốc, giữ bìa, Revision History, Phần 1–2 và Phần 5 Jira WBS, thay Phần 3 bằng các bảng hàm sinh từ `scripts/master_spec/data_*.py`; hỗ trợ Review Markup ở mục 2.1b). Chạy: `python3 scripts/master_spec/build_master.py`, sau đó `python3 scripts/master_spec/verify.py`. Đoạn mã bên dưới là bản tối giản dùng để tham khảo khi tự dựng tài liệu mới.

Dưới đây là module Python hoàn chỉnh, sử dụng thư viện `python-docx`, tích hợp đầy đủ các hàm xử lý XML cấp thấp để thiết lập viền bảng 1.5pt/0.75pt, căn lề ô nhãn phải - dữ liệu trái, hợp nhất ô (`gridSpan`), chống gãy dòng (`cantSplit`), và định dạng typography chuẩn mực của Karl Wiegers:

```python
"""
Module: generate_functional_requirements_docx.py
Mục đích: Tự động hóa tạo tài liệu Đặc tả Yêu cầu Chức năng Hàm Backend (Functional Requirements)
Chuẩn mực: Karl Wiegers (Process Impact), IEEE 830, ISO/IEC/IEEE 29148:2018.
Tác giả: Nguyễn Văn Minh Tâm (Tech Lead & Lead Business Analyst)
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Thiết lập padding bên trong ô bảng (dxa)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table):
    """
    Thiết lập đường viền bảng chuẩn Karl Wiegers:
    - Viền ngoài (top, bottom, left, right): Nét đơn đậm 1.5 pt (sz="12", color="000000")
    - Viền trong (insideH, insideV): Nét đơn mảnh 0.75 pt (sz="6", color="000000")
    """
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
        f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def format_cell_text(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10.0, font_name="Times New Roman", red=False, strike=False):
    """Định dạng typography và căn lề đoạn văn bản trong ô bảng"""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.12
    
    # Xử lý nhiều dòng nếu có ký tự xuống dòng
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if i > 0:
            p = cell.add_paragraph()
            p.alignment = align
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.12
        run = p.add_run(line)
        run.bold = bold or red            # đỏ luôn đi kèm in đậm (mục 2.1b)
        run.italic = italic
        run.font.strike = strike          # gạch ngang đỏ = nội dung bị bỏ
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(255, 0, 0) if (red or strike) else RGBColor(0, 0, 0)

def add_backend_function_table(doc, fn_data):
    """
    Sinh bảng đặc tả hàm backend 14 dòng x 4 cột chuẩn Karl Wiegers.
    Độ rộng tổng: 6.5 inch (9360 dxa) chia 4 cột bằng nhau: 1.625 inch (2340 dxa).
    """
    table = doc.add_table(rows=14, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    # Khóa thuộc tính chống ngắt trang giữa dòng
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    col_widths = [Inches(1.625), Inches(1.625), Inches(1.625), Inches(1.625)]
    
    # Dòng 0: Function ID & Name (Cột 0: 1 col, Cột 1: span 3 cols)
    table.cell(0, 1).merge(table.cell(0, 3))
    format_cell_text(table.cell(0, 0), "Function ID & Name:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(0, 1), fn_data.get("id_name", ""), bold=True)
    
    # Dòng 1: Created By & Date Created (4 cột riêng)
    format_cell_text(table.cell(1, 0), "Created By:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 1), fn_data.get("created_by", ""))
    format_cell_text(table.cell(1, 2), "Date Created:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 3), fn_data.get("date_created", ""))

    # Dòng 2: Reviewed By & Approval Status (4 cột riêng)
    format_cell_text(table.cell(2, 0), "Reviewed By:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 1), fn_data.get("reviewed_by", ""))
    format_cell_text(table.cell(2, 2), "Approval Status:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 3), fn_data.get("status", "Approved"))

    # Dòng 3: HTTP Method & Route & Controller (4 cột riêng)
    format_cell_text(table.cell(3, 0), "HTTP Method & Route:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(3, 1), fn_data.get("route", ""), bold=True)
    format_cell_text(table.cell(3, 2), "Module / Controller:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(3, 3), fn_data.get("controller", ""))

    # Dòng 4: Authorization Role & Related Use Case (4 cột riêng)
    format_cell_text(table.cell(4, 0), "Authorization Role:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(4, 1), fn_data.get("role", "Public"))
    format_cell_text(table.cell(4, 2), "Related Use Case:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(4, 3), fn_data.get("usecase", ""))

    # Các dòng từ 5 đến 13 (Cột 0: 1 col, Cột 1: span 3 cols)
    span_fields = [
        (5, "Function Description:", fn_data.get("description", "")),
        (6, "Preconditions:", fn_data.get("preconditions", "")),
        (7, "Input Parameters (Request DTO):", fn_data.get("inputs", "")),
        (8, "Processing Logic (Internal Steps):", fn_data.get("logic", "")),
        (9, "Success Response (200/201 DTO):", fn_data.get("success_output", "")),
        (10, "Error Responses Matrix:", fn_data.get("error_matrix", "")),
        (11, "Business Rules Applied:", fn_data.get("business_rules", "")),
        (12, "Database Interaction:", fn_data.get("database", "")),
        (13, "Notes & Performance Constraint:", fn_data.get("notes", ""))
    ]

    for row_idx, label, content in span_fields:
        table.cell(row_idx, 1).merge(table.cell(row_idx, 3))
        format_cell_text(table.cell(row_idx, 0), label, align=WD_ALIGN_PARAGRAPH.RIGHT)
        format_cell_text(table.cell(row_idx, 1), content, align=WD_ALIGN_PARAGRAPH.LEFT)

    # Cài đặt độ rộng cột chuẩn
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            if idx < len(row.cells):
                row.cells[idx].width = width
                set_cell_margins(row.cells[idx])

    # Khoảng cách sau bảng
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(12)
    return table
```

---

## 7. Tiêu Chí Nghiệm Thu Bản Đặc Tả (Quality Checklist)

Trước khi ký duyệt (`Approval Status = Approved`) cho bất kỳ hàm backend nào, Tech Lead và nhóm kiểm duyệt phải kiểm tra 8 tiêu chí cốt lõi:

1. [ ] **Không emoji / ký hiệu đặc biệt:** Bản đặc tả không chứa emoji hoặc ký hiệu lạ (ví dụ `⊕`); hàm mới dùng nhãn `[NEW]`. Màu đỏ chỉ dùng cho Review Markup (mục 2.1b).
2. [ ] **Khung bảng 14 dòng hoàn chỉnh:** Bảng có đủ 14 dòng từ Dòng 0 đến Dòng 13, không thiếu trường nào.
3. [ ] **Định danh kép (Created By & Reviewed By):** Có đầy đủ tên thành viên biên soạn, ngày tạo, người kiểm duyệt và trạng thái phê duyệt.
4. [ ] **Truy vết 2 chiều (Traceability):** Mã `Function ID` khớp với Jira WBS Matrix, mã `Related Use Case` khớp với Use Case Specification, và mã `Business Rules Applied` khớp với Business Rules Catalog.
5. [ ] **Đặc tả DTO đầy đủ:** Bảng Input DTO có kiểu dữ liệu, ràng buộc validation, và ví dụ JSON rõ ràng.
6. [ ] **Logic tuần tự rõ ràng:** Có từ 5 - 8 bước logic tuần tự phản ánh luồng Controller -> Service -> Repository.
7. [ ] **Envelope JSON & Error Matrix:** Có Success Response dạng Envelope (`statusCode`, `message`, `data`) và Ma trận lỗi phủ đủ các mã HTTP (400, 401, 403, 404, 422, 500) kèm mã lỗi nội bộ `ERR_XXX`.
8. [ ] **Tương tác CSDL minh bạch:** Ghi rõ bảng Đọc (SELECT), bảng Ghi (INSERT/UPDATE/DELETE) và khai báo rõ có dùng Database Transaction Scope hay không.
