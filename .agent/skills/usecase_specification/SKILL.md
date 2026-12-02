---
name: usecase_specification
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, định dạng và xuất bản tài liệu Đặc tả Use Case (Use Case Specification) theo khuôn mẫu học thuật kinh điển của Karl Wiegers (Process Impact - Software Requirements, 3rd Edition) từ bản mẫu gốc "COS Use Cases.docx". Kỹ năng bao gồm: cấu trúc 15 trường Karl Wiegers tiêu chuẩn, kiến trúc bảng 4 cột với độ rộng và căn lề chính xác tuyệt đối (Col 0: 1998 dxa, Col 1: 2430 dxa, Col 2: 1890 dxa, Col 3: 3240 dxa), viền bảng 1.5pt/0.75pt, quy chuẩn typography (Arial cho Headings, Times New Roman cho nội dung và bảng), quy tắc bài trừ văn phong AI (Anti-AI slop, cấm 100% emoji, cấm chi tiết GUI/code trong Normal Flow), bảng ánh xạ Actor ↔ Use Cases, và mã Python tự động xuất tài liệu Word (.docx) chất lượng xuất bản. Kích hoạt khi cần viết, định dạng, bóc tách hoặc hợp nhất tài liệu Use Case Specification cho đồ án phần mềm (SWP391/Capstone) hoặc tài liệu phân tích nghiệp vụ chuyên nghiệp.
---

# Use Case Specification: Academic Engineering Standard (Karl Wiegers - Process Impact)

Kỹ năng này chuẩn hóa toàn diện phương pháp luận, cấu trúc dữ liệu, quy tắc biên soạn ngôn ngữ và quy chuẩn định dạng tài liệu **Đặc tả Use Case (Use Case Specification)** theo khuôn mẫu kinh điển của **Karl Wiegers (Process Impact - *Software Requirements, 3rd Edition*)**, trích xuất trực tiếp từ tài liệu mẫu gốc **`COS Use Cases.docx`** (Cafeteria Ordering System, Release 1.0).

---

## 1. Cấu Trúc Tổng Thể Của Tài Liệu Use Case Chuẩn (COS Architecture)

Một tài liệu Use Case hoàn chỉnh theo Karl Wiegers gồm 3 phần chính (3 Sections):

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ SECTION 1: TRANG TIÊU ĐỀ & LỊCH SỬ THAY ĐỔI (Title Page & Revision History) │
│ - Document Title: "Use Cases for <System Name>, Release X.X"                │
│ - ByLine: Version, Prepared by, Organization, Date                         │
│ - Revision History Table (Name, Date, Reason For Changes, Version)         │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
┌──────────────────────────────────────▼──────────────────────────────────────┐
│ SECTION 2: BẢNG ÁNH XẠ TÁC NHÂN ↔ USE CASES (Actor to Use Cases Catalog)   │
│ - Câu dẫn nhập phân lớp người dùng (User classes & primary actors)          │
│ - Bảng 2 cột: Primary Actor | Danh mục Use Cases tương ứng                  │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ (Page Break)
┌──────────────────────────────────────▼──────────────────────────────────────┐
│ SECTION 3: CHI TIẾT BẢNG ĐẶC TẢ USE CASE (Detailed Use Case Specifications) │
│ - Phân nhóm theo Tác nhân (Role) / Phân hệ chức năng / Thành viên phụ trách │
│ - Bảng đặc tả chuẩn Karl Wiegers (Lưới cố định 4 cột):                      │
│   + Mẫu 1 (Đầy đủ 15 trường - Full): Áp dụng cho Use Case cốt lõi (UC-1)   │
│   + Mẫu 2 (Tinh gọn 13 trường - Reduced): Cho nghiệp vụ tiêu chuẩn (UC-5)  │
│   + Mẫu 3 (Tóm lược 7 trường - Streamlined): Cho nghiệp vụ phụ trợ (UC-11)  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Quy Chuẩn Trình Bày, Typography & Kích Thước XML (COS Formatting Rules)

Dựa trên kết quả bóc tách mã nguồn XML từ file mẫu gốc `COS Use Cases.docx`, tài liệu phải tuân thủ nghiêm ngặt các tham số định dạng sau:

### 2.1. Cài Đặt Trang (Page Setup) & Lề Trang (Margins)
- **Khổ giấy:** Letter (`612 x 792 pt` = `8.5 x 11 inches`) hoặc A4 (`595.3 x 841.9 pt`), hướng giấy đứng (*Portrait*).
- **Lề trang:** Chuẩn xác **1.0 inch (72.0 pt = 1440 dxa)** trên cả 4 cạnh: *Top, Bottom, Left, Right*.
- **Khoảng cách Header / Footer:** `36.0 pt` (0.5 inch = `720 dxa`).
- **Header (Đầu trang):**
  - Section 1 (Front matter): Phông Arial hoặc Times New Roman 9pt - 10pt Regular/Italic, căn phải: `Use Cases for <Project>\t\tPage ii`.
  - Section 2 & 3 (Body): Căn phải: `Use Cases for <System Name>\t\tPage <page_number>`.
- **Footer (Chân trang):**
  - Căn giữa (Center): `Copyright © <Year> by <Authors / Organization>` (Phông Times New Roman 9.5pt, In nghiêng).

### 2.2. Quy Chuẩn Typography (Phông Chữ & Cỡ Chữ)
- **Thiết lập mặc định hệ thống (DocDefaults):**
  - `rFonts`: `ascii="Times New Roman"`, `hAnsi="Times New Roman"`, `cs="Times New Roman"`.
  - `sz`: `22` (11.0 pt), `line`: `240` (Single line), Màu chữ: `auto` (Đen chuẩn `#000000`).
- **Hệ thống Tiêu đề (Headings):** Sử dụng phông **`Arial`**, Đậm (**Bold**):
  - **Document Title:** Phông Arial hoặc Times New Roman 30pt - 32pt Bold (Space before: 40pt, space after: 2pt).
  - **Subtitle / ByLine:** Arial 13pt - 14pt Regular (Space before: 2pt, space after: 2pt).
  - **ChangeHistory Title / Section Title:** Phông Arial 18pt Bold (Space before: 36pt, space after: 6pt).
  - **Heading 1:** Phông Arial 16pt Bold (Space before: 16pt, space after: 6pt, `keep_with_next=True`).
  - **Heading 2:** Phông Arial 13pt Bold (Space before: 12pt, space after: 4pt, `keep_with_next=True`).
  - **Heading 3 (Tên Use Case trên mục lục):** Phông Arial 11pt Bold (Space before: 8pt, space after: 2pt, `keep_with_next=True`).
- **Nội dung văn bản (Body Paragraphs):**
  - Phông **`Times New Roman`**, Cỡ **11pt**, Màu đen tự động (`auto`). Giãn dòng 1.15 line, space before 2pt, space after 3pt.
- **Nội dung trong ô bảng biểu (Table Cells):**
  - Phông **`Times New Roman`**, Cỡ **10pt - 10.5pt** (`sz="20"` - `sz="21"`).
  - Đệm lề ô (Cell Margins): Top/Bottom: 80 dxa (~4pt), Left/Right: 120 dxa (~6pt).

### 2.3. Quy Chuẩn Màu Sắc (Color Palette)
- **Màu chữ:** Toàn bộ văn bản và dữ liệu bảng sử dụng màu đen tự động (`#000000` / `color="auto"`). Trường hợp đánh dấu trạng thái duyệt: dùng đỏ `#FF0000` cho phần mới/sửa hoặc gạch đỏ ngang cho Phase 2.
- **Màu nền ô bảng (Shading):**
  - Hàng tiêu đề bảng (Table Header): Màu xám phấn nhạt `#F1F5F9`.
  - Cột nhãn thuộc tính (Label cells - Col 0 & Col 2): Màu xám phấn tối giản `#F8FAFC`.
  - Ô nội dung dữ liệu: Màu nền trắng trong suốt (`clear`). Tuyệt đối KHÔNG dùng màu xanh, vàng, cam sặc sỡ.

---

## 3. Kiến Trúc Chi Tiết Các Bảng Trong Tài Liệu (Bóc Tách Từ File Gốc COS)

File gốc `COS Use Cases.docx` sử dụng 3 kiến trúc bảng kỹ thuật:

### 3.1. Bảng Lịch Sử Thay Đổi (Table 0: Revision History)
Lưới 4 cột cố định:
- Cột 0 (`Name`): `2160 dxa` (~1.50 in)
- Cột 1 (`Date`): `1170 dxa` (~0.81 in)
- Cột 2 (`Reason For Changes`): `4954 dxa` (~3.44 in)
- Cột 3 (`Version`): `1584 dxa` (~1.10 in)
- Tổng chiều rộng: `9868 dxa` (~6.85 in).
- Đường viền: Viền ngoài 1.5pt (`sz="12"`), viền trong 0.75pt (`sz="6"`).

### 3.2. Bảng Danh Mục Tác Nhân ↔ Use Cases (Table 1: Actor to Use Cases)
Lưới 2 cột cố định:
- Cột 0 (`Primary Actor`): `2448 dxa` (~1.70 in)
- Cột 1 (`Use Cases`): `7110 dxa` (~4.94 in)
- Tổng chiều rộng: `9558 dxa` (~6.64 in).
- Đường viền: Nét đơn mảnh đồng nhất 0.5pt (`w:val="single" w:sz="4"`).

### 3.3. Bảng Đặc Tả Chi Tiết Use Case (Table 2, 3, 4: Detailed Specifications)
Lưới 4 cột cố định tuyệt đối (**4-Column Fixed Grid**):

```
┌───────────────┬──────────────────────┬───────────────┬────────────────────────┐
│ Col 0 (1998)  │ Col 1 (2430)         │ Col 2 (1890)  │ Col 3 (3240)           │
├───────────────┴──────────────────────┴───────────────┴────────────────────────┤
│ Total Width: 9558 dxa (~6.64 inches, khớp hoàn hảo lề 1.0 inch trên Letter/A4)│
└───────────────────────────────────────────────────────────────────────────────┘
```

#### Quy cách đường viền (Table Borders)
- **Viền bao ngoài (top, bottom, left, right):** Nét đơn đậm **1.5 pt** (`w:val="single" w:sz="12" w:color="auto"`).
- **Viền phân cách trong (insideH, insideV):** Nét đơn mảnh **0.75 pt** (`w:val="single" w:sz="6" w:color="auto"`).
- **Bố cục bảng:** `w:tblLayout w:type="fixed"`.
- **Thuộc tính hàng:** Bắt buộc gắn `w:cantSplit` cho tất cả các dòng để ngăn gãy hàng khi chuyển trang.

#### Quy cách căn lề ô (Cell Alignment)
- **Cột nhãn thuộc tính (Col 0 và Col 2):**
  - **Bắt buộc căn lề phải (`w:jc w:val="right"`)**!
  - Luôn kết thúc bằng dấu hai chấm `:`.
  - Phông chữ: In đậm (**Bold**), Times New Roman 10pt.
- **Cột dữ liệu giá trị (Col 1, Col 3 hoặc Col 1-3 merged):**
  - **Căn lề trái (`Left-aligned`)**.
  - Các trường chiếm toàn bộ chiều ngang: Gộp cột 1, 2, 3 bằng thuộc tính `w:gridSpan w:val="3"` (chiều rộng 7560 dxa).

---

## 4. Ba Biến Thể Bảng Đặc Tả Use Case Trong Bản Mẫu Gốc COS

Tùy theo mức độ phức tạp và vai trò của Use Case trong hệ thống, Karl Wiegers áp dụng 3 biến thể cấu trúc:

### 4.1. Mẫu 1: Đầy Đủ 15 Trường (Full 15-Field Specification - Mẫu UC-1)
Áp dụng cho các Use Case nghiệp vụ cốt lõi (Core Business Transaction):

| Hàng | Cột 0 (Nhãn, 1998 dxa, Phải) | Cột 1 (Dữ liệu) | Cột 2 (Nhãn, 1890 dxa, Phải) | Cột 3 (Dữ liệu, 3240 dxa) | Quy Cách Cấu Trúc |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **0** | `ID and Name:` | `UC-<ID> <Tên Use Case>` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Chữ **In Đậm (Bold)** |
| **1** | `Created By:` | Tên tác giả | `Date Created:` | Ngày tạo (DD/MM/YYYY) | Tách 4 cột |
| **2** | `Primary Actor:` | Tác nhân chính | `Secondary Actors:` | Hệ thống phụ trợ / Tác nhân phụ | Tách 4 cột |
| **3** | `Description:` | Tóm tắt mục tiêu nghiệp vụ | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |
| **4** | `Trigger:` | Sự kiện kích hoạt Use Case bắt đầu | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |
| **5** | `Preconditions:` | Điều kiện tiên quyết: `PRE-1`, `PRE-2`... | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Đánh số `PRE-X.` |
| **6** | `Postconditions:` | Điều kiện hoàn thành: `POST-1`, `POST-2`...| *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Đánh số `POST-X.` |
| **7** | `Normal Flow:` | Luồng sự kiện chính (Happy Path) | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Tiêu đề `<UC>.0 <Tên>`, đánh số các bước, có `(see ...)` |
| **8** | `Alternative Flows:` | Các kịch bản rẽ nhánh thay thế | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Tiêu đề `<UC>.<Nhánh>`, nêu rõ điểm `Return to step X...` |
| **9** | `Exceptions:` | Các kịch bản xử lý ngoại lệ, sự cố lỗi | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Tiêu đề `<UC>.0.E<N>`, logic 2a/2b phân nhánh |
| **10**| `Priority:` | Mức độ ưu tiên: `High` / `Medium` / `Low` | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |
| **11**| `Frequency of Use:`| Tần suất sử dụng & Tải đỉnh (Peak usage) | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |
| **12**| `Business Rules:` | Mã quy tắc nghiệp vụ liên quan | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"`, Dẫn chiếu `BR-X` |
| **13**| `Other Information:`| Ghi chú bổ sung, quy định hủy bỏ, timeout| *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |
| **14**| `Assumptions:` | Giả định nghiệp vụ / Thống kê cơ sở | *(Đã gộp vào Cột 1)* | *(Đã gộp vào Cột 1)* | `gridSpan="3"` |

### 4.2. Mẫu 2: Tinh Gọn 13 Trường (Reduced Specification - Mẫu UC-5)
Áp dụng cho các Use Case nghiệp vụ tiêu chuẩn không có giả định đặc thù hoặc tần suất sử dụng không quá phức tạp:
- Giữ nguyên toàn bộ cấu trúc từ Hàng 0 đến Hàng 10, cùng Hàng Business Rules và Other Information.
- Lược bỏ trường `Frequency of Use` và `Assumptions` (giảm xuống còn 13 hàng).

### 4.3. Mẫu 3: Tóm Lược 7 Trường (Streamlined Specification - Mẫu UC-11)
Áp dụng cho các Use Case quản trị cấp cao, cấu hình đơn giản hoặc chức năng nội bộ:
- Row 0: `ID and Name:`
- Row 1: `Created By:` | `Date Created:`
- Row 2: `Description:`
- Row 3: `Exceptions:`
- Row 4: `Priority:`
- Row 5: `Business Rules:`
- Row 6: `Other Information:`

---

## 5. Phương Pháp Soạn Thảo Luồng Nghiệp Vụ Chuẩn Karl Wiegers

### 5.1. Góc Nhìn Đối Thoại Actor - System (Dialogue Flow)
Normal Flow phải được viết dưới dạng chuỗi tương tác đối thoại luân phiên giữa Tác nhân và Hệ thống:
- **Bước 1 (Actor):** Tác nhân thực hiện hành vi nghiệp vụ có chủ đích.
- **Bước 2 (System):** Hệ thống kiểm tra, xử lý và phản hồi dữ liệu.
- **Bước 3 (Actor):** Tác nhân đưa ra lựa chọn hoặc xác nhận.
- **Bước 4 (System):** Hệ thống ghi nhận trạng thái và hoàn tất giao dịch.

*Ví dụ chuẩn từ `COS Use Cases.docx` (UC-1):*
```
1.0 Order a Single Meal
1. Patron asks to view menu for a specific date. (see 1.0.E1, 1.0.E2)
2. COS displays menu of available food items and the daily special.
3. Patron selects one or more food items from menu. (see 1.1)
4. Patron indicates that meal order is complete. (see 1.2)
5. COS displays ordered menu items, individual prices, and total price, including taxes and delivery charge.
6. Patron either confirms meal order (continue normal flow) or requests to modify meal order (return to step 2).
7. COS displays available delivery times for the delivery date.
8. Patron selects a delivery time and specifies the delivery location.
9. Patron specifies payment method.
10. COS confirms acceptance of the order.
11. COS sends Patron an email message confirming order details, price, and delivery instructions.
12. COS stores order, sends food item information to Cafeteria Inventory System, and updates available delivery times.
```

### 5.2. Ký Pháp Đánh Số Luồng & Liên Kết Chéo (Cross-References)
1. **Mã Luồng Chính:** `<Số UC>.0 <Tên luồng chính>` (In đậm, không có số thứ tự phía trước).
2. **Các bước luồng chính:** Đánh số tự động `1.`, `2.`, `3.`...
3. **Dẫn chiếu lỗi / rẽ nhánh ngay tại bước phát sinh:**
   - Khi bước có khả năng sinh lỗi hoặc rẽ nhánh, phải ghi chú ngay trong ngoặc đơn: `(see 1.0.E1, 1.0.E2)` hoặc `(see 1.1)`.
4. **Mã Luồng Thay Thế (Alternative Flows):**
   - Đặt tên: `<Số UC>.<Thứ tự nhánh> <Tên nhánh>` (In đậm).
   - Cuối luồng thay thế bắt buộc phải chỉ rõ điểm quay lại hoặc điểm kết thúc:
     * `Return to step 4 of normal flow.` hoặc `Return to step 1 of normal flow.`
5. **Mã Luồng Ngoại Lệ (Exceptions) & Logic Phân Nhánh 2a/2b:**
   - Đặt tên: `<Số UC>.0.E<Thứ tự lỗi> <Mô tả điều kiện phát sinh>` (In đậm).
   - Logic xử lý gồm:
     * `1. Hệ thống thông báo lý do lỗi...`
     * `2a. If <Điều kiện người dùng hủy>, then <Hệ thống chấm dứt use case>.`
     * `2b. Else if <Điều kiện người dùng chọn lại>, then Return to step X of normal flow (hoặc restart use case).`

---

## 6. Bộ Quy Tắc: Những Gì Được Viết & Những Gì Cấm Viết (Anti-AI Slop)

### 6.1. Những Gì ĐƯỢC VIẾT (What MUST be written)
1. Sử dụng thuật ngữ nghiệp vụ nhất quán với tài liệu Phân tích miền (Domain Model) và Từ điển dữ liệu (Data Dictionary).
2. Tuyên bố rõ ràng Preconditions (điều kiện bắt buộc trước khi bắt đầu) và Postconditions (trạng thái hệ thống và dữ liệu được cam kết sau khi kết thúc thành công).
3. Truy vết 100% đến mã Business Rules (`BR-X`) và mã Hàm Backend tương ứng (`FN-X`).

### 6.2. Những Gì TUYỆT ĐỐI CẤM VIẾT (What MUST NOT be written)
1. **CẤM TUYỆT ĐỐI EMOJI:**
   - Cấm 100% biểu tượng cảm xúc (`🟢, 🟡, 🔴, 📌, ⚠️, ❌, ✅, 💡, 🚀...`) trong tiêu đề, nhãn ô hay bất kỳ vị trí nào trong tài liệu.
2. **CẤM ĐƯA CHI TIẾT GIAO DIỆN (No GUI Specifics):**
   - Không viết: *"Người dùng bấm nút Button màu xanh hình chữ nhật ở góc trên bên phải màn hình"*.
   - Viết chuẩn: *"Người dùng chọn chức năng Xác nhận đơn hàng"*.
   - Không viết: *"Hệ thống hiển thị Modal pop-up có icon tam giác vàng và nút Cancel màu xám"*.
   - Viết chuẩn: *"Hệ thống hiển thị cảnh báo dị ứng và yêu cầu xác nhận"*.
3. **CẤM ĐƯA CÔNG NGHỆ & MÃ CODE VÀO LUỒNG NGHIỆP VỤ (No Code in Normal Flow):**
   - Không viết: *"Hệ thống gọi API POST /api/v1/auth/login truyền JWT header..."* hoặc *"Hệ thống chạy câu lệnh SELECT * FROM Products WHERE id = ..."*.
   - Viết chuẩn: *"Người dùng cung cấp thông tin định danh. Hệ thống xác thực danh tính và khởi tạo phiên làm việc"*.
4. **CẤM BIẾN USE CASE THÀNH CRUD VỤN VẶT (No Micro-CRUD Fragmentation):**
   - Không chia vụn 1 nghiệp vụ thành 4 use case nhỏ: `Thêm công thức`, `Sửa công thức`, `Xóa công thức`, `Xem công thức`.
   - Quy chuẩn Karl Wiegers: Gom thành một Use Case có mục tiêu trọn vẹn: `Quản lý công thức món ăn` (trong đó luồng chính là tạo/sửa, luồng thay thế là xóa/lưu trữ).
5. **CẤM ĐỂ LUỒNG CHÍNH CHỨA QUÁ NHIỀU RẼ NHÁNH IF-ELSE:**
   - Normal Flow phải là con đường trơn tru nhất (Happy Path). Mọi trường hợp điều kiện phải được đẩy sang Alternative Flows hoặc Exceptions.

---

## 7. Bộ Script Tự Động Hóa Xuất Bản Word (.docx)

Skill đi kèm bộ công cụ Python tại thư mục `scripts/`:

1. **`scripts/generate_usecase_docx.py`**:
   - Tự động sinh file Word hoàn chỉnh từ cấu trúc dữ liệu JSON/Dictionary.
   - Thiết lập lề 1.0 inch, Header/Footer, docDefaults Times New Roman 11pt, Headings Arial Bold.
   - Tự động dựng 3 bảng chuẩn: Revision History, Actor-to-UC Catalog và Use Case Detail (hỗ trợ cả 3 mode `full`, `reduced`, `streamlined`).
   - Tự động áp dụng XML borders (`sz="12"` ngoài, `sz="6"` trong), `cantSplit`, cell padding và shading chuẩn Karl Wiegers.

2. **`scripts/inspect_cos_usecases.py`**:
   - Trích xuất và phân tích toàn diện bố cục XML từ file Word bất kỳ để đối chiếu với bản gốc `COS Use Cases.docx`.

### Hướng Dẫn Sử Dụng Script Trong Python

```python
from scripts.generate_usecase_docx import generate_usecase_specification_document

doc_metadata = {
    "system_name": "VeggieLife Platform",
    "release": "1.0",
    "version": "1.0",
    "prepared_by": "SWP391 Group 7 Development Team",
    "organization": "FPT University",
    "date": "October 6, 2026",
    "copyright": "Copyright © 2026 by VeggieLife Project Team - SWP391"
}

revision_history = [
    {"name": "Nguyễn Văn Minh Tâm", "date": "20/09/2026", "reason": "Tách 11 Use Case phân hệ Admin", "version": "1.0 draft 1"},
    {"name": "Group 7 Master", "date": "06/10/2026", "reason": "Hợp nhất 29 Use Cases toàn hệ thống chuẩn 15 trường", "version": "1.0 approved"}
]

actor_catalog = [
    {"actor": "Guest", "use_cases": ["UC-01 Đăng ký", "UC-02 Đăng nhập", "UC-04 Tìm kiếm món ăn"]},
    {"actor": "Member", "use_cases": ["Kế thừa toàn bộ Use Cases của Guest", "UC-05 Quản lý công thức món ăn", "UC-08 Thực đơn tuần"]}
]

use_cases = [
    {
        "id": "UC-01",
        "name": "Đăng ký tài khoản",
        "created_by": "Nguyễn Văn Minh Tâm",
        "date_created": "20/09/2026",
        "primary_actor": "Guest",
        "secondary_actors": "Hệ thống Email (SMTP)",
        "description": "Người dùng vãng lai tạo tài khoản thành viên mới trong nền tảng.",
        "trigger": "Người dùng nhấn nút Đăng ký từ màn hình trang chủ.",
        "preconditions": ["Người dùng chưa đăng nhập vào hệ thống."],
        "postconditions": ["Tài khoản mới được lưu ở trạng thái Chờ kích hoạt; email kích hoạt được gửi đi."],
        "normal_flow": [
            "1.0 Đăng ký bằng Email và Mật khẩu",
            "1. Người dùng yêu cầu tạo tài khoản mới.",
            "2. Hệ thống hiển thị biểu mẫu đăng ký.",
            "3. Người dùng nhập thông tin họ tên, email, mật khẩu.",
            "4. Hệ thống xác thực tính hợp lệ của dữ liệu đầu vào. (see 1.0.E1, 1.0.E2)",
            "5. Hệ thống khởi tạo tài khoản và gửi email xác thực.",
            "6. Hệ thống hiển thị thông báo hướng dẫn người dùng kiểm tra hòm thư."
        ],
        "alternative_flows": [
            "1.1 Đăng ký nhanh qua tài khoản Google",
            "1. Người dùng chọn phương thức đăng ký qua Google OAuth. (see 1.1.E1)",
            "2. Return to step 6 of normal flow."
        ],
        "exceptions": [
            "1.0.E1 Email đã tồn tại trong hệ thống",
            "1. Hệ thống hiển thị cảnh báo email đã được sử dụng.",
            "2a. If người dùng chọn đăng nhập, then chuyển sang UC-02 Đăng nhập.",
            "2b. Else người dùng nhập địa chỉ email khác, then Return to step 4 of normal flow."
        ],
        "priority": "High",
        "frequency_of_use": "Khoảng 50 lượt/ngày; cao điểm vào 11h - 13h và 18h - 20h.",
        "business_rules": ["BR-AUTH-01", "BR-AUTH-02"],
        "other_info": "Mã kích hoạt qua email có thời hạn hiệu lực trong 24 giờ.",
        "assumptions": "Dịch vụ gửi email hoạt động ổn định và sẵn sàng.",
        "mode": "full"
    }
]

output_docx_path = "Output_Usecase_Specification.docx"
generate_usecase_specification_document(output_docx_path, doc_metadata, revision_history, actor_catalog, use_cases)
print("Xuất bản tài liệu thành công:", output_docx_path)
```
