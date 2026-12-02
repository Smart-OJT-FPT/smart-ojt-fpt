---
name: swimlane-diagram
description: Thiết kế và chuẩn hóa Sơ đồ Làn bơi (Swimlane Diagrams / Cross-Functional Activity Diagrams) theo chuẩn UML 2.0 / UML 2.5 (O'Reilly Learning UML 2.0 - Chương 3) và Draw.io Container, tích hợp trọn bộ ký hiệu nâng cao (Flow Final, Fork, Join, Send Signal, Accept Event, Time Event, Call Activity, Object Node, Merge), quy chuẩn chống chồng chéo đường nối, nguyên tắc cô đọng nội dung, khoảng thở hình thoi >= 54px, và tự động hóa xuất tệp Draw.io XML cùng SVG vector.
---

# Skill: Draw.io Swimlane Diagram Generator (UML 2.0 / UML 2.5 Standard)
> **Căn cứ học thuật:** Dựa trên cấu trúc lý thuyết kinh điển từ giáo trình *O'Reilly: Learning UML 2.0 (Chương 3: Modeling System Workflows: Activity Diagrams)* kết hợp hệ thống hình khối container trực giao chuẩn của *Draw.io (diagrams.net)*.

---

## 1. Mục Tiêu & Triết Lý Cốt Lõi (Core Principles)

Skill này thiết lập các nguyên tắc công nghệ, thuật toán hình học và quy chuẩn đồ họa tối cao để tạo ra các sơ đồ Làn bơi (Swimlane Diagrams / Cross-Functional Process Flows) chất lượng chuyên gia, phục vụ báo cáo đồ án phần mềm (SWP391/Capstone), kiến trúc hệ thống doanh nghiệp, và hồ sơ phân tích nghiệp vụ (BABOK v3 / Karl Wiegers):

1. **Nguyên tắc Bất biến về Ký hiệu & Ngữ nghĩa (Semantic & Symbol Invariance Principle):**
   * **CẤM TUYỆT ĐỐI:** Khi tối ưu hóa bố cục thẩm mỹ hoặc gỡ lỗi đường nối (chống đè mũi tên, chống cắt xuyên node), **KHÔNG ĐƯỢC PHÉP xóa bỏ, hạ cấp (downgrade) hoặc giản lược các ký hiệu chuyên biệt** (Fork, Join, Send Signal, Accept Event, Time Event, Call Activity, Object Node) thành các Action Box thông thường.
   * Mọi bài toán bố cục hình học BẮT BUỘC phải được giải quyết thông qua việc điều phối dải tọa độ $Y$ (Y-offset), căn chỉnh khoảng cách thông thủy (clearance), và tối ưu hóa cổng kết nối (port routing), tuyệt đối không đánh đổi ngữ nghĩa mô hình hóa chuẩn mực để lấy sự đơn giản của thuật toán.
2. **Phân biệt rành mạch Activity Final (`◎`) và Flow Final (`⊗`):**
   * **Activity Final Node (`◎`):** Đóng toàn bộ tiến trình workflow, mọi nhánh đang chạy và toàn bộ phiên hoạt động của hệ thống đều dừng lại (kết thúc thành công use case tổng thể).
   * **Flow Final Node (`⊗`):** Chỉ đóng nhánh rẽ cục bộ hiện tại (nhánh ngoại lệ, hủy thao tác, lỗi validate, hết quota, hoặc nhánh rẽ phụ kết thúc) mà **không làm dừng tiến trình chung hay phiên làm việc của người dùng**. Người dùng vẫn tiếp tục tương tác được với hệ thống.
3. **Mô hình hóa xử lý đồng thời bằng Fork & Join (`▬`):**
   * **Fork Node:** Tách một luồng đơn thành 2 hay nhiều luồng xử lý song song/bất đồng bộ độc lập (ví dụ: cập nhật CSDL đồng thời ghi cache Redis và kích hoạt tiến trình gửi email ngầm).
   * **Join Node:** Điểm đồng bộ hóa rào chắn (synchronization barrier), bắt buộc **tất cả các luồng song song phải hoàn tất** trước khi nhường quyền điều khiển cho bước tiếp theo.
4. **Phân tách luồng thông điệp bất đồng bộ bằng Send Signal (`>--`) & Accept Event (`--<`):**
   * **Send Signal Node:** Gửi thông điệp/tín hiệu bất đồng bộ ra hệ sinh thái bên ngoài (gửi email thông báo, bắn webhook, push notification, phát sự kiện lên Message Queue, gửi prompt tới AI API).
   * **Accept Event Node (Receive Signal):** Lắng nghe và tiếp nhận sự kiện kích hoạt từ bên ngoài (nhận callback/kết quả từ AI Gemini, nhận mã OTP từ SMS, nhận tọa độ GPS từ thiết bị di động, người dùng click thao tác).
5. **Kiểm soát thời gian bằng Time Event (`⧖`):**
   * Thể hiện độ trễ, khoảng thời gian chờ (delay đồng bộ CSDL 5s, timeout 15s kết nối AI, khóa tài khoản tạm thời 15 phút sau 5 lần nhập sai, chu kỳ làm mới hạn mức 24h).
6. **Đặc tả Use Case lồng nhau bằng Call Activity Action (`[===⋔]`):**
   * Ký hiệu chiếc chĩa ba (`⋔` Rake icon) ở góc dưới bên phải action biểu thị bước này gọi tới một Use Case con độc lập hoặc tiến trình chi tiết đã được mô hình hóa ở diagram khác (tương tự gọi hàm/thủ tục, ví dụ: `UC-AUTH-BMI`).
7. **Biểu diễn thực thể dữ liệu bằng Object Node (`[ Object [State] ]`):**
   * Khối chữ nhật góc vuông (`rounded=0`) phân biệt hoàn toàn với Action (góc bo tròn), biểu thị dữ liệu/vật phẩm luân chuyển và mang trạng thái cụ thể trong ngoặc vuông `[State]` (ví dụ: `User Token [JWT_Active]`, `Hồ sơ dinh dưỡng [Profile_Completed]`, `Tài khoản [Locked_Blacklisted]`).
8. **Quy chuẩn Decision Node (`◇`) & Merge Node (`◇`) theo UML 2.0 (Figure 3-6):**
   * **Decision Node (`◇`):** Hình thoi tinh giản kích thước $40 \times 32\text{px}$, **hoàn toàn để trống lòng bên trong (`value=""`)**. Tuyệt đối không nhồi chữ câu hỏi vào trong hình thoi. Mọi điều kiện rẽ nhánh (Guard Conditions) BẮT BUỘC phải đặt trên các đường nối đi ra, bọc trong dấu ngoặc vuông `[Điều kiện rẽ nhánh]`.
   * **Merge Node (`◇`):** Khi hai hoặc nhiều luồng điều kiện hội tụ lại thành một luồng trước khi chuyển sang bước tiếp theo hoặc kết thúc, BẮT BUỘC biểu diễn rõ ràng bằng khối Merge Node hình thoi rỗng ($40 \times 32\text{px}$) với nhiều đường vào và duy nhất 1 đường ra.
   * **Khoảng thở sau hình thoi (Breathing Room):** Sau mỗi khối hình thoi, bước nhảy cao độ tới node tiếp theo bên dưới phải duy trì khoảng cách thông thủy **$\ge 54\text{px}$** (thường từ $70\text{px} \dots 130\text{px}$) để tránh hiện tượng ngợp entity.
9. **Quy chuẩn Mũi tên chữ V hở chuẩn UML 2.0 Activity Diagram (`──>`):**
   * Theo chuẩn giáo trình *O'Reilly: Learning UML 2.0* (Hình 3-6, 3-9), mọi đường luồng điều khiển trong Activity Diagram phải sử dụng mũi tên chữ V hở (`endArrow=open;endSize=8;`), thay thế hoàn toàn mũi tên tam giác đặc màu đen (`classic`).
10. **Quy chuẩn Nhánh rẽ Fork & Join 2 bên song song đối xứng (Symmetric 2-Sided Parallel Layout):**
    * Khi phân nhánh đồng thời, thanh Fork ($200 \times 6\text{px}$) rẽ sang 2 nhánh ở 2 làn liền kề (ví dụ Làn 2 và Làn 3): Nhánh trái đi thẳng từ `bottom` xuống action cùng làn; Nhánh phải đi từ `bottom_right` rẽ ngang qua vách ngăn làn và đi thẳng xuống action làn bên cạnh. Cả 2 nhánh sau đó đổ về thanh Join ($200 \times 6\text{px}$) để đồng bộ.
11. **Nguyên tắc cách ly pha & so le cao độ (Phase Isolation & Staggered Row Sequencing):**
    * Khi luồng cần di chuyển ngang qua làn trung gian, tuyệt đối không đặt bất kỳ node nào ở làn trung gian tại cùng cao độ $Y$ đó để triệt tiêu 100% hiện tượng đường nối đâm xuyên qua thân node khác.
12. **Quy chuẩn UML 2.5 & Bảng màu Tối giản (Academic Minimalist B&W):**
    * Trắng - Đen chuẩn đồ án học thuật: `fillColor=#ffffff`, `strokeColor=#000000`, đường nét thanh thoát $1.2\text{px} - 1.4\text{px}$, không dùng màu mè lòe loẹt.
13. **Nguyên tắc Cô Đọng Hành Động (Action Conciseness & Anti-Overstuffing Principle):**
    * **CẤM NHỒI NHÉT CHỮ & CẤM CẮT QUÁ CỤT:** Activity Node là một đơn vị hành vi nguyên tử (Atomic Behavioral Step), cần đủ thông tin nhận diện ngữ cảnh nghiệp vụ nhưng không biến thành câu văn mô tả dài dòng.
    * Mỗi node chuẩn hóa ở khoảng **8 – 10 từ** (không cắt quá ít dưới 6 từ gây cụt ngủn, và không vượt quá 11 từ gây nhồi nhét).
    * Hiển thị tối ưu trên **2 dòng cân đối** ($\le 28$ ký tự/dòng, tổng $\le 65$ ký tự toàn node).
    * Tuyệt đối cấm đưa mã quy tắc nghiệp vụ (`BR-XXX`), thông số kỹ thuật nội bộ (`Gemini Flash`, `chuẩn WHO`), câu văn thông báo UI dài dòng hoặc gộp nhiều hành vi vào một hộp Action. Mọi điều kiện rẽ nhánh phải đưa ra đường nối `[Guard]`.

---

## 2. Hệ Thống Ký Hiệu Hình Khối Chuẩn UML 2.0 / UML 2.5 Trên Draw.io

*(Căn cứ theo O'Reilly Learning UML 2.0 - Chapter 3)*

| Ký Hiệu UML 2.0 | Tên Phần Tử | Ý Nghĩa Nghiệp Vụ & Kỹ Thuật | Kích Thước | Style String Chuẩn Trên Draw.io | Thể Hiện Vector SVG |
| :---: | :--- | :--- | :--- | :--- | :--- |
| `●` | **Initial Node** | Điểm bắt đầu tiến trình workflow. | $24 \times 24$ px | `ellipse;fillColor=#000000;strokeColor=none;html=1;` | `<circle cx="..." cy="..." r="12" fill="#000000" />` |
| `[===]` | **Action Node** | Một bước công việc / hành động thực thi đơn lẻ (tự động ngắt dòng thông minh). | $230 \times 48$ px | `rounded=1;arcSize=40;whiteSpace=wrap;html=1;fontSize=11.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<rect rx="16" ry="16" fill="#ffffff" stroke="#000000" stroke-width="1.3" />` |
| `[===⋔]` | **Call Activity Action** | Bước gọi tới một Sub-Activity / Use Case con chi tiết (có biểu tượng chiếc chĩa ba `⋔`). | $230 \times 48$ px | `rounded=1;arcSize=40;whiteSpace=wrap;html=1;fontSize=11.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` + Child rake `⋔` | `<rect rx="16" ry="16" ... /><path d="M ... v 8 M ... h 10 v 4 ..." stroke="#000000" fill="none" />` |
| `◇` | **Decision Node** | Điểm rẽ nhánh có điều kiện. **Hình thoi rỗng (`value=""`), điều kiện đặt ngoài trên đường rẽ `[Guard]`.** | $40 \times 32$ px | `rhombus;whiteSpace=wrap;html=1;fontSize=10;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<polygon points="..." fill="#ffffff" stroke="#000000" stroke-width="1.3" />` |
| `◇` | **Merge Node** | Điểm gộp các nhánh rẽ điều kiện về làm một luồng tiếp diễn (nhiều vào, 1 ra). **Hình thoi rỗng (`value=""`).** | $40 \times 32$ px | `rhombus;whiteSpace=wrap;html=1;fontSize=10;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<polygon points="..." fill="#ffffff" stroke="#000000" stroke-width="1.3" />` |
| `▬` | **Fork Node** | Tách luồng điều khiển thành các luồng xử lý song song / đồng thời (2 bên đối xứng). | $200 \times 6$ px | `html=1;shape=rect;fillColor=#000000;strokeColor=none;rounded=0;` | `<rect width="200" height="6" rx="2" fill="#000000" />` |
| `▬` | **Join Node** | Rào chắn đồng bộ hóa: đợi tất cả các nhánh song song xong mới đi tiếp. | $200 \times 6$ px | `html=1;shape=rect;fillColor=#000000;strokeColor=none;rounded=0;` | `<rect width="200" height="6" rx="2" fill="#000000" />` |
| `>--` | **Send Signal** | Gửi tín hiệu / thông điệp bất đồng bộ ra bên ngoài (ngũ giác lồi sang phải). | $220 \times 46$ px | `html=1;shape=mxgraph.infographic.ribbonSimple;notch1=0;notch2=20;align=center;verticalAlign=middle;fontSize=10.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<polygon points="x,y x+w-16,y x+w,cy x+w-16,y+h x,y+h" fill="#ffffff" stroke="#000000" />` |
| `--<` | **Accept Event** | Chờ & tiếp nhận sự kiện kích hoạt từ bên ngoài (ngũ giác lõm bên trái). | $220 \times 46$ px | `html=1;shape=mxgraph.infographic.ribbonSimple;notch1=20;notch2=0;align=center;verticalAlign=middle;fontSize=10.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<polygon points="x,y x+w,y x+w,y+h x,y+h x+16,cy" fill="#ffffff" stroke="#000000" />` |
| `⧖` | **Time Event** | Sự kiện thời gian, đếm ngược timeout hoặc delay đồng bộ CSDL (đồng hồ cát). | $44 \times 48$ px | `shape=hourglass;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontSize=10;fontColor=#000000;fontFamily=Helvetica;strokeWidth=1.3;` | `<polygon points="top-left top-right center bottom-right bottom-left center" fill="#ffffff" stroke="#000000" />` |
| `[===]` | **Object Node** | Dữ liệu / Thực thể nghiệp vụ luân chuyển và mang trạng thái `[State]` (chữ nhật góc vuông). | $200 \times 44$ px | `rounded=0;whiteSpace=wrap;html=1;fontSize=11;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;` | `<rect x="..." y="..." width="..." height="..." fill="#ffffff" stroke="#000000" stroke-width="1.3" rx="0" ry="0" />` |
| `◎` | **Activity Final** | Kết thúc TOÀN BỘ tiến trình nghiệp vụ của use case (vòng tròn mắt bò). | $26 \times 26$ px | `ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;` | Outer `<circle r="13" fill="#ffffff" stroke="#000000" stroke-width="1.6" />` + Inner `<circle r="8" fill="#000000" />` |
| `⊗` | **Flow Final** | Chỉ kết thúc nhánh rẽ / ngoại lệ hiện tại, hệ thống & phiên vẫn hoạt động. | $26 \times 26$ px | `ellipse;whiteSpace=wrap;html=1;aspect=fixed;strokeColor=#000000;strokeWidth=1.5;fillColor=#ffffff;fontSize=15;fontStyle=1;fontColor=#000000;align=center;` (`&#10005;`) | `<circle r="13" fill="#ffffff" stroke="#000000" stroke-width="1.5" /><line x1="..." y1="..." x2="..." y2="..." stroke="#000000" stroke-width="1.5" /><line ... />` |
| `──>` | **Control Flow** | Mũi tên chữ V hở chuẩn UML 2.0 Activity Diagram, nền chữ trắng chống đè. | N/A | `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=open;endSize=8;strokeColor=#000000;strokeWidth=1.2;fontFamily=Helvetica;fontSize=10.5;labelBackgroundColor=#ffffff;` | `<path d="M ... L ... L ..." fill="none" stroke="#222222" stroke-width="1.3" marker-end="url(#arrow)" />` |

---

## 3. Kiến Trúc Container 4 Làn Trực Giao Chuẩn (4-Lane Pool Structure)

Trong Draw.io, mô hình Swimlane bắt buộc phải xây dựng theo kiến trúc lồng Container chuẩn (`childLayout=stackLayout`):

```xml
<!-- 1. Outer Pool Container -->
<mxCell id="pool_ID" value="[TICKET-ID] Tên Tiến Trình Nghiệp Vụ" 
        style="swimlane;html=1;childLayout=stackLayout;resizeParent=1;resizeParentMax=0;startSize=32;horizontal=1;horizontalStack=1;whiteSpace=wrap;fillColor=#f8f9fa;strokeColor=#333333;fontStyle=1;fontSize=13;fontFamily=Helvetica;fontColor=#000000;" 
        vertex="1" parent="1">
  <mxGeometry x="40" y="40" width="1120" height="1200" as="geometry" />
</mxCell>

<!-- 2. Four Child Swimlanes (280px width each) -->
<mxCell id="lane_0" value="Actor (Người Dùng)" style="swimlane;html=1;startSize=28;strokeColor=#666666;fillColor=#ffffff;fontStyle=1;fontSize=12;fontFamily=Helvetica;fontColor=#111111;collapsible=0;" vertex="1" parent="pool_ID">
  <mxGeometry x="0" y="32" width="280" height="1168" as="geometry" />
</mxCell>
<mxCell id="lane_1" value="React Frontend (Client)" style="swimlane;html=1;startSize=28;strokeColor=#666666;fillColor=#ffffff;fontStyle=1;fontSize=12;fontFamily=Helvetica;fontColor=#111111;collapsible=0;" vertex="1" parent="pool_ID">
  <mxGeometry x="280" y="32" width="280" height="1168" as="geometry" />
</mxCell>
<mxCell id="lane_2" value="ASP.NET Core Backend" style="swimlane;html=1;startSize=28;strokeColor=#666666;fillColor=#ffffff;fontStyle=1;fontSize=12;fontFamily=Helvetica;fontColor=#111111;collapsible=0;" vertex="1" parent="pool_ID">
  <mxGeometry x="560" y="32" width="280" height="1168" as="geometry" />
</mxCell>
<mxCell id="lane_3" value="External / AI / CSDL" style="swimlane;html=1;startSize=28;strokeColor=#666666;fillColor=#ffffff;fontStyle=1;fontSize=12;fontFamily=Helvetica;fontColor=#111111;collapsible=0;" vertex="1" parent="pool_ID">
  <mxGeometry x="840" y="32" width="280" height="1168" as="geometry" />
</mxCell>
```

---

## 4. Hướng Dẫn Vận Dụng Ký Hiệu Chuyên Sâu Vào Phần Mềm Thực Tế

### 4.1. Quy tắc sử dụng Flow Final (`⊗`) vs Activity Final (`◎`)
* **Dùng Flow Final (`⊗`):**
  * Khi người dùng bấm "Hủy" hoặc đóng popup modal.
  * Khi nhập sai thông tin validate và form hiển thị lỗi để người dùng sửa lại.
  * Khi khách hết quota câu hỏi AI và bị chặn không cho chat tiếp.
  * Khi Admin bấm khóa tài khoản nhưng vi phạm quy tắc cấm khóa Admin cuối cùng (`BR-ADM-USR-001`).
  $\rightarrow$ Trong tất cả các trường hợp này, **phiên làm việc vẫn sống**, chỉ có nhánh thao tác bị hủy.
* **Dùng Activity Final (`◎`):**
  * Khi luồng chính hoàn thành trọn vẹn: Tài khoản đã đăng ký thành công, đơn hàng đã tạo, bài viết đã được duyệt, dữ liệu đã lưu xong.

### 4.2. Quy tắc sử dụng Fork & Join (`▬`)
* **Dùng Fork & Join khi Backend thực thi các tác vụ song song không phụ thuộc kết quả lẫn nhau:**
  * **Ví dụ 1 (Kỷ luật tài khoản):** Sau khi ghi nhận trạng thái Khóa trong DB $\rightarrow$ Fork tách làm 2 nhánh:
    * Nhánh 1: Đưa Token JWT vào Redis Blacklist.
    * Nhánh 2 (Send Signal): Gửi email thông báo kỷ luật tới thành viên.
    * Join: Cả 2 nhánh hoàn tất $\rightarrow$ Trả kết quả thành công về Frontend UI.
  * **Ví dụ 2 (Đăng ký & Onboarding):** Sau khi xác thực OTP $\rightarrow$ Fork tách:
    * Nhánh 1: Tính toán tự động chỉ số BMI & TDEE từ thể trạng ban đầu.
    * Nhánh 2: Mã hóa mật khẩu và lưu bản ghi tài khoản vào SQL Database.
    * Join: Cả 2 luồng hoàn tất $\rightarrow$ Khởi tạo đối tượng `Hồ sơ dinh dưỡng [Profile_Completed]`.

### 4.2.1. Quy chuẩn định tuyến ngã rẽ Fork & gộp Join (Anti-Collision Routing Standard)
* **Quy chuẩn thoát khỏi Fork Node (`▬`):**
  * Tất cả các nhánh đồng thời phải xuất phát từ **mặt đáy** của thanh Fork (`exitX=0.25;exitY=1` cho nhánh thẳng trong làn, `exitX=0.75;exitY=1` / `bottom_right` cho nhánh rẽ sang làn kế bên).
  * **TUYỆT ĐỐI CẤM** cắm đường nối xuất phát từ đầu mút hẹp 6px (`exitX=1;exitY=0.5`) của thanh Fork, vì điều này tạo điểm gãy dị thường và khiến Draw.io tự động kéo đường nối đâm xuyên qua các node bên dưới.
* **Quy chuẩn đi vào Join Node (`▬`):**
  * Tất cả các nhánh đồng bộ phải đi vào **mặt trên** của thanh Join (`entryX=0.25;entryY=0` hoặc `entryX=0.75;entryY=0` / `top_right`).
  * **TUYỆT ĐỐI CẤM** đâm mũi tên ngang vào đầu mút hẹp 6px (`entryX=1;entryY=0.5`) của Join Node.
* **Quy chuẩn đi ra từ Node ngoại vi (Send Signal, Action) về Join:**
  * Node ở làn bên cạnh khi nối về Join phải thoát ra từ **mặt đáy** (`exitX=0.5;exitY=1`), hạ độ cao xuống hành lang an toàn bên dưới node, sau đó mới rẽ ngang 90 độ qua vách ngăn làn để đi vào mặt trên của thanh Join.
  * **TUYỆT ĐỐI CẤM** thoát ngang từ sườn node (`exitX=0`) sang Join khi Join ở cao độ thấp hơn, vì điều này khiến đường nối cắt ngang qua thân node hoặc chạy dọc đè lên vách ngăn làn bơi.

### 4.3. Quy chuẩn Decision Node & Merge Node theo UML 2.0 (O'Reilly Hình 3-6)
* **Khối Quyết định (Decision Node `◇`):**
  * **Kích thước tinh giản:** $40 \times 32\text{px}$.
  * **Ruột hình thoi hoàn toàn rỗng (`value=""`):** TUYỆT ĐỐI KHÔNG ghi câu hỏi, text hay mã nghiệp vụ bên trong hình thoi.
  * **Guard Conditions trên nhánh rẽ:** Điều kiện rẽ nhánh BẮT BUỘC đặt trên các đường nối đi ra, đóng mở ngoặc vuông chuẩn UML: e.g. `[Hợp lệ / Cho phép]`, `[Không hợp lệ]`, `[Email đã tồn tại]`.
  * **Đa cổng xuất:** Nhánh chính thoát cổng đáy `bottom`, nhánh phụ thoát cổng sườn `left` hoặc `right`.
  * **Khoảng thở chống ngợp (Breathing Room):** Node tiếp theo bên dưới hình thoi phải cách đáy hình thoi tối thiểu **$\ge 54\text{px}$** (bước nhảy $Y \ge 90\text{px} \dots 130\text{px}$).
* **Khối Gộp luồng (Merge Node `◇`):**
  * **Kích thước:** $40 \times 32\text{px}$, ruột rỗng (`value=""`).
  * **Mục đích:** Hội tụ hai hay nhiều nhánh rẽ điều kiện (ví dụ luồng chính và luồng xử lý ngoại lệ/chuyển giao an toàn) về lại làm một dòng điều khiển duy nhất trước khi bước sang hành động tiếp theo hoặc điểm kết thúc (Final Node).
  * **Đặc tính luồng:** Nhiều đường vào (vào từ đỉnh trên `top`, từ sườn trái `left` hoặc phải `right`), duy nhất một đường ra (`bottom`).

### 4.3.1. Quy chuẩn mô hình hóa chu trình Validation & Xác thực OTP (Validation Cycle Pattern)
* **Thách thức:** Khi Backend kiểm tra tính hợp lệ dữ liệu (Form input, mã OTP, token hết hạn), nếu bố trí node báo lỗi ngang hàng với Decision Node sẽ làm nhãn điều kiện `[Guard]` bị đè nghẹt vào vách ngăn và đường nối nhánh thành công đi xuống sẽ cắt ngang đường nối khác.
* **Quy chuẩn giải pháp chuẩn hóa:**
  1. **So le cao độ nhánh Lỗi:** Đặt Action hiển thị lỗi trên Frontend (Làn 1) ở cao độ thấp hơn Decision Node (Làn 2) ($Y_{\text{err}} \ge Y_{\text{dec}} + 45\text{px}$). Đường rẽ thoát từ sườn trái `exitX=0;exitY=0.5` của Decision Node và đâm thẳng vào đỉnh trên `entryX=0.5;entryY=0` của Action báo lỗi. Nhãn điều kiện lỗi `[Thông tin không hợp lệ]` nằm thoáng đãng trên đoạn ngang giữa 2 làn.
  2. **Đóng nhánh Lỗi bằng Flow Final (`⊗`):** Action báo lỗi đi thẳng xuống Flow Final (`⊗`) ngay trong Làn 1 ($Y_{\text{fin}} = Y_{\text{err}} + 75\text{px}$). Nhánh lỗi được đóng dứt điểm tại đây.
  3. **Hạ cao độ nhánh Thành công vượt qua đáy nhánh Lỗi:** Action tiếp theo của nhánh thành công trong Làn 2 (ví dụ: Sinh mã OTP, Tạo User Token) BẮT BUỘC phải đặt ở cao độ thấp hơn đáy của Flow Final nhánh lỗi ($Y_{\text{success}} \ge Y_{\text{fin}} + 35\text{px}$). Điều này tạo ra một hành lang thông thủy nằm ngang hoàn toàn trống giữa các làn, giúp đường điều khiển tiếp theo (ví dụ: gửi OTP từ Backend sang Actor) chạy ngang qua mà không bao giờ cắt xuyên qua bất kỳ node nào.

### 4.3.2. Quy chuẩn Đường Thoát Ngang Phẳng Tuyệt Đối từ Decision Node (Zero-Dip Horizontal Exit Law)
* **Hiện tượng lỗi thường gặp:** Đường nối đi ra từ cổng sườn của Decision Node (`exitX=0;exitY=0.5` hoặc `exitX=1;exitY=0.5`) không phải là đường thẳng nằm ngang mà bị "cụp xuống 1 nhịp" (bị gãy khúc đi xuống một đoạn ngắn vài pixel đến 28px rồi mới đi ngang sang làn khác).
* **Nguyên nhân gốc rễ:**
  1. Điểm uốn đầu tiên (`waypoint_1`) được gán tọa độ $Y$ không bằng với tâm hình thoi ($Y_{\text{center}}$), thường do tính toán nhầm offset canvas (bẫy cộng thừa 28px của lane header).
  2. Thuật toán định tuyến `orthogonalEdgeStyle` của Draw.io khi nhận thấy waypoint đầu tiên có cao độ $Y > Y_{\text{center}}$ sẽ tự động bẻ đường nối đi xuống theo phương thẳng đứng trước khi rẽ ngang, tạo thành nấc cụp rất mất thẩm mỹ.
* **Quy chuẩn khắc phục bất biến:**
  1. **Khóa cứng cao độ tâm tuyệt đối:** Điểm uốn đầu tiên của đường thoát sườn từ Decision Node **BẮT BUỘC PHẢI CÙNG CAO ĐỘ VỚI TÂM HÌNH THOI**:
     $$Y_{\text{waypoint\_1}} = Y_{\text{center}}(\text{Decision}) = Y_{\text{top}}(\text{Decision}) + \frac{h_{\text{decision}}}{2}$$
     *(Với Decision Node kích thước chuẩn $40 \times 32\text{px}$, $h=32\text{px} \Rightarrow Y_{\text{center}} = Y_{\text{top}} + 16\text{px}$)*.
  2. **Đoạn thoát ngang phẳng $180^\circ$:** Đoạn đường nối từ sườn Decision Node đi ra tới rãnh hành lang an toàn (Corridor hoặc Gutter) **BẮT BUỘC PHẢI LÀ ĐƯỜNG THẲNG BĂNG NẰM NGANG HOÀN HẢO** ($\Delta Y = 0$).
  3. **Bẻ góc vuông tại tim hành lang:** Chỉ khi đường nối đã chạm tới tọa độ $X$ của hành lang an toàn ($X_{\text{corridor}}$), đường nối mới được phép bẻ góc $90^\circ$ đi thẳng đứng dọc theo hành lang.
  4. **Quy tắc tính waypoint cho cổng thoát sườn:**
     * Thoát sườn trái (`exitX=0;exitY=0.5`): `waypoints=[(X_corridor, Y_center), (X_corridor, Y_target_entry_corridor)]`
     * Tuyệt đối không để waypoint đầu tiên có tọa độ $Y$ lệch dù chỉ $1\text{px}$ so với $Y_{\text{center}}$ của Decision Node!

### 4.4. Quy chuẩn Mũi tên chữ V hở UML 2.0 (Open Stick Arrowhead `──>`)
* **Khác biệt cốt lõi với Flowchart truyền thống:**
  * UML 2.0 / 2.5 Activity Diagram chuẩn học thuật (*O'Reilly Learning UML 2.0* - Figures 3-6, 3-9) **BẮT BUỘC dùng mũi tên chữ V hở (`open stick arrowhead`)**.
* **Đặc tả Style Draw.io XML:**
  * `endArrow=open;endSize=8;strokeColor=#000000;strokeWidth=1.2;labelBackgroundColor=#ffffff;`
* **Đặc tả SVG Vector:**
  * Marker định nghĩa trong `<defs>`:
    ```xml
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1.5 1.5 L 8 5 L 1.5 8.5" fill="none" stroke="#000000" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />
    </marker>
    ```

### 4.4.1. Quy chuẩn Triệt Tiêu Mũi Tên Ngược (Anti-Inverted Arrowhead Law)
* **Hiện tượng lỗi thường gặp:** Khi cắm đường nối vào cổng đỉnh của một node (`entryX=0.5;entryY=0`), đầu mũi tên bị quay ngược lên trời (`^`) thay vì đâm từ trên xuống dưới (`v`).
* **Nguyên nhân gốc rễ:**
  1. **Thiếu hành lang thông thủy phía trên đỉnh:** Điểm uốn cuối cùng (`waypoint_last`) trước khi cắm vào đỉnh node có cao độ $Y \ge Y_{\text{top\_target}}$ (ngang bằng hoặc nằm thấp hơn mặt trên của node đích). Trình render của Draw.io sẽ suy luận rằng đường nối đang tiếp cận từ dưới đi lên, dẫn đến việc vẽ mũi tên ngược hướng.
  2. **Bẫy cộng sai 28px:** Điểm uốn bị cộng nhầm 28px của lane header làm $Y_{\text{waypoint\_last}}$ bị kéo tụt xuống lòng node đích.
  3. **Góc tiếp cận không vuông góc:** Đường nối từ một node khác đi ngang đâm thẳng vào cổng đỉnh mà không có một đoạn hạ độ cao thẳng đứng ở phía trên.
* **Quy chuẩn khắc phục bất biến:**
  1. **Hành lang thông thủy đỉnh an toàn (Top Clearance Corridor):** Điểm uốn cuối cùng trước khi cắm vào cổng đỉnh (`entryX=0.5;entryY=0`) BẮT BUỘC phải nằm cao hơn mặt trên của node đích tối thiểu **$15\text{px} \dots 25\text{px}$**:
     $$Y_{\text{waypoint\_last}} \le Y_{\text{top\_target}} - 15\text{px}$$
  2. **Đoạn tiếp cận thẳng đứng thuần túy (Pure Vertical Inbound Segment):** Điểm uốn cuối cùng BẮT BUỘC phải có hoành độ trùng khớp hoàn toàn với hoành độ tâm của node đích:
     $$X_{\text{waypoint\_last}} = X_{\text{center\_target}}$$
     Đảm bảo đường nối luôn có một đoạn thẳng đứng đâm thẳng từ trên xuống vuông góc $90^\circ$ vào cổng đỉnh, triệt tiêu 100% nguy cơ đảo chiều mũi tên.
  3. **Công thức tính cao độ an toàn giữa 2 node liên tiếp:** Khi nối từ đáy node trước (`exitX=0.5;exitY=1`) sang đỉnh node sau ở làn khác hoặc sau điểm rẽ, cao độ điểm uốn ngang trung gian phải lấy trung điểm:
     $$Y_{\text{safe}} = \frac{Y_{\text{bottom\_prev}} + Y_{\text{top\_target}}}{2}$$
     Đảm bảo $Y_{\text{bottom\_prev}} < Y_{\text{safe}} < Y_{\text{top\_target}} - 15\text{px}$.

### 4.5. Quy chuẩn Mô tả Hành động Súc tích & Bộ Quy tắc Chống Nhồi Nhét Chữ (Action Conciseness & Anti-Overstuffing Standard)

#### 4.5.1. Triết lý & Bản chất của Activity Node trong UML 2.0
* **Bản chất:** Activity Node (Action) là một **đơn vị hành vi nguyên tử (Atomic Behavioral Step)** trong tiến trình nghiệp vụ, **TUYỆT ĐỐI KHÔNG PHẢI** là tài liệu đặc tả văn bản (SRS), không phải Use Case Specification, và không phải nơi giải thích chi tiết code hay thuật toán.
* **Mục đích:** Người xem (Giảng viên hướng dẫn, Hội đồng bảo vệ, Kỹ sư phần mềm, Product Owner) phải nắm bắt được ý nghĩa hành động chỉ trong **1 giây** lướt nhìn. Nếu một node bị nhồi nhét quá nhiều chữ, người xem sẽ bị ngợp thị giác (cognitive overload), mất tập trung vào luồng điều khiển chính và làm hỏng tính chuyên nghiệp của sơ đồ.

#### 4.5.2. Công thức Ngữ pháp Chuẩn (Standard Grammar Formula)
Mọi Action Box, Send Signal, Accept Event BẮT BUỘC tuân theo cấu trúc ngữ pháp mệnh lệnh chủ động:
$$\text{[Số thứ tự]}. \text{ [Động từ hành động mạnh]} + \text{[Đối tượng / Tân ngữ ngắn gọn]}$$
*(Active Verb + Concise Object)*

* **Các Động từ hành động mạnh khuyên dùng:**
  * *Actor / Frontend:* `Nhập`, `Chọn`, `Bấm`, `Gửi`, `Hiển thị`, `Điều hướng`, `Tải lên`, `Xác nhận`.
  * *Backend:* `Kiểm tra`, `Xác thực`, `Khởi tạo`, `Tính toán`, `Gán`, `Mã hóa`, `Gửi`, `Trả về`.
  * *Database / External:* `Lưu`, `Truy vấn`, `Cập nhật`, `Xóa`, `Đồng bộ`, `Trích xuất`.

#### 4.5.3. Ngân sách Từ & Ký tự Chuẩn Hóa (Standard 8–10 Words Budget)
* **Số từ lý tưởng:** Chuẩn hóa ở khoảng **8 – 10 từ** cho 1 Action node (CẤM cắt quá cụt $< 6$ từ gây mất ngữ cảnh nghiệp vụ, và CẤM nhồi nhét $> 11$ từ gây tràn hộp).
* **Số dòng hiển thị:** Hiển thị cân đối trên **2 dòng** (mỗi dòng khoảng 4 – 5 từ, $\le 26 – 28$ ký tự/dòng). Tuyệt đối cấm nhảy sang dòng thứ 3 hay thứ 4.
* **Số ký tự:** Tổng chiều dài văn bản toàn bộ node $\le 60 – 68$ ký tự.

#### 4.5.4. Bộ 6 Điều CẤM Nhồi Nhét (The 6 Anti-Overstuffing Commandments)
1. **CẤM nhồi mã Quy tắc nghiệp vụ (Business Rule IDs) vào Action:**
   * ❌ *Sai:* `14. Kiểm tra dữ liệu Form đăng ký (BR-AUTH-001 & BR-USR-AUTH-02)`
   * ✅ *Đúng (8-10 từ):* `14. Kiểm tra dữ liệu đăng ký tài khoản thành viên mới`
   * *Lý do:* Bản thân động từ "Kiểm tra dữ liệu đăng ký" đã thể hiện nghiệp vụ. Mã `BR-XXX` chỉ thuộc về tài liệu văn bản Word SRS / Use Case Specification.
2. **CẤM nhồi thông số kỹ thuật chi tiết & thuật toán (Technical Specs & Algorithms):**
   * ❌ *Sai:* `6d. Chọn [Hỏi AI Chatbot] (≤ 5 câu, Gemini Flash)`
   * ✅ *Đúng (8-10 từ):* `6d. Gửi câu hỏi tư vấn thực đơn tới Chatbot AI`
   * ❌ *Sai:* `20a. Tính toán tự động BMI, BMR & TDEE theo chuẩn WHO`
   * ✅ *Đúng (8-10 từ):* `20a. Tính toán tự động chỉ số thể trạng BMI và TDEE`
   * ❌ *Sai:* `7. Backend sinh OrderID duy nhất, tính tiền & ký số bảo mật HMAC-SHA256`
   * ✅ *Đúng (8-10 từ):* `7. Khởi tạo đơn hàng thanh toán và ký số bảo mật`
3. **CẤM bê nguyên văn câu thông báo / UI Modal Text vào nhãn:**
   * ❌ *Sai:* `11c. Thông báo: Đã tiếp nhận báo cáo, bài viết đã được tạm ẩn để Admin duyệt`
   * ✅ *Đúng (8-10 từ):* `11c. Hiển thị thông báo tiếp nhận báo cáo và tạm ẩn bài`
   * ❌ *Sai:* `14a. Hiển thị thông báo: Giao dịch lỗi, mời kiểm tra lại số dư hoặc thử lại`
   * ✅ *Đúng (8-10 từ):* `14a. Hiển thị thông báo giao dịch thất bại và hướng dẫn xử lý`
   * ❌ *Sai:* `2. Hiển thị Bảng so sánh đặc quyền: Free vs VIP (AI, Vision, IoT)`
   * ✅ *Đúng (8-10 từ):* `2. Hiển thị bảng so sánh đặc quyền gói tài khoản VIP`
4. **CẤM gộp nhiều hành vi độc lập vào cùng một Node (Action Bundling):**
   * ❌ *Sai:* `5a. Sinh Embeddings nạp tài liệu vào Vector DB; Hiệu chỉnh nhãn phụ gia Open Food Facts`
   * ✅ *Đúng:* Tách làm 2 bước tuần tự hoặc song song (Fork/Join): `5a1. Sinh vector embeddings nạp vào cơ sở dữ liệu tri thức` và `5a2. Cập nhật nhãn phụ gia thực phẩm thuần chay`.
   * ❌ *Sai:* `11b. Tự động ẨN BÀI TỨC THÌ khỏi bảng tin, gán cờ [Reported] & đẩy vào Review Queue`
   * ✅ *Đúng (8-10 từ):* `11b. Tạm ẩn bài viết vi phạm và đưa vào hàng đợi duyệt`
5. **CẤM dùng từ ngữ thừa, văn phong AI dài dòng (AI Fluff & Filler Words):**
   * ❌ *Cấm các tiền tố rườm rà:* "Tiến hành thực hiện việc...", "Hệ thống tự động xử lý...", "Bắt đầu khởi chạy quy trình...", "Thực hiện kiểm tra xem xét...".
   * ✅ *Thay bằng động từ trực diện:* "Kiểm tra...", "Xác thực...", "Lưu...", "Gửi...".
6. **CẤM đưa điều kiện rẽ nhánh hoặc trạng thái dữ liệu vào tên Action:**
   * Điều kiện rẽ nhánh BẮT BUỘC thuộc về **Guard Condition (`[Điều kiện]`)** đặt trên đường nối đi ra từ Decision Node (`◇`), KHÔNG BAO GIỜ đặt tên action là "Kiểm tra nếu đúng thì...".
   * Trạng thái thực thể dữ liệu BẮT BUỘC đặt trong **Object Node (`[ Object [State] ]`)**, không mô tả lê thê trong Action.

#### 4.5.5. Bảng Đối Chiếu Chuẩn Hóa Nhãn Hành Động (Before vs. After Reference Table)

| STT | ❌ Nhãn Bị Nhồi Nhét / Lan Man (AI Overstuffed) | ✅ Nhãn Chuẩn Hóa (8 – 10 Từ Chuẩn UML 2.0) | Số Từ | Số Dòng | Phân Loại Lỗi Ban Đầu |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | `14. Kiểm tra dữ liệu Form đăng ký<br>(BR-AUTH-001 & BR-USR-AUTH-02)` | `14. Kiểm tra dữ liệu đăng ký tài khoản thành viên mới` | 10 từ | 2 dòng | Nhồi mã Business Rule |
| 2 | `15. Sinh mã OTP 6 số (BR-USR-AUTH-01)<br>& gửi qua Email/SMS` | `15. Sinh mã xác thực OTP và gửi qua tin nhắn SMS` | 10 từ | 2 dòng | Nhồi mã BR & tham số |
| 3 | `17. Kiểm tra mã OTP & đối soát<br>thời hạn hiệu lực (BR-USR-AUTH-01)` | `17. Xác thực mã OTP và kiểm tra thời hạn hiệu lực` | 10 từ | 2 dòng | Văn phong rườm rà + mã BR |
| 4 | `6d. Chọn [Hỏi AI Chatbot]<br>(≤ 5 câu, Gemini Flash)` | `6d. Gửi câu hỏi tư vấn thực đơn tới Chatbot AI` | 9 từ | 2 dòng | Nhồi thông số quota & model |
| 5 | `10. Hiển thị kết quả tương ứng &<br>đếm ngược số lượt dùng thử` | `10. Hiển thị kết quả tra cứu và số lượt dùng còn lại` | 10 từ | 2 dòng | Lan man, nhiều liên từ |
| 6 | `20a. Tính toán tự động BMI,<br>BMR & TDEE theo chuẩn WHO` | `20a. Tính toán tự động chỉ số thể trạng BMI và TDEE` | 9 từ | 2 dòng | Nhồi tiêu chuẩn thuật toán |
| 7 | `20b. Mã hóa mật khẩu &<br>lưu bản ghi vào SQL DB` | `20b. Mã hóa mật khẩu và lưu thông tin vào cơ sở dữ liệu` | 10 từ | 2 dòng | Chi tiết cài đặt SQL DB thừa |
| 8 | `11b. Tự động ẨN BÀI TỨC THÌ khỏi bảng tin,<br>gán cờ [Reported] & đẩy vào Review Queue` | `11b. Tạm ẩn bài viết vi phạm và đưa vào hàng đợi duyệt` | 9 từ | 2 dòng | Gộp 3 hành động + từ đệm |
| 9 | `11c. Thông báo: Đã tiếp nhận báo cáo,<br>bài viết đã được tạm ẩn để Admin duyệt` | `11c. Hiển thị thông báo tiếp nhận báo cáo và tạm ẩn bài` | 10 từ | 2 dòng | Bê nguyên câu thông báo UI |
| 10 | `3. Token Tracker Middleware tổng hợp dữ liệu,<br>bật cảnh báo nếu chạm 80% ngân sách (/ngày)` | `3. Theo dõi hạn mức ngân sách tiêu thụ Token AI hàng ngày` | 10 từ | 2 dòng | Nhồi middleware + điều kiện |
| 11 | `11. Cổng thanh toán xử lý trừ tiền an toàn<br>(chuẩn bảo mật thẻ quốc tế PCI-DSS)` | `11. Xử lý thanh toán thẻ an toàn qua cổng giao dịch` | 10 từ | 2 dòng | Nhồi chuẩn bảo mật PCI-DSS |
| 12 | `9b. HappyCow API: Lấy thông tin quán chay,<br>thực đơn món ăn, địa chỉ & tọa độ (Lat, Long)` | `9b. Tra cứu thông tin thực đơn và tọa độ quán chay` | 9 từ | 2 dòng | Bê danh sách thuộc tính API |

---

## 5. Thuật Toán Tọa Độ & Định Tuyến Trực Giao Chống Xung Đột

### 5.1. Bộ Quy Chuẩn Phòng Chống Lỗi Kỹ Thuật (Critical Error Prevention Rules)

1. **Nguyên Tắc Độc Quyền Tọa Độ Làn (Unique Lane-Y Assignment) - Triệt Tiêu Chồng Lấn Node:**
   * **CẤM TUYỆT ĐỐI:** Không bao giờ được đặt hai node trong cùng một làn bơi có tọa độ $Y$ trùng nhau hoặc có khoảng $[y_{\text{top}}, y_{\text{bottom}}]$ giao nhau.
   * **Quy chuẩn khoảng cách cùng làn:** Hai node liên tiếp trong cùng một làn phải có khoảng cách thông thủy $\Delta Y_{\text{gap}} \ge 25\text{px} \dots 50\text{px}$ ($y_{\text{next}} \ge y_{\text{prev}} + h_{\text{prev}} + 25\text{px}$).
   * **Xử lý các nhánh rẽ đối kháng (Success vs Failure):**
     * **Cách 1 (Ưu tiên):** Phân bổ 2 nhánh sang 2 làn khác nhau.
     * **Cách 2 (So le cao độ - Staggered Y):** Nếu 2 nhánh bắt buộc phải đi qua cùng một làn, nhánh phụ/kết thúc (Flow Final `⊗`) phải được đặt ở cao độ $Y$ phía trên và đóng lại hoàn toàn, sau đó luồng chính mới được bắt đầu ở khoảng cao độ $Y$ phía dưới ($y_{\text{main}} \ge y_{\text{flow\_final}} + 60\text{px}$).

2. **Nguyên Tắc Hành Lang Trắng Trực Giao (Anti-Node-Slicing White-Space Corridor):**
   * **CẤM TUYỆT ĐỐI:** Đường nối (edge) từ Node A sang Node B không bao giờ được phép đi xuyên qua lòng (inner core) của bất kỳ Node C nào khác nằm ở giữa.
   * **Thiết lập hành lang trắng chuyển làn:** Khi đường nối cần đi ngang từ Làn $L_1$ sang Làn $L_2$ ($|L_1 - L_2| \ge 1$):
     * Tại độ cao $Y$ mà đường nối chạy ngang, **tuyệt đối không được bố trí bất kỳ node nào** trên tất cả các làn trung gian cũng như làn đích.
     * Nếu Node A ở Làn 0 cần nối tới Node B ở Làn 1, và ở Làn 1 đã có Node C cùng cao độ với Node A:
       * Node A **BẮT BUỘC** phải đi xuống theo chiều dọc (`exit_pos="bottom"`) để vượt qua khỏi đáy của Node C ($Y > y_{\text{bottom}}(C) + 20\text{px}$), sau đó mới rẽ ngang 90 độ vào làn 1 và đâm xuống Node B.
   * **Cơ chế Nắn Cổng Kết Nối (Port Clamping):**
     * Khi node đích ở cao độ thấp hơn node nguồn ($y_{\text{target}} > y_{\text{source}} + 15\text{px}$), nếu làn đích nằm về phía phải của làn nguồn, cổng vào không được chọn sườn `right` (tránh đường nối vòng qua phải rồi đâm xuyên lòng node từ phải sang trái). Cổng vào tự động chuyển thành `top` hoặc `left`.

3. **Quy Chuẩn Khoảng Hở An Toàn Thanh Fork & Join (Fork/Join Clearance $\ge 35\text{px} \dots 50\text{px}$):**
   * **Trước thanh Fork:** Hành động phía trước đi vào thanh Fork phải duy trì khoảng hở thông thủy tối thiểu $\ge 35\text{px} \dots 45\text{px}$ ($y_{\text{fork}} \ge y_{\text{action}} + h_{\text{action}} + 35\text{px}$). Tuyệt đối không để khoảng cách $10\text{px} \dots 15\text{px}$ làm mũi tên bị đè bẹp dí vào thanh đồng bộ.
   * **Sau thanh Fork:** Các action song song bên dưới phải cách mặt đáy thanh Fork tối thiểu $\ge 40\text{px} \dots 50\text{px}$ ($y_{\text{child}} \ge y_{\text{fork}} + h_{\text{fork}} + 40\text{px}$).
   * **Trước thanh Join:** Đáy của các action song song phải cách mặt trên thanh Join tối thiểu $\ge 45\text{px} \dots 60\text{px}$ ($y_{\text{join}} \ge \max(y_{\text{child}} + h_{\text{child}}) + 45\text{px}$).
   * **Sau thanh Join:** Action kế tiếp bên dưới phải cách đáy thanh Join tối thiểu $\ge 40\text{px} \dots 50\text{px}$ ($y_{\text{next}} \ge y_{\text{join}} + h_{\text{join}} + 40\text{px}$).

4. **Quy Chuẩn Chống Chồng Chéo Đường Mũi Tên & Trùng Lặp Nhãn:**
   * Không được để 2 đường nối chạy song song cách nhau dưới $20\text{px}$ hoặc đè lên nhau.
   * Nhãn điều kiện rẽ nhánh `[Guard Condition]` phải được đặt trên đường nối trong khoảng trống rộng rãi, tuyệt đối không được đè lên đường biên của các Action/Object lân cận.
   * Đỉnh dưới của Decision Diamond (`◇`) cách đỉnh trên node tiếp theo bên dưới $\ge 65\text{px} \dots 90\text{px}$ để nhãn nhánh thẳng có đủ không gian hiển thị độc lập.

### 5.2. Các Định Luật Hình Học Nâng Cao Phòng Chống Rối Dây Toàn Diện (Advanced Geometric Routing Laws)

1. **Định Luật Tuyệt Đối Hóa Tọa Độ Điểm Uốn & Khắc Phục Bẫy 28px (Absolute Coordinates & Anti-28px-Trap Law):**
   * **Công thức ánh xạ tọa độ Canvas tuyệt đối chuẩn xác:**
     Trong kiến trúc Container Draw.io tiêu chuẩn (Pool ở $X=40, Y=40$, các Lane là con của Pool ở $Y_{\text{lane}}=32$, độ rộng mỗi lane $280\text{px}$):
     $$X_{\text{canvas}} = 40 + (\text{lane\_idx} \times 280) + X_{\text{rel}}$$
     $$Y_{\text{canvas}} = Y_{\text{pool}} + Y_{\text{lane}} + Y_{\text{rel}} = 40 + 32 + Y_{\text{rel}} = Y_{\text{rel}} + 72\text{px}$$
   * **CẢNH BÁO TỬ HUYỆT - BẪY CỘNG THỪA 28PX (The 28px Lane Header Trap):**
     * **CẤM TUYỆT ĐỐI** cộng thêm thuộc tính `startSize=28` của lane header vào tọa độ ($Y_{\text{rel}} + 100\text{px}$ là SAI LẦM NGHIÊM TRỌNG).
     * *Lý do kỹ thuật:* Thuộc tính `startSize=28` của Lane trong Draw.io chỉ dùng để render dải màu tiêu đề của lane, hoàn toàn KHÔNG làm dời gốc tọa độ $(0, 0)$ của không gian con bên trong lane.
     * *Hậu quả tai hại nếu cộng sai $+100\text{px}$:*
       1. Điểm uốn đầu tiên của Decision Node bị lệch xuống dưới $28\text{px}$, khiến Draw.io tự động bẻ đường nối đi xuống một nhịp rồi mới rẽ ngang (**gây lỗi đường ra Decision bị cụp xuống 1 nhịp**).
       2. Điểm uốn trước khi cắm vào đỉnh node bị thụt sâu xuống $28\text{px}$ lọt vào lòng node đích, khiến Draw.io hiểu đường nối đi từ dưới lên và **vẽ mũi tên quay ngược lên trời (`^`)**.
   * **Nguyên tắc vàng:** Mọi điểm uốn thủ công truyền vào tham số `waypoints=[(x, y), ...]` của hàm `add_edge()` **BẮT BUỘC** phải tính theo công thức chuẩn:
     $$Y_{\text{waypoint}} = Y_{\text{rel}} + 72\text{px}$$

2. **Định Luật Hành Lang Thông Thủy & Rãnh Kép Phân Làn An Toàn (Corridors & Dual-Gutter Safety Law):**
   * **Vùng cấm (Forbidden Spine):** Các trục tâm node $X = 180$ (Làn 0), $460$ (Làn 1), $740$ (Làn 2), $1020$ (Làn 3) là **VÙNG CẤM ĐI ĐƯỜNG DỌC DÀI QUA**, chỉ cho phép đường nối thẳng đứng giữa 2 node liền kề trên cùng một làn.
   * **Mạng lưới Hành lang thông thủy an toàn (Zero Collision Corridors):** Khi một đường nối cần nhảy cóc qua nhiều tầng cao độ hoặc bypass qua các node trung gian, đường nối phải thoát sang ngang (exit `left` hoặc `right`) và đi dọc theo các rãnh thông thủy chuẩn:
     * **Phân làn rãnh kép lề trái (Dual-Channel Left Gutter):** Khi có nhiều luồng dọc cùng chạy ở mép ngoài Làn 0 (luồng hủy/thoát modal, nhánh lỗi bypass, vòng lặp retry/loopback), BẮT BUỘC phải phân tách 2 rãnh song song cách nhau $\ge 8\text{px}$ để triệt tiêu hiện tượng đè vạch (line overlapping):
       * *Rãnh trong (Inner Left Gutter):* $X = 52\text{px}$ — Dành cho các luồng bypass ngắn, nhánh rẽ cục bộ hoặc nhánh lỗi trong Làn 0.
       * *Rãnh ngoài (Outer Left Gutter):* $X = 44\text{px}$ — Dành cho các luồng vòng lặp đường dài (Deep Loopback), hoàn tác từ Backend/Admin quay ngược về đầu tiến trình ở Actor.
     * **Corridor 0-1 (Hành lang Làn 0 - Làn 1):** $X \in [295, 345]$ (chuẩn: $X = 320$).
     * **Corridor 1-2 (Hành lang Làn 1 - Làn 2):** $X \in [575, 625]$ (chuẩn: $X = 595$ hoặc $X = 600$).
     * **Corridor 2-3 (Hành lang Làn 2 - Làn 3):** $X \in [855, 905]$ (chuẩn: $X = 880$).
     * **Right Gutter (Rãnh biên phải):** $X \in [1135, 1160]$ (chuẩn: $X = 1145$). Dành riêng cho các luồng Webhook IPN, Callback Gateway từ Làn 3 nhảy cóc về Làn 2/Làn 1.

3. **Định Luật So Le Cao Độ Rẽ Nhánh (Staggered Y Branching Law):**
   * Khi một Decision Diamond rẽ thành 2 nhánh:
     * **Nhánh phụ / Thất bại / Kết thúc sớm (Flow Final `⊗`):** Phải được xử lý và đóng lại hoàn toàn ở dải cao độ $Y_1$.
     * **Nhánh chính / Thành công:** Phải bắt đầu ở dải cao độ $Y_2$ nằm sâu bên dưới ($Y_2 \ge Y_1 + h_1 + 45\text{px}$).
     * Đường rẽ nhánh từ Decision phải thoát sang rãnh hành lang an toàn bên ngoài, đi dọc xuống dưới đáy của nhánh phụ rồi mới rẽ ngang vào node kế tiếp của nhánh chính. Tuyệt đối không cho đường nối cắt ngang thân nhánh phụ.

4. **Định Luật Thanh Đồng Bộ Song Song Đối Xứng (Symmetric Parallel Fork/Join Law):**
   * Hai hoặc nhiều hành động song song sau thanh Fork nếu phân bố trên các làn khác nhau (ví dụ: Làn 2 và Làn 3) thì **BẮT BUỘC PHẢI ĐẶT Ở CÙNG MỘT CAO ĐỘ $Y$** ($y_{\text{lane2}} = y_{\text{lane3}}$).
   * Thanh Fork (`fork`) và Thanh Join (`join`) phải có bề rộng cân đối ($w = 200\text{px}$), đặt đối xứng qua đường biên giữa 2 làn, duy trì khoảng hở an toàn với các node con $\ge 35\text{px} \dots 50\text{px}$. Cấm đặt các nhánh song song so le cao độ làm cho đường rẽ từ thanh đồng bộ bị méo mó, xiên vẹo và mất tính đối xứng chuẩn UML.

5. **Quy Chuẩn Cầu Vượt Đồ Họa Vòng Cung Draw.io (Arc Jump Line-Crossing Standard):**
   * Mọi đường nối (Edge) trong Draw.io XML phải tích hợp thuộc tính phong cách nhảy cầu:
     `jumpStyle=arc;jumpSize=6;`
   * Khi hai đường nối trực giao bắt buộc phải giao cắt nhau về mặt hình học trong các luồng nghiệp vụ phức tạp, đường phía trên sẽ tự động uốn thành cầu vồng bán nguyệt $6\text{px}$ bắc qua đường phía dưới. Điều này giúp sơ đồ đạt độ trực quan tối đa, loại bỏ hoàn toàn cảm giác "chập mạch", rối mắt hoặc mơ hồ về mặt ngữ nghĩa luồng điều khiển.

---

## 6. Thuật Toán Ngắt Dòng Thông Minh & Kiểm Soát Độ Dài Nhãn

### 6.1. Ngắt dòng thông minh (`wrap_label`)
Để tránh text quá dài làm tràn hộp action/object hoặc phá vỡ tính cân đối, ngưỡng bẻ dòng chuẩn hóa là `max_chars = 26`:
```python
def wrap_label(text: str, max_chars: int = 26) -> str:
    """Tự động phân tách dòng văn bản theo ranh giới từ ngữ nếu chưa có xuống dòng."""
    if not text or '\n' in text:
        return text
    words = text.split()
    if len(text) <= max_chars or len(words) <= 1:
        return text
    lines, cur_line, cur_len = [], [], 0
    for w in words:
        w_len = len(w)
        add_len = w_len + (1 if cur_line else 0)
        if cur_len + add_len <= max_chars:
            cur_line.append(w)
            cur_len += add_len
        else:
            if cur_line:
                lines.append(" ".join(cur_line))
            cur_line = [w]
            cur_len = w_len
    if cur_line:
        lines.append(" ".join(cur_line))
    return "\n".join(lines)
```

### 6.2. Kiểm tra độ súc tích & chống nhồi nhét chữ (`validate_action_label`)
Hàm tiền kiểm duyệt nhãn Action trước khi render sơ đồ:
```python
import re

def validate_action_label(text: str) -> Tuple[bool, str]:
    """Kiểm tra độ dài và phát hiện vi phạm nhồi nhét chữ trong Action Box.
    Chuẩn hóa: 8 – 10 từ, tối đa 2 dòng cân đối, <= 68 ký tự.
    """
    clean_text = text.replace("<br>", " ").replace("\n", " ").strip()
    words = clean_text.split()
    
    # 1. Cảnh báo quá cụt (< 6 từ)
    if len(words) < 6:
        return False, f"Nhãn quá ngắn/cụt lủn ({len(words)} từ < 6 từ), cần bổ sung ngữ cảnh (chuẩn 8–10 từ): '{text}'"
        
    # 2. Cảnh báo quá dài (> 11 từ)
    if len(words) > 11:
        return False, f"Vượt quá ngân sách từ ({len(words)} từ > 11 từ, chuẩn 8–10 từ): '{text}'"
        
    # 3. Kiểm tra chiều dài ký tự (<= 68 ký tự)
    if len(clean_text) > 68:
        return False, f"Văn bản quá dài ({len(clean_text)} ký tự > 68 ký tự): '{text}'"
        
    # 4. Cấm nhồi mã Business Rule
    if re.search(r'\bBR-[A-Z0-9_-]+\b', text, re.IGNORECASE):
        return False, f"Phát hiện nhồi mã Business Rule (BR-XXX) vào Action: '{text}'"
        
    # 5. Cấm từ ngữ đệm rườm rà
    fluff_patterns = [r'tiến hành', r'thực hiện việc', r'hệ thống tự động', r'bắt đầu khởi chạy']
    for pat in fluff_patterns:
        if re.search(pat, text, re.IGNORECASE):
            return False, f"Chứa từ đệm rườm rà ('{pat}'): '{text}'"
            
    return True, "Hợp lệ"
```

### 6.3. Mã hóa thuộc tính Draw.io XML (`escape_drawio_attr`)
Draw.io yêu cầu ký tự xuống dòng trong thuộc tính `value="..."` phải được mã hóa thành `&#xa;`. Nếu dùng `\n` trần, trình phân tích cú pháp XML của trình duyệt hoặc Draw.io sẽ biến đổi `\n` thành khoảng trắng đơn:
```python
def escape_drawio_attr(s: str) -> str:
    """Mã hóa văn bản cho Draw.io XML attribute, bảo toàn ngắt dòng bằng &#xa;."""
    if not s:
        return ""
    return html.escape(str(s)).replace('"', '&quot;').replace("'", "&#x27;").replace("\n", "&#xa;")
```

---

## 7. Phương Pháp Luận Hợp Nhất Luồng E2E (End-to-End Aggregation Workflow)

Khi phân tích đồ án hoặc hệ thống lớn, thay vì để các Use Case/Swimlane đơn lẻ rời rạc theo từng Role (Guest, Authorized User, Admin), kỹ sư phân tích nghiệp vụ cần tổng hợp thành các luồng **End-to-End (E2E) Process Flows**:

1. **E2E_01 - Discovery, Freemium Conversion & Onboarding:**
   * Từ Khách vãng lai tìm kiếm công thức $\rightarrow$ Thử nghiệm Chatbot AI $\rightarrow$ Chạm ngưỡng Quota $\rightarrow$ Đăng ký tài khoản $\rightarrow$ Xác thực SMS OTP $\rightarrow$ Phân nhánh Fork/Join Onboarding thể trạng (BMI/TDEE song song ghi nhận DB) $\rightarrow$ Cấp JWT Token.
2. **E2E_02 - Personalized Nutrition, AI Meal Planner & Grocery Checklist:**
   * Người dùng đăng nhập $\rightarrow$ Yêu cầu sinh thực đơn tuần $\rightarrow$ AI tổng hợp dinh dưỡng cá nhân $\rightarrow$ Điều chỉnh món $\rightarrow$ Trích xuất bảng Checklist đi chợ $\rightarrow$ Định vị quán chay gần nhất qua Maps API.
3. **E2E_03 - Recipe Creation, Community Interaction & Knowledge Anonymization:**
   * Thành viên đăng tải bài viết ẩm thực $\rightarrow$ Kiểm duyệt an toàn $\rightarrow$ Cộng đồng thả tim, bình luận $\rightarrow$ Quyền xóa tài khoản $\rightarrow$ Cơ chế ẩn danh hóa tri thức (giữ lại công thức nấu ăn, ẩn thông tin tác giả).
4. **E2E_04 - Admin Governance, AI Moderation & Category Management:**
   * AI tự động quét nội dung độc hại (Red Alert) $\rightarrow$ Admin tiếp nhận báo cáo $\rightarrow$ Thực thi khóa tài khoản kỷ luật (Fork: Cập nhật Redis Blacklist song song gửi Email thông báo) $\rightarrow$ Time Event chờ đồng bộ CSDL $\rightarrow$ Quản trị cây danh mục món ăn.

---

## 8. Quy Trình Kiểm Tra Chất Lượng Tự Động (Automated QA Harness)

Trước khi nghiệm thu bất kỳ sơ đồ nào, chạy bộ kiểm tra chất lượng tự động:
```bash
python3 skills/swimlane-diagram/scripts/qa_verify_swimlanes.py
```

### Tiêu chí Đạt (Pass Criteria - 100% Zero-Defect):
1. **[Unique Lane-Y]:** 100% các node trong cùng làn độc quyền dải $Y$, không có 2 node nào chồng lấn ($\Delta Y \ge 25\text{px}$).
2. **[Fork & Join Clearance]:** 100% thanh Fork và Join đạt khoảng hở thông thủy trước/sau $\ge 35\text{px}$.
3. **[Anti-Node-Slicing]:** 0 đường nối cắt xuyên qua lòng (inner core) của bất kỳ node trung gian nào.
4. **[Anti-Divider Clashing]:** Không có đường thẳng đứng nào trùng khít trong phạm vi $5\text{px}$ của vách ngăn làn.
5. **[Zero-Dip Horizontal Exit]:** 100% đường nối thoát sườn từ Decision Node (`exitX=0` hoặc `exitX=1`) có điểm uốn đầu tiên nằm trên đường thẳng ngang $180^\circ$ phẳng tuyệt đối ($Y_{\text{waypoint}} = Y_{\text{center}}$), triệt tiêu hoàn toàn hiện tượng cụp xuống 1 nhịp.
6. **[Anti-Inverted Arrowhead]:** 100% đường nối cắm vào cổng đỉnh trên (`entryX=0.5;entryY=0`) có điểm uốn liền trước nằm cao hơn đỉnh node $\ge 15\text{px}$, đường nối đâm thẳng từ trên xuống (`v`), 0 mũi tên bị quay ngược lên trời (`^`).
7. **[UML 2.0 Compliance]:** 100% hình thoi Decision/Merge để trống ruột (`value=""`), 100% mũi tên chữ V hở (`endArrow=open`), nhãn điều kiện `[Guard]` hiển thị rõ ràng trên đường rẽ.
8. **[Action Conciseness & Anti-Overstuffing]:** 100% Action node chuẩn hóa ở khoảng 8 – 10 từ (cấm cụt < 6 từ, cấm nhồi > 11 từ), $\le 68$ ký tự, hiển thị 2 dòng cân đối; không chứa mã `BR-XXX`, không chứa thông số thuật toán hay câu văn UI dài dòng.
9. **[Deliverables Integrity]:** Tệp `.drawio` và `.svg` được sinh đầy đủ, đồng bộ tab trong `Master_E2E_Swimlanes.drawio`.

---

## 9. Cấu Trúc Thư Mục & Tài Nguyên Đi Kèm

```
skills/swimlane-diagram/
├── SKILL.md                                 # Bản đặc tả kỹ năng chuẩn mực này
├── scripts/
│   ├── drawio_swimlane_generator.py         # Engine tự động sinh Draw.io XML & SVG
│   └── qa_verify_swimlanes.py               # Bộ harness kiểm thử chất lượng hình học tự động
└── examples/
    ├── generate_example_swimlane.py         # Script mẫu minh họa toàn diện 12 phần tử UML
    └── output/
        ├── example_swimlane_uml2.drawio     # Bản vẽ Draw.io mẫu
        └── images/
            └── example_swimlane_uml2.svg    # Ảnh vector SVG xuất bản
```
