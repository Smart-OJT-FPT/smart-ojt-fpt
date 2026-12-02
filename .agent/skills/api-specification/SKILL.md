---
name: api-specification
description: >-
  Chuẩn hóa quy trình thiết kế, đặc tả hợp đồng API và kiểm soát phiên bản (API Specification & Contract Engineering Handbook) theo chuẩn học thuật của Karl Wiegers (Process Impact), OpenAPI 3.0.3, RESTful Specification và khuôn mẫu kỹ thuật thực tế từ "Template_ API Specification KarlWiegers_Standard.docx" của Nguyễn Văn Minh Tâm. Kỹ năng bao gồm: 5 quy tắc kiến trúc toàn cục (Unified Response Envelope, RESTful Routing & Integer Identity, Pagination/Filter/Sort Metadata, Git PR Design-First, Stateless JWT Bearer), khung bảng đặc tả API 12 dòng x 4 cột chuẩn xác tuyệt đối (Function ID, HTTP Method & Route, Controller, Role, Use Case, Preconditions, Input DTO, Processing Logic 6 bước, Success Response Envelope, Error Matrix 4xx/5xx có 429 Rate Limit, Business Rules, DB Interactions, Performance & SLA), quy chuẩn bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.75pt, typography Arial/Times New Roman), và mã Python tự động xuất tài liệu Word (.docx) chuyên nghiệp đồng bộ 100% với openapi.yaml và Database Schema. Kích hoạt khi cần thiết kế API Contract, viết đặc tả API cho SRS/Capstone, sinh file tài liệu Word API Specification hoặc kiểm thử tích hợp Frontend-Backend.
---

# API Specification & Contract Engineering: Academic & Industry Standard (Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn bộ phương pháp luận, kiến trúc hợp đồng kỹ thuật, 5 quy tắc kiến trúc toàn cục, cấu trúc DTO đầu vào/ra và quy chuẩn định dạng cho **Tài liệu Quy chuẩn Thiết kế và Đặc tả Hợp đồng API (API Specification Specification Handbook)** theo chuẩn học thuật kinh điển của **Karl Wiegers (Process Impact - *Software Requirements, 3rd Edition*)**, **OpenAPI 3.0.3** và tiêu chuẩn công nghiệp RESTful, lấy khuôn mẫu kỹ thuật thực tế từ tài liệu gốc **`Template_ API Specification KarlWiegers_Standard.docx`** do Technical Lead & Lead Business Analyst **Nguyễn Văn Minh Tâm** biên soạn cho dự án VeggieLife (Đại học FPT TP. Hồ Chí Minh).

---

## 1. Ba Trụ Cột Triết Lý Thiết Kế API & Mô Hình Đặc Tả Hai Tầng

Tài liệu này đóng vai trò là **Hợp đồng Kỹ thuật Duy nhất (Single Source of Truth - SSOT)** bắt buộc tuân thủ cho toàn bộ các thành viên nhóm phát triển (Frontend, Backend, AI Service, Database, Tester). Bản đặc tả kết hợp chặt chẽ giữa 3 trụ cột:

```
[ TRỤ CỘT 1: API DESIGN-FIRST ]
  • Thống nhất bản hợp đồng OpenAPI 3.0.3 (Swagger / openapi.yaml) TRƯỚC KHI viết code.
  • Frontend dùng contract tạo Mock Server (Prism / Postman) để code giao diện song song.
  • Backend dùng contract tự sinh bộ khung DTO, Interface Service và Controller stubs.
                  │
                  ▼
[ TRỤ CỘT 2: CHUẨN KARL WIEGERS - MÔ HÌNH ĐẶC TẢ 2 TẦNG ]
  • TẦNG 1: Use Case Specification (15 trường thông tin: Actor, Pre/Post-conditions, Normal/Alt/Exception Flows).
  • TẦNG 2: API Specification (Khung bảng 12 dòng x 4 cột: Endpoint, Auth, DTO, Logic 6 bước, Envelope, DB, SLA).
                  │
                  ▼
[ TRỤ CỘT 3: TIÊU CHUẨN HỌC THUẬT NGHIÊM NGẶT (ANTI-AI SLOP) ]
  • Cấm 100% Emoji, cấm khung viền bo tròn màu mè phong cách web-marketing.
  • Hệ thống bảng kẻ viền học thuật đen trắng (Viền ngoài 1.5pt, viền trong 0.75pt).
  • Hệ thống phông chữ kép chuẩn mực: Arial cho Headings, Times New Roman cho nội dung và bảng.
```

---

## 2. Năm Quy Tắc Kiến Trúc Toàn Cục (Global Architectural Rules)

Năm quy tắc kiến trúc này đã được phê duyệt chính thức bởi Tech Lead và có hiệu lực bắt buộc cho 100% các endpoint trong toàn bộ dự án:

### 2.1. Quy Tắc 1: Cấu Trúc Vỏ Bọc Phản Hồi Đồng Nhất (Unified JSON Response Envelope)
Toàn bộ 100% các API Endpoint của hệ thống (kể cả thành công và thất bại) **bắt buộc** phải trả về theo cấu trúc vỏ bọc đồng nhất để Frontend xử lý tập trung:

#### Phản hồi thành công (HTTP 200 OK, HTTP 201 Created):
```json
{
  "statusCode": 200,
  "success": true,
  "message": "Thao tác thực hiện thành công.",
  "data": {
    /* Dữ liệu DTO chi tiết hoặc đối tượng nghiệp vụ */
  },
  "errors": null
}
```

#### Phản hồi thất bại (HTTP 400, 401, 403, 404, 422, 429, 500):
```json
{
  "statusCode": 400,
  "success": false,
  "message": "Dữ liệu đầu vào không hợp lệ.",
  "data": null,
  "errors": [
    {
      "field": "budgetPerDayVND",
      "code": "ERR_MIN_VALUE",
      "message": "Ngân sách tối thiểu từ 30.000 VNĐ."
    }
  ]
}
```

---

### 2.2. Quy Tắc 2: Định Tuyến URL RESTful & Khóa Chính (Routing & ID Format)
1. **Cú pháp Route:** URL luôn bắt đầu bằng tiền tố phiên bản `/api/v1/`, sử dụng danh từ số nhiều chữ thường nối dấu gạch ngang (`kebab-case`):
   - `/api/v1/meal-plans`
   - `/api/v1/recipes`
   - `/api/v1/users`
   - `/api/v1/vegan-venues`
2. **Sub-resources:** Biểu diễn tường minh quan hệ lồng ghép cha - con:
   - `/api/v1/recipes/{recipeId}/comments`
   - `/api/v1/users/{userId}/diet-profiles`
3. **Kiểu Khóa chính:** Sử dụng số nguyên tự tăng `int` (`Identity(1,1)` trong SQL Server) cho khóa chính để tối ưu hóa Clustered Index và hiệu năng truy vấn phân trang.

---

### 2.3. Quy Tắc 3: Phân Trang (Pagination), Bộ Lọc & Sắp Xếp (Sorting)
1. **Tham số Query:** Áp dụng Page-based Pagination qua query string tiêu chuẩn:
   - `?pageNumber=1&pageSize=10&sortBy=createdAt&sortOrder=desc&keyword=...`
2. **Envelope Danh Sách Phân Trang:** Trường `data` chứa mảng `items` kèm đầy đủ siêu dữ liệu (metadata) phân trang:
   ```json
   {
     "statusCode": 200,
     "success": true,
     "message": "Tải danh sách thành công.",
     "data": {
       "items": [ /* Danh sách các phần tử DTO */ ],
       "pageNumber": 1,
       "pageSize": 10,
       "totalCount": 120,
       "totalPages": 12,
       "hasPreviousPage": false,
       "hasNextPage": true
     },
     "errors": null
   }
   ```

---

### 2.4. Quy Tắc 4: Quy Trình Quản Lý Hợp Đồng API Design-First Qua Git PR
1. **Quy trình Git:** Mọi bổ sung endpoint mới hoặc sửa đổi thuộc tính DTO bắt buộc phải cập nhật tệp hợp đồng OpenAPI (`openapi.yaml`) qua Pull Request (PR) và được Tech Lead duyệt **trước khi** tiến hành viết code Backend hoặc Frontend.
2. **Tích hợp Phát triển:** Frontend sử dụng `openapi.yaml` để tạo Mock Server bằng **Prism** (`npx @stoplight/prism-cli mock openapi.yaml`) hoặc import trực tiếp vào Postman để kiểm thử và dựng UI song song mà không cần đợi Backend hoàn thành.

---

### 2.5. Quy Tắc 5: Cơ Chế Xác Thực & Phân Quyền (Stateless JWT Bearer)
1. **Cơ chế:** Token gửi qua HTTP Header tiêu chuẩn:
   ```http
   Authorization: Bearer <access_token>
   ```
   Payload JWT chứa các Claims nhận diện: `sub` (User ID), `email`, và `role` (`Administrator`, `Member`).
2. **Thời hạn (TTL):**
   - `Access Token`: Có thời hạn **60 phút**, ký số bằng thuật toán `HMAC-SHA256` với khóa bí mật an toàn.
   - `Refresh Token`: Có thời hạn **7 ngày**, chuỗi ngẫu nhiên bảo mật cao (`CryptoSecure`), lưu trữ an toàn trong bảng `UserTokens` của cơ sở dữ liệu để phục vụ cấp mới token mà không bắt người dùng đăng nhập lại.

---

## 2.6. Điều chỉnh theo quyết định dự án VeggieLife (cập nhật 05/10/2026, Decision Log D85)
Khi áp dụng cho VeggieLife, các quyết định đã chốt THẮNG mẫu gốc ở mục 2.1, 2.3, 2.5 và 7:
- Envelope thành công `{statusCode, message, data[, meta]}`; lỗi `{statusCode, errorCode, message[, details]}`; KHÔNG có `success`, `errors` (D52). Phân trang: query `page`, `size`; metadata trong `meta {page,size,total}`.
- Access Token 15 phút, Refresh Token 7 ngày lưu Redis (BR-AUTH-004); claim role GUEST/MEMBER/VIP/ADMIN; Admin đăng nhập qua `/auth/login`.
- Mã chức năng `FN-<MODULE>-nn` theo FR_Master (AUTH, PROF, POST, COMM, MEAL, VIS, BAR, MAP, CHAT, SUB, ADM).
- Review markup trong giai đoạn Draft: chữ ĐỎ ĐẬM = thêm/sửa/chức năng mới (nhãn `[NEW]`), GẠCH NGANG ĐỎ = nội dung bỏ; trạng thái `Draft` cho đến buổi duyệt nhóm. Đây là ngoại lệ có kiểm soát đối với quy tắc "chỉ đen trắng".
- Bộ sinh thực tế: `scripts/master_spec/build_api_template.py` (mở file Template làm gốc, Phần 4 = 78 bảng 12 dòng, Phần 5 từ điển mã lỗi, Phần 6 ký duyệt), chạy qua `python3 scripts/master_spec/build_master.py` rồi `verify.py`.

---

## 3. Kiến Trúc Khung Bảng Mẫu Chuẩn 12 Dòng (The 12-Row Standard Table Schema)

Khác với tài liệu Functional Requirements (14 dòng - có thêm thông tin phân công cá nhân Created By/Reviewed By trên từng hàm), tài liệu **API Specification** sử dụng khung bảng **12 dòng x 4 cột** tập trung hoàn toàn vào khế ước kỹ thuật và kiến trúc truyền thông của API Endpoint. Bảng phân công trách nhiệm nhóm được quy hoạch tập trung tại Bảng Trách Nhiệm API ở đầu tài liệu.

### Chi Tiết Hình Học & Cấu Trúc Khung Bảng 12 Dòng:
- **Chiều rộng tổng bảng:** 6.5 inch (9360 dxa).
- **Chia 4 cột cơ sở:** 1.625 inch (2340 dxa) mỗi cột.
- **Viền ngoài:** Nét đơn đậm **1.5 pt** (`sz="12"`, color `auto`/`000000`).
- **Viền trong:** Nét đơn mảnh **0.75 pt** (`sz="6"`, color `auto`/`000000`).
- **Chống gãy dòng:** Bật cờ `w:cantSplit` cho toàn bộ 12 hàng.

| Dòng | Nhãn Cột 0 (Right, w=1.625") | Nội Dung Cột 1 (Left, w=1.625") | Nhãn Cột 2 (Right, w=1.625") | Nội Dung Cột 3 (Left, w=1.625") | Quy Cách Ô (gridSpan) |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **0** | `Function ID & Name:` | `FN-[MODULE]-[STT] [Tên chức năng viết hoa chữ cái đầu]` *(In đậm)* | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** (w=4.875") |
| **1** | `HTTP Method & Route:` | `[POST/GET/PUT/DELETE] /api/v1/[resource-path]` *(In đậm)* | `Module / Controller:` | `[Name]Controller.cs` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **2** | `Authorization Role:` | `Public` / `Bearer (Member)` / `Bearer (Admin)` | `Related Use Case:` | `UC-[MODULE]-[STT]` | 4 ô riêng biệt (mỗi ô w=1.625") |
| **3** | `Function Description:` | Mô tả mục tiêu nghiệp vụ của endpoint trong 2-3 câu ngắn gọn, súc tích. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **4** | `Preconditions:` | `PRE-1. [Trạng thái phiên xác thực / Bearer Token]`<br>`PRE-2. [Dữ liệu tiên quyết trong CSDL]` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **5** | `Input Parameters (DTO):` | **A. Tham số URL (Path / Query Parameters):**<br>• `paramName` (Query, string, Optional): Mô tả.<br>**B. Thân yêu cầu (Request Body DTO - [Name]RequestDto):**<br>• `fieldName` (type, Required/Optional, constraints): Mô tả.<br>Ví dụ JSON Request Body minh họa đầy đủ. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **6** | `Processing Logic:` | **Chuỗi 6 bước xử lý chuẩn mực:**<br>1. *Input Validation:* Kiểm tra hợp lệ DTO bằng FluentValidation. Sai trả về HTTP 400.<br>2. *Auth & Role Check:* Kiểm tra Claim Role và trạng thái tài khoản. Sai trả về HTTP 401/403.<br>3. *Existence Check:* Kiểm tra bản ghi phụ thuộc trong CSDL. Không tồn tại trả về HTTP 404/422.<br>4. *Core Business / AI Inference:* Xử lý logic cốt lõi hoặc gọi dịch vụ ngoài (Gemini Vision, Cloudinary, MoMo).<br>5. *Database Persistence:* Ghi CSDL trong transaction (`IDbContextTransaction`). Ghi `AuditLogs`.<br>6. *Response Formatting:* Ánh xạ DTO, bọc vỏ `ApiResponse` và trả về HTTP 200/201. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **7** | `Success Response:` | • HTTP 200 OK / 201 Created (`ApiResponse<[Name]ResponseDto>`)<br>• Khung JSON Envelope thành công minh họa rõ ràng các trường dữ liệu trả về. | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **8** | `Error Responses Matrix:` | Liệt kê chi tiết các mã lỗi theo cấu trúc `Mã HTTP (Mã lỗi nội bộ): Điều kiện nảy sinh`:<br>• `400 Bad Request (ERR_VALIDATION_FAILED)`<br>• `401 Unauthorized (ERR_UNAUTHORIZED / ERR_INVALID_CREDENTIALS)`<br>• `403 Forbidden (ERR_FORBIDDEN / ERR_ACCOUNT_LOCKED)`<br>• `404 Not Found (ERR_NOT_FOUND)`<br>• `422 Unprocessable Entity (ERR_BUSINESS_VIOLATION)`<br>• `429 Too Many Requests (ERR_RATE_LIMIT)`<br>• `500 Internal Server Error (ERR_INTERNAL_SERVER)` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **9** | `Business Rules Applied:` | Danh sách mã Business Rule ràng buộc trực tiếp: `BR-[MODULE]-01`, `BR-[MODULE]-02` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **10** | `Database Interaction:` | • **Bảng đọc:** `[TableA]` (SELECT)<br>• **Bảng ghi:** `[TableB]` (INSERT, UPDATE, DELETE)<br>• **Giao dịch:** `IDbContextTransaction` (Bắt buộc Rollback khi có lỗi / Không yêu cầu) | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |
| **11** | `Performance & SLA:` | Thời gian phản hồi API (ví dụ: `<= 250ms` dưới tải 200 concurrent users; tác vụ AI `<= 3500ms`). | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | Cột 0: 1 col<br>Cột 1: **span 3 cols** |

---

## 4. Cấu Trúc Tổng Thể Sổ Tay Đặc Tả Hợp Đồng API (Handbook Outline)

Một tài liệu đặc tả API chuẩn mực gồm 6 phần nội dung được tổ chức chặt chẽ:

```
[ BÌA TÀI LIỆU & TIÊU ĐỀ HỌC THUẬT ]
  - Đơn vị đào tạo (Times New Roman 11pt Bold): TRƯỜNG ĐẠI HỌC FPT - TP. HỒ CHÍ MINH / KHOA CÔNG NGHỆ THÔNG TIN
  - Tiêu đề chính (Arial 18pt Bold): TÀI LIỆU QUY CHUẨN THIẾT KẾ VÀ ĐẶC TẢ HỢP ĐỒNG API (API SPECIFICATION SPECIFICATION)
  - Thông tin dự án (Times New Roman 11.5pt Italic): Dự án, Môn học SWP391, Lớp, Nhóm thực hiện
  - Table 0: Bảng Phân Công & Trách Nhiệm API Thành Viên (Họ và Tên | Mã SV / Vai Trò | Phân Hệ & Trách Nhiệm API)

[ PHẦN 1: TỔNG QUAN VÀ PHƯƠNG PHÁP LUẬN THIẾT KẾ API ]
  - 1.1 Triết lý API Design-First (Hợp đồng OpenAPI 3.0.3 Swagger trước mã nguồn)
  - 1.2 Chuẩn Karl Wiegers (Mô hình đặc tả 2 tầng Use Case ➔ API Contract)
  - 1.3 Tiêu chuẩn Học thuật Nghiêm ngặt (Bộ quy tắc bài trừ văn phong AI - Anti-AI Slop)

[ PHẦN 2: NĂM QUY TẮC KIẾN TRÚC TOÀN CỤC (GLOBAL ARCHITECTURAL RULES) ]
  - 2.1 Quy tắc 1: Cấu trúc Vỏ bọc Phản hồi Đồng nhất (Unified JSON Response Envelope)
  - 2.2 Quy tắc 2: Định tuyến URL RESTful & Khóa chính (Routing & ID Format)
  - 2.3 Quy tắc 3: Phân trang (Pagination), Bộ lọc & Sắp xếp (Sorting)
  - 2.4 Quy tắc 4: Quy trình Quản lý Hợp đồng API Design-First qua Git PR
  - 2.5 Quy tắc 5: Cơ chế Xác thực & Phân quyền (Stateless JWT Bearer)

[ PHẦN 3: KHUNG BIỂU MẪU ĐẶC TẢ API KIỂU MẪU (BLANK TEMPLATE) ]
  - Table 1: Khung bảng mẫu rỗng 12 dòng x 4 cột kèm hướng dẫn chi tiết từng trường

[ PHẦN 4: ĐẶC TẢ CHI TIẾT CÁC ENDPOINT KIỂU MẪU (VEGGIELIFE MODEL APIS) ]
  - Table 2: Model 1 - Phân hệ Xác thực: FN-AUTH-01 Đăng Nhập Người Dùng & Cấp Phát JWT Token (POST /api/v1/auth/login)
  - Table 3: Model 2 - Phân hệ Quản trị Admin: FN-ADMIN-01 Tra Cứu, Phân Trang & Khóa Tài Khoản (GET /api/v1/admin/users)
  - Các Table tiếp theo: FN-VIS-01 (AI Vision), FN-BAR-01 (Barcode Scanner), FN-MEAL-01 (Meal Planner)...

[ PHẦN 5: MA TRẬN MÃ LỖI TOÀN HỆ THỐNG (GLOBAL ERROR CODE DICTIONARY) ]
  - Bảng tổng hợp mã lỗi toàn cục phân theo module: AUTH, USER, RECIPE, MEAL, BARCODE, VISION, VENUE, PAYMENT, SYSTEM

[ PHẦN 6: KÝ TÊN PHÊ DUYỆT HỢP ĐỒNG KỸ THUẬT (SIGN-OFF BLOCK) ]
  - Chữ ký xác nhận của Technical Lead & Lead Business Analyst
```

---

## 5. Quy Chuẩn Đặt Tên & Khế Ước Dữ Liệu (Naming Conventions)

1. **Quy tắc đặt mã định danh Endpoint (Function ID):**
   - Định dạng: `FN-[MODULE]-[STT]`
   - Ví dụ: `FN-AUTH-01`, `FN-ADMIN-01`, `FN-REC-02`, `FN-VIS-01`.
2. **Quy tắc định tuyến RESTful:**
   - Phiên bản: `/api/v1`
   - Tài nguyên: Danh từ số nhiều, chữ thường, nối dấu gạch ngang (`kebab-case`): `/api/v1/meal-plans`, `/api/v1/recipes`.
   - Quan hệ phụ thuộc: `/api/v1/recipes/{recipeId}/comments`.
3. **Quy tắc đặt tên lớp DTO & Thuộc tính:**
   - Tên lớp C# / TypeScript: `PascalCase`, kết thúc bằng hậu tố `RequestDto` hoặc `ResponseDto`.
   - Thuộc tính JSON trao đổi giữa Client và API: Bắt buộc viết ở dạng `camelCase` (ví dụ: `email`, `fullName`, `accessToken`, `pageNumber`, `totalCount`).
   - Cột CSDL SQL Server: `Pascal_Snake` hoặc `PascalCase` (ví dụ: `User_ID`, `Is_Active`, `LastLoginAt`).
4. **Quy tắc mã lỗi hệ thống (`code` trong `errors`):**
   - Định dạng: `ERR_[MODULE]_[NGUYÊN_NHÂN]`
   - Ví dụ: `ERR_VALIDATION_FAILED`, `ERR_INVALID_CREDENTIALS`, `ERR_ACCOUNT_LOCKED`, `ERR_FORBIDDEN`, `ERR_NOT_FOUND`, `ERR_RATE_LIMIT`.

---

## 6. Mã Nguồn Python Tự Động Hóa Xuất File Word (.docx) Chuẩn Xác 100%

Dưới đây là module Python hoàn chỉnh, sử dụng thư viện `python-docx`, tích hợp đầy đủ các hàm xử lý XML cấp thấp để thiết lập viền bảng 1.5pt/0.75pt, căn lề ô nhãn phải - dữ liệu trái, hợp nhất ô (`gridSpan`), chống gãy dòng (`cantSplit`), và định dạng typography chuẩn mực của Karl Wiegers:

```python
"""
Module: generate_api_specification_docx.py
Mục đích: Tự động hóa tạo tài liệu Quy chuẩn Thiết kế và Đặc tả Hợp đồng API (API Specification)
Chuẩn mực: Karl Wiegers (Process Impact), OpenAPI 3.0.3, RESTful Engineering Standard.
Tác giả: Nguyễn Văn Minh Tâm (Technical Lead & Lead Business Analyst)
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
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
    - Viền ngoài (top, bottom, left, right): Nét đơn đậm 1.5 pt (sz="12", color="auto")
    - Viền trong (insideH, insideV): Nét đơn mảnh 0.75 pt (sz="6", color="auto")
    """
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def format_cell_text(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10.0, font_name="Times New Roman"):
    """Định dạng typography và căn lề đoạn văn bản trong ô bảng"""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.12
    
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if i > 0:
            p = cell.add_paragraph()
            p.alignment = align
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.12
        run = p.add_run(line)
        run.bold = bold
        run.italic = italic
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0, 0, 0)

def add_team_wbs_table(doc, members):
    """
    Sinh Bảng Phân Công & Trách Nhiệm API Thành Viên (Table 0).
    Độ rộng: 6.5 inch chia 3 cột đều: 2.167 inch mỗi cột.
    """
    table = doc.add_table(rows=len(members) + 1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    # Dòng Header
    headers = ["Họ và Tên", "Mã Sinh Viên / Vai Trò", "Phân Hệ & Trách Nhiệm API"]
    for idx, h in enumerate(headers):
        format_cell_text(table.cell(0, idx), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    # Dòng Dữ liệu
    for r_idx, m in enumerate(members, start=1):
        format_cell_text(table.cell(r_idx, 0), m["name"], align=WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(table.cell(r_idx, 1), m["role"], align=WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(table.cell(r_idx, 2), m["responsibility"], align=WD_ALIGN_PARAGRAPH.LEFT)

    for row in table.rows:
        for cell in row.cells:
            cell.width = Inches(2.167)
            set_cell_margins(cell)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(12)
    return table

def add_api_endpoint_table(doc, api_data):
    """
    Sinh Bảng Đặc Tả Hợp Đồng API 12 dòng x 4 cột chuẩn Karl Wiegers.
    Độ rộng tổng: 6.5 inch (9360 dxa) chia 4 cột bằng nhau: 1.625 inch (2340 dxa).
    """
    table = doc.add_table(rows=12, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    # Khóa thuộc tính chống gãy dòng qua trang
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    col_widths = [Inches(1.625), Inches(1.625), Inches(1.625), Inches(1.625)]
    
    # Dòng 0: Function ID & Name (Cột 0: 1 col, Cột 1: span 3 cols)
    table.cell(0, 1).merge(table.cell(0, 3))
    format_cell_text(table.cell(0, 0), "Function ID & Name:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(0, 1), api_data.get("id_name", ""), bold=True)
    
    # Dòng 1: HTTP Method & Route & Module / Controller (4 cột riêng)
    format_cell_text(table.cell(1, 0), "HTTP Method & Route:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 1), api_data.get("route", ""), bold=True)
    format_cell_text(table.cell(1, 2), "Module / Controller:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 3), api_data.get("controller", ""))

    # Dòng 2: Authorization Role & Related Use Case (4 cột riêng)
    format_cell_text(table.cell(2, 0), "Authorization Role:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 1), api_data.get("role", "Public"))
    format_cell_text(table.cell(2, 2), "Related Use Case:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 3), api_data.get("usecase", ""))

    # Các dòng từ 3 đến 11 (Cột 0: 1 col, Cột 1: span 3 cols)
    span_fields = [
        (3, "Function Description:", api_data.get("description", "")),
        (4, "Preconditions:", api_data.get("preconditions", "")),
        (5, "Input Parameters (DTO):", api_data.get("inputs", "")),
        (6, "Processing Logic:", api_data.get("logic", "")),
        (7, "Success Response:", api_data.get("success_output", "")),
        (8, "Error Responses Matrix:", api_data.get("error_matrix", "")),
        (9, "Business Rules Applied:", api_data.get("business_rules", "")),
        (10, "Database Interaction:", api_data.get("database", "")),
        (11, "Performance & SLA:", api_data.get("sla", ""))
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

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(12)
    return table
```

---

## 7. Tiêu Chí Nghiệm Thu Kỹ Thuật (Quality Checklist & Sign-off Criteria)

Trước khi ký duyệt bản hợp đồng API Specification, Tech Lead và nhóm phát triển phải đối soát 8 tiêu chí kiểm định:

1. [ ] **Không emoji (Zero Emojis):** Tài liệu sạch 100%, không chứa bất kỳ biểu tượng cảm xúc hay biểu tượng đồ họa trang trí nào.
2. [ ] **Khung bảng 12 dòng hoàn chỉnh:** Bảng đặc tả có đúng 12 dòng từ Dòng 0 đến Dòng 11, tuân thủ đúng tỷ lệ độ rộng 1.625" x 4 và viền 1.5pt/0.75pt.
3. [ ] **Khế ước Response Envelope đồng nhất:** 100% response thành công và thất bại tuân thủ đúng định dạng `statusCode`, `success`, `message`, `data`, `errors`.
4. [ ] **RESTful Routing & Integer Identity:** Route bắt đầu bằng `/api/v1/`, dùng danh từ số nhiều `kebab-case`, và sử dụng khóa chính dạng số nguyên `int`.
5. [ ] **Phân trang có siêu dữ liệu chuẩn:** API danh sách trả về đầy đủ `pageNumber`, `pageSize`, `totalCount`, `totalPages`, `hasPreviousPage`, `hasNextPage`.
6. [ ] **Quy trình 6 bước xử lý logic minh bạch:** Logic mô tả tuần tự qua Controller ➔ Service ➔ Repository (Validation ➔ Auth ➔ Existence ➔ Core/AI ➔ DB ➔ Response).
7. [ ] **Ma trận lỗi đầy đủ:** Khai báo rõ ràng các mã lỗi HTTP (400, 401, 403, 404, 422, 429, 500) kèm mã định danh nội bộ `ERR_XXX`.
8. [ ] **Đồng bộ hóa OpenAPI & Database Schema:** Mọi thuộc tính DTO khớp 100% với tệp `openapi.yaml` và các bảng CSDL liên quan.
