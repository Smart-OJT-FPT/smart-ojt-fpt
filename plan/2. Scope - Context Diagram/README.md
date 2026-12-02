# Scope và Context Diagram – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Nguồn:**
> - `0. Current Bussiness/README.md`: phân tích hiện trạng OJT FPTU HCM (as-is, pain points P1–P12).
> - `1. Bussiness Requirement/README.md`: Actor, nghiệp vụ, Business Rules (nhóm đề xuất, ưu tiên cao nhất).
> - Sơ đồ: [`OJT_Context_Diagram.drawio`](OJT_Context_Diagram.drawio) (mở bằng draw.io, sửa được) và [`OJT_Context_Diagram.svg`](OJT_Context_Diagram.svg) (sinh từ `present/1. website-present-introdcution/src/context_dfd.py`; `.drawio` sửa nhãn đồng bộ bằng tay).

---

## 1. Bối cảnh và vấn đề

OJT là học kỳ 6 bắt buộc của FPTU (14 tuần, kết quả Đạt/Không đạt). Hiện nay quy trình chạy bằng email, Google Form, file PDF trên Drive, FAP và Zalo:

- 50 file PDF doanh nghiệp (khoảng 143 vị trí, 885 chỉ tiêu), sinh viên phải đọc từng file, không lọc và không thấy chỉ tiêu còn lại (P1, P2).
- Không theo dõi được trạng thái đơn sau khi nộp Google Form (P3). Thông tin rải rác và có chỗ mâu thuẫn ngày tháng (P4, P5).
- Doanh nghiệp không có công cụ quản lý ứng viên, tự sắp lịch phỏng vấn nên dễ trùng (P9).
- P. QHDN phân bổ thủ công, không có dashboard (P12).

**Mục tiêu của SmartOJT:** một hệ thống web để sinh viên ứng tuyển và chốt đúng một vị trí OJT, đơn vị tiếp nhận tuyển chọn và phỏng vấn không trùng lịch, Admin nắm tình hình toàn cục, có AI hỗ trợ nhưng quyết định cuối cùng thuộc về con người.

---

## 2. Scope (phạm vi)

### 2.1 Trong phạm vi (In scope)

| Nhóm | Chức năng | Ưu tiên |
|---|---|---|
| **Sinh viên** | Quản lý CV (PDF ≤ 10MB, tên `MSSV_HỌ TÊN`); tìm kiếm, lọc vị trí; xem chi tiết (chỉ tiêu còn lại, đếm ngược hạn); nộp đơn; theo dõi tiến độ **từng đơn**; xem lịch phỏng vấn, xác nhận hoặc đề nghị đổi ca; xem Offer có đồng hồ TTL, Accept/Decline (chốt **một** vị trí trong kỳ) | Must |
| **Đơn vị tiếp nhận** | Đăng ký tài khoản (chờ duyệt); tạo, công bố, sửa, đóng tin (quota, hạn nộp); xem ứng viên thuộc tin của mình; chuyển trạng thái xét duyệt; đề xuất và chốt ca phỏng vấn (kiểm tra trùng lịch hai chiều); ghi kết quả; gửi Offer có hạn phản hồi; theo dõi SV đã xác nhận | Must |
| **Quản trị viên (Admin)** | Phê duyệt tài khoản doanh nghiệp; quản lý người dùng; quản lý danh mục (ngành, kỳ OJT); thống kê tổng quan | Must |
| **AI (nhóm chọn)** | Pre-Apply CV Coach (SV); đổi lịch bằng ngôn ngữ tự nhiên (SV); Evidence-Grounded Matching (DN) | Must |
| **Tự động hóa nền** | Tự đóng tin hết hạn; thu hồi Offer quá hạn và hoàn trả chỉ tiêu | Must |
| **Nên có** | Thông báo trong ứng dụng; nhắc lịch phỏng vấn và hạn Offer (trước 24h, 1h, chống gửi trùng); thông tin cá nhân SV; Chatbot RAG tư vấn quy trình; đánh giá JD so với mặt bằng SV; Interview Assistant; bộ câu hỏi, rubric và email phản hồi; thống kê thiếu hụt kỹ năng | Should |
| **Mở rộng** | GitHub Verification Agent | Could |

### 2.2 Ngoài phạm vi (Out of scope)

- Phân bổ tự động toàn trường, xét điều kiện tín chỉ/học phí (chỉ nhận danh sách SV đủ điều kiện từ FAP).
- Đánh giá cuối kỳ của doanh nghiệp, khảo sát SV/DN, công nhận kết quả OJT.
- OJT nước ngoài (P. IC-PDP) và đề xuất doanh nghiệp ngoài danh sách (MOU).
- Dashboard quản lý ở mức chuyên sâu của P. Đào tạo, P. Khảo thí.

### 2.3 Giả định và ràng buộc

- Mỗi SV chỉ **chốt một vị trí** trong kỳ (BR-01). Số đơn nộp đồng thời là tham số cấu hình (BR-02, **cần xác nhận**).
- AI chỉ gợi ý, đơn vị luôn thấy CV gốc, AI không tự loại ứng viên (BR-08).
- Ngày tháng và ngưỡng điều kiện lấy từ cấu hình có cấu trúc, không để AI tự sinh (BR-09).
- CV gửi sang AI phải che thông tin cá nhân (PII) trước.
- Do giới hạn thời gian, chỉ có 3 Actor chính (Sinh viên, Đơn vị tiếp nhận, Admin). Thông báo, tự đóng tin, thu hồi Offer là nghiệp vụ nền, không vẽ thành Actor.

---

## 3. Context Diagram (DFD mức 0)

![Context Diagram SmartOJT](OJT_Context_Diagram.svg)

Hệ thống **SmartOJT** ở giữa, xung quanh là 8 thực thể ngoài, mỗi thực thể có một luồng vào và một luồng ra.

> **Quy ước ký hiệu:** mọi thực thể ngoài là hình chữ nhật **nét liền**. Riêng **FAP** vẽ **nét đứt** vì nhóm chỉ giả lập liên kết, chưa chắc kết nối được với FAP thật.

### 3.1 Thực thể ngoài

| # | Thực thể | Loại | Vai trò |
|---|---|---|---|
| 1 | **Student** (Sinh viên) | Người dùng | Tìm và nộp đơn, phỏng vấn, nhận và chốt Offer |
| 2 | **Recruiter** (Đơn vị tiếp nhận) | Người dùng | Đăng tin, sàng lọc, phỏng vấn, gửi Offer |
| 3 | **OJT Office** (P. QHDN, Admin OJT) | Người dùng | Duyệt doanh nghiệp và tin, quản lý kỳ, xem thống kê |
| 4 | **Google OAuth 2.0** | Hệ thống ngoài | Xác thực đăng nhập (Identity Provider) |
| 5 | **AI Service** (Gemini LLM + Embedding) | Hệ thống ngoài | Chấm điểm khớp CV–JD, gợi ý ca phỏng vấn thay thế |
| 6 | **Cloudinary** | Hệ thống ngoài | Lưu file CV PDF (truy cập riêng tư), cấp signed URL |
| 7 | **FAP** (nét đứt) | Hệ thống ngoài, giả lập | Cung cấp danh sách SV đủ điều kiện, nhận file kết quả OJT |
| 8 | **Gmail SMTP** | Hệ thống ngoài | Gửi email nhắc lịch phỏng vấn và hạn Offer |

### 3.2 Luồng dữ liệu (nhãn trên sơ đồ, tiếng Anh)

| Thực thể | Vào hệ thống | Ra khỏi hệ thống |
|---|---|---|
| Student | CV, applications, schedule confirmations, offer replies | positions, application status, interview schedule, offers |
| Recruiter | postings & deadlines, interview slots, results, offers | candidates, AI scores, conflict alerts |
| OJT Office | approve orgs/postings, eligible student list | statistics, placement list |
| Google OAuth 2.0 | ID token & profile | auth request |
| AI Service | CV–JD match score, free slots | PII-masked CV, JD, time slots |
| Cloudinary | signed URL | file CV (PDF) |
| FAP (nét đứt, giả lập) | eligible student list | OJT result file |
| Gmail SMTP | delivery status | interview & offer reminders |

> Toàn bộ nhãn trong sơ đồ (context, use case, swimlane, architecture) được trình bày bằng tiếng Anh.
>
> **Không vẽ thành thực thể ngoài** (quyết định 02/12/2026, khớp `5. System Architecture`): **FEID** là tài khoản username/mật khẩu *nội bộ* (username = MSSV, băm BCrypt) do Admin cấp sau khi nhập danh sách SV đủ điều kiện từ FAP giả lập, bắt buộc đổi mật khẩu lần đầu; **thông báo trong ứng dụng** dùng SignalR, nằm trong hệ thống. Email chỉ gửi qua Gmail SMTP, không có kênh thông báo đẩy.

---

## 4. Truy vết: pain point → phạm vi

| Pain point | Giải pháp trong scope |
|---|---|
| P1, P2: khó tìm vị trí, không thấy chỉ tiêu | Danh mục vị trí có lọc, chỉ tiêu còn lại, đếm ngược hạn (SV-03, SV-04) |
| P3: trạng thái đơn mờ mịt | Tiến độ riêng cho từng đơn (SV-06) |
| P4: thông tin rải rác | Thông báo trong ứng dụng, nhắc lịch (SV-11, SYS-01/02) |
| P8: hồ sơ dễ sai | Kiểm tra CV: PDF, ≤ 10MB, đúng tên file (SV-01) |
| P9: DN thiếu công cụ, trùng lịch | Quản lý tin, ứng viên, lịch có kiểm tra trùng hai chiều (DN-02 đến DN-09) |
| P12: không nắm toàn cục | Thống kê của Admin (AD-04) |
| Rủi ro sai thông tin quy trình | Chatbot RAG có trích nguồn (SV-AI3, mức Should) |

## 5. Điểm cần xác nhận

1. Số đơn SV được nộp cùng lúc (BR-02).
2. Chốt 2–3 tính năng AI làm điểm nhấn, vì nhóm đang liệt kê nhiều.
3. Mức độ làm Admin: đầy đủ hay tối thiểu (AD-01, AD-02, AD-04).
4. Có thêm Actor "Time/System" vào sơ đồ hay chỉ ghi ở nghiệp vụ nền.
5. Context diagram đang có FAP, OJT Office; cần đối chiếu với phạm vi "ngoài" ở mục 2.2 (FAP chỉ trao đổi danh sách điều kiện và file kết quả).
