---
name: fomatdocument
description: >-
  Hệ thống chuẩn hóa quy trình phân tích và định dạng tài liệu kỹ thuật phần mềm (Word .docx và Markdown) theo chuẩn học thuật nghiêm ngặt của Karl Wiegers (Process Impact), IEEE 830, ISO/IEC/IEEE 29148:2018 và RESTful API Specification. Bao gồm: bộ quy tắc bài trừ văn phong AI (anti-AI slop, cấm emoji, cấm màu mè), cấu trúc 15 trường Use Case Specification, đặc tả kỹ thuật chi tiết hàm Backend (Input DTO, Processing Logic, Output 200/201, Error Matrix 4xx/5xx, Database Interactions), và mã Python tự động tạo file Word với đầy đủ căn lề, viền bảng và typography chuẩn mực. Kích hoạt khi người dùng muốn viết, định dạng, chuẩn hóa tài liệu SRS, Use Case, API Contract, hoặc tài liệu kỹ thuật đồ án/doanh nghiệp.
---

# FomatDocument: Academic Software Engineering Document & API Specification Standard

Kỹ năng này cung cấp phương pháp luận và bộ công cụ chuẩn mực để soạn thảo, cấu trúc và định dạng các tài liệu kỹ thuật phần mềm (Software Requirements Specification - SRS, Use Case Specification, Detailed Backend Function Specification / API Contracts) theo chuẩn học thuật của **Karl Wiegers (Process Impact)**, **IEEE 830**, **ISO/IEC/IEEE 29148:2018** và **OpenAPI Specification**.

---

## 1. Bộ Quy Tắc Bài Trừ "Văn Phong AI" (Anti-AI Slop & Academic Constraints)

Khi soạn thảo tài liệu kỹ thuật hoặc báo cáo đồ án phần mềm (như SWP391, Capstone Project, đồ án đại học hoặc tài liệu bàn giao doanh nghiệp), TUYỆT ĐỐI tuân thủ các nguyên tắc sau:

1. **Tuyệt đối cấm sử dụng Emoji:**
   - Không dùng bất kỳ emoji nào (như 📌, ⚠️, ❌, ✅, 🟢, 🟡, 🔴, 💡, 🚀) trong tiêu đề, nội dung văn bản hay bảng biểu.
   - Thay thế bằng số thứ tự (1, 2, 3), ký hiệu la mã (I, II, III), dấu gạch đầu dòng chuẩn (•) hoặc mã định danh kỹ thuật (`[PASS]`, `[FAIL]`, `[PRE-1]`, `[ERR_01]`).

2. **Bài trừ Callout Card lòe loẹt:**
   - Không tạo các khung viền màu mè (viền đỏ, viền xanh dương) kiểu giao diện web/marketing.
   - Trình bày thông tin quan trọng bằng đoạn văn bản in nghiêng hoặc đưa vào bảng kẻ viền học thuật chuẩn.

3. **Quy chuẩn Typography chuẩn Karl Wiegers (Process Impact):**
   - **Phông chữ Tiêu đề (Titles & Headings):** `Arial`.
     - Document Title: 30pt - 32pt Bold.
     - Document Subtitle: 20pt - 24pt Italic.
     - Heading 1: 16pt - 18pt Bold (Space before: 16pt, space after: 6pt, keep_with_next: True).
     - Heading 2: 13pt - 14pt Bold (Space before: 12pt, space after: 4pt, keep_with_next: True).
     - Heading 3: 11pt - 12pt Bold (Space before: 8pt, space after: 2pt, keep_with_next: True).
   - **Phông chữ Nội dung (Body Text & Table Cells):** `Times New Roman`.
     - Đoạn văn thông thường: 11pt Regular, màu đen tự động (`#000000`), line spacing 1.15, space before 2pt, space after 3pt.
     - Nội dung trong ô bảng: 10pt - 10.5pt Regular, line spacing 1.12, space before 1.5pt, space after 1.5pt.
   - **Lề trang (Page Margins):** Chuẩn 1.0 inch (2.54 cm = 1440 dxa) trên cả 4 cạnh (Top, Bottom, Left, Right).

4. **Quy chuẩn Đường Viền Bảng (Table Borders):**
   - Viền bao ngoài (Outer Borders: top, bottom, left, right): Nét đơn đậm 1.5 pt (`sz="12"`, color="auto").
   - Viền ngăn cách trong (Inner Grid: insideH, insideV): Nét đơn mảnh 0.75 pt (`sz="6"`, color="auto").
   - Nhãn thuộc tính (cột 0, cột 2): Căn lề phải (Right-aligned).
   - Nội dung dữ liệu (cột 1, cột 3): Căn lề trái (Left-aligned).
   - Bắt buộc gắn thuộc tính `cantSplit` cho mọi dòng và `tblHeader` cho hàng tiêu đề khi xuất file Word.

---

## 2. Mô Hình Đặc Tả Hai Tầng (The Two-Tier Specification Model)

Tài liệu kỹ thuật phần mềm chuẩn trước khi code gồm 2 tầng liên kết mật thiết:

```
[ TẦNG 1: NGHIỆP VỤ & USE CASE ] (Góc nhìn Người dùng & Hệ thống)
  Karl Wiegers 15 Fields: ID, Actor, Trigger, Pre/Post-conditions, Normal Flow, Alt, Exceptions
                │
                ▼ (Chuyển hóa & Bóc tách kỹ thuật)
[ TẦNG 2: HÀM BACKEND & API CONTRACT ] (Góc nhìn Lập trình viên)
  7 Components: Endpoint, Auth, Request DTO (Input), Processing Logic, Response DTO (Output 200),
                Error Matrix (4xx/5xx), Database Interactions
```

---

## 3. Tầng 1: Khung Mẫu Đặc Tả Use Case Chuẩn 15 Trường (Karl Wiegers Standard)

Áp dụng bảng 4 cột với tỷ lệ độ rộng: `[1998, 2430, 1890, 3240]` dxa.

| Cột 0 (Nhãn, Căn phải) | Cột 1 (Nội dung) | Cột 2 (Nhãn, Căn phải) | Cột 3 (Nội dung) |
| :--- | :--- | :--- | :--- |
| **ID and Name:** | **[Mã UC & Tên ca sử dụng, ví dụ: UC-M-03 Scan Refrigerator Ingredients]** *(Gộp Cột 1-3)* | | |
| **Created By:** | [Họ tên tác giả] | **Date Created:** | [DD/MM/YYYY] |
| **Primary Actor:** | [Tác nhân khởi phát chính] | **Secondary Actors:** | [Hệ thống / Dịch vụ ngoài hỗ trợ] |
| **Description:** | [Mô tả tóm tắt mục tiêu nghiệp vụ trong 2-3 câu ngắn gọn] *(Gộp Cột 1-3)* | | |
| **Trigger:** | [Sự kiện cụ thể kích hoạt Use Case, ví dụ: Người dùng nhấn nút 'Quét Tủ Lạnh'] *(Gộp Cột 1-3)* | | |
| **Preconditions:** | `PRE-1.` [Điều kiện đăng nhập, trạng thái tài khoản]<br>`PRE-2.` [Quyền phần cứng camera, kết nối Internet] *(Gộp Cột 1-3)* | | |
| **Postconditions:** | `POST-1.` [Hậu điều kiện thành công: Dữ liệu được ghi nhận vào CSDL]<br>`POST-2.` [Hậu điều kiện tối thiểu: Dữ liệu tạm được dọn dẹp khi lỗi] *(Gộp Cột 1-3)* | | |
| **Normal Flow:** | `1.0 [Tên phân đoạn luồng chính]`<br>1. Tác nhân thực hiện thao tác khởi đầu. `(see 1.0.E1)`<br>2. Hệ thống phản hồi và hiển thị giao diện tiếp nhận.<br>3. Tác nhân cung cấp dữ liệu hoặc bấm xác nhận. `(see 1.1)`<br>4. Hệ thống xác thực tính hợp lệ và gọi dịch vụ xử lý.<br>5. Hệ thống hoàn tất giao dịch, cập nhật CSDL và hiển thị kết quả. *(Gộp Cột 1-3)* | | |
| **Alternative Flows:** | `1.1 [Tên nhánh phụ 1]`: Tác nhân chọn phương thức thay thế hợp lệ $\rightarrow$ `Return to step X of normal flow`.<br>`1.2 [Tên nhánh phụ 2]`: Tác nhân bổ sung thông tin tùy chọn $\rightarrow$ `Return to step Y of normal flow`. *(Gộp Cột 1-3)* | | |
| **Exceptions:** | `1.0.E1 [Tên tình huống lỗi 1]`: 1. Hệ thống hiển thị thông báo lỗi cụ thể `(ERR_XXX)`. 2a. Nếu tác nhân hủy bỏ $\rightarrow$ Hệ thống chấm dứt Use Case. 2b. Nếu tác nhân thử lại $\rightarrow$ Quay lại bước 1.<br>`1.0.E2 [Tên tình huống lỗi 2]`: Hệ thống kích hoạt cơ chế dự phòng (Fallback). *(Gộp Cột 1-3)* | | |
| **Priority:** | `High` / `Medium` / `Low` *(Gộp Cột 1-3)* | | |
| **Frequency of Use:** | [Tần suất sử dụng ước tính và khung giờ tải cao điểm] *(Gộp Cột 1-3)* | | |
| **Business Rules:** | [Danh sách các mã quy tắc nghiệp vụ liên quan: `BR-1, BR-2, BR-15`] *(Gộp Cột 1-3)* | | |
| **Other Information:** | [Mã màn hình UI Mockup `SCR-XXX`, Ràng buộc thời gian phản hồi API] *(Gộp Cột 1-3)* | | |
| **Assumptions:** | [Các giả định kỹ thuật hoặc nghiệp vụ làm nền tảng] *(Gộp Cột 1-3)* | | |

---

## 4. Tầng 2: Chuẩn Đặc Tả Chi Tiết Hàm Backend & API Contract (7 Thành Phần)

Đây là tài liệu mà Lập trình viên Backend và Frontend dùng trực tiếp để code controller, service, DTO và kiểm thử API.

### Cấu Trúc Bảng Đặc Tả Hàm Backend:
Áp dụng bảng 4 cột với tỷ lệ độ rộng: `[2100, 2400, 1800, 3258]` dxa.

```
+---------------------------------------------------------------------------------------+
| Function ID & Name: | FN-AUTH-01 User Login Authentication and Token Issuance        |
+---------------------+-------------------------------+---------------------+-----------+
| Created By:         | [Họ tên thành viên biên soạn] | Date Created:       | DD/MM/YYYY|
+---------------------+-------------------------------+---------------------+-----------+
| Reviewed By:        | [Họ tên Tech Lead / Reviewer] | Approval Status:    | Approved  |
+---------------------+-------------------------------+---------------------+-----------+
| HTTP Method & Route:| POST /api/v1/auth/login       | Module / Controller:| Auth      |
+---------------------+-------------------------------+---------------------+-----------+
| Authorization Role: | Public (No Auth Required)     | Related Use Case:   | UC-M-01   |
+---------------------+-------------------------------+---------------------+-----------+
| Function Description:                                                                 |
| Tiếp nhận thông tin định danh (Email, Password), xác thực với CSDL, cấp phát JWT.    |
+---------------------------------------------------------------------------------------+
| Preconditions:                                                                        |
| PRE-1. Kết nối CSDL SQL Server sẵn sàng; PRE-2. Khóa ký JWT HMAC-SHA256 hợp lệ.      |
+---------------------------------------------------------------------------------------+
| Input Parameters (Request Body / DTO):                                                |
| Bảng chi tiết các trường nhận vào: Tên trường, Kiểu dữ liệu, Bắt buộc, Ràng buộc...   |
| Kèm ví dụ Request JSON Payload mẫu.                                                   |
+---------------------------------------------------------------------------------------+
| Processing Logic (Internal Steps):                                                    |
| 1. Validation -> 2. Query DB -> 3. Check Status (BR) -> 4. Hash Match -> 5. Issue JWT|
+---------------------------------------------------------------------------------------+
| Success Response (HTTP 200/201 DTO):                                                  |
| Cấu trúc JSON Envelope chuẩn: statusCode, message, data. Kèm ví dụ JSON Response mẫu. |
+---------------------------------------------------------------------------------------+
| Error Responses Matrix:                                                               |
| 400 Bad Request, 401 Unauthorized, 403 Forbidden, 422 Unprocessable, 500 Error.       |
+---------------------------------------------------------------------------------------+
| Business Rules Applied: BR-AUTH-01, BR-AUTH-02, BR-SEC-01                             |
+---------------------------------------------------------------------------------------+
| Database Interaction:                                                                 |
| Users (SELECT, UPDATE), UserTokens (INSERT), AuditLogs (INSERT). Giao dịch: TxScope.  |
+---------------------------------------------------------------------------------------+
| Performance Constraint: Thời gian phản hồi API <= 350ms dưới tải 100 concurrent.      |
+---------------------------------------------------------------------------------------+
```

### Chi Tiết Từng Thành Phần Của Một Hàm Backend:

#### A. Cấu trúc Dữ liệu Đầu vào (Input / Request DTO):
Mỗi tham số bắt buộc phải làm rõ:
- **Tên tham số (Parameter Name):** Viết theo camelCase (ví dụ: `email`, `password`, `rememberMe`).
- **Vị trí nhận (Location):** `Body` (JSON), `Path` (REST URL `/users/{id}`), `Query` (`?page=1&limit=20`), hoặc `Header` (`Authorization: Bearer <token>`).
- **Kiểu dữ liệu (Data Type):** `string`, `int`, `boolean`, `decimal`, `array`, `binary/file`.
- **Bắt buộc (Required):** `Yes` hoặc `No (Nullable)`.
- **Ràng buộc kiểm tra (Validation Rules):** Độ dài tối thiểu/tối đa, biểu thức chính quy (Regex), khoảng giá trị (min/max), định dạng Enum.
- **Mô tả nghiệp vụ:** Giải thích ý nghĩa của trường.

#### B. Các Bước Xử Lý Logic Nội Bộ (Processing Logic):
Viết rõ thuật toán tuần tự bên trong Backend Service:
1. **Kiểm tra hợp lệ (DTO Validation):** Kiểm tra rỗng, kiểm tra định dạng regex. Nếu sai $\rightarrow$ ném `ValidationException` (HTTP 400).
2. **Truy vấn CSDL (DB Query):** Tìm kiếm bản ghi theo khóa chính hoặc chỉ mục duy nhất.
3. **Kiểm tra tồn tại & trạng thái:** Nếu không tìm thấy $\rightarrow$ trả về HTTP 401 hoặc 404. Kiểm tra các cờ trạng thái khóa/kích hoạt theo Business Rule (`BR-XXX`).
4. **Xử lý nghiệp vụ chính / Mã hóa / Gọi API ngoài:** So khớp mật khẩu băm (`BCrypt.Verify`), gọi dịch vụ AI ngoại vi (Gemini API, Open Food Facts), tính toán chỉ số.
5. **Cập nhật CSDL & Ghi log (Persistence & Audit):** Thực thi các câu lệnh `INSERT`, `UPDATE` trong giao dịch (Transaction Scope). Ghi nhật ký hành động vào bảng `AuditLogs`.
6. **Đóng gói dữ liệu đầu ra:** Gán các thuộc tính vào Response DTO và trả về.

#### C. Cấu trúc Dữ liệu Đầu ra (Output / Response Envelope Pattern):
Toàn bộ phản hồi API của hệ thống phải được bọc trong cấu trúc chuẩn:
```json
{
  "statusCode": 200,
  "message": "Thông điệp mô tả kết quả xử lý thân thiện",
  "data": {
    /* Đối tượng DTO trả về cho Client */
  }
}
```

#### D. Ma trận Ngoại lệ & Mã Lỗi (Exception Matrix):
Bảng đối chiếu rõ ràng:
- `400 Bad Request`: Sai tham số đầu vào (`ERR_VALIDATION_FAILED`).
- `401 Unauthorized`: Chưa đăng nhập hoặc sai thông tin xác thực (`ERR_INVALID_CREDENTIALS`).
- `403 Forbidden`: Tài khoản bị khóa hoặc không đủ quyền (`ERR_ACCESS_DENIED`, `ERR_ACCOUNT_BANNED`).
- `404 Not Found`: Không tìm thấy bản ghi dữ liệu (`ERR_RECORD_NOT_FOUND`).
- `422 Unprocessable Entity`: Dữ liệu đúng cú pháp nhưng vi phạm quy tắc nghiệp vụ (ví dụ: ảnh mờ không thấy rau củ, vi phạm Zero-Meat policy).
- `504 Gateway Timeout`: Dịch vụ ngoài (AI Gemini, SMS OTP) không phản hồi sau thời gian quy định.

---

## 5. Mẫu Code Python Tự Động Hóa Xuất File Word (`python-docx` Blueprint)

Khi cần sinh tệp Word `.docx` chuẩn học thuật, sử dụng khung mã nguồn Python sau:

```python
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls

def apply_academic_table_borders(table):
    """Viền ngoài 1.5pt, viền trong 0.75pt chuẩn Karl Wiegers."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_table_widths_and_behavior(table, widths_dxa):
    """Đặt độ rộng cột và chống cắt ngang trang."""
    tblGrid = OxmlElement('w:tblGrid')
    for w in widths_dxa:
        tblGrid.append(parse_xml(f'<w:gridCol {nsdecls("w")} w:w="{w}"/>'))
    table._tbl.insert(table._tbl.index(table._tbl.tblPr) + 1, tblGrid)
    
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for idx, w in enumerate(widths_dxa):
            if idx < len(row.cells):
                row.cells[idx].width = w

    if len(table.rows) > 0:
        table.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

def add_cell_text(cell, text, bold=False, italic=False, align=WD_PARAGRAPH_ALIGNMENT.LEFT):
    p = cell.paragraphs[0] if len(cell.paragraphs) == 1 and cell.paragraphs[0].text == "" else cell.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(1.5)
    pf.space_after = Pt(1.5)
    pf.line_spacing = 1.12
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    return p
```

---

## 6. Checklist Kiểm Định Chất Lượng Tài Liệu Trước Khi Bàn Giao (Definition of Ready)

Mọi bản đặc tả chức năng trước khi chuyển sang giai đoạn Coding phải đạt 100% các tiêu chí:
1. `[ ]` **Không chứa Emoji:** Đã rà soát và loại bỏ toàn bộ emoji cảm tính.
2. `[ ]` **Đủ 3 Cấp độ:** Xác định rõ Business Rule (`BR-XXX`), Use Case (`UC-XXX`) và Backend Function (`FN-XXX`).
3. `[ ]` **Rõ ràng Đầu vào:** Bảng Request DTO có đầy đủ kiểu dữ liệu, bắt buộc hay không, ràng buộc validation và ví dụ JSON.
4. `[ ]` **Rõ ràng Đầu ra:** Có cấu trúc Response Envelope thành công 200/201 kèm dữ liệu JSON mẫu.
5. `[ ]` **Đầy đủ Ngoại lệ:** Có ma trận lỗi 400, 401, 403, 404, 422, 500 kèm mã lỗi nghiệp vụ (`ERR_XXX`).
6. `[ ]` **Tác động CSDL:** Liệt kê các bảng đọc (SELECT) và bảng ghi (INSERT/UPDATE/DELETE).
7. `[ ]` **Đúng chuẩn Viền & Lề:** Lề trang 1.0 inch, viền ngoài 1.5pt, viền trong 0.75pt, nhãn căn phải, nội dung căn trái.
