---
name: flowchart
description: Thiết kế biểu đồ luồng nghiệp vụ (Flowchart / Activity Flow), chuyển đổi Use Case Main Flow thành sơ đồ Draw.io chuẩn phong cách tối giản đen trắng trực giao và xuất ra các tệp .drawio XML cùng ảnh SVG.
---

# Skill: Draw.io Flowchart Generator

## 1. Mục Tiêu & Phạm Vi (Objective & Scope)
Skill này hướng dẫn quy chuẩn thiết kế, nguyên tắc bố cục tọa độ và phương pháp tự động hóa kết xuất các biểu đồ **Flowchart / Main Flow / Activity Flow** từ tài liệu đặc tả Use Case (theo chuẩn Karl Wiegers / BABOK v3) sang định dạng **Draw.io XML (`.drawio`)** và **Ảnh vector SVG**, tuân thủ nghiêm ngặt phong cách đồ họa tối giản (Minimalist Black & White) trực giao.

---

## 2. Quy Chuẩn Thẩm Mỹ & Ký Hiệu Hình Khối (Styling Specifications)

Toàn bộ biểu đồ tuân thủ ngôn ngữ thiết kế tối giản đen trắng chuẩn mực:

| Thành Phần | Ký Hiệu UML / Flowchart | Kích Thước Chuẩn | Quy Cách Định Dạng Draw.io (Style String) | Ý Nghĩa Nghiệp Vụ |
| :--- | :---: | :---: | :--- | :--- |
| **Terminator** | Hình Elip (Bo tròn) | $100 \times 40$ px | `ellipse;whiteSpace=wrap;html=1;fontSize=13;fontStyle=1;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;` | Điểm bắt đầu (`Start`) hoặc kết thúc (`End`). |
| **Process / Action** | Hình chữ nhật vuông | $200 \times 50$ px *(hoặc $240 \times 50$)* | `rounded=0;whiteSpace=wrap;html=1;fontSize=12;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;` | Một hành động của Actor hoặc bước xử lý của Hệ thống. |
| **Decision** | Hình thoi (Diamond / Rhombus) | $150 \times 70$ px *(hoặc $180 \times 75$)* | `rhombus;whiteSpace=wrap;html=1;fontSize=12;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;` | Điểm rẽ nhánh điều kiện logic. Câu hỏi luôn kết thúc bằng dấu `?`. |
| **Connector** | Mũi tên trực giao ($90^\circ$) | N/A | `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;strokeWidth=1;fontFamily=Helvetica;` | Luồng điều khiển, đi thẳng đứng và bẻ góc vuông. |
| **Branch Label** | Nhãn trên mũi tên | Tự co giãn | `edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=11;fontStyle=1;` | Ghi chú điều kiện rẽ nhánh: `Yes`, `No`, hoặc nhãn logic. |
| **Diagram Title** | Text không viền | $400 \times 30$ px | `text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontFamily=Helvetica;` | Đặt ở đầu sơ đồ: `Flow: [Tên Use Case / Nghiệp Vụ]`. |

---

## 3. Quy Tắc Bố Cục & Căn Chỉnh Hình Học (Layout & Geometry Rules)

```
                            TRỤC TỌA ĐỘ BỐ CỤC CHUẨN
                          X_Center = 375 (Trục chính)
                                     │
           X_Left = 80 - 120         │         X_Right = 550 - 620
           (Nhánh No / Lỗi)          ▼         (Nhánh Yes / Phụ)
                                  [ Start ]
                                     │
                                     ▼
                                 [ Process ]
                                     │
                                     ▼
                ┌───────────────◄ {Decision?} ►───────────────┐
                │ (No)                                  (Yes) │
                ▼                                             ▼
          [ Alt Action ]                                [ Alt Action ]
                │                                             │
                └────────────────────► ◯ ◄────────────────────┘
                                       │
                                       ▼
                                    [ End ]
```

1. **Trục dọc trung tâm (Main Vertical Spine):**
   * Tọa độ trung tâm: $X_{\text{center}} = 375$ (khổ giấy chuẩn chiều rộng 850px).
   * Khối Process có chiều rộng $W=200 \Rightarrow X = 325$.
   * Khối Terminator có chiều rộng $W=100 \Rightarrow X = 375$.
   * Khối Decision có chiều rộng $W=160 \Rightarrow X = 345$.
   * Điểm `Start` đặt tại $(X=375, Y=60)$.
   * Luồng chính thành công (*Happy Path / Normal Flow*) luôn ưu tiên đi thẳng đứng từ trên xuống dọc theo trục trung tâm này.
2. **Khoảng cách dọc (Vertical Gap):**
   * Khoảng cách giữa hai khối tuần tự liên tiếp: $\Delta Y = 30 \text{px} - 50 \text{px}$.
3. **Quy tắc rẽ nhánh (Decision Branching):**
   * Nhánh **`No` / Ngoại lệ / Báo lỗi:** Rẽ sang bên trái ($X \approx 80 - 120$) hoặc đi tiếp xuống dưới tùy độ dài luồng.
   * Nhánh **`Yes` / Rẽ nhánh chức năng:** Rẽ sang bên phải ($X \approx 550 - 620$).
   * **Vòng lặp thử lại (Retry Loop):** Khi nhập sai hoặc không tìm thấy dữ liệu, mũi tên đi ngược lên trên (`exit_pos='top'`) và quay lại cổng bên của khối nhập liệu trước đó.
4. **Hội tụ luồng (Join & Termination):**
   * Các nhánh rẽ sau khi hoàn tất phải kết nối trực giao hội tụ về một điểm xử lý chung (như khối ghi Audit Log / Database) trước khi chạm điểm `End`, hoặc kết thúc trực tiếp vào điểm `End` nếu là luồng hủy/khóa.

---

## 4. Cấu Trúc File Draw.io XML (`.drawio`) Chuẩn

### 4.1. Quy tắc bắt buộc về XML Encoding
Mọi chuỗi văn bản trong thuộc tính `value="..."` **bắt buộc phải được mã hóa HTML/XML Entity** để tránh lỗi `not well-formed (invalid token)` khi import vào draw.io:
* Ký tự `&` $\rightarrow$ `&amp;`
* Ký tự `<` $\rightarrow$ `&lt;`
* Ký tự `>` $\rightarrow$ `&gt;`
* Ký tự `"` $\rightarrow$ `&quot;`
* Dấu nháy đơn `'` $\rightarrow$ `&#x27;`

### 4.2. Cấu trúc khung XML cơ bản
```xml
<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" modified="2026-09-19T17:15:00.000Z" agent="Antigravity" version="24.7.5">
  <diagram id="diag_single" name="UC-NAME">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="850" pageHeight="1100" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- Các Node Vertex và Edge tại đây -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

---

## 5. Quy Trình Chuyển Đổi Use Case Thành Flowchart (4-Step Agent Workflow)

Khi nhận yêu cầu tạo flowchart cho một Use Case, Agent thực hiện theo quy trình 4 bước sau:

```
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 1: Phân Tích       │ ──► │ Bước 2: Bóc Tách        │
│ Đặc Tả Use Case         │     │ Các Node & Nhánh Rẽ     │
└─────────────────────────┘     └─────────────────────────┘
                                             │
                                             ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│ Bước 4: Kiểm Thử &      │ ◄── │ Bước 3: Lập Tọa Độ &    │
│ Lưu File (.drawio, SVG) │     │ Kết Xuất Script Python  │
└─────────────────────────┘     └─────────────────────────┘
```

1. **Bước 1 - Phân tích Use Case:**
   * Xác định: Tên Use Case, Actor chính, Điều kiện tiên quyết (Pre-conditions), Luồng chính (Normal Flow 1..N), Các luồng phụ/ngoại lệ (Alternative & Exception Flows).
2. **Bước 2 - Bóc tách Node & Decision:**
   * Khối `Start` $\rightarrow$ Hành động khởi phát (Trigger).
   * Khối `Process` $\rightarrow$ Từng bước tương tác của Actor hoặc bước xử lý/kiểm tra dữ liệu của Hệ thống.
   * Khối `Decision` $\rightarrow$ Các điểm kiểm tra điều kiện (xác thực mật khẩu, kiểm tra quyền, validate form, AI kiểm duyệt).
   * Khối `End` $\rightarrow$ Kết thúc thành công hoặc hủy bỏ/khóa.
3. **Bước 3 - Lập tọa độ & Kết xuất:**
   * Sử dụng thư viện `scripts/drawio_generator.py` để sinh đồ thị.
   * Đặt các node luồng chính dọc trục $X = 325 \sim 375$.
   * Đặt các node xử lý lỗi / rẽ nhánh ở cánh trái ($X=100$) hoặc cánh phải ($X=580$).
4. **Bước 4 - Kiểm thử & Xuất file:**
   * Xuất file `.drawio` độc lập vào thư mục đích.
   * Xuất file vector `.svg` đi kèm để xem trước trực tiếp trên Markdown / GitHub.
   * Kiểm tra cú pháp XML bằng `xml.etree.ElementTree`.

---

## 6. Sử Dụng Bộ Script Sinh Draw.io Tự Động (Reusable Python Utility)

Skill cung cấp sẵn bộ công cụ tại `.agent/skills/flowchart/scripts/drawio_generator.py`:

```python
import os
import sys
# Import module sinh flowchart
sys.path.append(".agent/skills/flowchart/scripts")
from drawio_generator import DrawioDiagram, build_master_drawio

# Khởi tạo sơ đồ
d = DrawioDiagram(name="UC_ADM_01", title_text="Flow: Quản trị phiên & Xác thực Admin")

# Thêm tiêu đề, start, các bước và quyết định
t0 = d.add_title("Flow: Quản trị phiên & Xác thực Admin", x=225, y=20, w=400, h=30)
s1 = d.add_terminator("Start", x=375, y=60, w=100, h=40)
p1 = d.add_process("1. Admin truy cập Portal\nvà nhập Email/Mật khẩu", x=325, y=130, w=200, h=50)
dec1 = d.add_decision("2. Thông tin hợp lệ?", x=345, y=210, w=160, h=70)

# Nhánh No (Lỗi / Sai mật khẩu) -> rẽ trái
p_fail = d.add_process("2.1. Báo lỗi và ghi nhận\nsố lần đăng nhập sai", x=100, y=220, w=180, h=50)

# Nhánh Yes -> đi thẳng xuống dưới
p2 = d.add_process("3. Cấp Token & Chuyển vào\nDashboard Quản trị", x=325, y=310, w=200, h=50)
e1 = d.add_terminator("End", x=375, y=390, w=100, h=40)

# Kết nối các đường trực giao
d.add_edge(s1, p1)
d.add_edge(p1, dec1)
d.add_edge(dec1, p_fail, label="No", exit_pos="left", entry_pos="right")
d.add_edge(p_fail, p1, exit_pos="top", entry_pos="left")  # Retry
d.add_edge(dec1, p2, label="Yes", exit_pos="bottom", entry_pos="top")
d.add_edge(p2, e1)

# Lưu cả file .drawio và .svg
d.save(out_dir="Admin_Usecase/flows", file_prefix="Flow_UC_ADM_01")
```

---

## 7. Tiêu Chí Nghiệm Thu Chất Lượng Biểu Đồ (Quality Gates Checklist)

Mọi biểu đồ flowchart khi tạo xong phải thỏa mãn toàn bộ 4 tiêu chí sau:

1. **Kiểm tra cú pháp XML (Syntax Validation):**
   * Lệnh kiểm tra: `python3 -c "import xml.etree.ElementTree as ET; ET.parse('path/to/flow.drawio')"` không báo lỗi.
2. **Tính toàn vẹn đồ thị (Graph Integrity):**
   * Duy nhất **1 điểm `Start`**.
   * Mọi nhánh rẽ đều kết thúc tại điểm `End` hoặc quay vòng lặp lại hợp lệ (không có node cụt treo lơ lửng).
   * Mọi hình thoi `Decision` bắt buộc có ít nhất 2 luồng ra kèm nhãn rõ ràng (`Yes` / `No`).
3. **Độ sạch trực giao (Orthogonal Cleanliness):**
   * Mũi tên không cắt xuyên qua mặt chữ của các hộp chức năng khác.
   * Khoảng cách căn lề giữa các cột trái/phải cân đối, hài hòa thị giác.
4. **Bộ đôi sản phẩm (Deliverables Pair):**
   * Tệp `.drawio` độc lập để mở chỉnh sửa trên web [app.diagrams.net](https://app.diagrams.net/) hoặc VS Code Draw.io Integration.
   * Tệp vector `.svg` kèm theo để nhúng trực tiếp vào tài liệu Markdown / GitHub.
