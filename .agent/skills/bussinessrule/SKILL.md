---
name: bussinessrule
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, phân loại và định dạng tài liệu Quy tắc Nghiệp vụ (Business Rules) theo khuôn mẫu học thuật kinh điển của Karl Wiegers (Process Impact) từ "COS Business Rules.docx". Kỹ năng bao gồm: hệ thống phân loại 5 nhóm quy tắc (Fact, Constraint, Action Enabler, Inference, Computation), xác định tính biến động (Static vs. Dynamic), truy xuất nguồn gốc (Source/Authority), quy chuẩn bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.5pt, typography Arial/Times New Roman), và mã nguồn Python tự động xuất tài liệu Word (.docx) chuẩn xác 100% theo bản gốc. Kích hoạt khi người dùng cần trích xuất, xây dựng danh mục Business Rules, định dạng bảng quy tắc nghiệp vụ cho SRS, Use Case hoặc đồ án công nghệ phần mềm.
---

# Business Rules: Academic Engineering & Specification Standard (Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn bộ quy trình nhận diện, trích xuất, phân loại, biên soạn và xuất bản tài liệu **Quy tắc Nghiệp vụ (Business Rules Catalog / Matrix)** theo chuẩn mực học thuật của **Karl Wiegers (Process Impact - *Software Requirements, 3rd Edition*)**, lấy khuôn mẫu thực tế từ tài liệu gốc **`COS Business Rules.docx`** (Cafeteria Ordering System).

---

## 1. Bản Chất Của Business Rule & Phân Biệt Với Yêu Cầu Chức Năng (FR)

Theo Karl Wiegers và chuẩn kỹ nghệ yêu cầu phần mềm quốc tế (ISO/IEC/IEEE 29148:2018, IEEE 830):

1. **Định nghĩa Business Rule (Quy tắc Nghiệp vụ):**
   - Business Rule là một chính sách (policy), quy định pháp lý (regulation), tiêu chuẩn vận hành (operational standard) hoặc công thức tính toán (formula) **thuộc về môi trường nghiệp vụ của tổ chức/doanh nghiệp**.
   - **Tính độc lập:** Business Rule tồn tại ngay cả khi hệ thống phần mềm **chưa từng được viết ra** hoặc doanh nghiệp vẫn đang vận hành hoàn toàn bằng giấy tờ thủ công.
   
2. **Sự khác biệt sống còn giữa Business Rule và Functional Requirement:**
   - **Business Rule (BR):** Tuyên bố về *sự thật*, *giới hạn*, *điều kiện* hoặc *công thức* của nghiệp vụ (Ví dụ: *"Khung giờ giao đồ ăn trưa từ 10:00 sáng đến 2:00 chiều"*).
   - **Functional Requirement (FR):** Hành vi cụ thể mà *phần mềm phải thực thi* để thực thi hoặc tuân thủ quy tắc đó (Ví dụ: *"Hệ thống phải kiểm tra thời gian đặt hàng; nếu thời gian giao hàng nằm ngoài khoảng 10:00 - 14:00, hệ thống phải từ chối đơn hàng và thông báo lỗi"*).
   - **Mối quan hệ:** Một Business Rule có thể làm nảy sinh (give rise to) nhiều Use Cases, Functional Requirements, Quality Attributes hoặc Database Constraints.

---

## 2. Bộ Quy Tắc Bài Trừ "Văn Phong AI" & Chuẩn Trình Bày Học Thuật (Anti-AI Slop)

Kế thừa trực tiếp từ thiết kế gốc của **`COS Business Rules.docx`**, tài liệu Business Rules phải tuân thủ nghiêm ngặt phong cách khoa học, chuyên nghiệp, tối giản đen-trắng của tài liệu đặc tả công nghiệp:

### 2.1. Cấm Tuyệt Đối Emoji & Biểu Tượng Lòe Loẹt
- **Không dùng:** 📌, ⚠️, ❌, ✅, 🟢, 🟡, 🔴, 💡, 🚀, ⚡, 📋... trong toàn bộ tiêu đề, nhãn bảng hay nội dung.
- **Thay thế bằng:** Mã định danh chuẩn học thuật: `BR-1`, `BR-2`, `[Fact]`, `[Constraint]`, `[Static]`, `[Dynamic]`.

### 2.2. Không Dùng Callout Card Màu Mè
- Không sử dụng các khung viền bo tròn màu xanh, vàng, cam kiểu web marketing. Mọi quy tắc và dữ liệu phải được tổ chức trong **Bảng Ma Trận Quy Tắc Nghiệp Vụ (Business Rules Matrix Table)** theo chuẩn của Karl Wiegers.

### 2.3. Quy Chuẩn Typography & Bố Cục Trang
- **Lề trang (Margins):** Chuẩn 1.0 inch (72 pt = 1440 dxa) trên cả 4 cạnh (Top, Bottom, Left, Right). Khổ giấy Letter (612 x 792 pt) hoặc A4 (595.3 x 841.9 pt). Hướng đứng (Portrait).
- **Tiêu đề tài liệu (Document Heading):** 
  - Kiểu: `Heading 1`.
  - Phông chữ: `Arial`, Đậm (Bold), Cỡ chữ: `14pt` (28 dxa).
  - Giãn đoạn: Space before `12pt` (240 dxa), space after `12pt` (240 dxa).
  - Định dạng tên: `Business Rules for <Tên Hệ Thống / Dự Án>`.
- **Chân trang (Footer):**
  - Căn giữa (Center), phông `Times New Roman` hoặc `Arial`, cỡ `10pt`, In nghiêng (Italic).
  - Nội dung: Thông tin bản quyền, phiên bản hoặc mã môn học/dự án (Ví dụ: `Copyright © 2026 by VeggieLife Project Team - SWP391`).

### 2.4. Quy Chuẩn Đường Viền & Căn Lề Bảng (Table Specifications)
Dựa trên phân tích mã XML gốc của file template `COS Business Rules.docx`:
- **Đường viền bao ngoài (Outer Borders - top, bottom, left, right):** Nét đơn đậm `1.5 pt` (`w:val="single" w:sz="12" w:color="auto"`).
- **Đường viền phân cách trong (Inner Grid - insideH, insideV):** Nét đơn mảnh `0.5 pt` (`w:val="single" w:sz="4" w:color="auto"`).
- **Hàng tiêu đề bảng (Header Row):**
  - Kiểu đoạn văn: `TableHead` (dựa trên `Heading 3`).
  - Phông chữ: `Arial`, Đậm (Bold), In nghiêng (Italic), Căn giữa (`w:jc w:val="center"`).
  - Thuộc tính bắt buộc: `w:tblHeader` (lặp lại tiêu đề khi qua trang mới), `w:keepNext`, `w:keepLines`, `w:spacing w:before="60"`.
- **Các dòng nội dung (Data Rows):**
  - Kiểu đoạn văn: `TableText` (dựa trên `Normal`).
  - Phông chữ: `Times New Roman`, Cỡ chữ: `11pt` (`w:sz w:val="22"`), Regular.
  - Giãn dòng: Exact 12pt (`w:line="240" w:lineRule="exact"`), padding thụt lề nhẹ (`w:ind w:left="91" w:right="89"`).
  - Căn lề: Căn trái (`Left-aligned`) cho toàn bộ nội dung trong ô.
  - Thuộc tính bắt buộc: `w:cantSplit` cho mọi dòng để ngăn việc một quy tắc bị xé rách làm đôi khi qua trang.

---

## 3. Cấu Trúc Bảng Ma Trận Business Rules Chuẩn (5 Cột Chuẩn Karl Wiegers)

Bảng ma trận quy tắc nghiệp vụ trong `COS Business Rules.docx` bao gồm đúng 5 cột với tỷ lệ kích thước chính xác tuyệt đối:

| Cột 0: ID | Cột 1: Rule Definition | Cột 2: Type of Rule | Cột 3: Static or Dynamic | Cột 4: Source |
| :--- | :--- | :--- | :--- | :--- |
| **Độ rộng dxa:** `991` (~10.2%) | **Độ rộng dxa:** `4320` (~44.4%) | **Độ rộng dxa:** `1530` (~15.7%) | **Độ rộng dxa:** `1258` (~12.9%) | **Độ rộng dxa:** `1630` (~16.8%) |
| **Độ rộng pt:** ~`49.5 pt` | **Độ rộng pt:** ~`216.0 pt` | **Độ rộng pt:** ~`76.5 pt` | **Độ rộng pt:** ~`62.9 pt` | **Độ rộng pt:** ~`81.5 pt` |
| Mã định danh duy nhất của quy tắc. | Phát biểu đầy đủ, rõ ràng, không nhập nhằng của quy tắc. | Phân loại loại hình quy tắc (5 loại chuẩn Karl Wiegers). | Tính biến động: Cố định (Static) hay Cấu hình động (Dynamic). | Thẩm quyền, tài liệu chính sách hoặc bên liên quan ban hành. |

*Tổng bề rộng bảng (Total Table Width):* `9729 dxa` (~`6.75 inch`), ăn khớp hoàn hảo với lề trang 1 inch trên khổ Letter/A4 có độ thụt lề bảng `tblInd = -76 dxa`.

---

## 4. Hệ Thống Phân Loại 5 Nhóm Business Rules (Karl Wiegers Taxonomy)

Mỗi quy tắc trong cột `Type of Rule` bắt buộc phải thuộc về một trong 5 nhóm học thuật sau:

```
                          ┌──────────────────────────┐
                          │   BUSINESS RULES (BR)    │
                          └─────────────┬────────────┘
         ┌──────────────────┬───────────┴───────────┬──────────────────┐
         ▼                  ▼                       ▼                  ▼
   1. FACTS           2. CONSTRAINTS         3. COMPUTATIONS   4. ACTION ENABLERS / 5. INFERENCES
(Sự thật bất biến)   (Ràng buộc hạn chế)   (Công thức tính toán)    (Kích hoạt / Suy luận)
```

### 4.1. Fact (Sự Thật Nghiệp Vụ)
- **Định nghĩa:** Phát biểu chân lý bất biến về các thực thể nghiệp vụ và mối quan hệ giữa chúng trong thế giới thực của doanh nghiệp.
- **Đặc điểm:** Không ép buộc hành vi (không dùng từ "phải" - must/shall) mà chỉ nêu thực tế cấu trúc hoặc thời gian vận hành.
- **Ví dụ từ bản gốc COS:**
  - `BR-1`: *"Delivery time windows are 15 minutes, beginning on each quarter hour."* (Các khung thời gian giao hàng là 15 phút, bắt đầu vào mỗi mốc 15 phút của giờ).

### 4.2. Constraint (Ràng Buộc Nghiệp Vụ)
- **Định nghĩa:** Hạn chế đặt ra cho các hành động mà người dùng, hệ thống hoặc quy trình được phép thực hiện. Constraint giới hạn không gian lựa chọn và đặt ra các điều kiện tiên quyết.
- **Đặc điểm:** Thường chứa các trợ động từ điều kiện: "phải" (must), "chỉ được phép" (only... can), "không được" (must not), "yêu cầu" (require). Đây là nhóm quy tắc chiếm số lượng lớn nhất trong hầu hết hệ thống phần mềm.
- **Ví dụ từ bản gốc COS:**
  - `BR-2`: *"Deliveries must be completed between 10:00 A.M. and 2:00 P.M. local time, inclusive."*
  - `BR-3`: *"All meals in a single order must be delivered to the same location."*
  - `BR-4`: *"All meals in a single order must be paid for by using the same payment method."*
  - `BR-11`: *"If an order is to be delivered, the patron must pay by payroll deduction."*
  - `BR-24`: *"Only cafeteria employees who are designated as Menu Managers by the Cafeteria Manager can create, modify, or delete cafeteria menus."*
  - `BR-33`: *"Network transmissions that involve financial information or personally identifiable information require 256-bit encryption."*
  - `BR-86`: *"Only regular employees can register for payroll deduction for any company purchase."*
  - `BR-88`: *"An employee can register for payroll deduction payment of cafeteria meals if no more than 40 percent of his gross pay is currently being deducted for other reasons."*

### 4.3. Computation (Công Thức Tính Toán)
- **Định nghĩa:** Thuật toán, công thức toán học hoặc phương pháp định lượng dùng để tính toán các chỉ số nghiệp vụ (giá cả, thuế, giảm giá, phí vận chuyển, điểm thưởng, dinh dưỡng, v.v.).
- **Đặc điểm:** Định nghĩa rõ công thức đầu vào, phép tính và đầu ra số học.
- **Ví dụ từ bản gốc COS:**
  - `BR-12`: *"Order price is calculated as the sum of each food item price times the quantity of that food item ordered, plus applicable sales tax, plus a delivery charge if a meal is delivered outside the free delivery zone."*

### 4.4. Action Enabler (Quy Tắc Kích Hoạt Hành Động)
- **Định nghĩa:** Quy tắc kích hoạt một hành động cụ thể khi một tập hợp điều kiện được thỏa mãn (mô hình Sự kiện - Điều kiện - Hành động: Event-Condition-Action hoặc If-Then).
- **Đặc điểm:** Khi điều kiện đúng, một quy trình hoặc thông báo lập tức được khởi phát tự động.
- **Ví dụ:** *"If a delivery driver has not checked in at the delivery location within 10 minutes after the delivery window start time, send an SMS alert to the Cafeteria Supervisor."*

### 4.5. Inference (Suy Luận / Tri Thức Phái Sinh)
- **Định nghĩa:** Quy tắc logic dùng để kết luận một sự thật mới từ các sự thật hoặc điều kiện đã có sẵn (Derived Fact / Decision Logic).
- **Đặc điểm:** Không kích hoạt một hành động gửi đi hay quy trình bên ngoài, mà chỉ gắn một nhãn/phân loại/trạng thái mới cho đối tượng nghiệp vụ.
- **Ví dụ:** *"If a patron has placed at least 15 meal orders within the current calendar month, the patron is designated as a Frequent Diner."*

---

## 5. Xác Định Tính Biến Động (Static vs. Dynamic) & Ý Nghĩa Kiến Trúc Phần Mềm

Đây là cột mang giá trị kỹ thuật cực kỳ lớn cho đội ngũ Lập trình viên (Architect & Developers):

| Giá trị | Ý Nghĩa Nghiệp Vụ | Ý Nghĩa Đối Với Lập Trình Viên & Kiến Trúc |
| :--- | :--- | :--- |
| **`Static`** | Quy tắc bất biến, cố định theo thời gian dài, luật định quốc gia hoặc chính sách cốt lõi của công ty khó lòng thay đổi. | **Hardcode hoặc Enforce tại tầng cấu trúc:** Được hiện thực hóa trực tiếp qua schema CSDL (Primary Key, Foreign Key, Check Constraints), kiến trúc bảo mật (TLS/SSL, mã hóa 256-bit), hoặc logic enum/service cố định. |
| **`Dynamic`** | Quy tắc thường xuyên biến đổi theo mùa vụ, chiến dịch kinh doanh, chính sách điều hành của ban quản lý hoặc thị trường. | **Database-Driven / Configurable:** TUYỆT ĐỐI KHÔNG HARDCODE trong mã nguồn. Bắt buộc phải lưu trữ dưới dạng cấu hình (Config file, bảng CSDL `system_settings`, Admin Dashboard UI) để người quản lý nghiệp vụ có thể điều chỉnh mà **không cần compile hoặc deploy lại mã nguồn**. |

*Ví dụ minh họa tính Static vs Dynamic:*
- Khung giờ giao hàng 10:00 - 14:00 (`Dynamic`): Cafeteria Manager có thể mở rộng thành 09:30 - 14:30 trong mùa thi. $\rightarrow$ Cần bảng cấu hình `store_operating_hours`.
- Giao dịch tài chính bắt buộc mã hóa 256-bit (`Static`): Tiêu chuẩn bảo mật không thể thay đổi tùy tiện. $\rightarrow$ Cấu hình TLS/HTTPS cố định tại Gateway/Server.

---

## 6. Nguồn Gốc Quy Tắc (Source & Authority)

Cột `Source` định danh thẩm quyền ban hành hoặc tài liệu pháp lý làm căn cứ:
1. **Vai trò quản lý:** `Cafeteria Manager`, `Corporate Accounting Manager`, `Chief Medical Officer`, `Store Owner`.
2. **Chính sách nội bộ công ty:** `cafeteria policy`, `corporate security policy`, `employee handbook`.
3. **Quy định pháp lý của nhà nước:** `state tax code`, `Decree 13/2023/ND-CP on Personal Data Protection`, `Law on Food Safety`.
4. **Chuẩn kỹ thuật quốc tế:** `PCI-DSS v4.0`, `ISO/IEC 27001`.

*Tầm quan trọng:* Khi một quy tắc cần thay đổi, cột Source cho biết chính xác **phải hỏi ý kiến ai** hoặc **phải tuân theo văn bản pháp lý nào**.

---

## 7. Quy Tắc Biên Soạn Nội Dung Chuẩn (Rule Writing Guidelines)

Khi phân tích và soạn thảo văn bản quy tắc trong cột `Rule Definition`:

1. **Nguyên tắc Nguyên tử (Atomicity):** Mỗi mã `BR-x` chỉ chứa duy nhất một quy tắc. Không gộp 3-4 điều kiện rời rạc vào một dòng.
2. **Tính Kiểm Thử Được (Testability):** Phát biểu phải rõ ràng, định lượng được, không dùng các từ mơ hồ như "giao hàng nhanh chóng", "giá cả hợp lý", "hạn chế truy cập".
3. **Độc Lập Công Nghệ (Technology Neutrality):** Business Rule không đề cập đến giao diện đồ họa (không viết: *"Người dùng nhấn vào nút màu xanh"* hay *"Dropdown select hiển thị danh sách"*).
4. **Quy ước Định danh (ID Convention):**
   - Định dạng toàn cục: `BR-1`, `BR-2`, `BR-3`...
   - Hoặc định dạng theo phân hệ chuyên sâu: `BR-ORD-01` (Order), `BR-PAY-01` (Payment), `BR-AUTH-01` (Auth), `BR-DEL-01` (Delivery).

---

## 8. Bảng Đối Chiếu Ma Trận Mẫu (Trích Xuất 100% Từ File Gốc COS)

Dưới đây là nguyên mẫu 10 quy tắc nghiệp vụ trong tệp `COS Business Rules.docx`:

| ID | Rule Definition | Type of Rule | Static or Dynamic | Source |
| :--- | :--- | :--- | :--- | :--- |
| `BR-1` | Delivery time windows are 15 minutes, beginning on each quarter hour. | Fact | Dynamic | Cafeteria Manager |
| `BR-2` | Deliveries must be completed between 10:00 A.M. and 2:00 P.M. local time, inclusive. | Constraint | Dynamic | Cafeteria Manager |
| `BR-3` | All meals in a single order must be delivered to the same location. | Constraint | Static | Cafeteria Manager |
| `BR-4` | All meals in a single order must be paid for by using the same payment method. | Constraint | Static | Cafeteria Manager |
| `BR-11` | If an order is to be delivered, the patron must pay by payroll deduction. | Constraint | Dynamic | Cafeteria Manager |
| `BR-12` | Order price is calculated as the sum of each food item price times the quantity of that food item ordered, plus applicable sales tax, plus a delivery charge if a meal is delivered outside the free delivery zone. | Computation | Dynamic | cafeteria policy; state tax code |
| `BR-24` | Only cafeteria employees who are designated as Menu Managers by the Cafeteria Manager can create, modify, or delete cafeteria menus. | Constraint | Static | cafeteria policy |
| `BR-33` | Network transmissions that involve financial information or personally identifiable information require 256-bit encryption. | Constraint | Static | corporate security policy |
| `BR-86` | Only regular employees can register for payroll deduction for any company purchase. | Constraint | Static | Corporate Accounting Manager |
| `BR-88` | An employee can register for payroll deduction payment of cafeteria meals if no more than 40 percent of his gross pay is currently being deducted for other reasons. | Constraint | Dynamic | Corporate Accounting Manager |

---

## 9. Mã Nguồn Python Tự Động Hóa Xuất File Word (.docx) Chuẩn Xác 100%

Đoạn mã Python dưới đây sử dụng thư viện `python-docx` kết hợp thao tác trực tiếp trên OpenXML để tạo ra tệp Word có giao diện, kiểu chữ, căn lề và đường viền giống hệt tệp `COS Business Rules.docx`:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_business_rules_docx.py
Khởi tạo tài liệu Word (.docx) chuẩn học thuật kinh điển của Karl Wiegers (Process Impact):
Kế thừa cấu trúc, bảng ma trận 5 cột, typography và đường viền 1.5pt/0.5pt từ "COS Business Rules.docx".
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def apply_table_borders(table, outer_sz="12", inner_sz="4"):
    """
    Áp dụng đường viền bảng chuẩn Karl Wiegers từ COS Business Rules.docx:
    - Viền ngoài (Outer): Nét đơn 1.5 pt (sz="12")
    - Viền trong (Inner grid): Nét đơn 0.5 pt (sz="4")
    - Màu viền: auto (đen học thuật)
    """
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="{outer_sz}" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="single" w:sz="{outer_sz}" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="single" w:sz="{outer_sz}" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="single" w:sz="{outer_sz}" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="single" w:sz="{inner_sz}" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="single" w:sz="{inner_sz}" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_table_grid_and_cell_widths(table, widths_dxa):
    """
    Thiết lập tblGrid và gán độ rộng chính xác dxa cho từng cột theo template COS:
    Cột 0 (ID): 991 dxa
    Cột 1 (Rule Definition): 4320 dxa
    Cột 2 (Type of Rule): 1530 dxa
    Cột 3 (Static or Dynamic): 1258 dxa
    Cột 4 (Source): 1630 dxa
    Tổng bảng = 9729 dxa (~6.75 inches)
    """
    tblPr = table._tbl.tblPr
    # Thêm tblW
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="9729" w:type="dxa"/>')
    tblPr.append(tblW)
    
    # Thêm tblInd -76 dxa để cân đối lề
    tblInd = parse_xml(f'<w:tblInd {nsdecls("w")} w:w="-76" w:type="dxa"/>')
    tblPr.append(tblInd)
    
    # Thiết lập tblGrid
    tblGrid = OxmlElement('w:tblGrid')
    for w in widths_dxa:
        gridCol = parse_xml(f'<w:gridCol {nsdecls("w")} w:w="{w}"/>')
        tblGrid.append(gridCol)
    table._tbl.insert(table._tbl.index(tblPr) + 1, tblGrid)
    
    # Gán độ rộng cho từng cell
    for row in table.rows:
        for idx, w in enumerate(widths_dxa):
            if idx < len(row.cells):
                cell = row.cells[idx]
                tcPr = cell._tc.get_or_add_tcPr()
                tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="{w}" w:type="dxa"/>')
                tcPr.append(tcW)

def format_cell_paragraph(p, text, is_header=False):
    """Định dạng paragraph và text run trong ô bảng."""
    p.text = ""
    run = p.add_run(text)
    
    if is_header:
        # Chuẩn TableHead: Arial, Bold, Italic, Centered
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
        pPr.append(parse_xml(f'<w:keepLines {nsdecls("w")}/>'))
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="60"/>'))
        pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="91" w:right="89"/>'))
        run.font.name = 'Arial'
        run.font.size = Pt(11)
        run.bold = True
        run.italic = True
    else:
        # Chuẩn TableText: Times New Roman, 11pt, Regular, Left-aligned
        p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:line="240" w:lineRule="exact"/>'))
        pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="91" w:right="89"/>'))
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.bold = False
        run.italic = False

def create_business_rules_document(output_path, system_name, rules_data, footer_text=""):
    """Hàm tạo tài liệu Word Business Rules hoàn chỉnh."""
    doc = Document()
    
    # Cấu hình Section và Lề trang 1.0 inch
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    
    # Thiết lập Footer
    if footer_text:
        footer_p = section.footer.paragraphs[0]
        footer_p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        f_run = footer_p.add_run(footer_text)
        f_run.font.name = 'Times New Roman'
        f_run.font.size = Pt(10)
        f_run.italic = True
        
    # Heading 1: Business Rules for <System Name>
    title_p = doc.add_paragraph()
    title_p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
    title_p_format = title_p.paragraph_format
    title_p_format.space_before = Pt(12)
    title_p_format.space_after = Pt(12)
    t_run = title_p.add_run(f"Business Rules for {system_name}")
    t_run.font.name = 'Arial'
    t_run.font.size = Pt(14)
    t_run.bold = True
    
    # Khởi tạo bảng: 1 header row + N data rows, 5 cột
    widths_dxa = [991, 4320, 1530, 1258, 1630]
    headers = ["ID", "Rule Definition", "Type of Rule", "Static or Dynamic", "Source"]
    
    table = doc.add_table(rows=len(rules_data) + 1, cols=5)
    apply_table_borders(table, outer_sz="12", inner_sz="4")
    set_table_grid_and_cell_widths(table, widths_dxa)
    
    # Định dạng Header Row
    hdr_row = table.rows[0]
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    
    for idx, title in enumerate(headers):
        cell = hdr_row.cells[idx]
        format_cell_paragraph(cell.paragraphs[0], title, is_header=True)
        
    # Điền dữ liệu Data Rows
    for r_idx, rule in enumerate(rules_data):
        row = table.rows[r_idx + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        # rule = (ID, Definition, Type, Static/Dynamic, Source)
        for c_idx in range(5):
            cell = row.cells[c_idx]
            format_cell_paragraph(cell.paragraphs[0], str(rule[c_idx]), is_header=False)
            
    # Lưu file
    doc.save(output_path)
    print(f"[OK] Tài liệu Business Rules đã xuất thành công tại: {output_path}")

if __name__ == "__main__":
    # Mẫu dữ liệu thực tế kiểm thử
    sample_rules = [
        ("BR-1", "Delivery time windows are 15 minutes, beginning on each quarter hour.", "Fact", "Dynamic", "Cafeteria Manager"),
        ("BR-2", "Deliveries must be completed between 10:00 A.M. and 2:00 P.M. local time, inclusive.", "Constraint", "Dynamic", "Cafeteria Manager"),
        ("BR-3", "All meals in a single order must be delivered to the same location.", "Constraint", "Static", "Cafeteria Manager"),
        ("BR-4", "All meals in a single order must be paid for by using the same payment method.", "Constraint", "Static", "Cafeteria Manager"),
        ("BR-11", "If an order is to be delivered, the patron must pay by payroll deduction.", "Constraint", "Dynamic", "Cafeteria Manager"),
        ("BR-12", "Order price is calculated as the sum of each food item price times the quantity of that food item ordered, plus applicable sales tax, plus a delivery charge if a meal is delivered outside the free delivery zone.", "Computation", "Dynamic", "cafeteria policy; state tax code"),
        ("BR-24", "Only cafeteria employees who are designated as Menu Managers by the Cafeteria Manager can create, modify, or delete cafeteria menus.", "Constraint", "Static", "cafeteria policy"),
        ("BR-33", "Network transmissions that involve financial information or personally identifiable information require 256-bit encryption.", "Constraint", "Static", "corporate security policy"),
        ("BR-86", "Only regular employees can register for payroll deduction for any company purchase.", "Constraint", "Static", "Corporate Accounting Manager"),
        ("BR-88", "An employee can register for payroll deduction payment of cafeteria meals if no more than 40 percent of his gross pay is currently being deducted for other reasons.", "Constraint", "Dynamic", "Corporate Accounting Manager"),
    ]
    
    out_file = "Business_Rules_Catalog.docx"
    create_business_rules_document(
        output_path=out_file,
        system_name="Cafeteria Ordering System",
        rules_data=sample_rules,
        footer_text="Copyright © 2013 by Karl Wiegers and Seilevel"
    )
```

---

## 10. Mối Liên Kết Ma Trận Khép Kín (Traceability Matrix)

Khi đưa Business Rules vào tài liệu phân tích hệ thống (SRS, Use Case, API Contract):

```
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS RULES (BR)                      │
│ (BR-1: Khung giờ giao 15p, BR-12: Công thức tính tổng tiền) │
└──────────────┬───────────────────────────────┬──────────────┘
               │ Trực tiếp chi phối            │ Tham chiếu tại trường 'Business Rules'
               ▼                               ▼
┌───────────────────────────────┐   ┌───────────────────────────────┐
│ FUNCTIONAL REQUIREMENTS (FR)  │   │     USE CASE SPECIFICATION    │
│ FR-ORD-01: Tính tiền đơn hàng │   │ UC-ORD-02: Đặt món ăn online  │
│ Tuân thủ BR-12                │   │ Ràng buộc bởi: BR-1, BR-2...  │
└──────────────┬────────────────┘   └──────────────┬────────────────┘
               │                                   │
               ▼                                   ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND FUNCTION & DATABASE LAYER              │
│ - DTO Validation: Kiểm tra khung giờ giao hàng (BR-2)        │
│ - Service Layer: Hàm `calculateOrderTotal()` áp dụng BR-12  │
│ - Security: Mã hóa TLS AES-256 theo BR-33                   │
│ - Database Table: `system_settings` lưu giá trị Dynamic     │
└─────────────────────────────────────────────────────────────┘
```

Mỗi Use Case trong đặc tả chuẩn 15 trường (Karl Wiegers Standard) đều có một trường bắt buộc:
- **Business Rules:** Liệt kê các mã quy tắc liên quan (Ví dụ: `BR-1, BR-2, BR-11, BR-12`).
Lập trình viên khi triển khai Use Case đó bắt buộc phải tra cứu bảng Ma trận Business Rules để hiện thực hóa chính xác mọi ràng buộc và công thức tính toán.
