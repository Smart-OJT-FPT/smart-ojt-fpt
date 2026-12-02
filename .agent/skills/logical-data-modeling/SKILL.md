---
name: logical-data-modeling
description: Chuẩn hóa quy trình thiết kế Mô hình Dữ liệu Mức Logic (Logical Data Model / Relational 3NF) theo chuẩn Crow's Foot Notation từ Admin_Logical_Data_Model.drawio. Quy chuẩn bao gồm: phong cách thiết kế tối giản đen trắng, cấu tạo bảng Swimlane 2 cột liền nét, cấm tuyệt đối đưa kiểu dữ liệu vào bảng trên sơ đồ Draw.io/SVG (cột 2 chỉ hiển thị tên thuộc tính, kiểu dữ liệu đưa vào Data Dictionary 6 cột), phân rã bắt buộc quan hệ Nhiều - Nhiều (M:N) thành Bảng Trung Gian (Junction Table) với khóa chính tổ hợp (PK, FK), gom cụm 100% Khóa Ngoại (FK) lên đầu, triệt tiêu 100% giao cắt đường quan hệ (Zero Crossings) bằng ma trận lưới và hành lang định tuyến (Routing Corridors/Perimeter Routing), cấm tuyệt đối huy hiệu "UK" và viền ngang nội bộ, cùng bộ mã Python tự động xuất bản Draw.io XML và Word Specification chuẩn fomatdocument. Kích hoạt khi cần phân tích domain, chuyển dịch từ Conceptual sang Logical, thiết kế CSDL quan hệ 3NF, hoặc lập tài liệu SRS Data Dictionary.
---

# Skill: Logical Data Modeling (Relational 3NF & Crow's Foot Standard)

Kỹ năng này chuẩn hóa toàn diện phương pháp luận kỹ thuật phần mềm, quy chuẩn thiết kế cơ sở dữ liệu quan hệ bậc ba (Third Normal Form - 3NF), và công cụ tự động hóa để xây dựng **Mô hình Dữ liệu Mức Logic (Logical Data Model - LDM)** theo chuẩn ký hiệu **Crow's Foot Notation** và chuẩn đặc tả tài liệu công nghiệp **ISO/IEC 11179**, **IEEE 830 / ISO/IEC/IEEE 29148:2018**, kết hợp khuôn mẫu học thuật kinh điển của **Karl Wiegers (Process Impact)**, được đúc kết trực tiếp từ bản vẽ mẫu chuẩn mực `Admin_Logical_Data_Model.drawio`.

---

## 1. Bản Chất & Các Bước Chuyển Dịch Từ Conceptual Sang Logical Data Model

### 1.1. Mục Tiêu Cốt Lõi Của Tầng Logic
Mô hình dữ liệu logic là bước chuyển giao sống còn từ các khái niệm nghiệp vụ thuần túy (Conceptual Data Model) sang cấu trúc quan hệ chặt chẽ sẵn sàng cho việc lập trình Backend và tạo bảng Database (Physical Schema):
1. **Chuẩn hóa quan hệ (Normalization):** Đưa toàn bộ các thực thể về dạng chuẩn 3NF:
   - **1NF (First Normal Form):** Loại bỏ toàn bộ mảng lặp (repeating groups), mỗi thuộc tính chỉ chứa một giá trị nguyên tử (atomic value).
   - **2NF (Second Normal Form):** Loại bỏ phụ thuộc một phần (partial functional dependency) vào khóa chính tổ hợp; mọi thuộc tính không khóa phải phụ thuộc vào toàn bộ khóa chính.
   - **3NF (Third Normal Form):** Loại bỏ phụ thuộc bắc cầu (transitive functional dependency); không có thuộc tính không khóa nào phụ thuộc vào một thuộc tính không khóa khác.
2. **Xác định toàn vẹn tham chiếu (Referential Integrity):** Xác định rõ ràng Khóa chính (`PK`), Khóa ngoại (`FK`), Khóa chính tổ hợp (`PK, FK`), và luật quan hệ Crow's Foot (`1:1`, `1:N`).
3. **Định kiểu dữ liệu Logic (Logical Data Types):** Gắn kiểu dữ liệu tiêu chuẩn công nghiệp (`INT`, `BIGINT`, `VARCHAR(n)`, `NVARCHAR(n)`, `DECIMAL(p,s)`, `BIT`, `DATETIME2(7)`) trong tài liệu từ điển dữ liệu (Data Dictionary 6 cột). **LƯU Ý:** Kiểu dữ liệu KHÔNG hiển thị trên các ô bảng của sơ đồ Draw.io / SVG để đảm bảo tính trực quan và tránh quá tải thông tin.

### 1.2. Bảng So Sánh 3 Tầng Mô Hình Dữ Liệu
| Đặc Tính Kỹ Thuật | Conceptual Data Model (Mức Quan Niệm) | Logical Data Model (Mức Logic - Chuẩn Hiện Tại) | Physical Data Model (Mức Vật Lý) |
| :--- | :--- | :--- | :--- |
| **Mục đích** | Bắt trọn miền tri thức nghiệp vụ (Domain Concepts) | Thiết kế cấu trúc bảng quan hệ chuẩn 3NF | Tối ưu hóa lưu trữ trên RDBMS cụ thể (SQL Server, PostgreSQL) |
| **Ký hiệu quan hệ** | Crow's Foot thuần túy hoặc Chen | **Crow's Foot thuần túy (Pure Crow's Foot)** | Đường nối kèm ràng buộc `ON DELETE CASCADE` |
| **Quan hệ Nhiều - Nhiều ($M:N$)** | **Được phép giữ nguyên** trực tiếp giữa 2 entity | **CẤM TUYỆT ĐỐI**: Bắt buộc phân rã thành Bảng Trung Gian | Bảng trung gian vật lý kèm chỉ mục (Index, Foreign Keys) |
| **Khóa chính / Khóa ngoại** | Chỉ hiển thị thuộc tính định danh sơ cấp (nếu có) | **Xác định đầy đủ `PK`, `FK`, Composite `PK, FK`** | Khóa vật lý (`PRIMARY KEY`, `FOREIGN KEY`, `CLUSTERED INDEX`) |
| **Giao cắt đường nối** | Cố gắng hạn chế | **TUYỆT ĐỐI KHÔNG CẮT NHAU (Zero Crossings)** | Cho phép cầu nhảy tùy DBMS |
| **Kiểu dữ liệu** | Không có hoặc kiểu trừu tượng (`Text`, `Number`) | **Đặc tả trong tài liệu Từ điển Dữ liệu (Word/Markdown)**; **TRÊN SƠ ĐỒ DRAW.IO/SVG CẤM BỎ KIỂU DỮ LIỆU VÀO BẢNG** (Chỉ hiển thị Tên thuộc tính) | Kiểu dữ liệu vật lý chi tiết, Storage Engine, Collation |

---

## 2. Cấu Tạo Bảng Thực Thể & Phong Cách Thiết Kế Chuẩn (Visual & Structural Architecture)

Được trích xuất trực tiếp từ kiến trúc hình học của `Admin_Logical_Data_Model.drawio`:

```
┌──────────────────────────────────────────────┐
│ [-]                 EntityName               │  <- Header: Nền trắng, in đậm, căn giữa (cao 30px)
├────────┬─────────────────────────────────────┤  <- Đường kẻ ngang phân cách Header (#000000)
│   PK   │  <u>PrimaryKeyAttribute</u>        │  <- Thuộc tính PK: In đậm & GẠCH CHÂN
├────────┼─────────────────────────────────────┤  <- ĐƯỜNG KẺ NGANG ĐEN DƯỚI PK (#000000) (Cao 1.5px)
│   FK   │  ForeignKeyAttribute1               │  <- Thuộc tính FK: Regular, KHÔNG gạch chân
│   FK   │  ForeignKeyAttribute2               │  <- Toàn bộ FK gom cụm lên đầu!
│        │  RegularAttribute1                  │  <- Cột Key để trống (&nbsp;), KHÔNG có viền ngang
│        │  RegularAttribute2                  │     phân cách giữa các dòng thường!
│        │  RegularAttribute3                  │
│        │  Created_At                         │  <- Nhóm trường kiểm toán (Audit fields)
│        │  Updated_At                         │     luôn nằm ở cuối bảng
└────────┴─────────────────────────────────────┘
    ▲                    ▲
    │                    │
    └──── Cột Key        └──── Cột Tên Thuộc Tính
          (Rộng 44px)          (Rộng 226px, padding-left: 8px)
          
    [ ĐƯỜNG PHÂN CÁCH DỌC ĐEN XUYÊN SUỐT 1.5px (#000000) ]
```

### 2.1. Phong Cách Thiết Kế Tối Giản Đen Trắng (Black & White Minimalist Standard)
1. **Bảng màu:**
   - Nền thùng chứa và ô dữ liệu: Màu trắng tinh khiết (`fillColor=#ffffff`).
   - Đường viền và phân cách: Đen đơn sắc (`strokeColor=#000000; strokeWidth=1.5; rounded=0;`).
   - Màu chữ: Đen tuyền (`fontColor=#000000`).
   - **Tuyệt đối không sử dụng:** Màu nền xanh/vàng/đỏ/cam, dải màu gradient, bóng đổ (`shadow=0`), góc bo tròn mềm (`rounded=0`).
2. **Kích thước tiêu chuẩn hình học:**
   - Chiều rộng bảng chuẩn: `270px` (`TABLE_WIDTH = 270`).
   - Chiều cao dòng Header: `30px` (`HEADER_HEIGHT = 30`).
   - Chiều cao mỗi dòng thuộc tính: `26px` (`ROW_HEIGHT = 26`).
   - Nút thu gọn Header: Bắt buộc bật `collapsible=1` để sinh nút `[-]` ở góc trái Header.

### 2.2. Cấu Tạo Bảng Thực Thể Swimlane 2 Cột Liền Nét
Bảng được xây dựng dựa trên Draw.io Swimlane (`childLayout=stackLayout; horizontalStack=0`), bên trong mỗi hàng là một thẻ HTML `<table>` 2 cột nhúng trực tiếp:
1. **Đường phân cách dọc xuyên suốt (Vertical Column Divider):**
   - Cột 1 (Key Badge) có chiều rộng cố định **`44px`** (`width:44px; min-width:44px; max-width:44px;`).
   - Đường kẻ dọc đen `1.5px solid #000000` (`border-right:1.5px solid #000000;`) chạy liên tục 100% từ đáy Header đến đáy bảng.
   - Để chống hiện tượng đứt khúc (gãy nét), bắt buộc dùng `border-collapse:collapse;` và chèn ký tự `&nbsp;` vào các ô badge trống.
2. **Đường phân cách ngang dưới PK (Horizontal PK Divider):**
   - Một đường kẻ ngang đen `1.5px solid #000000` (`border-bottom:1.5px solid #000000;`) cắt ngang trọn vẹn cả 2 cột của bảng.
   - Đường này được áp dụng **chính xác ở cạnh đáy của dòng PK cuối cùng** (nếu là bảng trung gian có khóa tổ hợp, nó nằm ở đáy dòng `PK, FK` thứ 2).
   - Đường phân cách dọc và đường phân cách ngang giao cắt vuông góc tạo dấu thập phân chia ranh giới tuyệt đối giữa khối định danh và khối thuộc tính mô tả.
3. **Không có viền ngang giữa các dòng dữ liệu thường (No Inner Row Borders):**
   - Bên dưới đường kẻ ngang PK, toàn bộ các dòng `FK` và thuộc tính thường đều đặt `border-bottom:none;`.
   - Nền trắng thông suốt, **tuyệt đối cấm các nét đứt mờ hay đường kẻ xám `#eee` giữa từng hàng**.
4. **Định dạng văn bản thuộc tính:**
   - **Thuộc tính PK:** Bắt buộc **IN ĐẬM** và **GẠCH CHÂN** (`<b><u>Admin_ID</u></b>`).
   - **Thuộc tính FK:** Chữ thường (regular), không gạch chân (`Reporter_User_ID`).
   - **Huy hiệu Key:** In hoa đậm, căn giữa (`<b>PK</b>`, `<b>FK</b>`, `<b>PK, FK</b>`).
5. **Cột Tên Thuộc Tính Tuyệt Đối KHÔNG Chứa Kiểu Dữ Liệu (No Data Types in Diagram Rows):**
   - Cột 2 (Rộng 226px) **CHỈ chứa duy nhất TÊN THUỘC TÍNH** (`Attribute_Name`, ví dụ: `Admin_ID`, `Email`, `Role`, `Created_At`).
   - **CẤM TUYỆT ĐỐI** ghép thêm kiểu dữ liệu vào ô dòng trên sơ đồ Draw.io / SVG (như `Admin_ID INT`, `Email VARCHAR(150)`, `Created_At DATETIME2(7)`).
   - *Lý do:* Kiểu dữ liệu logic (`INT`, `VARCHAR(150)`, `DATETIME2(7)`...) được đặc tả chuyên sâu trong Từ điển Dữ liệu (Data Dictionary 6 cột) của tài liệu Word/SRS. Việc đưa kiểu dữ liệu vào ô sơ đồ Draw.io/SVG sẽ gây quá tải thị giác, tràn ô chữ, và phá vỡ tính cô đọng trực quan của LDM.

### 2.3. Quy Tắc Gom Cụm 100% Khóa Ngoại (`FK`) Lên Đầu (FK Top-Grouping Rule)
> [!IMPORTANT]
> **Toàn bộ các thuộc tính Khóa Ngoại (`FK`) BẮT BUỘC phải được gom cụm đưa lên nhóm thuộc tính đầu tiên, đặt ngay bên dưới đường kẻ ngang của PK (trước tất cả các thuộc tính thông thường).**

Trật tự sắp xếp thuộc tính trong mỗi bảng thực thể tuân thủ phân tầng 3 cấp:
1. **Cấp 1 - PK (Primary Key Group):** Nằm ở đỉnh bảng, in đậm và gạch chân (`<u>PK</u>`). Phía dưới dòng PK cuối cùng là đường kẻ ngang đen `#000000`. (Nếu là bảng trung gian có khóa tổ hợp, các dòng `PK, FK` nằm liên tiếp ở trên cùng).
2. **Cấp 2 - All FKs (Foreign Keys Group):** Gom 100% các trường khóa ngoại tham chiếu (`Parent_ID`, `Admin_ID`, `User_ID`, `Category_ID`...) nằm ngay dưới đường kẻ ngang PK. Tuyệt đối KHÔNG để các trường `FK` nằm rải rác hoặc xen kẽ giữa các trường dữ liệu mô tả thường.
3. **Cấp 3 - Regular Attributes & Audit:** Các trường dữ liệu nghiệp vụ thông thường (Tên, Email, Mô tả, Trạng thái, Điểm số, Số lượng...), và kết thúc bằng bộ đôi trường kiểm toán hệ thống (`Created_At`, `Updated_At`).

### 2.4. Quy Chuẩn Nhãn Quan Hệ Tiếng Anh (Relationship Verb Label Sizing)
1. **Kích thước font chữ to rõ (13pt Bold):** Toàn bộ nhãn động từ thể hiện mối quan hệ giữa 2 entity (ví dụ: `monitors`, `governs`, `adjudicates`, `regulates`, `applied in`, `writes audit logs`, `reports user`, `flags recipe`...) bắt buộc phải sử dụng **cỡ chữ 13pt in đậm** (`fontSize=13; fontStyle=1; fontFamily=Helvetica;`).
2. **Khối nhãn rõ nét (High-Contrast Badge):** Nhãn chữ được đặt trong khung viền nền trắng (`labelBackgroundColor=#ffffff`) viền đen `#000000`, đảm bảo người đọc có thể bao quát toàn bộ luồng quan hệ từ xa mà không cần zoom sâu vào từng cạnh.

---

## 3. Danh Mục Các Thứ BẮT BUỘC KHÔNG ĐƯỢC CÓ Trong Logical Data Modeling

> [!CAUTION]
> **BỘ 11 ĐIỀU CẤM TUYỆT ĐỐI (NEGATIVE CONSTRAINTS & ANTI-PATTERNS)**  
> Mọi bản vẽ hoặc tài liệu vi phạm bất kỳ điều nào dưới đây đều bị coi là lỗi kiến trúc nghiêm trọng và không vượt qua vòng nghiệm thu.

| STT | Thành Phần Bị Cấm | Mô Tả Lỗi Sai / Dạng Vi Phạm | Cách Khắc Phục Chuẩn Mực |
| :---: | :--- | :--- | :--- |
| **1** | **CẤM huy hiệu `UK` hoặc `FK, UK`** | Sử dụng badge `UK` (Unique Key) trên sơ đồ Draw.io hoặc trong cột Keys của tài liệu Word. | Cột Keys chỉ được chứa: `PK`, `FK`, `PK, FK` hoặc để trống. Tính Unique được chuyển thành ràng buộc `UNIQUE CONSTRAINT` / `UNIQUE INDEX` trong tài liệu đặc tả. |
| **2** | **CẤM quan hệ Nhiều - Nhiều ($M:N$) trực tiếp** | Để đường nối nhiều-nhiều trực tiếp giữa 2 thực thể ở mức Logical. | Bắt buộc tách thêm 1 Bảng Trung Gian (Junction Table) với khóa chính tổ hợp `PK, FK` và 2 quan hệ $1:N$. |
| **3** | **CẤM hình thoi Chen notation** | Sử dụng khối hình thoi biểu diễn quan hệ (Chen Notation). | Chỉ dùng đường nối trực giao liền nét với ký hiệu chân chim Crow's Foot ở 2 đầu. |
| **4** | **CẤM viền ngang giữa các dòng dữ liệu thường** | Vẽ đường kẻ ngang viền bảng giữa các thuộc tính thông thường bên trong bảng thực thể. | Toàn bộ dòng FK và thuộc tính thường nằm trên nền trắng thông suốt (`border-bottom:none;`). Chỉ duy nhất dòng PK cuối cùng có viền đáy đen 1.5px. |
| **5** | **CẤM để FK nằm rải rác lộn xộn** | Đặt thuộc tính `FK` xen kẽ giữa các trường mô tả (ví dụ đặt `Author_ID` dưới trường `Title`, `Description`). | Bắt buộc gom cụm 100% thuộc tính `FK` lên đầu bảng, đặt ngay dưới đường kẻ ngang PK. |
| **6** | **CẤM đường chéo tự do / đường cong lượn** | Sử dụng đường chéo góc tự do, đường xiên hoặc đường cong spline (`edgeStyle=entityRelationEdgeStyle` lượn sóng) cắt xéo mặt bảng. | 100% đường nối phải là đường trực giao vuông góc (`edgeStyle=orthogonalEdgeStyle; rounded=0;`). |
| **7** | **CẤM xung đột từ khóa hệ thống SQL** | Đặt tên thuộc tính trùng từ khóa dành riêng của RDBMS (`TIMESTAMP`, `USER`, `ORDER`, `GROUP`, `TABLE`). | Đổi tên chuẩn hóa: `Logged_At` (thay vì `TIMESTAMP`), `Admin_ID` / `User_ID` (thay vì `USER`), `Order_Record_ID` (thay vì `ORDER`). |
| **8** | **CẤM đưa kiểu dữ liệu vào bảng trên sơ đồ Draw.io / SVG** | Nhồi nhét kiểu dữ liệu (`INT`, `VARCHAR(150)`, `DATETIME2`...) vào dòng thuộc tính trong bảng thực thể trên sơ đồ thị giác. | **Cột 2 trên sơ đồ chỉ hiển thị TÊN THUỘC TÍNH (`Attribute_Name`)**. Toàn bộ kiểu dữ liệu được tách riêng vào bảng Data Dictionary 6 cột trong tài liệu Word/SRS. |
| **9** | **CẤM kiểu dữ liệu vật lý đặc thù nền tảng** | Hiển thị các kiểu dữ liệu nội bộ đặc thù của DBMS cụ thể trên sơ đồ (`serial`, `oid`, `rowversion`, `geometry`) làm loãng tính logic. | Dùng kiểu dữ liệu Logic chuẩn công nghiệp (`INT`, `BIGINT`, `VARCHAR(n)`, `DECIMAL(p,s)`, `BIT`, `DATETIME2(7)`). |
| **10** | **CẤM văn phong AI slop & Icon Emoji** | Dùng icon emoji (🔑, ❌, ✅, ⚠️, 👤), hộp callout màu mè kiểu web marketing. | Giữ nguyên phong cách học thuật, bảng biểu 6 cột sắc sảo, viền bảng nét đơn 1.5pt/0.75pt, font Arial/Times New Roman. |
| **11** | **CẤM vi phạm dạng chuẩn 1NF, 2NF, 3NF** | Lưu trữ danh sách phân tách bằng dấu phẩy trong 1 cột (vi phạm 1NF); thuộc tính phụ thuộc một phần vào PK tổ hợp (vi phạm 2NF); thuộc tính tính toán phụ thuộc bắc cầu (vi phạm 3NF). | Tách thành các thực thể phụ thuộc riêng biệt, tính toán runtime qua query/view. |

---

## 4. Nguyên Tắc Tuyệt Đối KHÔNG CẮT 2 ĐƯỜNG RELATIONSHIP (Zero Crossings Architecture)

> [!IMPORTANT]
> **TIÊU CHUẨN ĐỒ THỊ PHẲNG (PLANAR ROUTING STANDARD)**  
> Trừ trường hợp cấu trúc đồ thị toán học phi phẳng bất khả kháng (Non-planar Kuratowski Subgraphs $K_5$ hoặc $K_{3,3}$), **TUYỆT ĐỐI KHÔNG ĐỂ 2 ĐƯỜNG QUAN HỆ CẮT NHAU TRÊN SƠ ĐỒ LOGICAL DATA MODEL**.

Trong `Admin_Logical_Data_Model.drawio`, toàn bộ 18 mối quan hệ kết nối giữa 16 thực thể đạt **tỷ lệ 0% giao cắt (Zero Crossings)** nhờ sự kết hợp chặt chẽ của 4 kỹ thuật hình học sau:

### 4.1. Kỹ Thuật Khung Lưới Ma Trận (Matrix Grid 4x4) & Hub-and-Spoke
Toàn bộ 16 thực thể được phân bố trên một ma trận lưới gồm 4 Cột x 4 Hàng với tọa độ hình học xác định:
- **Cột X (Chiều rộng 270px, khoảng cách cột 250px):**
  - Cột 1: `x = 80`
  - Cột 2: `x = 600` (80 + 270 + 250 = 600)
  - Cột 3: `x = 1120` (600 + 270 + 250 = 1120)
  - Cột 4: `x = 1640` (1120 + 270 + 250 = 1640)
- **Hàng Y (Khoảng cách hàng 120px - 180px):**
  - Hàng 1: `y = 80` (Cụm Infrastructure & AI Config: `SystemMaintenance`, `AIQuotaLogs`, `AIFeedbackLogs`, `AIGroundTruths`)
  - Hàng 2: `y = 580` (Cụm Core Admin Hub: `AuditLogs`, **`AdminUsers` (Hub trung tâm)**, `DietarySchools`, `ENumberDictionary`)
  - Hàng 3: `y = 1100` (Cụm Operations & Queues: `UserAppeals`, `ReviewQueues`, `RecipeCategories`, **`DietarySchool_ENumbers` (Junction Table)**)
  - Hàng 4: `y = 1580` (Cụm End-User Entities & Content: `TargetUsers`, `ViolationReports`, `Recipes`, `Comments`)

Thực thể điều phối trung tâm (`AdminUsers` tại Cột 2, Hàng 2) đóng vai trò Hub trung tâm phát tỏa ra các hướng (Spokes) mà không chồng chéo lên nhau.

```
       [SystemMaintenance]      [AIQuotaLogs]        [AIFeedbackLogs]      [AIGroundTruths]
            (Col 1, Row 1)       (Col 2, Row 1)       (Col 3, Row 1)        (Col 4, Row 1)
                  ▲                    ▲                                          ▲
                  │ [Corridor y=490]   │ (Trực tiếp)                              │ [Corridor y=440]
                  │                    │                                          │
       [AuditLogs] <────── [AdminUsers (CENTER HUB)] ─────────────────────────────┘
      (Col 1, Row 2)       (Col 2, Row 2) ──────> [DietarySchools] ──┐
                  │                    │          (Col 3, Row 2)      │
                  │ [Corridor y=1000]  │                              │ [Corridor x=1515]
                  ▼                    ▼                              ▼
        [UserAppeals]          [ReviewQueues]       [RecipeCategories]    [DietarySchool_ENumbers]
       (Col 1, Row 3)          (Col 2, Row 3)       (Col 3, Row 3)        (Col 4, Row 3 - Junction)
            ▲                         │                     │                     ▲
            │                         ▼                     ▼                     │
       [TargetUsers] <───── [ViolationReports] ────>   [Recipes] ────────>   [Comments]
       (Col 1, Row 4)       (Col 2, Row 4)          (Col 3, Row 4)        (Col 4, Row 4)
                                      │                                           ▲
                                      └───────────────────────────────────────────┘
                                                [Perimeter Corridor y=2050]
```

### 4.2. Kỹ Thuật Hành Lang Định Tuyến Ngang/Dọc (Routing Corridors)
Thay vì nối thẳng chéo góc giữa các thực thể ở xa, sơ đồ sử dụng các dải đất trống (hành lang) giữa các hàng và cột để dẫn dây tín hiệu:
1. **Hành lang ngang giữa Hàng 1 và Hàng 2 (Khoảng y từ 400 đến 550):**
   - Tuyến 1: `edge_adm_maint` chạy lên từ `AdminUsers`, rẽ trái theo hành lang ở cao độ **`y = 490`** để tới `SystemMaintenance`.
   - Tuyến 2: `edge_adm_ground` chạy lên từ `AdminUsers`, rẽ phải theo hành lang ở cao độ **`y = 440`** để tới `AIGroundTruths`.
   - **Nguyên lý chống cắt:** Vì `y = 440` lệch cao độ với `y = 490` (chênh lệch 50px), hai đường dây chạy song song hoàn hảo trong hành lang mà **không bao giờ giao nhau**.
2. **Hành lang ngang giữa Hàng 2 và Hàng 3 (Khoảng y từ 980 đến 1080):**
   - Tuyến 1: `edge_adm_appeal` rẽ trái theo cao độ **`y = 1000`** tới `UserAppeals`.
   - Tuyến 2: `edge_adm_cat` rẽ phải theo cao độ **`y = 1040`** tới `RecipeCategories`.
   - **Nguyên lý chống cắt:** Chênh lệch cao độ 40px giữa 2 tuyến song song trong cùng hành lang.
3. **Hành lang dọc giữa Cột 3 và Cột 4 (`x = 1515`):**
   - Tuyến `edge_diet_diet_enumber`: Thực thể `DietarySchools` (Cột 3) xuất phát từ hông phải (`x = 1390`), đi vào hành lang dọc **`x = 1515`**, chạy thẳng đứng xuống từ `y = 740` đến `y = 1180`, rồi rẽ phải cắm vào hông trái của `DietarySchool_ENumbers` (Cột 4). Đường dây hoàn toàn nằm ngoài không gian của các bảng khác.

### 4.3. Kỹ Thuật Định Tuyến Chu Vi Đáy (Perimeter Routing)
Khi 2 thực thể ở xa cần kết nối nhưng bị cản trở bởi các thực thể và đường nối ở giữa:
- **Tình huống thực tế:** `ViolationReports` (Cột 2, Hàng 4) cần gắn cờ bình luận vi phạm trong bảng `Comments` (Cột 4, Hàng 4). Ở giữa hai bảng này là thực thể `Recipes` (Cột 3, Hàng 4) vốn đã có rất nhiều kết nối qua lại (`edge_violation_recipe`, `edge_cat_recipe`, `edge_recipe_comment`).
- **Giải pháp Định tuyến Chu vi:**
  - `edge_violation_comment` xuất phát từ cạnh đáy của `ViolationReports` (`exitX=0.8; exitY=1`).
  - Thả dây thẳng xuống dải chu vi tự do dưới đáy toàn bộ canvas ở cao độ **`y = 2050`** (bên dưới Hàng 4 có đáy là y=1948).
  - Chạy ngang suốt chiều dài mép đáy canvas từ `x = 816` sang `x = 1775`.
  - Từ `x = 1775`, bẻ góc vuông 90 độ đi thẳng lên cắm vào đáy của bảng `Comments` (`entryX=0.5; entryY=1`).
  - **Kết quả:** Triệt tiêu hoàn toàn khả năng cắt ngang qua thực thể `Recipes` và các đường nối trung gian.

### 4.4. Kỹ Thuật Phân Bổ Cổng Ra/Vào (Exit/Entry Port Offsetting)
Khi một thực thể trung tâm phát đi nhiều mối quan hệ (như `AdminUsers` phát đi 7 đường nối):
- **CẤM:** Không chụm toàn bộ các đường nối vào cùng một điểm góc hoặc giữa cạnh.
- **BẮT BUỘC:** Phân bổ các cổng kết nối theo tỷ lệ phần trăm:
  - Cạnh trên (`exitY=0`): `exitX=0.2` (luồng rẽ trái sang Maintenance), `exitX=0.5` (luồng đi thẳng lên QuotaLogs), `exitX=0.8` (luồng rẽ phải sang GroundTruths).
  - Cạnh đáy (`exitY=1`): `exitX=0.2` (luồng rẽ trái xuống UserAppeals), `exitX=0.5` (luồng đi thẳng xuống ReviewQueues), `exitX=0.8` (luồng rẽ phải xuống RecipeCategories).
  - Cạnh bên: `exitX=0; exitY=0.35` (luồng ngang sang AuditLogs), `exitX=1; exitY=0.35` (luồng ngang sang DietarySchools).

### 4.5. Xử Lý Trường Hợp Bất Khả Kháng (Non-Planar Graph Exception)
- Nếu cấu trúc quan hệ đồ thị nghiệp vụ phức tạp về mặt toán học chứng minh vi phạm định lý Kuratowski (chứa đồ thị con đồng phôi với đồ thị đầy đủ $K_5$ hoặc đồ thị 2 phía đầy đủ $K_{3,3}$):
  1. Ưu tiên 1: Tái bố trí vị trí các thực thể (đổi chỗ giữa các cột/hàng) để tìm kiếm phép trải phẳng.
  2. Ưu tiên 2: Sử dụng Định tuyến Chu vi (Perimeter Routing) vòng qua mép ngoài cùng (trái, phải, trên, dưới) của canvas.
  3. Biện pháp cuối cùng (Chỉ khi 1 và 2 không giải quyết được): Kích hoạt cầu nhảy bán nguyệt `lineJumps=1` trong thuộc tính `<mxGraphModel>` của Draw.io. Khi đó, đường đến sau sẽ nhảy cong hình bán nguyệt vượt qua đường đến trước, **tuyệt đối không để 2 đường cắt chéo dạng dấu thập `+`**.

---

## 5. Phân Rã Quan Hệ Nhiều - Nhiều ($M:N$) Thành Bảng Trung Gian (Junction Table Standard)

### 5.1. Nguyên Lý Kỹ Thuật Bắt Buộc
Trong mô hình cơ sở dữ liệu quan hệ (Codd's Relational Algebra), mối quan hệ Nhiều - Nhiều ($M:N$) **không thể cài đặt trực tiếp** vì:
- Bảng cha không thể chứa danh sách nhiều giá trị khóa ngoại trong một ô dữ liệu mà không vi phạm 1NF.
- Không thể áp đặt toàn vẹn tham chiếu `FOREIGN KEY` trực tiếp cho quan hệ đa trị.
- **Do đó, quy tắc vàng ở tầng Logic:**  
  $$\text{1 Quan hệ } M:N \text{ (Conceptual)} \Longrightarrow \text{1 Bảng Trung Gian} + \text{2 Quan hệ } 1:N \text{ (Logical)}$$

### 5.2. Cấu Trúc Bảng Trung Gian (Junction / Associative Table Structure)
Bảng trung gian bắt buộc phải tuân thủ nghiêm ngặt 4 quy tắc kiến trúc:
1. **Tên bảng trung gian:** Ghép tên 2 thực thể cha kèm dấu gạch dưới (ví dụ `DietarySchool_ENumbers`, `Recipe_Ingredients`, `User_Roles`).
2. **Khóa chính tổ hợp (Composite Primary Key):**
   - Khóa chính của bảng trung gian bao gồm 2 thuộc tính khóa ngoại tham chiếu đến khóa chính của 2 bảng cha.
   - Cả 2 thuộc tính này **đều phải mang huy hiệu `PK, FK`**.
   - Cả 2 thuộc tính này **đều phải được in đậm và gạch chân** (`<b><u>School_ID</u></b>`, `<b><u>Code</u></b>`).
3. **Đường kẻ ngang PK:**
   - Nằm **ngay bên dưới thuộc tính `PK, FK` thứ hai** (cắt ngang trọn vẹn cả 2 cột của bảng).
4. **Thuộc tính kết hợp (Associative Attributes):**
   - Bảng trung gian có thể mang các trường mô tả tính chất của mối quan hệ (ví dụ: `Restriction_Level`, `Exemption_Condition`, `Quantity`, `Assigned_At`). Các trường này là Regular Attributes, nằm dưới đường kẻ ngang PK.
5. **Hướng quan hệ Crow's Foot:**
   - Bảng cha 1 (1) [││─────────○⋔] ($N$) Bảng trung gian
   - Bảng cha 2 (1) [││─────────○⋔] ($N$) Bảng trung gian
   - **Ghi nhớ cốt lõi:** Bảng cha luôn là đầu "Một" (`ERmandOne`), Bảng trung gian luôn là đầu "Nhiều" (`ERzeroToMany` hoặc `ERoneToMany`). Tuyệt đối không có chiều ngược lại.

### 5.3. Case Study Thực Tế: Bóc Tách `DietarySchool_ENumbers` Từ File Bản Mẫu

Trong `Admin_Logical_Data_Model.drawio`:
- **Bên Conceptual:** Thực thể `DietarySchools` có quan hệ Nhiều - Nhiều ($M:N$) với `ENumberDictionary` (Một trường phái ăn kiêng cấm nhiều chất phụ gia E-number, và một chất E-number có thể bị cấm bởi nhiều trường phái ăn kiêng).
- **Bên Logical:** Phân rã thành bảng trung gian `DietarySchool_ENumbers`:

```xml
<!-- Thùng chứa Swimlane Bảng Trung Gian -->
<mxCell id="ent_diet_enumber" parent="1" style="fontColor=#000000;swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize=30;horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=1;marginBottom=0;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1.5;fontSize=12;fontFamily=Helvetica;" value="DietarySchool_ENumbers" vertex="1">
  <mxGeometry x="1640" y="1100" width="270" height="160" as="geometry" />
</mxCell>

<!-- Dòng 1: Khóa tổ hợp 1 (PK, FK) -->
<mxCell id="ent_diet_enumber_row_1" parent="ent_diet_enumber" style="text;html=1;..." value="&lt;table style=&quot;width:270px;...&quot;&gt;&lt;tr&gt;&lt;td style=&quot;width:44px; border-right:1.5px solid #000000; border-bottom:none;&quot;&gt;&lt;b&gt;PK, FK&lt;/b&gt;&lt;/td&gt;&lt;td style=&quot;width:226px; border-bottom:none;&quot;&gt;&lt;b&gt;&lt;u&gt;School_ID&lt;/u&gt;&lt;/b&gt;&lt;/td&gt;&lt;/tr&gt;&lt;/table&gt;" vertex="1">
  <mxGeometry x="0" y="30" width="270" height="26" as="geometry" />
</mxCell>

<!-- Dòng 2: Khóa tổ hợp 2 (PK, FK) - KÈM ĐƯỜNG KẺ NGANG 1.5px Ở ĐÁY -->
<mxCell id="ent_diet_enumber_row_2" parent="ent_diet_enumber" style="text;html=1;..." value="&lt;table style=&quot;width:270px;...&quot;&gt;&lt;tr&gt;&lt;td style=&quot;width:44px; border-right:1.5px solid #000000; border-bottom:1.5px solid #000000;&quot;&gt;&lt;b&gt;PK, FK&lt;/b&gt;&lt;/td&gt;&lt;td style=&quot;width:226px; border-bottom:1.5px solid #000000;&quot;&gt;&lt;b&gt;&lt;u&gt;Code&lt;/u&gt;&lt;/b&gt;&lt;/td&gt;&lt;/tr&gt;&lt;/table&gt;" vertex="1">
  <mxGeometry x="0" y="56" width="270" height="26" as="geometry" />
</mxCell>

<!-- Dòng 3 & 4: Thuộc tính kết hợp (Associative Attributes) -->
<mxCell id="ent_diet_enumber_row_3" parent="ent_diet_enumber" style="text;html=1;..." value="...Restriction_Level..." vertex="1">
  <mxGeometry x="0" y="82" width="270" height="26" as="geometry" />
</mxCell>
<mxCell id="ent_diet_enumber_row_4" parent="ent_diet_enumber" style="text;html=1;..." value="...Exemption_Condition..." vertex="1">
  <mxGeometry x="0" y="108" width="270" height="26" as="geometry" />
</mxCell>
```

---

## 6. Chuẩn Hóa Thuộc Tính Quốc Tế (ISO/IEC 11179 & SQL Best Practices)

Toàn bộ thuộc tính trong mô hình dữ liệu Logic phải được chuẩn hóa theo các nguyên tắc sau:

| Quy chuẩn | Quy tắc chi tiết | Ví dụ Chuẩn Hóa | Ví dụ Cấm / Sai Lệch |
| :--- | :--- | :--- | :--- |
| **Quy tắc Vị ngữ Boolean** | Thuộc tính kiểu boolean/BIT bắt buộc có tiền tố động từ vị ngữ `Is_`, `Has_`, `Requires_`, `Can_`. | `Is_Active`, `Is_Verified`, `Requires_Allium_Free` | `Active`, `Verified_Badge`, `Avoid_Allium` |
| **Trật tự Danh từ & Tính từ** | Tính từ bổ nghĩa đứng TRƯỚC danh từ chính theo ngữ pháp tiếng Anh. | `Average_Rating`, `Total_Amount`, `Primary_Phone` | `Rating_Average`, `Amount_Total` |
| **Bỏ số nhiều trước số lượng** | Danh từ đứng trước các từ chỉ số lượng (`Count`, `Size`) dùng dạng số ít theo ISO/IEC 11179. | `Upvote_Count`, `Comment_Count`, `Item_Count` | `Upvotes_Count`, `Comments_Count` |
| **Khử xung đột từ khóa hệ thống** | Tuyệt đối không dùng các từ khóa dành riêng của SQL Server (`TIMESTAMP`, `USER`, `ORDER`, `GROUP`, `TABLE`). | `Logged_At`, `Admin_ID`, `Order_Record_ID` | `Timestamp` (trùng kiểu binary `ROWVERSION`), `User` |
| **Hậu tố thời gian chuẩn** | Thuộc tính thời điểm (DATETIME2) dùng hậu tố `_At` thay vì `_Time` để tránh nhầm với kiểu `TIME`. | `Created_At`, `Starts_At`, `Resolved_At` | `Create_Time`, `Start_Time` |
| **Khử rò rỉ công nghệ (Decoupling)**| Không gắn tên hãng công nghệ hoặc định dạng tệp tạm vào tên thuộc tính CSDL. | `Vector_Point_ID`, `Is_Exported_For_Training` | `Qdrant_Point_ID`, `Is_Exported_To_JSONL` |
| **Bộ thuộc tính Audit bắt buộc** | Mọi bảng nghiệp vụ chính phải có các trường kiểm soát vòng đời và truy vết bảo mật. | `Created_At`, `Updated_At`, `Deleted_At`, `Last_Login_IP` | Thiếu dấu vết kiểm toán |

---

## 7. Quy Chuẩn Tài Liệu Đặc Tả Word 6 Cột Chuẩn SRS (`fomatdocument`)

Tài liệu Word đặc tả từ điển dữ liệu (Data Dictionary) Logic phải tuân thủ nghiêm ngặt chuẩn học thuật của Karl Wiegers và IEEE 830:

### 7.1. Cấu Trúc Bảng 6 Cột Tiêu Chuẩn

```
┌──────────────────┬──────────────┬──────────┬─────────────┬───────────────────┬──────────────────────────────────────────┐
│  Attribute Name  │  Data Type   │   Keys   │ Nullability │  Default / Check  │           Business Description           │
├──────────────────┼──────────────┼──────────┼─────────────┼───────────────────┼──────────────────────────────────────────┤
│ Admin_ID         │ INT          │    PK    │  NOT NULL   │ IDENTITY(1,1)     │ Mã định danh duy nhất tăng tự động.       │
│ Email            │ VARCHAR(150) │   None   │  NOT NULL   │ UNIQUE INDEX      │ Địa chỉ email đăng nhập quản trị viên.   │
│ Role             │ VARCHAR(20)  │   None   │  NOT NULL   │ CHECK IN(...)     │ Phân quyền: SUPER_ADMIN, MODERATOR...    │
│ Created_At       │ DATETIME2(7) │   None   │  NOT NULL   │ SYSDATETIME()     │ Thời điểm tạo bản ghi hệ thống.          │
├──────────────────┼──────────────┼──────────┼─────────────┼───────────────────┼──────────────────────────────────────────┤
│ School_ID        │ INT          │  PK, FK  │  NOT NULL   │ FK -> Schools     │ Khóa ngoại tham chiếu trường phái ăn kiêng│
│ Code             │ VARCHAR(20)  │  PK, FK  │  NOT NULL   │ FK -> ENumbers    │ Khóa ngoại tham chiếu mã số phụ gia E.   │
│ Restriction_Level│ VARCHAR(30)  │   None   │  NOT NULL   │ CHECK IN(...)     │ Mức độ cấm kỵ: STRICTLY_FORBIDDEN...     │
└──────────────────┴──────────────┴──────────┴─────────────┴───────────────────┴──────────────────────────────────────────┘
```

### 7.2. Quy Chuẩn Định Dạng Bảng (Table Formatting Rules)
1. **Đường viền bảng:** Viền bao ngoài nét đơn đậm `1.5pt` (`sz=12`), viền lưới ngăn cách bên trong nét đơn mảnh `0.75pt` (`sz=6`).
2. **Hàng tiêu đề (Header Row):** Phông `Arial`, Đậm, Cỡ chữ `9.5pt`, nền xám nhạt `#F2F2F2`, căn giữa. Bắt buộc có thuộc tính `tblHeader` (lặp lại khi qua trang) và `keep_with_next`.
3. **Các hàng dữ liệu (Data Rows):** Phông `Times New Roman`, Cỡ chữ `9.5pt`, giãn dòng 1.15. Thuộc tính `PK` và `PK, FK` in đậm. Cột 1, 2, 3 căn giữa; Cột 0, 4, 5 căn trái. Bắt buộc gắn cờ `cantSplit` để chống gãy hàng.
4. **Quy tắc bài trừ AI Slop:** 100% không emoji, không dùng khung màu mè kiểu web marketing.

---

## 8. Tiêu Chí Nghiệm Thu Chất Lượng Mô Hình Logic (Quality Gates Checklist)

Mọi sản phẩm Logical Data Model hoàn thiện bắt buộc phải vượt qua bộ 8 tiêu chí kiểm định:

1. **Phân rã 100% quan hệ $M:N$ thành Bảng Trung Gian:** Không còn bất kỳ quan hệ nhiều-nhiều trực tiếp nào; các bảng trung gian mang khóa chính tổ hợp `PK, FK` với 2 quan hệ $1:N$ từ bảng cha.
2. **Tuyệt đối 0% Giao Cắt Đường Quan Hệ (Zero Crossings):** Toàn bộ đường nối Crow's Foot được định tuyến trực giao qua các hành lang ngang/dọc (Corridors) và chu vi đáy (Perimeter Routing), không cắt chéo nhau.
3. **Tuyệt đối 0% huy hiệu `UK`:** Không có bất kỳ nhãn `UK` hay `FK, UK` nào trên sơ đồ Draw.io hoặc trong cột Keys của tài liệu Word; ràng buộc Unique được chuyển sang `UNIQUE CONSTRAINT`.
4. **Gom cụm 100% Khóa Ngoại (`FK`) lên đầu:** Toàn bộ thuộc tính FK phải được tập hợp ngay bên dưới đường kẻ ngang của PK (trước các thuộc tính thường), tuyệt đối không để FK xen kẽ giữa các trường dữ liệu thường.
5. **Đúng 100% Template Bảng Thực Thể Liền Nét & CẤM Kiểu Dữ Liệu Trong Sơ Đồ:**
   - Cấu trúc HTML Table đảm bảo 2 đường phân cách dọc (44px) và ngang (dưới PK) cắt chéo nhau liền nét tuyệt đối.
   - Thuộc tính PK được in đậm và gạch chân (`<b><u>PK</u></b>`).
   - Không có đường kẻ ngang giữa các dòng thường.
   - **Cột 2 chỉ chứa duy nhất TÊN THUỘC TÍNH (Attribute Name)**; 100% không chứa bất kỳ chuỗi kiểu dữ liệu nào (như `INT`, `VARCHAR`, `DATETIME2`...). Kiểu dữ liệu được lưu trữ chuẩn xác và đầy đủ trong tài liệu Word đặc tả 6 cột.
6. **Nhãn quan hệ to rõ (13pt Bold):** Động từ quan hệ tiếng Anh hiển thị cỡ chữ 13pt in đậm, có nhãn nền trắng viền đen rõ nét.
7. **Chuẩn hóa đặt tên ISO/IEC 11179:** Tiền tố boolean `Is_`, `Requires_`; danh từ số ít; không trùng từ khóa SQL Server (`Logged_At` thay cho `Timestamp`).
8. **Bộ ba Deliverables Đồng bộ & Syntax Validation:**
   - Sơ đồ `.drawio` mở chỉnh sửa được trên diagrams.net và parse thành công bằng `xml.etree.ElementTree`.
   - Bản vẽ vector `.svg` sắc nét phục vụ nhúng báo cáo.
   - Tài liệu Word `.docx` đặc tả 6 cột chuẩn `fomatdocument` mở mượt mà không cảnh báo format corruption.
