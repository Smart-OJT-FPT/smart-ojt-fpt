---
name: datamodel-document
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, cấu trúc và định dạng tài liệu Đặc tả Mô hình Dữ liệu Logic (Logical Data Model Specification / Data Dictionary) theo chuẩn học thuật IEEE 830, ISO/IEC/IEEE 29148:2018, Karl Wiegers (Process Impact) và khuôn mẫu kỹ thuật thực tế từ "1.Admin_ Logical Data Model Specification.docx" của Minh Tâm. Kỹ năng bao gồm: hệ thống cấu trúc tài liệu 5 phần chuẩn mực, bảng từ điển dữ liệu 6 cột chuẩn xác (Attribute Name, Data Type, Keys, Nullability, Default / Check, Business Description), ma trận toàn vẹn tham chiếu, bộ quy tắc bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.75pt, typography Arial/Times New Roman), và mã Python tự động xuất tài liệu Word (.docx) chuyên nghiệp 100% đồng bộ với bản vẽ kỹ thuật Draw.io.
---

# Data Model Document: Academic Logical Data Model Specification Standard (Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn bộ phương pháp luận, cấu trúc tài liệu và quy chuẩn định dạng cho **Tài liệu Đặc tả Mô hình Dữ liệu Logic (Logical Data Model Specification / Data Dictionary / Database Schema Specification)** theo các tiêu chuẩn kỹ thuật phần mềm quốc tế (**IEEE 830**, **ISO/IEC/IEEE 29148:2018**, **Karl Wiegers - *Software Requirements, 3rd Edition***), lấy khuôn mẫu kỹ thuật thực tế từ tài liệu gốc **`1.Admin_ Logical Data Model Specification.docx`** do sinh viên **Nguyễn Văn Minh Tâm** phụ trách.

---

## 1. Bản Chất Của Mô Hình Dữ Liệu Logic (Logical Data Model - 3NF)

Trong chu trình phát triển phần mềm chuẩn mực (Software Engineering Lifecycle):

1. **Vị trí của Logical Data Model:**
   - Nằm ở tầng trung gian chuyển hóa từ **Mô hình Dữ liệu Quan niệm (Conceptual ERD)** sang **Mô hình Dữ liệu Vật lý (Physical Database Schema)**.
   - **Đặc trưng:** Hoàn toàn độc lập với chi tiết phần cứng hoặc storage engine, nhưng đã xác định chính xác kiểu dữ liệu RDBMS (SQL Server / PostgreSQL / MySQL), chuẩn hóa dữ liệu đến **Chuẩn bậc ba (Third Normal Form - 3NF)**, phân rã 100% quan hệ Nhiều - Nhiều (M:N) thành các bảng trung gian (Junction Tables), xác định rõ ràng Khóa chính (Primary Key - PK), Khóa ngoại (Foreign Key - FK), tính rỗng (Nullability), và các ràng buộc toàn vẹn dữ liệu (Constraints).

2. **Vai trò của Tài liệu Đặc tả Dữ liệu Logic (Data Specification Document):**
   - Là chiếc cầu nối pháp lý kỹ thuật giữa Kỹ sư phân tích nghiệp vụ (BA / Data Architect) và Đội ngũ Kỹ sư Lập trình Backend (Backend Developers / Database Administrators - DBA).
   - Mọi thực thể trên bản vẽ kỹ thuật (`.drawio`, `.svg`) **bắt buộc phải có bảng đặc tả chi tiết tương ứng** trong tài liệu đặc tả, không để xảy ra bất kỳ sự sai lệch nào về tên trường, kiểu dữ liệu hay ngữ nghĩa nghiệp vụ.

---

## 2. Bộ Quy Tắc Bài Trừ "Văn Phong AI" & Chuẩn Trình Bày Học Thuật (Anti-AI Slop)

Kế thừa trực tiếp từ khuôn mẫu gốc của **`1.Admin_ Logical Data Model Specification.docx`**, tài liệu đặc tả phải tuân thủ nghiêm ngặt phong cách khoa học, chuyên nghiệp, tối giản đen-trắng của tài liệu đặc tả công nghiệp:

### 2.1. Cấm Tuyệt Đối Emoji & Biểu Tượng Lòe Loẹt
- **Không dùng:** Các icon cảm xúc, emoji màu mè trong toàn bộ tiêu đề, nhãn bảng, ô thuộc tính hay nội dung mô tả.
- **Thay thế bằng:** Thuật ngữ học thuật và mã định danh: `PK`, `FK`, `[NOT NULL]`, `[NULL]`, `IDENTITY(1,1)`, `CHECK (...)`, `DEFAULT ...`.

### 2.2. Không Dùng Callout Card Kiểu Web-Marketing
- Không sử dụng khung viền bo tròn màu mè (xanh dương, cam, vàng) của giao diện web. Mọi thông tin ghi chú được trình bày bằng đoạn văn bản in nghiêng chuẩn mực (`*Note:* ...`) hoặc tổ chức trực tiếp bên trong bảng biểu.

### 2.3. Quy Chuẩn Typography & Bố Cục Trang (Page & Font Standards)
- **Lề trang (Page Margins):** Chuẩn 1.0 inch (72 pt = 1440 dxa) trên cả 4 cạnh (Top, Bottom, Left, Right). Khổ giấy Portrait (A4: 595.3 x 841.9 pt hoặc Letter: 612 x 792 pt).
- **Hệ thống phông chữ (Dual-Font Typography):**
  - **Phông Tiêu đề (Document Title & Headings):** `Arial`.
    - Document Main Title: 18 - 20 pt, In hoa, Đậm (Bold), Căn giữa hoặc Căn trái.
    - Document Subtitle: 12 - 14 pt, In hoa, Đậm (Bold).
    - Heading 1: 13 - 14 pt, In hoa, Đậm (Bold), Space before 12 pt, Space after 6 pt, `keep_with_next = True`.
    - Heading 2 (Tên thực thể): 11.5 - 12 pt, Đậm (Bold), Space before 10 pt, Space after 4 pt, `keep_with_next = True`.
  - **Phông Nội dung & Bảng (Body Text & Table Cells):** `Times New Roman`.
    - Đoạn văn mô tả (Body Text): 11 pt Regular, màu đen (`#000000`), giãn dòng 1.15, Space after 4 pt.
    - Tiêu đề cột bảng (Table Header): 9.5 - 10 pt, Đậm (Bold), phông `Arial` hoặc `Times New Roman`.
    - Nội dung dòng bảng (Data Row): 9 - 9.5 pt, Regular, phông `Times New Roman`.

### 2.4. Quy Chuẩn Đường Viền & Màu Nền Bảng (Table Grid & Shading)
Phân tích từ mã XML gốc của tài liệu mẫu:
- **Đường viền bao ngoài (Outer Borders - top, bottom, left, right):** Nét đơn đậm 1.5 pt (`w:val="single" w:sz="12" w:color="000000"`).
- **Đường viền phân cách trong (Inner Grid - insideH, insideV):** Nét đơn mảnh 0.75 pt (`w:val="single" w:sz="6" w:color="000000"`).
- **Hàng tiêu đề bảng (Header Row):**
  - Màu nền ô: Xám nhạt thanh lịch `#F2F2F2` (`w:shd w:val="clear" w:color="auto" w:fill="f2f2f2"`).
  - Thuộc tính bắt buộc: `w:tblHeader` (lặp lại tiêu đề khi bảng phân trang), `w:cantSplit` (chống gãy dòng ngang trang).
- **Căn lề ô trong bảng (Alignment):**
  - Cột 0 (`Attribute Name`): Căn lề trái (Left-aligned). Khóa chính PK gạch chân và in đậm; Khóa ngoại FK in đậm.
  - Cột 1 (`Data Type`): Căn giữa (Center-aligned), viết in hoa kiểu SQL (`INT`, `BIGINT`, `VARCHAR(150)`, `DATETIME2(7)`, `DECIMAL(8,4)`).
  - Cột 2 (`Keys`): Căn giữa (Center-aligned), giá trị: `PK`, `FK`, `PK, FK`, hoặc `None`.
  - Cột 3 (`Nullability`): Căn giữa (Center-aligned), giá trị: `NOT NULL` hoặc `NULL`.
  - Cột 4 (`Default / Check`): Căn giữa hoặc Căn trái tùy độ dài, giá trị: `IDENTITY(1,1)`, `SYSDATETIME()`, `'PENDING'`, `DEFAULT 0`, `CHECK (...)`, `None`.
  - Cột 5 (`Business Description`): Căn lề đều hoặc căn trái, diễn giải chi tiết ý nghĩa nghiệp vụ, ràng buộc logic, danh sách enum cho phép và liên kết khóa ngoại `ParentTable(PK_Column)`.

---

## 3. Cấu Trúc Tài Liệu Đặc Tả 5 Phần Tiêu Chuẩn

Tài liệu Đặc tả Mô hình Dữ liệu Logic hoàn chỉnh phải bao gồm đúng 5 phần nội dung sau:

```
TÀI LIỆU ĐẶC TẢ MÔ HÌNH DỮ LIỆU LOGIC (LOGICAL DATA MODEL SPECIFICATION)
│
├── PHẦN 1: KHỐI THÔNG TIN ĐỊNH DANH & METADATA DỰ ÁN
│   ├── Tên hệ thống / Phân hệ
│   ├── Dự án, Môn học, Lớp, Nhóm, Sinh viên phụ trách
│   └── Hệ quản trị CSDL mục tiêu, Chuẩn đặc tả, Phiên bản, Ngày hoàn thành
│
├── PHẦN 2: TỔNG QUAN HỆ THỐNG VÀ PHẠM VI DỮ LIỆU LOGIC
│   ├── Cơ sở thiết kế: Chuẩn 3NF, ánh xạ từ Conceptual ERD
│   └── Phân bổ danh mục thực thể theo các Phân nhóm nghiệp vụ cốt lõi (Functional Domains)
│
├── PHẦN 3: ĐẶC TẢ CHI TIẾT TỪNG THỰC THỂ DỮ LIỆU (DATA DICTIONARY)
│   ├── 2.1. Thực thể <Entity 1>: Ý nghĩa nghiệp vụ + Bảng đặc tả 6 cột
│   ├── 2.2. Thực thể <Entity 2>: Ý nghĩa nghiệp vụ + Bảng đặc tả 6 cột
│   └── ... (Toàn bộ n thực thể trong sơ đồ Logical)
│
├── PHẦN 4: MA TRẬN QUAN HỆ VÀ TÍNH TOÀN VẸN THAM CHIẾU (REFERENTIAL INTEGRITY)
│   └── Bảng ma trận: Bảng cha (PK) ── Bảng con (FK) ── Tên quan hệ ── Cardinality ── ON DELETE/UPDATE
│
└── PHẦN 5: QUY TẮC NGHIỆP VỤ & RÀNG BUỘC TOÀN VẸN ĐẶC THÙ (BUSINESS INTEGRITY CONSTRAINTS)
    ├── Quy tắc phân rã quan hệ Nhiều - Nhiều (M:N Junction Tables)
    ├── Quy tắc xử lý dữ liệu AI (STT Video, Chatbot, AI Generated Recipes)
    └── Ràng buộc kiểm toán bất biến (Immutable Audit Logs) & Cơ chế Xóa mềm (Soft Delete)
```

---

## 4. Chi Tiết Kiến Trúc Bảng Đặc Tả 6 Cột (Standard 6-Column Data Dictionary)

Mỗi thực thể dữ liệu logic được đặc tả bằng một bảng gồm đúng 6 cột:

| Attribute Name | Data Type | Keys | Nullability | Default / Check | Business Description |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **<u>User_ID</u>** | INT | PK | NOT NULL | IDENTITY(1,1) | Mã định danh duy nhất của tài khoản người dùng trong toàn hệ thống (Khóa chính chuẩn hóa). |
| **Dietary_School_ID** | INT | FK | NOT NULL | None | Khóa ngoại tham chiếu đến `DietarySchools(School_ID)` xác định trường phái ăn chay người dùng theo đuổi. |
| Email | VARCHAR(150) | None | NOT NULL | None | Địa chỉ thư điện tử định danh đăng nhập (Ràng buộc duy nhất UNIQUE). |
| Password_Hash | NVARCHAR(MAX) | None | NOT NULL | None | Chuỗi băm mật khẩu bảo mật chuẩn BCrypt / Argon2. |
| Full_Name | NVARCHAR(100) | None | NOT NULL | None | Họ và tên hiển thị đầy đủ của thành viên. |
| Is_AI_Generated | BIT | None | NOT NULL | DEFAULT 0 | Đánh dấu bản ghi do mô hình AI tự động sinh (1 = True, 0 = False). |
| Created_At | DATETIME2(7) | None | NOT NULL | SYSDATETIME() | Thời điểm tạo lập bản ghi trong cơ sở dữ liệu. |

### Độ Rộng Cột Đề Xuất (Column Width Allocation)
Tổng độ rộng bảng trên trang chuẩn (10740 dxa ≈ 537 pt):
- **Cột 0 (Attribute Name):** 2640 dxa (132 pt) — Đảm bảo tên trường dài không bị ngắt dòng phản cảm.
- **Cột 1 (Data Type):** 1560 dxa (78 pt) — Đủ chỗ cho `DATETIME2(7)`, `DECIMAL(8,4)`.
- **Cột 2 (Keys):** 1140 dxa (57 pt) — Đủ chỗ cho `PK, FK`.
- **Cột 3 (Nullability):** 1770 dxa (88.5 pt) — `NOT NULL` / `NULL`.
- **Cột 4 (Default / Check):** 1770 dxa (88.5 pt) — Giá trị mặc định / Ràng buộc.
- **Cột 5 (Business Description):** 1860 dxa (93 pt) — Diễn giải nghiệp vụ chi tiết.

---

## 5. Hướng Dẫn Sử Dụng Kỹ Năng Trong Dự Án

Kích hoạt kỹ năng `datamodel-document` khi:
1. Cần trích xuất hoặc xây dựng tài liệu **Logical Data Model Specification** từ sơ đồ Draw.io XML (`.drawio`) hoặc file thiết kế ERD.
2. Cần đồng bộ hóa 100% tên bảng, thuộc tính, kiểu dữ liệu giữa bản vẽ kỹ thuật và văn bản báo cáo đồ án SWP391 / Capstone Project.
3. Cần xuất bản tài liệu Microsoft Word (`.docx`) chuẩn mực học thuật Karl Wiegers, loại bỏ hoàn toàn các lỗi định dạng, viền bảng không đồng nhất hoặc văn phong AI slop.
