---
name: srs-document
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, cấu trúc, thẩm định và tự động hóa xuất bản tài liệu Đặc tả Yêu cầu Phần mềm (Software Requirement Specification - SRS) bám sát 100% mẫu chuẩn FPT University FA25 ("SWP391-AppDevProject_SRS Template-FA25.docx") và chuẩn học thuật Karl Wiegers (Process Impact - Software Requirements, 3rd Edition). Kỹ năng bao gồm: cấu trúc mục lục 3 phần kinh điển (I. Overview, II. System High Level Design, III. Functional Requirements), hệ thống 6 bảng biểu chuẩn mực (Business Rules #E7E6E6, Use Cases #FFE8E1, Screen Details, User Authorization Matrix, Non-Screen Functions, Table Descriptions), bộ quy tắc bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.75pt, màu tiêu đề đỏ thẩm #C00000 và xanh navy #1F4D78, typography Arial/Times New Roman), cùng mã Python tự động xuất tài liệu Word (.docx) chuyên nghiệp 100% đồng bộ với Use Case, Data Model và API Specification. Kích hoạt khi cần lập kế hoạch SRS, viết tài liệu yêu cầu đồ án SWP391/Capstone, rà soát cấu trúc mục lục hoặc xuất file docx chuẩn báo cáo.
---

# SRS Document: FPT University SWP391 Software Requirement Specification Standard (FA25 Template & Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn diện phương pháp luận, cấu trúc tài liệu, quy chuẩn định dạng và mã nguồn tự động hóa cho **Tài liệu Đặc tả Yêu cầu Phần mềm (Software Requirement Specification - SRS)**. Tài liệu được thiết kế bám sát **100% từng mục lục, từng nội dung và cách trình bày** từ khuôn mẫu chuẩn quốc gia và học thuật của trường Đại học FPT: **`SWP391-AppDevProject_SRS Template-FA25.docx`**, kết hợp với nguyên lý Kỹ nghệ Yêu cầu của **Karl Wiegers (*Software Requirements, 3rd Edition*)**, **IEEE 830** và **ISO/IEC/IEEE 29148:2018**.

---

## 1. Bản Chất & Vị Trí Cốt Lõi Của Tài Liệu SRS Trong Đồ Án SWP391

Trong vòng đời phát triển phần mềm (SDLC) tại Đại học FPT và môi trường kỹ nghệ phần mềm chuyên nghiệp:

```
[ GIAI ĐOẠN 1: THU THẬP & PHÂN TÍCH ] (Elicitation & Analysis)
  • Phỏng vấn Stakeholder, khảo sát nghiệp vụ thực tế
  • Danh mục Quy tắc Nghiệp vụ (Business Rules Catalog)
                 │
                 ▼
[ GIAI ĐOẠN 2: SRS - BẢN THIẾT KẾ ĐẶC TẢ YÊU CẦU ] (FA25 Template Standard)
  ┌────────────────────────────────────────────────────────────────────────┐
  │ I. OVERVIEW:                                                          │
  │    1. Introduction (Scope, Users, Constraints, Context Diagram DFD-0)  │
  │    2. Business Main Flows (Swimlane Diagrams 2.1, 2.2, 2.3...)         │
  │    3. Business Rules (Table: Business Rule ID & Describe)              │
  │    4. Use cases (4.1 UC Diagrams, 4.2 Descriptions Table)              │
  │    5. System Functions (Screen Flow, Details, Auth Matrix, Non-Screen) │
  │ II. SYSTEM HIGH LEVEL DESIGN:                                          │
  │    1. Conceptual ERD (Crow's Foot, Direct M:N, No FK Clutter)          │
  │    2. Logical ERD (3NF Normalized, Resolved M:N, PK/FK)                │
  │    3. Database Design (a. Database Schema, b. Table Descriptions)      │
  │ III. FUNCTIONAL REQUIREMENTS:                                         │
  │    Features & Functions (Trigger, Description, Layout, Details)        │
  └────────────────────────────────────────────────────────────────────────┘
                 │
                 ▼
[ GIAI ĐOẠN 3: THỰC THI & KIỂM THỬ ] (Implementation, Testing & Defense)
  • Kiến trúc mã nguồn Backend (ASP.NET Core / FastAPI / Spring Boot) & Frontend (React/Next.js)
  • Khế ước API (OpenAPI 3.0 / Swagger Contract)
  • Kịch bản kiểm thử (Test Cases / Test Automation Matrix)
  • Hội đồng chấm bảo vệ đồ án (Defense Committee Quality Review)
```

### Ba Yêu Cầu Sống Còn Khi Biên Soạn Tài Liệu SRS:
1. **Tính Toàn Vẹn Mục Lục Tuyệt Đối (100% TOC Fidelity):** Không được tự ý cắt xén, đổi tên, đảo lộn số thứ tự các mục lớn nhỏ đã được ban hành trong mẫu FA25.
2. **Tính Truy Vết Nhất Quán (Traceability):** Mỗi Use Case ở mục 4 phải phản ánh đúng Business Main Flow ở mục 2, tuân thủ Business Rules ở mục 3, có màn hình tương ứng trong Screen Details và Auth Matrix ở mục 5, truy xuất đúng các thực thể trong ERD ở Phần II, và được bóc tách đầy đủ thành Functional Requirements ở Phần III.
3. **Tính Chính Xác Kỹ Thuật (Engineering Rigor):** Bài trừ triệt để lối hành văn chung chung của AI. Mọi mô tả chức năng phải định lượng, tường minh về dữ liệu, quy tắc validation, luồng xử lý và mã lỗi.

---

## 2. Bộ Quy Tắc Bài Trừ "Văn Phong AI" & Chuẩn Trình Bày Học Thuật (Anti-AI Slop)

Kế thừa trực tiếp từ thiết kế gốc của **`SWP391-AppDevProject_SRS Template-FA25.docx`**, toàn bộ tài liệu SRS phải tuân thủ nghiêm ngặt chuẩn mực đồ họa và văn phong kỹ thuật:

### 2.1. Cấm Tuyệt Đối Emoji & Biểu Tượng Cảm Xúc
- **Cấm 100%:** 📌, ⚠️, ❌, ✅, 🟢, 🟡, 🔴, 💡, 🚀, ⚡, 📋... trong toàn bộ tiêu đề, nhãn bảng hay nội dung.
- **Thay thế bằng:** Thuật ngữ học thuật và mã định danh chuẩn: `[PASS]`, `[FAIL]`, `[REQUIRED]`, `[OPTIONAL]`, `BR-01`, `UC-01`, `FR-AUTH-01`.

### 2.2. Bài Trừ Callout Card Lòe Loẹt Kiểu Web-Marketing
- Tuyệt đối không sử dụng khung viền bo tròn màu mè (xanh, đỏ, vàng, gradient) kiểu landing page tiếp thị.
- Mọi ghi chú, chú giải được trình bày trực tiếp dưới dạng văn bản in nghiêng chuẩn mực (`*Note:* ...`) hoặc tổ chức trong các bảng biểu kỹ thuật.

### 2.3. Quy Chuẩn Typography & Bố Cục Trang
- **Lề trang (Page Margins):** Khổ giấy A4 (8.27 x 11.69 inch).
  - Top Margin: **0.8 inch** (1152 dxa).
  - Bottom Margin: **1.0 inch** (1440 dxa).
  - Left Margin: **1.0 inch** (1440 dxa).
  - Right Margin: **1.0 inch** (1440 dxa).
- **Hệ Thống Phông Chữ Kép (Dual-Font Typography):**
  - **Phông Tiêu đề (Document Title & Headings):** `Arial`.
    - Cover Project Name: **28 pt**, Đậm (Bold), Căn giữa, Màu đỏ thẩm **`#C00000`**.
    - Cover Document Subtitle: **22 pt**, Đậm (Bold), Căn giữa, Màu đỏ thẩm **`#C00000`**.
    - Cover Location & Date: **14 pt**, Regular, Căn giữa, Màu đen (`#000000`).
    - Heading 1 (I, II, III): **16 pt**, Đậm (Bold), Màu đỏ thẩm **`#C00000`**, Space before 14 pt, Space after 6 pt, `keep_with_next = True`.
    - Heading 2 (1, 2, 3...): **13 pt**, Đậm (Bold), Màu đen (`#000000`), Space before 10 pt, Space after 4 pt, `keep_with_next = True`.
    - Heading 3 (a, b, c...): **12 pt**, Đậm (Bold), Màu xanh Navy đậm **`#1F4D78`**, Space before 8 pt, Space after 3 pt, `keep_with_next = True`.
    - Heading 4 (2.1, 4.1, 5.1...): **11 pt**, Đậm (Bold), Màu đen (`#000000`), Space before 6 pt, Space after 2 pt, `keep_with_next = True`.
  - **Phông Nội dung & Bảng biểu (Body Text & Table Cells):** `Times New Roman` (hoặc `Calibri`).
    - Đoạn văn mô tả (Normal / Body): **11 pt** Regular, Màu đen (`#000000`), Căn đều hai bên (**Justified**), Giãn dòng **1.15**, Space after **4 pt**.
    - Danh sách thụt lề (List Paragraph): **11 pt**, Giãn dòng 1.15, Space after 2 pt.
    - Chữ trong ô bảng (Table Cell Text): **10.0 pt** (hoặc 9.5 pt cho ma trận phân quyền), Màu đen (`#000000`), Giãn dòng **1.05**, Căn giữa theo chiều dọc ô.

### 2.4. Quy Chuẩn Đường Viền & Màu Nền Bảng (Table Grid & Shading)
Dựa trên phân tích mã XML gốc của tài liệu mẫu FA25:
- **Đường viền bao ngoài (Outer Borders - top, bottom, left, right):** Nét đơn đậm **1.5 pt** (`w:val="single" w:sz="12" w:color="000000"`).
- **Đường viền phân cách trong (Inner Grid - insideH, insideV):** Nét đơn mảnh **0.75 pt** (`w:val="single" w:sz="6" w:color="000000"`).
- **Màu nền hàng tiêu đề (Header Row Shading):**
  - **Bảng Business Rules (Table 0):** Xám nhạt thanh lịch **`#E7E6E6`**.
  - **Các bảng còn lại (Table 1, 2, 3, 4, 5):** Màu hồng đào nhạt mềm mại **`#FFE8E1`** (chuẩn nhận diện FA25).
- **Thuộc tính chống lỗi phân trang bắt buộc cho mọi bảng:**
  - `w:cantSplit`: Áp dụng cho **100%** các dòng trong toàn bộ bảng để chống hiện tượng gãy ngang dòng giữa 2 trang giấy.
  - `w:tblHeader`: Áp dụng cho hàng số 0 của mỗi bảng để tự động lặp lại tiêu đề khi bảng dài tràn sang trang sau.
- **Đệm ô (Cell Margins / Padding):** Top = 140 dxa, Bottom = 140 dxa, Left = 160 dxa, Right = 160 dxa (tạo khoảng thở chuyên nghiệp, tránh chữ dính sát mép viền).

---

## 3. Kiến Trúc Mục Lục & Quy Chuẩn Nội Dung Chi Tiết 100% Theo Mẫu FA25

---

### TRANG BÌA (COVER PAGE)
1. **Logo Đầu Trang:** Logo trường Đại học FPT hoặc Logo Dự án, căn giữa, cách tiêu đề dự án khoảng 80 pt.
2. **Tên Dự Án (Project Name):** Dòng chữ `<<Project name>>` (thay thế bằng tên chính thức của dự án, ví dụ: `Cafeteria Ordering System`), phông `Arial`, cỡ **28 pt**, Đậm, căn giữa, màu **`#C00000`**.
3. **Tiêu Đề Tài Liệu (Document Title):** Dòng chữ `Software Requirement Specification`, phông `Arial`, cỡ **22 pt**, Đậm, căn giữa, màu **`#C00000`**.
4. **Địa Điểm & Học Kỳ (Location & Date):** Dòng chữ `– Hanoi, Fall 2025 –` (cập nhật theo học kỳ hiện tại), phông `Times New Roman`, cỡ **14 pt**, Regular, căn giữa.
5. **Ngắt Trang (Page Break):** Bắt buộc ngắt trang để phần nội dung bắt đầu từ trang mới.

---

### PHẦN I: OVERVIEW (Heading 1: Arial 16pt Bold, Màu `#C00000`)

#### 1. Introduction (Heading 2: Arial 13pt Bold)
Mục này gồm đúng 2 phần nội dung lý thuyết và 1 ví dụ thực tế:
- **Content part 1:**
  - Tổng quan mức cao về sản phẩm phần mềm (High-level product overview).
  - Môi trường vận hành, hạ tầng triển khai và hệ sinh thái kỹ thuật (Operating environment).
  - Đối tượng người dùng mục tiêu (Target user classes).
  - Các ràng buộc đã biết (Known constraints: thời gian, công nghệ, ngân sách), các giả định (Assumptions) và các phụ thuộc ngoại vi (Dependencies).
- **Content part 2:**
  - Mô tả ngữ cảnh sản phẩm dưới dạng **Sơ đồ Ngữ cảnh (Context Diagram / DFD Level 0)**.
  - Trình bày rõ: Ranh giới hệ thống (System boundary), các thực thể ngoài (Terminators: người dùng, hệ thống phần mềm đối tác, thiết bị phần cứng), các luồng dữ liệu (Data flows), luồng kiểm soát (Control flows) và vật chất (Material flows) tương tác với hệ thống.
- **Sample Paragraph & Context Diagram:**
  - Trích dẫn mẫu kinh điển của Karl Wiegers: *“The Cafeteria Ordering System is a new software system that replaces the current manual and telephone processes for ordering and picking up meals in the Process Impact cafeteria...”*
  - Chèn hình ảnh vector hoặc bản vẽ Context Diagram trực quan căn giữa.

#### 2. Business Main Flows (Heading 2: Arial 13pt Bold)
- **Định hướng:** Trình bày toàn bộ các luồng nghiệp vụ chính yếu (Business Main Flows) cần phải hiện thực hóa để đạt được mục tiêu dự án.
- **Phương pháp chuẩn:** Mỗi luồng nghiệp vụ chính bắt buộc phải có một **Sơ đồ Làn bơi (Swimlane Diagram / Cross-Functional Flowchart)** theo chuẩn UML 2.5:
  - Phân tách rõ các làn (Lanes): Khách hàng (Customer/Patron), Nhân viên/Bộ phận tác nghiệp (Staff/Kitchen), Hệ thống phần mềm (System), Hệ thống thứ ba (Payment Gateway / Corporate System).
  - Thể hiện rõ điểm bắt đầu (Initial Node), các bước hành động (Action Activities), điểm rẽ nhánh điều kiện (Decision Diamonds), và điểm kết thúc (Activity Final Node).
- **Cấu trúc phân mục con (Heading 4: Arial 11pt Bold):**
  - `2.1. Main-flow 01: [Tên luồng 1 - ví dụ: Luồng Đặt Món và Thanh Toán (Order Meals & Checkout)]` -> Chèn sơ đồ Swimlane 01.
  - `2.2. Main-flow 02: [Tên luồng 2 - ví dụ: Luồng Chế Biến và Giao Nhận Suất Ăn (Kitchen Preparation & Meal Delivery)]` -> Chèn sơ đồ Swimlane 02.
  - `2.3. Main-flow 03: [Tên luồng 3 - ví dụ: Luồng Quyết Toán Doanh Thu và Trừ Lương Cuối Ngày (Daily Reconciliation & Payroll Deduction)]` -> Chèn sơ đồ Swimlane 03.
  - *(Mở rộng thêm 2.4, 2.5... nếu phạm vi dự án yêu cầu).*

#### 3. Business Rules (Heading 2: Arial 13pt Bold)
Mô tả toàn bộ các Quy tắc nghiệp vụ chi phối hệ thống dưới dạng bảng danh mục chuẩn mực.

##### Bảng Mẫu Table 0: Business Rules Catalog
- **Số cột:** 2 cột (Cột 1: 1.5 inch, Cột 2: 4.8 inch).
- **Màu nền tiêu đề:** Xám nhạt **`#E7E6E6`**.
- **Quy chuẩn nội dung:** Áp dụng hệ thống phân loại 5 nhóm của Karl Wiegers: *Fact, Constraint, Action Enabler, Inference, Computation*.

| Business Rule ID | Business Rule Describe |
| :--- | :--- |
| **BR-01** | [Constraint] Thời hạn chốt đơn suất ăn trưa là đúng 10:00 AM hàng ngày. Mọi thao tác đặt mới, sửa đổi hoặc hủy đơn sau thời điểm này đều bị hệ thống từ chối. |
| **BR-02** | [Computation] Tổng mức chiết khấu tối đa áp dụng cho một đơn hàng của Patron không được vượt quá 20% tổng giá trị gốc của đơn hàng. |
| **BR-03** | [Action Enabler] Nếu số lượng tồn kho của một món ăn trong thực đơn giảm về 0, hệ thống phải tự động chuyển trạng thái món sang "Hết hàng" (Sold Out) và vô hiệu hóa nút chọn trên giao diện người dùng. |
| **BR-04** | [Constraint] Chỉ người dùng có vai trò Cafeteria Manager hoặc Administrator mới có thẩm quyền hủy hóa đơn đã quyết toán hoặc điều chỉnh đơn giá món ăn. |

#### 4. Use cases (Heading 2: Arial 13pt Bold)
- **Định nghĩa Use Case:** Chuỗi tương tác giữa hệ thống và tác nhân bên ngoài mang lại giá trị có thể đo lường được cho tác nhân. Tên Use Case **luôn có cấu trúc Động từ + Danh từ (Verb + Object)**.
- **4.1. Use case Diagram(s) (Heading 4: Arial 11pt Bold):**
  - Chèn sơ đồ Use Case tổng thể toàn hệ thống hoặc sơ đồ Use Case theo từng phân hệ.
  - Thể hiện rõ các Actor, quan hệ Actor - Use Case, và các quan hệ mở rộng giữa các Use Cases (`<<include>>`, `<<extend>>`, `Generalization`).
- **4.2. Descriptions (Heading 4: Arial 11pt Bold):**
  - Bảng tổng hợp tóm tắt toàn bộ Use Cases trong hệ thống.

##### Bảng Mẫu Table 1: Use Cases Summary Table
- **Số cột:** 4 cột (ID: 0.6", Feature: 1.8", Use Case: 1.6", Use Case Description: 2.3").
- **Màu nền tiêu đề:** Hồng đào nhạt **`#FFE8E1`**.

| ID | Feature | Use Case | Use Case Description |
| :---: | :--- | :--- | :--- |
| **01** | Menu Operations | View Menu | Cho phép Patron xem danh mục món ăn hàng ngày, giá bán, thành phần dinh dưỡng và trạng thái còn món. |
| **02** | Order Meals | Order a Meal | Cho phép Patron chọn món ăn, cấu hình số lượng, ghi chú đặc biệt và gửi đơn đặt cơm trước 10:00 AM. |
| **03** | Order Meals | Change Order | Cho phép Patron điều chỉnh số lượng hoặc đổi món ăn trong đơn hàng đã đặt khi chưa đến giờ chốt đơn. |
| **04** | Order Meals | Cancel Order | Cho phép Patron hủy đơn hàng đã đặt trước thời điểm bếp bắt đầu chế biến và hoàn lại tiền vào tài khoản. |

#### 5. System Functions (Heading 2: Arial 13pt Bold)

- **5.1. Screen Flow (Heading 4: Arial 11pt Bold):**
  - Sơ đồ chuyển dịch màn hình (UI Screen Flow / Navigation Architecture Diagram).
  - Thể hiện toàn bộ các màn hình trong ứng dụng và các đường dẫn chuyển trang dựa trên hành vi tương tác của người dùng (ví dụ: `Login Screen` -> `Home/Dashboard` -> `Menu Screen` -> `Cart/Order Confirmation` -> `Order Status Tracking`).
- **5.2. Screen Details (Heading 4: Arial 11pt Bold):**
  - Bảng danh mục mô tả chi tiết chức năng của từng màn hình xuất hiện trong Screen Flow.

##### Bảng Mẫu Table 2: Screen Details Table
- **Số cột:** 4 cột (#: 0.5", Feature: 1.8", Screen: 1.7", Description: 2.3").
- **Màu nền tiêu đề:** Hồng đào nhạt **`#FFE8E1`**.

| # | Feature | Screen | Description |
| :---: | :--- | :--- | :--- |
| **1** | Order Meals | Create Order | Màn hình chọn món, hiển thị danh mục theo thời gian thực, giỏ hàng tạm tính và form điền ghi chú giao hàng. |
| **2** | Order Meals | Change Order | Màn hình hiển thị chi tiết đơn hàng hiện tại của người dùng, cho phép sửa số lượng món hoặc xóa món trước 10:00 AM. |
| **3** | Menu Operations | Manage Products | Màn hình quản trị cho phép Manager tìm kiếm, lọc danh mục, thêm mới, sửa đơn giá và bật/tắt trạng thái món ăn. |

- **5.3. User Authorization (Heading 4: Arial 11pt Bold):**
  - Ma trận phân quyền kiểm soát truy cập (Role-Based Access Control - RBAC Matrix).
  - Quy cách: Cột đầu tiên là `Screen`. Liệt kê tên màn hình (in đậm); ngay dưới mỗi màn hình, thụt lề 4 khoảng trắng để liệt kê các hành động chi tiết (`Screen Activity`). Các cột tiếp theo là các Vai trò (Roles). Đánh dấu ký tự `X` in hoa căn giữa vào ô vai trò được cấp quyền.

##### Bảng Mẫu Table 3: User Authorization Matrix
- **Số cột:** 1 cột Screen + N cột theo số lượng vai trò trong hệ thống.
- **Màu nền tiêu đề:** Hồng đào nhạt **`#FFE8E1`**.

| Screen | Patron | Staff | Manager | Admin |
| :--- | :---: | :---: | :---: | :---: |
| **Create Order Screen** | **X** | | | |
| &nbsp;&nbsp;&nbsp;&nbsp;Submit Order | **X** | | | |
| **Change Order Screen** | **X** | | | |
| &nbsp;&nbsp;&nbsp;&nbsp;Modify Items Before Cut-off | **X** | | | |
| **Manage Products Screen** | | | **X** | **X** |
| &nbsp;&nbsp;&nbsp;&nbsp;Query All Products | **X** | **X** | **X** | **X** |
| &nbsp;&nbsp;&nbsp;&nbsp;Add New Product | | | **X** | **X** |
| &nbsp;&nbsp;&nbsp;&nbsp;Update Product Price & Info | | | **X** | **X** |
| &nbsp;&nbsp;&nbsp;&nbsp;Delete / Deactivate Product | | | | **X** |

- **Mục giải thích các vai trò (Role Descriptions List) nằm ngay dưới bảng:**
  - `In which:`
  - `Patron: Khách hàng cá nhân thuộc Process Impact đặt suất ăn trưa và quản lý đơn cá nhân.`
  - `Staff: Nhân viên nhà ăn/bếp tiếp nhận đơn hàng, chuẩn bị món và xác nhận xuất món.`
  - `Manager: Quản lý bếp ăn thiết lập thực đơn ngày, cấu hình thời gian chốt đơn và theo dõi doanh thu.`
  - `Admin: Quản trị viên hệ thống quản lý tài khoản người dùng, phân quyền truy cập và giám sát log hệ thống.`

- **5.4. Non-Screen Functions (Heading 4: Arial 11pt Bold):**
  - Danh mục các chức năng chạy ngầm hoặc phi giao diện: Batch job, Cron job, Background service, Message Queue consumer, Third-party Webhook / API.

##### Bảng Mẫu Table 4: Non-Screen Functions Table
- **Số cột:** 4 cột (#: 0.5", Feature: 1.8", System Function: 1.8", Description: 2.2").
- **Màu nền tiêu đề:** Hồng đào nhạt **`#FFE8E1`**.

| # | Feature | System Function | Description |
| :---: | :--- | :--- | :--- |
| **1** | Order Processing | Meal Order Cut-Off Cron Job | Tác vụ tự động kích hoạt vào lúc 10:00 AM hàng ngày để khóa toàn bộ đơn hàng đang ở trạng thái nháp và tổng hợp phiếu chế biến gửi nhà bếp. |
| **2** | Notification | Meal Ready Push Notification Service | Dịch vụ chạy ngầm lắng nghe sự kiện đổi trạng thái đơn từ nhà bếp; tự động gửi thông báo đẩy (push notification) và tin nhắn thông báo đến thiết bị của Patron khi cơm sẵn sàng. |
| **3** | Billing Integration | Daily Payroll Deduction Batch Job | Tác vụ xử lý lô định kỳ chạy lúc 23:00 hàng ngày, tổng hợp công nợ suất ăn trong ngày của từng nhân viên và đẩy sang hệ thống tính lương (Payroll System). |

---

### PHẦN II: SYSTEM HIGH LEVEL DESIGN (Heading 1: Arial 16pt Bold, Màu `#C00000`)

#### 1. Conceptual Entity Relationship Diagram (Heading 2: Arial 13pt Bold)
- **Mục tiêu:** Bản vẽ Mô hình Dữ liệu Mức Quan niệm (Conceptual ERD).
- **Quy chuẩn kỹ thuật nghiêm ngặt (theo skill `conceptual-data-modeling`):**
  - Áp dụng chuẩn ký hiệu Chân Chim thuần túy (Pure Crow's Foot Notation).
  - Tập trung vào các Thực thể Kinh doanh Cốt lõi (Core Business Entities) và quan hệ ngữ nghĩa miền nghiệp vụ.
  - **Giữ nguyên quan hệ Nhiều - Nhiều (M:N) trực tiếp:** Tuyệt đối KHÔNG phân rã bảng trung gian ở mức này (ví dụ: quan hệ trực tiếp `Order` --- (M:N) --- `MenuItem`).
  - **Tuyệt đối KHÔNG đưa Khóa ngoại (Foreign Keys - FK) vào:** Mức quan niệm không phụ thuộc vào công nghệ cơ sở dữ liệu quan hệ RDBMS.

#### 2. Logical Entity Relationship Diagram (Heading 2: Arial 13pt Bold)
- **Mục tiêu:** Bản vẽ Mô hình Dữ liệu Mức Logic (Logical ERD / Data Architecture).
- **Quy chuẩn kỹ thuật nghiêm ngặt (theo skill `logical-data-modeling` và `datamodel-document`):**
  - Dữ liệu được chuẩn hóa đạt **Chuẩn bậc ba (Third Normal Form - 3NF)**.
  - Phân rã 100% quan hệ Nhiều - Nhiều (M:N) thành các bảng trung gian (Junction Entities, ví dụ: `OrderDetail`).
  - Thể hiện đầy đủ: Tên thuộc tính (Attribute Name), Khóa chính (Primary Key - PK gạch chân), Khóa ngoại (Foreign Key - FK in đậm), tính Nullable, và quan hệ cơ số chính xác (1:1, 1:N).

#### 3. Database Design (Heading 2: Arial 13pt Bold)
- **a. Database Schema (Heading 4: Arial 11pt Bold):**
  - Sơ đồ lược đồ cơ sở dữ liệu vật lý (Physical Database Schema Diagram) kết xuất từ SQL Server Management Studio (SSMS), PostgreSQL hoặc MySQL Workbench.
  - Hiển thị trực quan các bảng vật lý cùng các đường mũi tên liên kết khóa ngoại (Foreign Key constraint links).
- **b. Table Descriptions (Heading 4: Arial 11pt Bold):**
  - Bảng từ điển dữ liệu tổng quan cho toàn bộ các bảng trong CSDL.

##### Bảng Mẫu Table 5: Table Descriptions Table
- **Số cột:** 3 cột (No: 0.6", Table: 1.8", Description: 3.9").
- **Màu nền tiêu đề:** Hồng đào nhạt **`#FFE8E1`**.
- **Quy chuẩn nội dung ô Description:** Bắt buộc phân tách rõ 3 phần:
  1. Mô tả mục đích lưu trữ dữ liệu của bảng.
  2. `- Primary keys: <<danh sách các cột khóa chính>>`
  3. `- Foreign keys: <<danh sách các cột khóa ngoại và bảng tham chiếu tương ứng>>`

| No | Table | Description |
| :---: | :--- | :--- |
| **01** | tbl_User | Bảng lưu trữ thông tin tài khoản người dùng, định danh đăng nhập, mật khẩu mã hóa và vai trò hệ thống.<br>- Primary keys: UserID (INT IDENTITY)<br>- Foreign keys: RoleID references tbl_Role(RoleID) |
| **02** | tbl_MenuItem | Bảng lưu trữ danh mục món ăn, tên món, đơn giá bán, lượng calories và trạng thái phục vụ.<br>- Primary keys: MenuItemID (INT IDENTITY)<br>- Foreign keys: CategoryID references tbl_Category(CategoryID), ProviderID references tbl_Provider(ProviderID) |
| **03** | tbl_Order | Bảng lưu trữ thông tin đơn đặt món, ngày đặt, ngày giao, địa chỉ nhận món, trạng thái xử lý và tổng tiền đơn hàng.<br>- Primary keys: OrderID (INT IDENTITY)<br>- Foreign keys: PatronID references tbl_User(UserID) |
| **04** | tbl_OrderDetail | Bảng trung gian chi tiết đơn hàng, lưu trữ từng món ăn được chọn, số lượng đặt, đơn giá tại thời điểm mua và ghi chú chế biến.<br>- Primary keys: OrderDetailID (INT IDENTITY)<br>- Foreign keys: OrderID references tbl_Order(OrderID), MenuItemID references tbl_MenuItem(MenuItemID) |

---

### PHẦN III: FUNCTIONAL REQUIREMENTS (Heading 1: Arial 16pt Bold, Màu `#C00000`)

Mục này đặc tả chi tiết toàn bộ các chức năng của hệ thống theo cấu trúc phân cấp chặt chẽ:
- **Cấp tính năng lớn (Heading 2: Arial 13pt Bold):** `1. <<Feature Name 1>>`, `2. <<Feature Name 2>>`...
- **Cấp hàm chi tiết (Heading 3: Arial 12pt Bold, Màu `#1F4D78`):** `a. <<Function Name 1>>`, `b. <<Function Name 2>>`...

Mỗi hàm (Function) dù là màn hình giao diện (Screen) hay tác vụ chạy ngầm (Non-screen) **bắt buộc phải trình bày đầy đủ 4 trường mục cấu trúc tiêu chuẩn**:

```markdown
III. Functional Requirements
1. Feature Name (Ví dụ: Menu Operations)
   a. Function Name (Ví dụ: Manage Products)
      [
      • Function trigger: ...
      • Function description: ...
      • Screen layout: ...
        [Hình ảnh Mockup Wireframe giao diện]
      • Function Details: ...
      ]
```

#### Chi Tiết 4 Trường Mục Bắt Buộc Của Mỗi Function:
1. **Function trigger:**
   - Cơ chế kích hoạt hàm: Đường dẫn điều hướng giao diện (Navigation path, ví dụ: *Sidebar -> Inventory -> Manage Products*), hoặc Tần suất thời gian (Timing frequency, ví dụ: *Định kỳ 10:00 AM hàng ngày*), hoặc Sự kiện hệ thống (Event trigger, ví dụ: *Sau khi nhận webhook thanh toán thành công*).
2. **Function description:**
   - Mô tả ngắn gọn nhưng đủ 4 yếu tố cốt lõi:
     - *Actors/Roles:* Những vai trò nào được phép tương tác hoặc gọi hàm.
     - *Purpose:* Mục tiêu nghiệp vụ đạt được khi thực thi hàm.
     - *Interface:* Loại giao diện hoặc cổng kết nối (Web form, Modal dialog, RESTful API endpoint).
     - *Data processing:* Tóm tắt tác vụ xử lý dữ liệu (Đọc CSDL, kiểm tra validation, tính toán số liệu, ghi CSDL).
3. **Screen layout:**
   - Hình ảnh Mockup Prototype hoặc Wireframe của màn hình giao diện (được thiết kế bằng Figma hoặc Draw.io). Đối với hàm phi màn hình (Non-screen function), thay thế bằng sơ đồ khối xử lý luồng dữ liệu (Data Processing Block Diagram).
4. **Function Details:**
   - Thuyết minh toàn diện và chi tiết về 5 khía cạnh kỹ thuật:
     - *Dữ liệu hiển thị & nhập liệu (Data Fields):* Bảng mô tả các trường dữ liệu trên form (Tên trường, kiểu dữ liệu, bắt buộc hay tùy chọn, giá trị mặc định).
     - *Quy tắc kiểm thực (Validation Rules):* Giới hạn độ dài, định dạng Regex (Email, Số điện thoại, Mã số thuế), miền giá trị hợp lệ (Số lượng > 0, Đơn giá >= 0).
     - *Quy tắc nghiệp vụ áp dụng (Business Logics Applied):* Trích dẫn rõ các mã quy tắc nghiệp vụ liên quan (ví dụ: áp dụng `BR-01`, `BR-02`), logic tính toán chiết khấu, thuế VAT hoặc chuyển đổi trạng thái đơn.
     - *Kịch bản thông thường (Normal Cases / Happy Path):* Các bước thực thi tuần tự từ khi người dùng nhập dữ liệu hợp lệ và bấm nút lưu cho đến khi hệ thống hoàn tất ghi nhận CSDL và thông báo thành công.
     - *Kịch bản dị thường & xử lý lỗi (Abnormal Cases / Error Handling):* Liệt kê các trường hợp lỗi có thể xảy ra (Dữ liệu không hợp lệ, vi phạm thời gian chốt đơn, mất kết nối mạng, xung đột tài nguyên) và thông điệp lỗi cụ thể hiển thị trên giao diện người dùng.

---

## 4. Hệ Thống Ánh Xạ & Đồng Bộ 100% Giữa SRS Và Bộ Kỹ Năng Đồ Án (Cross-Skill Traceability)

Tài liệu SRS đóng vai trò trung tâm liên kết toàn bộ các tài liệu phân tích kỹ thuật chuyên sâu trong dự án SWP391:

| Hạng Mục Trong SRS (FA25) | Kỹ Năng Chuyên Sâu Tương Ứng Trong Repo | Tệp Xuất Bản Kỹ Thuật Đồng Bộ |
| :--- | :--- | :--- |
| **Phần I.2: Business Main Flows** | `swimlane-diagram`, `flowchart` | Bản vẽ Swimlane `.drawio` và `.svg` chuẩn UML 2.5 |
| **Phần I.3: Business Rules** | `bussinessrule` | Bảng phân loại 5 nhóm BR theo chuẩn Karl Wiegers |
| **Phần I.4: Use Cases** | `use-case-generator`, `usecase_specification` | Bảng đặc tả Use Case 15 trường kinh điển Karl Wiegers |
| **Phần II.1: Conceptual ERD** | `conceptual-data-modeling`, `conceptual-ERD` | Bản vẽ Crow's Foot M:N trực tiếp không khóa ngoại |
| **Phần II.2: Logical ERD** | `logical-data-modeling`, `datamodel-document` | Bản vẽ 3NF chuẩn hóa và Từ điển dữ liệu Data Dictionary |
| **Phần II.3: Database Design** | `datamodel-document` | Sơ đồ Physical Schema và Bảng mô tả Table Descriptions |
| **Phần III: Functional Requirements** | `functional-requirements`, `api-specification` | Khung bảng FR 14 dòng x 4 cột và OpenAPI Contract `.yaml` |

---

## 5. Hướng Dẫn Vận Hành Tự Động Hóa Với Python (`generate_srs_docx.py`)

Kỹ năng này trang bị sẵn bộ công cụ tự động hóa mạnh mẽ bằng Python, sử dụng thư viện `python-docx` kết hợp xử lý XML trực tiếp để đảm bảo file Word kết xuất đạt chất lượng xuất bản cao nhất.

### 5.1. Vị Trí Script Python
`.agent/skills/srs-document/scripts/generate_srs_docx.py`

### 5.2. Lệnh Thực Thi Dòng Lệnh Cơ Bản
```bash
# Tạo file mẫu SRS mặc định chuẩn FA25
python3 ".agent/skills/srs-document/scripts/generate_srs_docx.py" \
  --output "SWP391_SRS_Document_Final.docx" \
  --project-name "Cafeteria Ordering System" \
  --semester "– Hanoi, Fall 2025 –"
```

### 5.3. Tích Hợp Lập Trình (Python API)
Bạn có thể nhập lớp `SRSDocumentBuilder` vào mã Python của bất kỳ sub-agent nào để tạo tài liệu SRS động từ dữ liệu JSON:

```python
from generate_srs_docx import SRSDocumentBuilder, get_sample_fa25_data

# Khởi tạo builder
builder = SRSDocumentBuilder(
    project_name="VeggieLife - Chay Thực Dưỡng",
    semester="– Hanoi, Fall 2025 –",
    assets_dir="path/to/assets"
)

# Xây dựng từng phần
builder.build_cover_page()
builder.build_section_1_overview(...)
builder.build_section_2_high_level_design(...)
builder.build_section_3_functional_requirements(...)

# Lưu tài liệu Word
builder.save("VeggieLife_SRS_Document.docx")
```

---

## 6. Bảng Kiểm Thẩm Định Chất Lượng SRS (Quality Gate Checklist)

Trước khi đóng gói tài liệu SRS để nộp cho Giảng viên hướng dẫn hoặc Hội đồng bảo vệ SWP391, hãy đối soát 10 tiêu chuẩn sau:

- [ ] **QG-01 (Mục lục FA25):** Đảm bảo đủ 100% các mục từ I.1 đến III mà không có bất kỳ mục nào bị thiếu hoặc đặt sai cấp tiêu đề.
- [ ] **QG-02 (Anti-AI Slop):** Đã xóa sạch 100% emoji, icon cảm xúc và callout card lòe loẹt.
- [ ] **QG-03 (Màu sắc chuẩn):** Tiêu đề chính trang bìa và Heading 1 mang đúng màu đỏ thẩm `#C00000`; Heading 3 mang màu xanh Navy `#1F4D78`.
- [ ] **QG-04 (Màu nền bảng):** Table 0 (Business Rules) mang màu nền xám `#E7E6E6`; Tables 1, 2, 3, 4, 5 mang màu nền hồng đào `#FFE8E1`.
- [ ] **QG-05 (Chống lỗi phân trang):** 100% các dòng trong mọi bảng đều có thuộc tính `cantSplit` và các dòng tiêu đề có `tblHeader`.
- [ ] **QG-06 (Sơ đồ làn bơi):** Mục I.2 có đủ các sơ đồ Swimlane phân làn rõ ràng giữa người dùng, nhân viên và hệ thống.
- [ ] **QG-07 (Ma trận phân quyền):** Mục I.5.3 có bảng ma trận phân quyền chi tiết xuống cấp Screen Activity kèm danh sách giải thích các vai trò bên dưới.
- [ ] **QG-08 (Chuẩn ERD):** Mục II.1 là Conceptual ERD (M:N trực tiếp, không FK); Mục II.2 là Logical ERD (3NF, phân rã bảng trung gian, hiển thị PK/FK).
- [ ] **QG-09 (Mô tả bảng CSDL):** Mục II.3.b có đủ danh mục bảng với 3 thành tố: Mục đích bảng, Primary keys và Foreign keys.
- [ ] **QG-10 (Đặc tả Functional Requirements):** Mỗi Function ở Phần III bắt buộc có đủ 4 trường: `Function trigger`, `Function description`, `Screen layout`, và `Function Details` (bao gồm cả Normal cases và Abnormal cases).
