---
name: nfr-specification
description: >-
  Chuẩn hóa quy trình phân tích, xây dựng, định lượng và đặc tả Yêu cầu Phi Chức năng (Non-Functional Requirements Specification - NFRS) theo chuẩn học thuật của Karl Wiegers (Process Impact - Software Requirements, 3rd Edition, Chương 9, 10, 14), cú pháp Planguage (Tom Gilb), ISO/IEC/IEEE 29148:2018 và IEEE 830. Kỹ năng bao gồm: phân loại học 16 Thuộc tính Chất lượng (10 External Runtime + 6 Internal Architecture), 4 nhóm Ràng buộc Hệ thống (CO-Series), 4 phân hệ Giao diện Ngoại vi (UI, SI, HI, CI), khung bảng đặc tả Planguage 10 trường (TAG, AMBITION, SCALE, METER, BASELINE, GOAL, STRETCH, WISH, FAIL THRESHOLD, CONSTRAINTS, SOURCE), ma trận đánh giá ưu tiên theo cặp (Pairwise Comparison Matrix), ma trận đánh đổi thuộc tính (Trade-off Matrix theo Hình 14-2), ma trận kiểm chứng nghiệm thu và ma trận truy xuất hai chiều (NFR ↔ BR ↔ Use Case). Đi kèm bộ quy tắc bài trừ văn phong AI (Anti-AI slop, cấm emoji, viền bảng 1.5pt/0.75pt, typography Arial/Times New Roman) và mã Python tự động xuất tài liệu Word (.docx) chuyên nghiệp 100% đồng bộ cho đồ án SWP391/Capstone.
---

# Nonfunctional Requirements Specification: Academic & Industry Engineering Standard (Karl Wiegers Standard)

Kỹ năng này chuẩn hóa toàn bộ phương pháp luận, cơ sở tri thức kỹ nghệ, hệ thống phân loại học, bộ câu hỏi khơi gợi và quy chuẩn trình bày cho **Tài liệu Đặc tả Yêu cầu Phi Chức năng (Nonfunctional Requirements Specification - NFRS)** theo chuẩn mực học thuật kinh điển của **Karl Wiegers (Process Impact - *Software Requirements, 3rd Edition*, Chương 9, 10, 14)**, cú pháp **Planguage (Tom Gilb)**, **ISO/IEC/IEEE 29148:2018** và **IEEE 830**, đối chiếu trực tiếp với tài liệu gốc **`COS SRS.docx`** (Cafeteria Ordering System).

---

## 1. Phân Định Rạch Ròi: Template (Biểu Mẫu) vs. Skill (Cơ Sở Tri Thức)

Theo đúng triết lý của Karl Wiegers và yêu cầu thực tế của kỹ nghệ phần mềm:
- **Biểu Mẫu (Document Template - `.docx`):** Là khung tài liệu sạch, thanh lịch, đóng vai trò **hướng dẫn người viết (BA / Engineer) cách thức trình bày từng mục NFR**. Template chứa:
  - Trang bìa chuẩn Process Impact (tiêu đề, tên hệ thống, khối tác giả căn phải, thanh gạch ngang đen).
  - Bảng Lịch sử sửa đổi (Revision History) và Mục lục (Table of Contents).
  - Các đoạn hướng dẫn mẫu in nghiêng trong ngoặc vuông `[Guidance Prompts]` gợi mở nội dung cần điền.
  - Các ví dụ ngắn gọn minh họa cách viết câu yêu cầu (`[TAG]: The system shall...`) và khung bảng Planguage mẫu.
  - **Tuyệt đối không nhồi nhét lý thuyết dông dài, tiểu luận học thuật vào trong Template.**
- **Kỹ Năng (Skill - `SKILL.md`):** Là nơi lưu trữ toàn bộ **cơ sở tri thức (Knowledge Base), phương pháp luận kỹ nghệ, phân loại học 16 thuộc tính, bộ câu hỏi phỏng vấn của BA, ma trận so sánh cặp, thuật toán đánh đổi kiến trúc và bộ quy tắc bài trừ AI slop**.

---

## 2. Quy Chuẩn Trang Bìa Chuẩn Process Impact (Cover Page Specification)

Trang bìa của tài liệu NFR Specification phải tuân thủ chính xác 100% bố cục trang bìa kinh điển của Karl Wiegers (Process Impact - tương tự tài liệu `COS SRS.docx` và `COS Vision and Scope.docx`):

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ Nonfunctional Requirements Specification for <System Name>                             │
│ Page 1                                                                                 │
│ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ │
│ (Thanh ngang đen đậm 4.5pt - w:sz="36" spanning full margin width)                     │
│                                                                                        │
│                                                            Nonfunctional Requirements  │
│                                                                         Specification  │
│                                                                                        │
│                                                                                   for  │
│                                                                                        │
│                                                            Cafeteria Ordering System,  │
│                                                                           Release 1.0  │
│                                                                                        │
│                                                                  Version 1.0 approved  │
│                                                              Prepared by Karl Wiegers  │
│                                                                        Process Impact  │
│                                                                       October 6, 2026  │
│                                                                                        │
│                                                                                        │
│                   Copyright © 2026 by Karl Wiegers and Process Impact                  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### Các Thông Số Kỹ Thuật Bắt Buộc Của Trang Bìa:
1. **Header trang bìa (Top Header):**
   - Dòng 1: `Nonfunctional Requirements Specification for <System Name>` (Times New Roman 10pt Italic Bold, Left-aligned).
   - Dòng 2: `Page 1` (Times New Roman 10pt Italic Bold, Left-aligned).
   - Thanh phân cách ngang (Horizontal Divider): Đường viền dưới đơn đậm **4.5 pt** (`<w:pBdr><w:bottom w:val="single" w:sz="36" w:space="8" w:color="000000"/></w:pBdr>`).
2. **Tiêu đề chính (Document Title):**
   - Phông chữ: `Arial`, Cỡ chữ: `30 pt`, In đậm (Bold), Căn phải (`Right-aligned`), Line spacing: `1.0`.
   - Nội dung: `Nonfunctional Requirements\nSpecification`.
3. **Từ nối "for":**
   - Phông chữ: `Arial`, Cỡ chữ: `18 pt`, In đậm (Bold), Căn phải (`Right-aligned`).
4. **Tên hệ thống & Phiên bản (System Name & Release):**
   - Phông chữ: `Arial`, Cỡ chữ: `28 pt`, In đậm (Bold), Căn phải (`Right-aligned`).
   - Nội dung: `<System Name>,\nRelease <X.Y>`.
5. **Khối thông tin tác giả (ByLine Metadata):**
   - Phông chữ: `Arial`, Cỡ chữ: `13 pt`, In đậm (Bold), Căn phải (`Right-aligned`), Line spacing: `1.3`.
   - Gồm 4 dòng:
     - Dòng 1: `Version 1.0 approved` (hoặc `Version 1.0 draft`)
     - Dòng 2: `Prepared by <Author Name>`
     - Dòng 3: `<Organization / Team Name>` (ví dụ: `Process Impact`)
     - Dòng 4: `<Date>` (ví dụ: `October 6, 2026`)
6. **Chân trang bìa (Bottom Footer):**
   - Phông chữ: `Times New Roman`, Cỡ chữ: `10 pt`, In nghiêng (Italic), Căn giữa (`Center-aligned`).
   - Nội dung: `Copyright © <Year> by <Organization/Author>`.

---

## 3. Kiến Thức Kỹ Nghệ: Tam Giác Yêu Cầu BR vs. FR vs. NFR

Theo Karl Wiegers (*Software Requirements, 3rd Edition*):
- **Business Rule (BR - Quy tắc Nghiệp vụ):** Là sự thật (Fact), chính sách (Policy) hoặc công thức (Computation) thuộc về môi trường kinh doanh/luật pháp, tồn tại độc lập với phần mềm.
- **Functional Requirement (FR - Yêu cầu Chức năng):** Mô tả hành vi cụ thể phần mềm phải thực thi ("Hệ thống làm gì?").
- **Non-Functional Requirement (NFR / Quality Attribute - Yêu cầu Phi Chức năng):** Mô tả đặc tính chất lượng của hành vi đó ("Hệ thống làm tốt như thế nào?", "Hệ thống phản hồi trong bao lâu?", "Hệ thống bảo vệ dữ liệu ra sao?").

---

## 4. Phân Loại Học 16 Thuộc Tính Chất Lượng (Karl Wiegers Chapter 14)

Karl Wiegers phân chia thuộc tính chất lượng thành hai nhóm lớn trong Bảng 14-1:

### 4.1. External Quality Attributes (Runtime - Người dùng & Hệ thống quan sát trực tiếp)
1. **Availability (Độ sẵn sàng):** Tỷ lệ thời gian hệ thống vận hành bình thường trên tổng thời gian dự kiến (Uptime %, MTBF, MTTR, thời gian bảo trì).
2. **Installability (Khả năng cài đặt):** Mức độ dễ dàng khi cài đặt, gỡ bỏ, cập nhật, rollback hoặc tự động hóa triển khai container.
3. **Integrity (Tính toàn vẹn):** Khả năng ngăn chặn mất mát dữ liệu, đảm bảo tính đúng đắn, toàn vẹn tham chiếu và giao dịch ACID.
4. **Interoperability (Khả năng tương tác):** Mức độ dễ dàng kết nối và trao đổi dữ liệu với các hệ thống ngoại vi (OpenAPI, Webhook, REST/JSON).
5. **Performance (Hiệu năng):** Tốc độ phản hồi (Latency P95/P99), thông lượng giao dịch (TPS) và năng lực xử lý tải đồng thời (Concurrency).
6. **Reliability (Độ tin cậy):** Xác suất hệ thống thực thi không lỗi trong một khoảng thời gian xác định (Defect density, crash rate < 0.1%).
7. **Robustness (Độ vững chắc):** Khả năng xử lý các điều kiện bất thường (mất mạng, lỗi ngoại lệ, dữ liệu rác) mà không bị crash hoặc mất dữ liệu.
8. **Safety (An toàn):** Khả năng ngăn chặn thiệt hại về người, tài sản, môi trường (cảnh báo dị ứng, interlock, fail-safe mode).
9. **Security (Bảo mật):** Kiểm soát truy cập (Authentication, Authorization/RBAC), mã hóa dữ liệu (TLS 1.3, AES-256), ghi nhật ký kiểm toán và phòng chống OWASP Top 10.
10. **Usability (Khả dụng):** Tính dễ học (Learnability), hiệu quả thao tác (ít bước click), công thái học và tuân thủ chuẩn WCAG 2.1 AA.

### 4.2. Internal Quality Attributes (Architecture - Kỹ sư & Bảo trì quan sát)
11. **Efficiency (Hiệu quả tài nguyên):** Mức độ tối ưu hóa phần cứng (CPU utilization, RAM footprint, Disk I/O, tiêu hao băng thông).
12. **Modifiability / Maintainability (Dễ bảo trì & sửa đổi):** Khả năng thay đổi mã nguồn mà không gây lỗi lan truyền (Cyclomatic complexity <= 10, Clean Architecture, Loose Coupling).
13. **Portability (Khả năng khả chuyển):** Khả năng chuyển đổi môi trường vận hành (đa nền tảng Linux/Windows, Docker containerization, Cloud agnosticism).
14. **Reusability (Khả năng tái sử dụng):** Khả năng tái sử dụng các module, thư viện miền nghiệp vụ (Domain packages) cho các dự án khác.
15. **Scalability (Khả năng co giãn):** Khả năng tăng quy mô tải (ngang qua Horizontal Pod Autoscaler, dọc qua tài nguyên phần cứng) mà không cần viết lại mã nguồn.
16. **Verifiability / Testability (Dễ kiểm thử):** Mức độ dễ dàng kiểm chứng phần mềm tự động (Line Coverage >= 80%, Mockability, CI/CD pipeline verification).

---

## 5. Bộ Câu Hỏi Khơi Gợi Của Business Analyst (Elicitation Catalog)

Khi phỏng vấn các bên liên quan, Business Analyst **không bao giờ hỏi câu hỏi chung chung** như *"Hệ thống cần nhanh thế nào?"*, mà sử dụng bộ câu hỏi dẫn dắt theo Roxanne Miller & Karl Wiegers:
- **Performance:**
  - *"Thời gian chờ tối đa mà người dùng chấp nhận được khi tra cứu là bao nhiêu giây?"*
  - *"Vào khung giờ cao điểm (Peak hour), dự kiến có bao nhiêu người cùng bấm nút gửi yêu cầu cùng lúc?"*
  - *"Người dùng sử dụng mạng Wifi công ty hay mạng 4G/3G khi thao tác?"*
- **Availability:**
  - *"Hệ thống được phép ngừng hoạt động tối đa bao nhiêu phút mỗi tháng?"*
  - *"Khung giờ nào trong ngày là 'giờ cấm' tuyệt đối không được phép bảo trì máy chủ?"*
- **Security & Safety:**
  - *"Dữ liệu nào nếu bị lộ sẽ gây kiện tụng hoặc tổn hại tài chính nghiêm trọng?"*
  - *"Những vai trò nào được phép chỉnh sửa danh mục món ăn và giá bán?"*
  - *"Nếu người dùng chọn món có thành phần họ bị dị ứng, hệ thống phải xử lý như thế nào trước khi gửi đơn?"*
- **Robustness:**
  - *"Điều gì sẽ xảy ra nếu người dùng đang điền đơn hàng thì đi vào thang máy mất sóng internet?"*
  - *"Hệ thống có cần lưu bản nháp tự động (auto-save draft) vào bộ nhớ máy không?"*

---

## 6. Quy Trình 4 Bước Khám Phá & Ưu Tiên NFR (Jim Brosseau & Karl Wiegers)

```
[ Bước 1: Broad Taxonomy ]  -->  Khảo sát toàn bộ 16 thuộc tính từ Bảng 14-1.
                                        │
[ Bước 2: Reduce the List ] -->  Lọc ra các thuộc tính quan trọng với bài toán, ghi Rationale.
                                        │
[ Bước 3: Pairwise Ranking] -->  So sánh từng cặp thuộc tính: "Nếu chỉ được chọn 1, bạn chọn cái nào?"
                                        │
[ Bước 4: Planguage Elicit] -->  Định lượng hóa bằng TAG, AMBITION, SCALE, METER, GOAL, FAIL.
```

---

## 7. Cú Pháp Đặc Tả Định Lượng Planguage (Tom Gilb & Karl Wiegers)

Planguage giúp chuyển hóa mọi yêu cầu chất lượng thành ngôn ngữ đo lường khách quan.

### 7.1. Bảng Từ Khóa Planguage Chuẩn:
- `TAG`: Mã định danh phân cấp (ví dụ: `Quality.Performance.SearchLatency`).
- `QUALITY ATTRIBUTE`: Tên thuộc tính chất lượng và khía cạnh đo lường.
- `AMBITION`: Mục tiêu cấp cao / Giá trị mong đợi mang lại cho người dùng.
- `SCALE`: Đơn vị đo lường khách quan (Mili-giây, %, TPS, Concurrency).
- `METER`: Phương pháp, công cụ và kịch bản thực nghiệm đo lường (k6, JMeter, SonarQube, Lab Test).
- `BASELINE`: Mức đo lường hiện tại của hệ thống cũ hoặc quy trình thủ công làm mốc so sánh.
- `GOAL (TARGET)`: Ngưỡng mục tiêu tối thiểu bắt buộc phải đạt để nghiệm thu sản phẩm.
- `STRETCH & WISH`: Mức mong đợi nâng cao (Stretch) và mức lý tưởng tuyệt đối (Wish).
- `FAIL THRESHOLD`: Ngưỡng thất bại kích hoạt từ chối nghiệm thu.
- `CONSTRAINTS & CONDITIONS`: Điều kiện biên và môi trường kiểm thử (cấu hình CPU, băng thông mạng).
- `STAKEHOLDER & SOURCE`: Bên liên quan đề xuất yêu cầu hoặc căn cứ tài liệu chính sách / SLA.

---

## 8. Đặc Tả Ràng Buộc Hệ Thống (System Constraints - Chương 9 & 14)

Ràng buộc (Constraints - mã `CO-x`) là các giới hạn áp đặt lên quyền lựa chọn thiết kế hoặc thực thi mã nguồn.

### Kỹ Thuật Tách Biệt Ràng Buộc Thực Sự vs. Ý Tưởng Giải Pháp:
Karl Wiegers cảnh báo rằng người dùng thường đưa ra các "giải pháp" họ tự nghĩ (ví dụ: *"Hệ thống phải dùng Oracle Database"*) thay vì nhu cầu thực sự. BA phải đặt câu hỏi *"Tại sao?"*:
- Nếu câu trả lời là: *"Vì tập đoàn đã mua bản quyền Oracle trị giá 1 triệu USD và bắt buộc dùng chung"* -> **Đây là Ràng buộc Hợp lệ (Legitimate Constraint)**.
- Nếu câu trả lời là: *"Vì tôi nghĩ Oracle chạy nhanh hơn"* -> **Đây là Giải pháp Vội vã (Solution Idea)**; BA phải chuyển hóa thành yêu cầu hiệu năng thực sự!

---

## 9. Ma Trận Đánh Đổi Thuộc Tính Chất Lượng (Quality Attribute Trade-Offs - Hình 14-2)

Khi tăng cường một thuộc tính chất lượng, hệ thống sẽ đối mặt với các tương tác đánh đổi:
- **Tăng Security -> Giảm Performance:** Việc mã hóa TLS 1.3, băm mật khẩu Argon2id, kiểm tra chữ ký số JWT và quét virus luôn tiêu tốn thêm chu kỳ CPU và độ trễ.
- **Tăng Modifiability -> Giảm Performance:** Việc áp dụng Clean Architecture, tách nhiều tầng trừu tượng (Interface, DTO mapping) làm phát sinh chi phí gọi hàm gián tiếp.
- **Tăng Safety/Integrity -> Giảm Usability:** Việc bắt buộc người dùng xác nhận cảnh báo dị ứng hoặc nhập OTP làm tăng thêm số bước tương tác.

**Quy tắc:** Mọi dự án phải lập **Bảng Ghi Nhận Quyết Định Đánh Đổi Kiến Trúc (Architectural Trade-Off Decisions - ATD)** ghi rõ: Lý do chọn thuộc tính nào hơn và Giải pháp kỹ thuật giảm thiểu thiệt hại (Mitigations).

---

## 10. Bộ Quy Tắc Bài Trừ "Văn Phong AI" (Anti-AI Slop Standards)

- **Cấm 100% Emoji:** Tuyệt đối không dùng 📌, ⚠️, ❌, ✅, 🟢, 💡, 🚀... Thay thế bằng mã chuẩn `[PASS]`, `[FAIL]`, `[REQUIRED]`, `CO-1`, `UI-1`, `PER-1`.
- **Cấm Callout Card Màu Mè:** Không dùng các khung viền bo tròn màu xanh, vàng, cam kiểu web marketing.
- **Typography Kép Học Thuật:** `Arial` cho Headings, `Times New Roman` cho Body Text (11pt) và Bảng biểu (9.5 - 10pt).
- **Viền Bảng Chuẩn Đen Trắng:** Outer border nét đơn đậm **1.5 pt** (`sz="12"`), Inner grid nét đơn mảnh **0.75 pt** (`sz="6"`).
- **Thuộc Tính Bắt Buộc:** `cantSplit` cho 100% các dòng và `tblHeader` cho hàng tiêu đề của mọi bảng.

---

## 11. Vận Hành Tự Động Hóa Xuất Bản File Word (.docx)

File script Python hoàn chỉnh nằm tại:
`.agent/skills/nfr-specification/scripts/generate_nfr_docx.py`

### Lệnh Thực Thi:
```bash
python3 ".agent/skills/nfr-specification/scripts/generate_nfr_docx.py"
```

Lệnh này sẽ tự động sinh file Word biểu mẫu chuẩn tại:
`template/Karl_Wiegers_NFR_Specification_Template.docx`
và thư mục template nội bộ của kỹ năng.
