---
name: conceptual-ERD
description: Thiết kế sơ đồ ERD Mức Quan Niệm (Conceptual Entity-Relationship Diagram) theo chuẩn ký hiệu Chân Chim (Pure Crow's Foot Notation), loại bỏ hoàn toàn các khối hình thoi trung gian (Chen notation) để đường nối trực giao đi thẳng từ Thực thể sang Thực thể, đồng thời tự động xuất ra tệp Draw.io XML (.drawio) và ảnh vector SVG chuẩn đồ họa tối giản đen trắng.
---

# Skill: Conceptual ERD Designer (Pure Crow's Foot Notation)

## 1. Mục Tiêu & Phạm Vi (Objective & Scope)
Skill này cung cấp toàn bộ quy chuẩn, phương pháp luận và công cụ tự động hóa để xây dựng **Sơ đồ Thực thể - Mối quan hệ Mức Quan niệm (Conceptual ERD)** theo chuẩn ký hiệu **Đường chân chim thuần túy (Pure Crow's Foot Notation / Information Engineering)**.

### Mục tiêu cốt lõi:
1. **Loại bỏ hoàn toàn hình thoi (Chen Notation Removal):** Xóa bỏ các khối hình thoi thể hiện hành động (`Has`, `Contains`, `Places`, `Paid by`, `Belongs`, `Create`, `Check`, v.v.) và các nhãn text số lượng (`1`, `N`) lơ lửng, chuyển toàn bộ sang các đường nối cắm trực tiếp từ Thực thể sang Thực thể.
2. **Chuẩn hóa Bản số (Cardinality & Multiplicity):** Tích hợp lý thuyết Multiplicity từ giáo trình *O'Reilly Learning UML 2.0* và chuẩn mô hình hóa dữ liệu *BABOK v3*, thể hiện chính xác giới hạn Min - Max ở cả hai đầu nối.
3. **Mỹ thuật Tối Giản Đen Trắng Trực Giao (Minimalist B&W Orthogonal):** Đường nối chỉ bẻ góc vuông 90°, không cắt xuyên qua tâm các ô chữ thực thể, xuất đồng thời tệp **Draw.io XML (`.drawio`)** và ảnh vector **SVG**.

---

## 2. Quy Chuẩn Ký Hiệu Chân Chim (Crow's Foot Notation Standards)

### 2.1. Ba Ký Hiệu Căn Bản
Mỗi đầu nối của mối quan hệ thể hiện **số lượng tối thiểu (Min)** và **số lượng tối đa (Max)** của các thể hiện (instances) từ thực thể đối ứng:

| Ký hiệu | Tên gọi | Ý nghĩa Bản số |
| :---: | :---: | :--- |
| **`○`** | **Circle (Vòng tròn)** | **Zero (0)** — Tùy chọn (Optional / Không bắt buộc). |
| **`│`** | **Line (Vạch thẳng đứng)** | **One (1)** — Đúng một (Mandatory / Bắt buộc có một). |
| **`⋔`** | **Crow's Foot (Chân chim)** | **Many / Infinite (Nhiều)** — Không giới hạn số lượng. |

---

### 2.2. Bảng Phối Hợp Đầu Nối Min - Max Chuẩn Draw.io
Ký hiệu bên trong biểu thị **Cực tiểu (Min)**, ký hiệu sát mép hộp Thực thể biểu thị **Cực đại (Max)**:

| Biểu Tượng | Mã Identifier trong Draw.io Style | Tên Bản Số | Min..Max | Ý Nghĩa Nghiệp Vụ Cụ Thể |
| :---: | :---: | :---: | :---: | :--- |
| **`││`** | `ERmandOne` | **Mandatory One** | `1..1` | Bắt buộc đúng 1. Không được thiếu, không được vượt quá 1. |
| **`○│`** | `ERzeroToOne` | **Optional One** | `0..1` | Tùy chọn 0 hoặc 1 (có thể chưa có, hoặc có tối đa 1). |
| **`○⋔`** | `ERzeroToMany` | **Optional Many** | `0..*` | Tùy chọn 0 đến nhiều (phổ biến nhất cho quan hệ 1-N phía Child). |
| **`│⋔`** | `ERoneToMany` | **Mandatory Many** | `1..*` | Bắt buộc có ít nhất 1 đến nhiều (ví dụ: Đơn hàng phải có ít nhất 1 chi tiết). |

---

### 2.3. Bảng Ánh Xạ Từ Chen Notation Sang Pure Crow's Foot

| Mối quan hệ dạng Chen cũ (1, N) | Đầu Nối Phía Nguồn (Source) | Đầu Nối Phía Đích (Target) | Quy Cách Vẽ Trực Tiếp |
| :--- | :---: | :---: | :--- |
| **1 — 1 (Bắt buộc hai chiều)** | `ERmandOne` (`││`) | `ERmandOne` (`││`) | `EntityA` [││───────││] `EntityB` |
| **1 — 1 (Tùy chọn một chiều)** | `ERmandOne` (`││`) | `ERzeroToOne` (`○│`) | `EntityA` [││───────○│] `EntityB` |
| **1 — N (Quan hệ Cha - Con)** | `ERmandOne` (`││`) | `ERzeroToMany` (`○⋔`) hoặc `ERoneToMany` (`│⋔`) | `ParentEntity` [││───────○⋔] `ChildEntity` |
| **N — N (Nhiều - Nhiều)** | `ERzeroToMany` (`○⋔`) | `ERzeroToMany` (`○⋔`) | `EntityA` [○⋔───────○⋔] `EntityB` |

> [!IMPORTANT]
> **Quy tắc vàng Mức Conceptual:** Ở mức Conceptual ERD, các quan hệ Nhiều - Nhiều ($M:N$) **TUYỆT ĐỐI KHÔNG ĐƯỢC TÁCH** thành các bảng trung gian (Junction Tables). Bảng trung gian chỉ được phép tạo khi chuyển sang mức Logical Data Model. Tại mức Conceptual, nối trực tiếp 2 thực thể bằng đầu nối Chân chim nhiều-nhiều kèm động từ tiếng Anh.

---

## 3. Quy Cách Định Dạng & Bố Cục Hình Học (Layout & Geometry Rules)

### 3.1. Phong Cách Đồ Họa Tối Giản (Minimalist Black & White)
* **Background:** Nền trắng `#ffffff`, không dùng lưới hạt màu, không dùng đổ bóng (shadow).
* **Entity Box:** Khối chữ nhật vuông góc:
  * `rounded=0;whiteSpace=wrap;html=1;fontSize=12;fontStyle=1;fontFamily=Helvetica;strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;`
  * Kích thước chuẩn: Chiều rộng $W = 80 \sim 110\text{px}$, chiều cao $H = 38 \sim 40\text{px}$. Tên thực thể viết theo chuẩn PascalCase hoặc UPPERCASE tùy quy ước dự án.
* **Connector Edge:** Đường gấp khúc trực giao 90°:
  * `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;strokeWidth=1.3;fontFamily=Helvetica;`
  * Cấm tuyệt đối: Mũi tên cong, mũi tên chéo cắt ngang qua mặt chữ của các thực thể khác.

### 3.2. Sơ Đồ Ma Trận Tọa Độ Mẫu (Grid Layout Strategy)
```
          Col 1 (50)     Col 2 (190)    Col 3 (380)    Col 4 (570)    Col 5 (780)    Col 6 (910)   Col 7 (1020)
       ┌──────────────┬──────────────┬──────────────┬──────────────┬──────────────┬─────────────┬──────────────┐
Row 0  │              │              │              │              │              │ [ Category] │              │
(Y=80) │              │              │              │              │              │             │              │
       ├──────────────┼──────────────┼──────────────┼──────────────┼──────────────┼─────────────┼──────────────┤
Row 1  │ [ Mesage ] ──┼─── [ Chat ] ─┼─ [Customer] ─┼─── [ Cart ] ─┼─── [ Book ] ─┼─────────────┼─── [ Shop ]  │
(Y=150)│              │      │       │      │       │              │      │       │             │      │       │
       ├──────────────┼──────┼───────┼──────┼───────┼──────────────┼──────┼───────┼─────────────┼──────┼───────┤
Row 2  │              │ [ Payment ] ─┼─── [ Order ] ┼──────────────┼─ [OrderDet.]─┼─ [Feedback] ┼─ [Response]  │
(Y=300)│              │              │      │       │              │              │             │              │
       ├──────────────┼──────────────┼──────┼───────┼──────────────┼──────────────┼─────────────┼──────────────┤
Row 3  │              │              │      │       │ [ReturnReq.] ┼──────────────┼─────────────┼──────────────┘
(Y=380)│              │              │      │       │      │       │              │             │
       ├──────────────┼──────────────┼──────┼───────┼──────┼───────┼──────────────┴─────────────┘
Row 4  │              │              │ [ Delivery ] │  [ Refund ]  │
(Y=490)│              │              │              │              │
       └──────────────┴──────────────┴──────────────┴──────────────┘
```

---

## 4. Phòng Tránh Các Bẫy Dữ Liệu (Chasm Trap & Fan Trap Prevention)

Theo giáo trình cơ sở dữ liệu và khuyến nghị chính thức từ Draw.io:
1. **Chasm Trap (Bẫy hố sâu):**
   * *Hiện tượng:* Một đường truy vấn bị đứt đoạn do đi qua một thực thể trung gian có bản số tùy chọn (`0..1` hoặc `0..N`), dẫn đến việc thất thoát dữ liệu khi truy vấn bảng con.
   * *Cách khắc phục:* Bổ sung đường nối trực tiếp giữa hai thực thể gốc và đích, hoặc đảm bảo bản số trung gian là bắt buộc (`1..1`).
2. **Fan Trap (Bẫy rẽ nhánh / nan quạt):**
   * *Hiện tượng:* Hai thực thể `1-N` cùng trỏ ra từ một thực thể gốc nhưng giữa hai thực thể nhánh lại có quan hệ phụ thuộc, gây ra kết quả số liệu sai lệch khi truy vấn chéo.
   * *Cách khắc phục:* Đổi cấu trúc phụ thuộc thành chuỗi tuần tự `A -> B -> C` thay vì hình quạt `B <- A -> C`.

---

## 5. Quy Trình 4 Bước Thiết Kế / Chuyển Đổi Conceptual ERD

```
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 1: Trích Xuất      │ ──► │ Bước 2: Bóc Tách        │
│ Danh Sách Thực Thể      │     │ Ma Trận Bản Số Min..Max │
└─────────────────────────┘     └─────────────────────────┘
                                             │
                                             ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 4: Kiểm Thử &      │ ◄── │ Bước 3: Lập Tọa Độ &    │
│ Lưu File (.drawio, SVG) │     │ Kết Xuất Script Python  │
└─────────────────────────┘     └─────────────────────────┘
```

1. **Bước 1 - Trích xuất Thực thể:**
   * Liệt kê các đối tượng nghiệp vụ cốt lõi (Noun/Entities).
   * Chuẩn hóa tên thực thể theo số ít (Singular PascalCase: `Customer`, `Order`, `Book`).
2. **Bước 2 - Bóc tách Bản số:**
   * Xác định mối quan hệ trực tiếp giữa từng cặp thực thể.
   * Xác định Min..Max ở cả hai đầu theo quy tắc nghiệp vụ.
   * Loại bỏ hoàn toàn các động từ/hình thoi trung gian.
3. **Bước 3 - Lập tọa độ & Chạy Script:**
   * Sử dụng thư viện `scripts/erd_generator.py`.
   * Căn chỉnh tọa độ dạng lưới (Grid-based rows and columns) để các đường nối thẳng hàng tối đa.
4. **Bước 4 - Kiểm thử & Xuất file:**
   * Kiểm tra cú pháp XML bằng `xml.etree.ElementTree`.
   * Xuất đồng thời tệp `.drawio` vào thư mục đích (ví dụ `plan/` hoặc `docs/`) và tệp vector `.svg` để xem trước trực tiếp trên Markdown / GitHub.

---

## 6. Sử Dụng Bộ Script Python Tái Sử Dụng (Reusable Python Utility)

Skill cung cấp sẵn bộ sinh đồ thị tại `.agent/skills/conceptual-ERD/scripts/erd_generator.py`:

```python
import os
import sys

# Import module sinh ERD
sys.path.append(".agent/skills/conceptual-ERD/scripts")
from erd_generator import ErdDiagram

# 1. Khởi tạo đồ thị
erd = ErdDiagram(name="ECommerce_Conceptual_ERD", width=1200, height=600)

# 2. Thêm các thực thể (Tên, X, Y, Width, Height)
e_cust = erd.add_entity("Customer", 200, 150, 90, 38)
e_order = erd.add_entity("Order", 200, 300, 90, 38)
e_detail = erd.add_entity("OrderDetails", 450, 300, 100, 38)
e_book = erd.add_entity("Book", 450, 150, 80, 38)

# 3. Kết nối quan hệ Chân Chim trực tiếp (Pure Crow's Foot)
# Customer (1) - Order (0..N)
erd.add_relationship(e_cust, e_order, start_arrow="ERmandOne", end_arrow="ERzeroToMany", exit_pos="bottom", entry_pos="top")

# Order (1) - OrderDetails (1..N)
erd.add_relationship(e_order, e_detail, start_arrow="ERmandOne", end_arrow="ERoneToMany", exit_pos="right", entry_pos="left")

# Book (1) - OrderDetails (0..N)
erd.add_relationship(e_book, e_detail, start_arrow="ERmandOne", end_arrow="ERzeroToMany", exit_pos="bottom", entry_pos="top")

# 4. Xuất file .drawio và .svg tự động
drawio_path, svg_path = erd.save(out_dir="plan", file_prefix="Sample_ERD")
print(f"Lưu thành công:\n- {drawio_path}\n- {svg_path}")
```

---

## 7. Tiêu Chí Nghiệm Thu Chất Lượng Biểu Đồ (Quality Gates Checklist)

Mọi sơ đồ Conceptual ERD hoàn thành bắt buộc phải thỏa mãn 4 tiêu chí sau:

1. **Cú pháp XML Hợp lệ (Syntax Validation):**
   * Lệnh kiểm tra: `python3 -c "import xml.etree.ElementTree as ET; ET.parse('path/to/diagram.drawio')"` không ném ngoại lệ.
2. **Loại Bỏ 100% Hình Thoi & Text Rác (Pure Crow's Foot Cleanliness):**
   * Không còn bất kỳ hình thoi (rhombus) nào trên canvas.
   * Không còn bất kỳ text `1`, `N`, `M` nào viết tay lơ lửng trên dây nối.
3. **Độ Sạch Trực Giao (Orthogonal Cleanliness):**
   * Mọi đường nối đều bẻ góc vuông 90°, cắm vào 4 mép chuẩn (`top`, `bottom`, `left`, `right`).
   * Không có dây nối cắt xuyên qua tâm của các hộp chữ nhật thực thể khác.
4. **Bộ Đôi Sản Phẩm Đồng Bộ (Deliverables Pair):**
   * Tệp `.drawio` độc lập để mở chỉnh sửa trên Draw.io / VS Code.
   * Tệp vector `.svg` kèm theo để nhúng hiển thị ngay lập tức trong tài liệu đặc tả SRS / README.
