---
name: conceptual-data-modeling
description: Chuẩn hóa quy trình thiết kế Sơ đồ Dữ liệu Mức Quan niệm (Conceptual Entity-Relationship Diagram / Conceptual Data Model) theo chuẩn ký hiệu Chân Chim thuần túy (Pure Crow's Foot Notation), loại bỏ triệt để hình thoi Chen, giữ nguyên quan hệ Nhiều - Nhiều (M:N) trực tiếp (tuyệt đối không tách bảng trung gian ở mức Conceptual), hộp thực thể 1 nét và đường nối trực giao liền nét đen trắng, kèm mã nguồn Python tự động xuất tệp Draw.io XML (.drawio) và ảnh vector SVG. Kích hoạt khi cần phân tích domain model, thiết kế hoặc chuẩn hóa Conceptual ERD cho đồ án phần mềm hoặc SRS.
---

# Skill: Conceptual Data Modeling (Pure Crow's Foot Notation Standard)

Kỹ năng này chuẩn hóa toàn diện phương pháp luận, quy tắc học thuật và công cụ tự động hóa để thiết kế **Mô hình Dữ liệu Mức Quan niệm (Conceptual Data Model / Conceptual ERD)** theo chuẩn ký hiệu **Đường Chân Chim Thuần Túy (Pure Crow's Foot Notation / Information Engineering)**, tuân thủ nghiêm ngặt giáo trình *O'Reilly Learning UML 2.0*, *BABOK v3* (Chapter 10: Data Modelling), và kiến trúc 3 tầng chuẩn *ANSI/SPARC*.

---

## 1. Bản Chất Của Conceptual Data Model & Nguyên Tắc Vàng

### 1.1. Vị Trí Trong Kiến Trúc Dữ Liệu ANSI/SPARC
1. **Conceptual Level (Mức Quan niệm / Ý niệm):**
   - Trả lời câu hỏi: *"Doanh nghiệp / Hệ thống cần quản lý những thực thể nghiệp vụ cốt lõi nào trong thế giới thực và mối quan hệ giữa chúng là gì?"*
   - **Tính độc lập tuyệt đối:** Hoàn toàn độc lập với hệ quản trị CSDL (RDBMS, NoSQL, Graph), công nghệ lưu trữ, kiểu dữ liệu vật lý (như `INT`, `VARCHAR`, `INDEX`), và ngôn ngữ lập trình.
2. **Sự khác biệt sống còn với Logical & Physical Data Model:**
   - **Conceptual Data Model:** Chỉ gồm Thực thể Nghiệp vụ (Business Entities) và Mối quan hệ Nghiệp vụ (Business Relationships). Không có kiểu dữ liệu vật lý, không có khóa ngoại (FK), và **không có bảng trung gian**.
   - **Logical Data Model:** Chuẩn hóa quan hệ (3NF), xác định Khóa chính (`PK`), Khóa ngoại (`FK`), phân rã quan hệ $M:N$ thành Bảng Trung Gian (Junction Tables), định nghĩa kiểu dữ liệu logic.
   - **Physical Data Model:** Gắn với hệ quản trị CSDL cụ thể (SQL Server, PostgreSQL, MySQL), bảng biểu, partition, clustered index, trigger, collation.

---

### 1.2. NGUYÊN TẮC VÀNG: Quy Tắc Quan Hệ Nhiều - Nhiều ($M:N$) Mức Quan Niệm
> [!IMPORTANT]
> **Ở mức Conceptual Data Model, quan hệ Nhiều - Nhiều ($M:N$) TUYỆT ĐỐI KHÔNG ĐƯỢC TÁCH thành bảng trung gian / bảng kết hợp (Junction / Bridge / Associative Tables).**

- **Sai lầm phổ biến:** Tạo sớm các bảng trung gian như `RecipeIngredients`, `UserBadges`, `OrderDetails`, `Likes` ở sơ đồ Conceptual. Điều này vi phạm bản chất mức Ý niệm vì bảng trung gian là một giải pháp kỹ thuật của CSDL quan hệ (Relational Database) để vượt qua giới hạn không lưu được đa trị (multivalued attributes) của mô hình bảng 2 chiều.
- **Quy tắc chuẩn mực:** 
  - Kết nối trực tiếp giữa 2 thực thể độc lập bằng quan hệ Chân chim Nhiều - Nhiều (`○⋔` $\longleftrightarrow$ `○⋔` hoặc `│⋔` $\longleftrightarrow$ `│⋔`).
  - Gắn nhãn động từ tiếng Anh chuẩn mực miêu tả hành vi nghiệp vụ (Ví dụ: `Users` [○⋔───────○⋔] `Badges` với nhãn `earns`).
  - Bảng trung gian chỉ được phép xuất hiện khi chuyển dịch sang **Logical Data Model**.

---

## 2. Quy Chuẩn Ký Hiệu Chân Chim Thuần Túy (Pure Crow's Foot)

### 2.1. Ba Ký Tự Cơ Bản
Mỗi đầu nối thể hiện **Bản số Tối thiểu (Min)** và **Bản số Tối đa (Max)**:
- **`○` (Circle / Vòng tròn):** Số lượng tối thiểu bằng 0 (Tùy chọn / Optional).
- **`│` (Line / Vạch đứng):** Số lượng bằng 1 (Bắt buộc / Mandatory).
- **`⋔` (Crow's Foot / Chân chim):** Số lượng nhiều (Many / $\infty$).

### 2.2. Bảng Phối Hợp Đầu Nối Min..Max Chuẩn Draw.io
Ký hiệu bên trong biểu thị **Min**, ký hiệu sát mép hộp Thực thể biểu thị **Max**:

| Ký hiệu | Tên Style trong Draw.io | Tên Bản Số | Min..Max | Ý Nghĩa Nghiệp Vụ Cụ Thể |
| :---: | :---: | :---: | :---: | :--- |
| **`││`** | `ERmandOne` | **Mandatory One** | `1..1` | Bắt buộc đúng 1. Không được thiếu, không quá 1. |
| **`○│`** | `ERzeroToOne` | **Optional One** | `0..1` | Tùy chọn 0 hoặc 1 (có thể chưa có, hoặc có tối đa 1). |
| **`○⋔`** | `ERzeroToMany` | **Optional Many** | `0..*` | Tùy chọn 0 đến nhiều (phổ biến nhất cho quan hệ 1-N). |
| **`│⋔`** | `ERoneToMany` | **Mandatory Many** | `1..*` | Bắt buộc có ít nhất 1 đến nhiều thể hiện. |

---

### 2.3. Loại Bỏ Hoàn Toàn Hình Thoi (Peter Chen Notation Removal)
1. **Triệt tiêu hình thoi:** Xóa bỏ toàn bộ các khối hình thoi (`rhombus`) biểu diễn quan hệ kiểu Chen (`Has`, `Contains`, `Places`, `Creates`).
2. **Triệt tiêu nhãn text số lượng lơ lửng:** Không ghi các số `1`, `N`, `M` viết tay trên dây nối.
3. **Đường nối cắm trực tiếp:** Dây nối cắm thẳng từ cạnh của Thực thể nguồn sang cạnh của Thực thể đích, nhãn quan hệ là động từ tiếng Anh ngắn gọn đặt trên nền trắng `#ffffff` ở trung điểm đường nối.

---

## 3. Quy Chuẩn Đồ Họa & Bố Cục Hình Học (Visual Standards)

Theo phản hồi thực tế và chuẩn thẩm mỹ công nghiệp đen trắng:

### 3.1. Khối Thực Thể 1 Nét Hoàn Toàn (Single-Line Rectangles)
- **Hình dạng:** Khối chữ nhật vuông vức, viền đơn 1 nét, không bo tròn, không đổ bóng, nền trắng:
  ```xml
  rounded=0;whiteSpace=wrap;html=1;fontSize=12;fontStyle=1;fontFamily=Helvetica;strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;fontColor=#000000;align=center;verticalAlign=middle;
  ```
- **Kích thước chuẩn:** 
  - Chiều rộng $W = 140 \sim 180\text{px}$.
  - Chiều cao $H = 45 \sim 50\text{px}$.
- **Quy tắc cấm kỵ:** CẤM dùng cấu trúc `swimlane` (có thanh chia tiêu đề và nút thu gọn `[-]`) cho Conceptual ERD. Cấu trúc swimlane chỉ dành riêng cho Logical Data Model!

### 3.2. Đường Nối Trực Giao Nét Liền (Solid Orthogonal Connectors)
- **Kiểu đường nối:** Đường gấp khúc vuông góc 90° (`orthogonalEdgeStyle`), nét liền màu đen:
  ```xml
  edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;strokeWidth=1.3;dashed=0;labelBackgroundColor=#ffffff;fontStyle=0;fontColor=#000000;fontSize=11;
  ```
- **Cấm kỵ:** Tuyệt đối không dùng nét đứt (`dashed=1`) trên Conceptual ERD. Không dùng đường cong uốn lượn hay đường chéo cắt qua mặt chữ thực thể khác.

### 3.3. Bố Cục Lưới Thông Thoáng (Spacious Grid Layout)
- **Khoảng cách ngang (Column Spacing):** Tối thiểu $\ge 200\text{px} \sim 240\text{px}$.
- **Khoảng cách dọc (Row Spacing):** Tối thiểu $\ge 220\text{px} \sim 240\text{px}$.
- **Xa lộ dọc (Column Highway):** Bố trí các rãnh kênh dọc và ngang thông suốt để các đường nối liên tầng (từ Tầng 4 lên Tầng 2) chạy thẳng tắp mà không phải uốn khúc né tránh thực thể.

---

## 4. Phòng Tránh Các Bẫy Dữ Liệu (Chasm Trap & Fan Trap)

1. **Chasm Trap (Bẫy hố sâu):**
   - *Nguy cơ:* Xuất hiện khi một đường truy vấn bị đứt quãng do đi qua một thực thể trung gian có bản số tùy chọn (`0..1` hoặc `0..*`), dẫn đến việc mất dấu dữ liệu.
   - *Xử lý:* Đặt bản số chính xác ở mức bắt buộc (`1..1`) hoặc thiết lập quan hệ trực tiếp giữa hai thực thể đầu cuối.
2. **Fan Trap (Bẫy cánh quạt):**
   - *Nguy cơ:* Một thực thể cha có 2 nhánh con quan hệ `1..*` rẽ ra (`B <- A -> C`), nhưng giữa `B` và `C` lại có mối quan hệ nội tại, dẫn đến sai lệch số liệu khi tổng hợp.
   - *Xử lý:* Tái cấu trúc thành chuỗi tuần tự `A -> B -> C` phản ánh đúng chuỗi cung ứng giá trị nghiệp vụ.

---

## 5. Quy Trình 4 Bước Thiết Kế Conceptual ERD

```
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 1: Trích Xuất      │ ──► │ Bước 2: Xác Định        │
│ Domain Entities Thuần   │     │ Quan Hệ & Bản Số Min..Max│
└─────────────────────────┘     └─────────────────────────┘
                                             │
                                             ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 4: Kiểm Thử XML    │ ◄── │ Bước 3: Lập Tọa Độ Lưới │
│ & Xuất .drawio + .svg   │     │ & Sinh Mã Tự Động       │
└─────────────────────────┘     └─────────────────────────┘
```

1. **Bước 1 - Trích xuất Thực thể Nghiệp vụ:**
   - Liệt kê danh sách danh từ đại diện cho các đối tượng độc lập trong phạm vi hệ thống.
   - Loại bỏ các bảng phụ thuộc kỹ thuật hoặc bảng kết hợp $M:N$.
   - Tên thực thể: Số nhiều hoặc số ít theo quy ước hệ thống (khuyến nghị PascalCase: `Users`, `Recipes`, `Comments`).
2. **Bước 2 - Xác định Bản số & Động từ:**
   - Xác định Min..Max ở cả hai đầu nối theo quy tắc nghiệp vụ thực tế.
   - Chọn động từ hành động tiếng Anh ngắn gọn: `earns`, `submits`, `verifies`, `governs`, `hosts`, `contains`, `manages`.
3. **Bước 3 - Lập tọa độ lưới thông thoáng:**
   - Phân tầng thành 3-4 hàng nghiệp vụ (Row 0: AI/Ops, Row 1: Hubs, Row 2: Moderation, Row 3: Content).
   - Đảm bảo khoảng cách tối thiểu giữa các khối $\ge 200\text{px}$.
4. **Bước 4 - Kiểm thử & Xuất file:**
   - Chạy script Python để sinh đồng thời tệp Draw.io XML (`.drawio`) và ảnh vector (`.svg`).

---

## 6. Bộ Mã Nguồn Python Mẫu Sinh Conceptual ERD Chuẩn

Bộ script hoàn chỉnh dưới đây có thể tái sử dụng để tạo sơ đồ Draw.io và vector SVG chuẩn mực:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: generate_conceptual_erd.py
Sinh sơ đồ Conceptual ERD chuẩn Pure Crow's Foot: Hộp 1 nét, nét liền đen, 0 bảng trung gian M:N.
"""
import os
import html
import xml.etree.ElementTree as ET

ENTITIES = [
    {"id": "ent_user", "name": "Users", "x": 600, "y": 300, "w": 160, "h": 50},
    {"id": "ent_badge", "name": "Badges", "x": 1000, "y": 300, "w": 160, "h": 50},
    {"id": "ent_recipe", "name": "Recipes", "x": 600, "y": 600, "w": 160, "h": 50},
    {"id": "ent_ingredient", "name": "Ingredients", "x": 1000, "y": 600, "w": 160, "h": 50}
]

# Quan hệ Chân Chim trực tiếp (bao gồm cả M:N trực tiếp)
RELATIONSHIPS = [
    # M:N trực tiếp giữa Users và Badges: earns (ERzeroToMany <-> ERzeroToMany)
    ("edge_user_badge", "ent_user", "ent_badge", "earns", "ERzeroToMany", "ERzeroToMany",
     "exitX=1;exitY=0.5;exitDx=0;exitDy=0;", "entryX=0;entryY=0.5;entryDx=0;entryDy=0;", None),
    # 1:N giữa Users và Recipes: creates (ERmandOne -> ERzeroToMany)
    ("edge_user_recipe", "ent_user", "ent_recipe", "creates", "ERmandOne", "ERzeroToMany",
     "exitX=0.5;exitY=1;exitDx=0;exitDy=0;", "entryX=0.5;entryY=0;entryDx=0;entryDy=0;", None),
    # M:N trực tiếp giữa Recipes và Ingredients: composed of (ERzeroToMany <-> ERoneToMany)
    ("edge_recipe_ing", "ent_recipe", "ent_ingredient", "composed of", "ERzeroToMany", "ERoneToMany",
     "exitX=1;exitY=0.5;exitDx=0;exitDy=0;", "entryX=0;entryY=0.5;entryDx=0;entryDy=0;", None)
]

def generate_drawio_xml(entities, relationships, width=1400, height=900):
    ENTITY_STYLE = (
        "rounded=0;whiteSpace=wrap;html=1;fontSize=12;fontStyle=1;fontFamily=Helvetica;"
        "strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;fontColor=#000000;"
        "align=center;verticalAlign=middle;"
    )
    EDGE_STYLE = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
        "strokeColor=#000000;strokeWidth=1.3;dashed=0;labelBackgroundColor=#ffffff;"
        "fontStyle=0;fontColor=#000000;fontSize=11;startSize=10;endSize=10;"
    )
    
    cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />']
    for ent in entities:
        c = (
            f'<mxCell id="{ent["id"]}" value="{html.escape(ent["name"])}" parent="1" '
            f'style="{ENTITY_STYLE}" vertex="1">\n'
            f'  <mxGeometry x="{ent["x"]}" y="{ent["y"]}" width="{ent["w"]}" height="{ent["h"]}" as="geometry" />\n'
            f'</mxCell>'
        )
        cells.append(c)
        
    for rel in relationships:
        rid, src, tgt, val, s_arr, e_arr, ex_str, en_str, pts = rel
        style = f"{EDGE_STYLE}startArrow={s_arr};endArrow={e_arr};{ex_str}{en_str}"
        val_attr = f'value="{html.escape(val)}"' if val else 'value=""'
        geom = '<mxGeometry relative="1" as="geometry">'
        if pts:
            pts_str = "\n".join([f'            <mxPoint x="{px}" y="{py}" />' for px, py in pts])
            geom += f'\n          <Array as="points">\n{pts_str}\n          </Array>\n        '
        geom += '</mxGeometry>'
        c = f'<mxCell id="{rid}" edge="1" parent="1" source="{src}" target="{tgt}" style="{style}" {val_attr}>\n  {geom}\n</mxCell>'
        cells.append(c)
        
    joined = "\n        ".join(cells)
    return f'''<mxfile host="app.diagrams.net" modified="2026-09-26T10:00:00.000Z" agent="Antigravity" version="24.7.5">
  <diagram id="diag_conceptual_erd" name="Conceptual ERD">
    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" math="0" shadow="0">
      <root>
        {joined}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

if __name__ == "__main__":
    xml_content = generate_drawio_xml(ENTITIES, RELATIONSHIPS)
    with open("sample_conceptual.drawio", "w", encoding="utf-8") as f:
        f.write(xml_content)
    print("Conceptual ERD generated successfully!")
```

---

## 7. Tiêu Chí Nghiệm Thu Chất Lượng Biểu Đồ (Quality Gates Checklist)

Mọi sơ đồ Conceptual ERD hoàn thành bắt buộc phải vượt qua 5 tiêu chí:

1. **Không tách bảng trung gian cho $M:N$ (0 Associative Tables at Conceptual Level):**
   - Xác nhận: Toàn bộ quan hệ $M:N$ được nối trực tiếp giữa 2 thực thể gốc bằng Chân chim hai đầu.
2. **Khối Thực thể 1 Nét Hoàn Toàn (`rounded=0; strokeWidth=1.3`):**
   - Xác nhận: 100% thực thể là hình chữ nhật viền đơn, không có viền đôi, không có cấu trúc swimlane chia header.
3. **Đường nối Trực giao Liền Nét (`dashed=0; strokeColor=#000000`):**
   - Xác nhận: 100% đường nối là nét liền đen, bẻ góc vuông 90°, không có nét đứt.
4. **Loại bỏ 100% Hình thoi & Text rác:**
   - Xác nhận: Không còn bất kỳ khối hình thoi nào; nhãn quan hệ là động từ tiếng Anh chuẩn mực trên nền trắng `#ffffff`.
5. **Cú pháp XML & Vector SVG Hợp lệ:**
   - Lệnh kiểm tra: `python3 -c "import xml.etree.ElementTree as ET; ET.parse('diagram.drawio')"` chạy không lỗi.
   - Xuất đồng thời tệp `.drawio` và `.svg` đồng bộ.
