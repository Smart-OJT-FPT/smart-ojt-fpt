# Actor và nghiệp vụ hệ thống – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT

> **Nguồn:**
> - (B) `0. Current Bussiness/` (tài liệu gốc P. QHDN, email, FAQ, timeline): **nguồn chính** cho mọi ràng buộc nghiệp vụ (cập nhật 02/12/2026).
> - (A) `1.1 Group Thinking/Business Requirements.docx`: nhóm tự đề xuất, dùng cho phạm vi tính năng và các giá trị plan/0 không nêu. Khi A lệch B, theo B.
>
> **Quy ước nhãn nguồn:** `[A+B]` cả hai nguồn cùng có (trùng nhau). `[A]` chỉ nhóm đề xuất. `[B]` chỉ có trong phân tích hiện trạng.
> **Quy ước ưu tiên:** **Must** (cốt lõi), **Should** (nên có), **Could** (mở rộng, làm nếu còn thời gian).

---

## 1. Actor chính

Do giới hạn thời gian, hệ thống chỉ hỗ trợ **3 Actor chính**.

| # | Actor | Mức | Đại diện ngoài đời | Nguồn |
|---|---|---|---|---|
| 1 | **Sinh viên** (Student) | Chính | Sinh viên FPTU học kỳ OJT | A+B |
| 2 | **Đơn vị tiếp nhận** (Host Organization / Recruiter) | Chính | Doanh nghiệp nhận thực tập, người làm tuyển dụng | A+B |
| 3 | **Quản trị viên** (Admin) | Phụ | P. Quan hệ doanh nghiệp (QHDN) | A (B nhắc ở mức mở rộng) |

### Không vẽ thành Actor (xử lý bên trong hệ thống)

| Đối tượng | Cách xử lý | Lý do |
|---|---|---|
| **Trợ lý AI** (CV Coach, Evidence Matching, GitHub Verification, Interview Assistant, Chatbot RAG) | Là tính năng hỗ trợ Sinh viên và Đơn vị tiếp nhận, vẽ thành use case "AI hỗ trợ" | Không phải người dùng bên ngoài |
| **Thông báo và tự động hóa** (nhắc lịch, nhắc hạn Offer, tự đóng tin hết hạn, thu hồi Offer quá hạn) | Ghi thành nghiệp vụ nền của hệ thống. Nếu giảng viên yêu cầu thì thêm Actor "Time/System" | Tự chạy theo thời gian, không có người thao tác |
| P. Đào tạo, P. Khảo thí, P. IC-PDP | Chỉ nêu như hướng mở rộng | Thuộc xét điều kiện, công bố kết quả, OJT nước ngoài, ngoài phạm vi đề tài |

---

## 2. Mô tả chi tiết từng Actor

### 2.1 Sinh viên (Student)

- **Mục tiêu:** tìm vị trí OJT phù hợp, nộp đơn, theo dõi từng đơn, phỏng vấn, nhận lời mời và chốt đúng một vị trí trong kỳ.
- **Nỗi đau hiện tại [B]:** phải đọc 50 file PDF rời (khoảng 143 vị trí), không thấy chỉ tiêu còn lại, trạng thái đơn mờ mịt sau khi nộp Google Form, thông tin rải rác ở email, Drive, FAP, Zalo.
- **Nghiệp vụ:** xem mục 3.1.

### 2.2 Đơn vị tiếp nhận (Host Organization / Recruiter)

- **Mục tiêu:** đăng nhu cầu tuyển, chọn ứng viên phù hợp, tổ chức phỏng vấn không trùng lịch, gửi lời mời và biết ai đã xác nhận.
- **Nỗi đau hiện tại [B]:** nhận hồ sơ qua trường rồi tự liên hệ, tự sắp lịch phỏng vấn (dễ trùng), không có công cụ quản lý ứng viên.
- **Nghiệp vụ:** xem mục 3.2.

### 2.3 Quản trị viên (Admin) – Actor phụ

- **Mục tiêu:** kiểm soát tài khoản và danh mục dùng chung, nắm tình hình toàn cục.
- **Nỗi đau hiện tại [B]:** không có dashboard, phân bổ làm tay, không biết bao nhiêu SV đã có chỗ, DN còn thiếu bao nhiêu.
- **Nghiệp vụ:** xem mục 3.3.

---

## 3. Nghiệp vụ hệ thống theo Actor

### 3.1 Sinh viên

#### a) Hồ sơ và CV

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SV-01 | Quản lý CV | Tạo, lưu, sửa, xóa CV. Kiểm tra định dạng: PDF ≤ 10MB, tên file `MSSV_HỌ TÊN` | Must | A (kiểm tra file: B) |
| SV-02 | Quản lý thông tin cá nhân | Ngành, GPA, ngoại ngữ, chứng chỉ. Hiển thị điều kiện ứng tuyển (tín chỉ, đã dự Orientation) | Should | B |

#### b) Tìm vị trí và nộp đơn

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SV-03 | Tìm kiếm và lọc vị trí | Lọc theo ngành, doanh nghiệp, hình thức (online/hybrid), có trợ cấp, hạn ứng tuyển | Must | A+B |
| SV-04 | Xem chi tiết vị trí | Mô tả công việc, yêu cầu, quyền lợi, **chỉ tiêu còn lại**, trạng thái đóng/mở, đếm ngược hạn nộp | Must | A+B |
| SV-05 | Nộp đơn vào vị trí | Chọn CV và nộp. Hệ thống chặn khi tin đã hết hạn hoặc hết chỉ tiêu | Must | A+B |
| SV-06 | Theo dõi tiến độ từng đơn | Mỗi đơn có trạng thái riêng: Đã nộp → Đang xét → Shortlisted / Rejected → Mời phỏng vấn → Có lời mời → Đã xác nhận / Từ chối | Must | A+B |

#### c) Phỏng vấn

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SV-07 | Xem lịch phỏng vấn đề xuất | Xem ca do Đơn vị tiếp nhận đề xuất | Must | A+B |
| SV-08 | Xác nhận hoặc đề nghị đổi ca | Xác nhận ca, hoặc yêu cầu đổi khi bị trùng lịch | Must | A+B |

#### d) Lời mời và chốt vị trí

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SV-09 | Xem lời mời (Offer) | Chi tiết điều kiện, **đồng hồ đếm ngược hạn phản hồi (TTL)** | Must | A+B |
| SV-10 | Accept / Decline | Nhận hoặc từ chối. Chỉ chốt **một vị trí OJT duy nhất trong kỳ** | Must | A+B |
| SV-11 | Thông báo | Nhận nhắc lịch phỏng vấn và hạn Offer ngay trong ứng dụng | Should | A+B |

#### e) Trợ lý AI cho Sinh viên

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SV-AI1 | **Pre-Apply CV Coach** | Chấm điểm khớp CV–JD trước khi nộp, chỉ ra kỹ năng thiếu, gợi ý viết lại theo chuẩn STAR | Must (nhóm chọn) | A (B: A2, A3) |
| SV-AI2 | **Đổi lịch bằng ngôn ngữ tự nhiên** | Nhập khung giờ bận/rảnh dạng văn bản, hệ thống gợi ý ca thay thế | Must (nhóm chọn) | A (B: A4) |
| SV-AI3 | **Chatbot RAG tư vấn quy trình OJT** | Hỏi đáp dựa trên tài liệu hướng dẫn, FAQ, thông báo. Bắt buộc trích nguồn, câu rủi ro thì chuyển QHDN | Should | B (A1) |

---

### 3.2 Đơn vị tiếp nhận

#### a) Quản lý tuyển dụng

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| DN-01 | Đăng ký tài khoản đơn vị | Gửi thông tin, chờ Admin phê duyệt | Must | A |
| DN-02 | Quản lý tin tuyển dụng | Tạo nháp, công bố, sửa, đóng tin. Kèm yêu cầu, **chỉ tiêu (quota)**, **hạn nộp** | Must | A+B |
| DN-03 | Tự đóng tin hết hạn | Hệ thống dừng nhận đơn mới khi quá hạn | Must | A |

#### b) Sàng lọc hồ sơ

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| DN-04 | Xem danh sách ứng viên | Chỉ thấy ứng viên thuộc tin của đơn vị mình | Must | A+B |
| DN-05 | Chuyển trạng thái xét duyệt | UNDER_REVIEW → SHORTLISTED hoặc REJECTED | Must | A+B |

#### c) Phỏng vấn

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| DN-06 | Đề xuất và chốt ca phỏng vấn | **Tự kiểm tra trùng lịch hai chiều** (cùng SV, cùng người phỏng vấn) trước khi chốt | Must | A+B |
| DN-07 | Ghi kết quả phỏng vấn | PASSED / FAILED | Must | A+B |

#### d) Lời mời và theo dõi

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| DN-08 | Gửi lời mời (Offer) | Cho ứng viên đạt, kèm điều kiện và **hạn phản hồi** | Must | A+B |
| DN-09 | Theo dõi vị trí đã xác nhận | Danh sách SV đã Accept, chỉ tiêu còn lại | Must | A+B |
| DN-10 | Thu hồi Offer quá hạn | Quá TTL thì tự thu hồi và **hoàn trả chỉ tiêu** | Must | A |

#### e) Trợ lý AI cho Đơn vị tiếp nhận

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| DN-AI1 | **Evidence-Grounded Matching** | Chấm điểm khớp CV–JD, xếp short list giảm dần, trích dẫn highlight trực tiếp trên PDF | Must (nhóm chọn) | A (B: A5) |
| DN-AI2 | **Đánh giá JD so với thông tin sinh viên** | Kiểm tra JD của đơn vị có phù hợp mặt bằng ứng viên không | Should | A |
| DN-AI3 | **GitHub Verification Agent** | Đối chiếu công nghệ ghi trên CV với commit/mã nguồn thực tế | Could | A |
| DN-AI4 | **Interview Assistant** | Sinh câu hỏi xoáy điểm mờ trong CV, kèm rubric chấm điểm | Should | A |
| DN-AI5 | **Bộ câu hỏi, rubric và email phản hồi tự động** | Tạo bộ câu hỏi + rubric chấm điểm, soạn email phản hồi. Đơn vị duyệt rồi mới gửi | Should | A (B: A6) |

---

### 3.3 Quản trị viên (Actor phụ)

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| AD-01 | Phê duyệt tài khoản doanh nghiệp **và tin tuyển dụng** | Duyệt hoặc từ chối đơn vị đăng ký. Mặc định duyệt thêm từng tin trước khi công bố (cờ `POSTING_REQUIRES_ADMIN_APPROVAL`, tắt được). Chốt 02/12/2026 | Must | A |
| AD-02 | Quản lý người dùng | Xem, khóa, mở khóa, phân quyền tài khoản | Must | A |
| AD-03 | Quản lý danh mục và cấu hình | Ngành, kỳ OJT (thời gian mở/đóng đăng ký, kỳ hiện tại), tham số cấu hình `SystemConfig` (toàn cục) và `TermSetting` (theo kỳ). Không hard-code chỉ số trong mã | Must | A |
| AD-04 | Thống kê tổng quan | Số đơn, tỷ lệ chốt vị trí, vị trí còn thiếu, SV chưa có chỗ | Must | A (B: P12) |
| AD-05 | **Thống kê thiếu hụt kỹ năng** | So nhu cầu kỹ năng của doanh nghiệp với mặt bằng CV sinh viên | Should | A |

---

### 3.4 Nghiệp vụ nền của hệ thống (không có Actor thao tác)

| Mã | Nghiệp vụ | Mô tả | Ưu tiên | Nguồn |
|---|---|---|---|---|
| SYS-01 | Nhắc lịch phỏng vấn | Gửi nhắc trước **24 giờ và 1 giờ** (mặc định, cấu hình ở `TermSetting`; plan/0 không quy định) | Should | A |
| SYS-02 | Nhắc hạn Offer | Gửi nhắc trước 24 giờ và 1 giờ | Should | A |
| SYS-03 | Chống gửi trùng thông báo | Dùng khóa chống trùng (`deduplication_key`) | Should | A |
| SYS-04 | Tự đóng tin hết hạn | Xem DN-03 | Must | A |
| SYS-05 | Thu hồi Offer quá hạn, hoàn chỉ tiêu | Xem DN-10 | Must | A |

---

## 4. Quy tắc nghiệp vụ (Business Rules)

| Mã | Quy tắc | Nguồn |
|---|---|---|
| BR-01 | Mỗi SV chỉ **chốt một vị trí OJT** trong kỳ (Accept một Offer thì các Offer/đơn còn lại tự vô hiệu) | A+B |
| BR-02 | Số đơn đang hoạt động cùng lúc là tham số `MAX_CONCURRENT_APPLICATIONS`, **mặc định 1** theo quy định P. QHDN (FAQ 10). Admin nâng lên 3 nếu có đa nguyện vọng. Còn hỏi P. QHDN | B, chờ xác nhận |
| BR-03 | Tin hết hạn thì ngừng nhận đơn mới | A+B |
| BR-04 | Lời mời có hạn phản hồi (TTL). Quá hạn thì hết hiệu lực, hoàn trả chỉ tiêu | A+B |
| BR-05 | Một ca phỏng vấn không được trùng lịch của cùng một SV hoặc cùng người phỏng vấn | A+B |
| BR-06 | Đơn vị chỉ xem được ứng viên thuộc tin của mình | A |
| BR-07 | Tài khoản doanh nghiệp phải được Admin duyệt mới đăng tin. Mặc định tin cũng phải được duyệt trước khi công bố | A |
| BR-08 | AI chỉ gợi ý. Quyết định cuối thuộc SV và Đơn vị tiếp nhận. Đơn vị luôn thấy CV gốc, AI không tự loại ứng viên | A+B |
| BR-09 | Ngày tháng, ngưỡng và mọi chỉ số vận hành lấy từ cấu hình có cấu trúc (`SystemConfig`, `TermSetting`, `TermMilestone`), không hard-code, không để AI tự sinh | B |
| BR-10 | Không đủ điều kiện (tín chỉ, học phí) thì đơn bị hủy | B |

---

## 5. Trạng thái chính của đơn ứng tuyển

```
SUBMITTED → UNDER_REVIEW → SHORTLISTED → INTERVIEW_SCHEDULED → INTERVIEWED (PASSED / FAILED)
                   ↘ REJECTED                                       ↓ PASSED
                                                                 OFFERED → ACCEPTED (chốt vị trí)
                                                                       ↘ DECLINED / EXPIRED (quá TTL)
```

---

## 6. Phạm vi

| Nhóm | Nội dung |
|---|---|
| **Trong phạm vi (Must)** | SV-01, 03–10; DN-01–09 và DN-AI1; AD-01–04; SV-AI1, SV-AI2; SYS-04, SYS-05 |
| **Nên có (Should)** | SV-02, SV-11, SV-AI3; DN-AI2, DN-AI4, DN-AI5; AD-05; SYS-01–03 |
| **Mở rộng (Could)** | DN-AI3 (GitHub Verification) |
| **Ngoài phạm vi** | Phân bổ tự động toàn trường, đánh giá cuối kỳ, khảo sát, OJT nước ngoài, đề xuất DN ngoài danh sách, xét điều kiện tín chỉ (hệ thống chỉ đọc kết quả điều kiện từ FAP và dùng quy chế làm tri thức cho chatbot, không tự xét hay chấm điểm) |

## 7. Điểm cần xác nhận

1. Đã chốt mặc định 1 đơn đang hoạt động (BR-02). Còn hỏi P. QHDN có cho đa nguyện vọng không.
2. Tính năng AI nào nhóm chắc chắn làm? File nhóm liệt kê nhiều AI, nên chốt 2–3 tính năng làm điểm nhấn.
3. Admin: đã chốt duyệt cả tài khoản đơn vị lẫn tin tuyển dụng (mặc định), kèm màn hình cấu hình hệ thống.
4. Có thêm Actor "Time/System" vào use case diagram không, hay chỉ ghi ở phần nghiệp vụ nền?
