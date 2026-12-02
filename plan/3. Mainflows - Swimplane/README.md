# Main Flows (Swimlane) – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT (SmartOJT)

> **Nguồn (xây mới, không dùng lại sơ đồ cũ):**
> - `0. Current Bussiness/README.md`: hiện trạng OJT FPTU HCM, pain point P1–P12.
> - `1. Bussiness Requirement/README.md`: 3 Actor, nghiệp vụ SV-xx / DN-xx / AD-xx / SYS-xx, Business Rules BR-01–BR-10, trạng thái đơn.
> - `2. Scope - Context Diagram/README.md`: phạm vi và các hệ thống ngoài (Google OAuth 2.0, AI Service, Object Storage, FAP giả lập, Email/Push).
>
> **File sơ đồ:** [OJT_Mainflows_Swimlane.drawio](OJT_Mainflows_Swimlane.drawio) (4 trang, mở và sửa bằng draw.io) và 4 ảnh `OJT_FLOW_01.svg` đến `OJT_FLOW_04.svg`. Cả hai được sinh từ [build_swimlanes.py](build_swimlanes.py) bằng skill `swimlane-diagram` (`.agent/skills/swimlane-diagram`), chuẩn UML 2.0/2.5. Chạy `python3 build_swimlanes.py` để dựng lại và chạy bộ kiểm tra chất lượng của skill.
>
> **Công nghệ backend:** ASP.NET Core (.NET C#), có Scheduler cho các tác vụ theo thời gian.
> **Quy tắc đặt tên Mainflow:** *Ai (Actor) làm gì, đạt được mục đích gì*.
> **Nguyên tắc thiết kế:** 4 flow phủ **100% nghiệp vụ** (SV, DN, AD, SYS, AI) và **mọi Actor** (xem mục 6, 7). Mã nghiệp vụ và BR theo `1. Bussiness Requirement`.

---

## 1. Tổng quan 4 Main Flow

| Flow | Ai (Actor) làm gì, đạt được mục đích gì | Pain point | Đầu ra |
|---|---|---|---|
| **FLOW-01** | Admin thiết lập kỳ OJT, Sinh viên đăng nhập và nộp CV, Đơn vị tiếp nhận đăng ký tài khoản **để có người dùng hợp lệ sẵn sàng tuyển dụng và ứng tuyển** | P7, P8, P10 | Tài khoản *Active*, CV hợp lệ |
| **FLOW-02** | Đơn vị tiếp nhận đăng tin tuyển dụng, Sinh viên tìm vị trí, hỏi chatbot, soát CV bằng AI và nộp đơn **để có đơn ứng tuyển hợp lệ (SUBMITTED)** | P1, P2, P3, P4, P6 | Đơn **SUBMITTED** |
| **FLOW-03** | Đơn vị tiếp nhận sàng lọc hồ sơ bằng AI và đặt lịch phỏng vấn, Sinh viên xác nhận hoặc đổi ca **để có kết quả phỏng vấn PASSED / FAILED không trùng lịch** | P9 | Kết quả **PASSED / FAILED** |
| **FLOW-04** | Đơn vị tiếp nhận gửi Offer, Sinh viên Accept hoặc Decline, Admin theo dõi **để Sinh viên chốt đúng một vị trí OJT và kết quả được thống kê, xuất sang FAP** | P3, P12 | Đơn **ACCEPTED**, thống kê |

```mermaid
flowchart LR
    F1["FLOW-01<br/>Thiết lập, đăng nhập, CV"] -->|"Người dùng Active, CV hợp lệ"| F2["FLOW-02<br/>Đăng tin, tìm kiếm, nộp đơn"]
    F2 -->|"SUBMITTED"| F3["FLOW-03<br/>Sàng lọc và phỏng vấn"]
    F3 -->|"PASSED"| F4["FLOW-04<br/>Offer, chốt vị trí, giám sát"]
    F4 -->|"ACCEPTED"| END(["Chốt 1 vị trí OJT mỗi kỳ"])
```

### 4 làn (lane) dùng chung trong mọi sơ đồ

| # | Lane | Nội dung |
|---|---|---|
| 1 | **Actor** | Sinh viên, Đơn vị tiếp nhận, Admin (P. QHDN). Mỗi bước ghi rõ `[Sinh viên]`, `[Đơn vị]` hoặc `[Admin]` |
| 2 | **Giao diện Web (Client)** | Hiển thị, kiểm tra sơ bộ trên form, gửi yêu cầu, nhận kết quả |
| 3 | **Backend ASP.NET Core (.NET C#)** | Kiểm tra quy tắc nghiệp vụ, transaction, gọi AI, Scheduler (nhắc hạn, đóng tin, thu hồi Offer) |
| 4 | **CSDL và Bên thứ 3** | SQL DB (dữ liệu nghiệp vụ), **Vector DB** (embedding CV, JD, tài liệu OJT cho RAG và matching), Google OAuth 2.0, Gemini AI, Object Storage, Email/Push, FAP (giả lập), GitHub (Could) |

**Ký hiệu (UML 2.0):** ● Initial, ◉ Activity Final (kết thúc cả luồng), ⊗ Flow Final (kết thúc nhánh, phiên vẫn tiếp tục), thanh đen là Fork/Join, hình thoi rỗng là Decision/Merge với điều kiện `[guard]` trên đường nối, ngũ giác lồi là Send Signal, ngũ giác lõm là Accept Event, đồng hồ cát là Time Event, hình chữ nhật vuông là Object Node.

### Trạng thái đơn xuyên suốt

```
SUBMITTED → UNDER_REVIEW → SHORTLISTED → INTERVIEW_SCHEDULED → INTERVIEWED (PASSED / FAILED)
  (F2)         (F3)           (F3)             (F3)                    (F3)
                  ↘ REJECTED (F3)                                       ↓ PASSED
                                                                   OFFERED → ACCEPTED (F4)
                                                                         ↘ DECLINED / EXPIRED (F4)
```

---

## 2. FLOW-01: Admin, Sinh viên và Đơn vị tiếp nhận thiết lập tài khoản để sẵn sàng tuyển dụng và ứng tuyển

**Mục tiêu:** Admin cấu hình kỳ OJT và danh mục, nhận danh sách SV đủ điều kiện từ FAP (giả lập). Sinh viên đăng nhập Google, hoàn thiện hồ sơ và CV đúng chuẩn. Đơn vị tiếp nhận đăng ký, được Admin duyệt mới đăng tin.

![OJT-FLOW-01 swimlane](OJT_FLOW_01.svg)

> Bản sửa được: trang `OJT-FLOW-01` trong [OJT_Mainflows_Swimlane.drawio](OJT_Mainflows_Swimlane.drawio).

| Bước | Lane chính | Nội dung | Nghiệp vụ / BR |
|---|---|---|---|
| 1–3 | Actor → Giao diện | [Admin] mở và nhập cấu hình kỳ OJT, danh mục ngành | AD-03 |
| 4–5b | Backend ∥ SQL DB (Fork/Join) | Kiểm tra, lưu cấu hình dạng có cấu trúc, cập nhật bộ nhớ đệm song song | AD-03, BR-09 |
| 6–8 | Backend ↔ FAP | Gửi yêu cầu, nhận danh sách sinh viên đủ điều kiện, nhập vào hệ thống | BR-10 |
| 9–12 | Actor → Backend → SQL DB | [Admin] khóa, mở khóa, phân quyền người dùng | AD-02 |
| 13–16 | Actor → Backend → SQL DB | [Đơn vị] đăng ký tài khoản, trạng thái chờ duyệt | DN-01, BR-07 |
| 17–20 | Actor → Backend → Email | [Admin] duyệt hoặc từ chối đơn vị, thông báo kết quả | AD-01, BR-07 |
| 21–24a | Actor → Google → Backend | [Sinh viên] đăng nhập Google, kiểm tra token và điều kiện, chưa đủ thì dừng nhánh | BR-10 |
| 25–28 | Backend → SQL DB → Giao diện | Tạo tài khoản, cấp token, [Sinh viên] cập nhật hồ sơ cá nhân | SV-02 |
| 29–32 | Actor → Giao diện → Backend → Object Storage | [Sinh viên] tải CV, kiểm tra định dạng, lưu kho riêng. CV lỗi thì dừng nhánh | SV-01 |

**Rẽ nhánh:** SV chưa đủ điều kiện, CV sai chuẩn, đơn vị bị từ chối → Flow Final (nhánh dừng, phiên vẫn tiếp tục).

---

## 3. FLOW-02: Đơn vị đăng tin, Sinh viên tìm vị trí và nộp đơn để có đơn ứng tuyển hợp lệ

**Mục tiêu:** Đơn vị công bố tin có chỉ tiêu và hạn nộp, tự đóng khi hết hạn. Sinh viên tìm, lọc, hỏi chatbot, soát CV bằng AI rồi nộp đơn. Backend chặn đơn không hợp lệ.

![OJT-FLOW-02 swimlane](OJT_FLOW_02.svg)

> Bản sửa được: trang `OJT-FLOW-02` trong [OJT_Mainflows_Swimlane.drawio](OJT_Mainflows_Swimlane.drawio).

| Bước | Lane chính | Nội dung | Nghiệp vụ / BR |
|---|---|---|---|
| 1–4 | Actor → Giao diện → Backend → SQL DB | [Đơn vị] nhập yêu cầu, chỉ tiêu, hạn nộp, lưu nháp | DN-02 |
| 5–8 | Backend ↔ Gemini AI | (Tùy chọn) AI nhận xét JD so với mặt bằng sinh viên | DN-AI2 |
| 9–11 | Actor → Backend → SQL DB | Công bố tin. Hạn nộp hoặc chỉ tiêu sai thì dừng nhánh. Đúng thì kiểm tra cờ `POSTING_REQUIRES_ADMIN_APPROVAL` (mặc định bật): bật thì tin vào *Pending_Approval*, [Admin] duyệt (10a) rồi mới *Published* (10b). Tắt thì *Published* ngay. Admin từ chối thì tin quay về nháp kèm lý do (không vẽ nhánh riêng) | DN-02, AD-01, BR-07 |
| 12–14 | Backend (Scheduler, Time Event) | Đến hạn nộp hoặc đủ chỉ tiêu thì **tự đóng tin** (nhánh song song sau Fork) | DN-03, SYS-04, BR-03 |
| 15–19 | Actor → Giao diện → Backend → SQL DB | [Sinh viên] tìm, lọc, xem chi tiết: chỉ tiêu còn lại, hạn nộp | SV-03, SV-04 |
| 20–24 | Actor → Backend → Vector DB, Gemini AI | Hỏi **Chatbot RAG**: truy xuất tài liệu từ **Vector DB**, trả lời kèm trích nguồn. Rủi ro thì [Admin] trả lời | SV-AI3, BR-09 |
| 25–29 | Actor → Backend → Vector DB, Gemini AI | **Pre-Apply CV Coach**: che thông tin cá nhân, tìm JD tương đồng trong **Vector DB**, điểm khớp, kỹ năng thiếu | SV-AI1, BR-08 |
| 30–33 | Actor → Giao diện → Backend | [Sinh viên] nộp đơn. Kiểm tra đủ điều kiện, còn chỉ tiêu, không trùng. Lỗi thì dừng nhánh | SV-05, BR-02, BR-03, BR-10 |
| 33a–35 | Backend → Vector DB → Giao diện | Lưu vector CV vào **Vector DB**, thông báo, theo dõi trạng thái từng đơn | SV-11, SV-06 |

**Rẽ nhánh:** tin chưa hợp lệ, đơn không hợp lệ → Flow Final, người dùng sửa rồi thao tác lại.

---

## 4. FLOW-03: Đơn vị sàng lọc và đặt lịch, Sinh viên xác nhận hoặc đổi ca để có kết quả phỏng vấn

**Mục tiêu:** Đơn vị xem ứng viên thuộc tin của mình, AI xếp hạng kèm dẫn chứng, đơn vị quyết định shortlist. Lịch phỏng vấn được kiểm tra trùng hai chiều, sinh viên xác nhận hoặc đổi ca, hệ thống nhắc lịch.

![OJT-FLOW-03 swimlane](OJT_FLOW_03.svg)

> Bản sửa được: trang `OJT-FLOW-03` trong [OJT_Mainflows_Swimlane.drawio](OJT_Mainflows_Swimlane.drawio).

| Bước | Lane chính | Nội dung | Nghiệp vụ / BR |
|---|---|---|---|
| 1–5 | Backend → Actor → SQL DB | Đơn chuyển **UNDER_REVIEW**, [Đơn vị] xem ứng viên **chỉ thuộc tin của mình** | DN-04, BR-06 |
| 6–9 | Backend → Vector DB, Gemini AI | **Evidence-Grounded Matching**: truy vấn vector CV và JD, highlight trên **CV gốc** | DN-AI1, BR-08 |
| 10–13 | Backend ↔ GitHub | (Could) **GitHub Verification Agent** đối chiếu công nghệ với commit | DN-AI3 |
| 13a–13f | Actor → Backend ↔ Gemini AI | Loại ứng viên: **REJECTED**, AI soạn email, đơn vị **duyệt rồi mới gửi** | DN-05, DN-AI5, BR-08 |
| 14–16 | Giao diện → Backend → SQL DB | Đưa vào shortlist: **SHORTLISTED**, thông báo sinh viên | DN-05, SV-06, SV-11 |
| 17–21 | Actor → Backend ↔ Gemini AI | **Interview Assistant**: câu hỏi xoáy điểm mờ và rubric chấm điểm | DN-AI4, DN-AI5 |
| 22–26 | Actor → Backend → SQL DB | Đề xuất ca. **Kiểm tra trùng lịch hai chiều**. Trùng thì chọn ca khác. SV xem ca *Proposed* | DN-06, BR-05, SV-07 |
| 26a–26e | Actor → Backend ↔ Gemini AI | [Sinh viên] cần đổi ca: nhập giờ bận/rảnh, AI gợi ý ca thay thế, quay lại bước 22 | SV-08, SV-AI2 |
| 27–30 | Actor → Backend → SQL DB | [Sinh viên] xác nhận. Chốt *Confirmed* trong một giao dịch | SV-08, BR-05 |
| 31 | Backend (Time Event) → Email/Push | Nhắc lịch trước **24h và 1h**, chống gửi trùng | SYS-01, SYS-03 |
| 32–35 | Actor → Backend → SQL DB | [Đơn vị] phỏng vấn, ghi **PASSED / FAILED** | DN-07 |

**Vòng lặp:** trùng lịch hoặc SV xin đổi ca → quay lại bước 22. FAILED hoặc bị loại → dừng nhánh.

---

## 5. FLOW-04: Đơn vị gửi Offer, Sinh viên chốt vị trí, Admin theo dõi để chốt đúng một vị trí OJT

**Mục tiêu:** Gửi Offer có hạn phản hồi, sinh viên Accept hoặc Decline, chốt **đúng một vị trí** trong kỳ. Hệ thống tự thu hồi Offer quá hạn và giải phóng chỉ tiêu. Đơn vị theo dõi vị trí đã xác nhận. Admin xem thống kê và xuất kết quả sang FAP (giả lập).

![OJT-FLOW-04 swimlane](OJT_FLOW_04.svg)

> Bản sửa được: trang `OJT-FLOW-04` trong [OJT_Mainflows_Swimlane.drawio](OJT_Mainflows_Swimlane.drawio).

| Bước | Lane chính | Nội dung | Nghiệp vụ / BR |
|---|---|---|---|
| 1–2a | Actor → Giao diện | [Đơn vị] soạn Offer kèm hạn phản hồi (**TTL**), chỉ cho ứng viên **PASSED**. Sai thì dừng nhánh | DN-08, BR-04 |
| 3–5 | Backend → SQL DB → Email/Push | Tạo Offer **OFFERED**, bắt đầu tính hạn, gửi cho sinh viên | BR-04, SV-11 |
| (Time Event) | Backend (Scheduler) | Nhắc hạn Offer trước **24h và 1h**, chống gửi trùng | SYS-02, SYS-03 |
| 6–8 | Giao diện → Actor | [Sinh viên] xem Offer với **đồng hồ đếm ngược**, chọn Accept hoặc Decline | SV-09, SV-10 |
| 8a–8b | Backend → SQL DB | **Quá hạn không phản hồi**: EXPIRED, thu hồi Offer, **giải phóng chỉ tiêu** (chỉ tiêu còn lại tính bằng truy vấn, không lưu) | DN-10, SYS-05, BR-04 |
| 9a–9b | Backend → SQL DB | **Decline**: DECLINED, thu hồi Offer, **giải phóng chỉ tiêu** | DN-10 |
| 10–11b | Backend ∥ SQL DB (Fork/Join) | **Accept**: một giao dịch, **ACCEPTED**, đơn khác chuyển VOIDED, Offer khác chuyển WITHDRAWN. Offer đã giữ chỗ từ khi OFFERED nên Accept không trừ thêm chỉ tiêu (D1) | SV-10, BR-01 |
| 12 | Giao diện | Thông báo đã chốt vị trí | SV-11 |
| 13–17 | Actor → Backend → SQL DB | [Đơn vị] xem sinh viên đã xác nhận, chỉ tiêu còn lại | DN-09 |
| 18–23 | Actor → Backend → Vector DB, Gemini AI | [Admin] xem thống kê tổng quan và thiếu hụt kỹ năng (truy vấn vector kỹ năng) | AD-04, AD-05, P12 |
| 24–26 | Actor → Backend → FAP | [Admin] xuất file kết quả OJT, FAP (giả lập) nhận | Context: FAP |

**Rẽ nhánh:** Offer chưa hợp lệ, Decline hoặc quá hạn → giải phóng chỉ tiêu, dừng nhánh. Accept → chốt vị trí.

---

## 6. Ma trận bao phủ tính năng (100%)

Mỗi mã nghiệp vụ trong `1. Bussiness Requirement` xuất hiện ít nhất một lần trong 4 flow.

### Sinh viên

| Mã | Tính năng | Flow (bước) |
|---|---|---|
| SV-01 | Quản lý CV (kiểm tra PDF, ≤ 10MB, tên file) | F1 (29–32) |
| SV-02 | Thông tin cá nhân và điều kiện ứng tuyển | F1 (25–28) |
| SV-03 | Tìm kiếm và lọc vị trí | F2 (15–18) |
| SV-04 | Xem chi tiết vị trí | F2 (19) |
| SV-05 | Nộp đơn | F2 (30–33) |
| SV-06 | Theo dõi tiến độ từng đơn | F2 (35), F3 (14–16) |
| SV-07 | Xem lịch phỏng vấn đề xuất | F3 (26) |
| SV-08 | Xác nhận hoặc đề nghị đổi ca | F3 (26a–26e, 27) |
| SV-09 | Xem Offer, đếm ngược TTL | F4 (6) |
| SV-10 | Accept / Decline | F4 (7–8, 10) |
| SV-11 | Thông báo trong ứng dụng | F2 (34), F3 (13f, 16), F4 (5, 12) |
| SV-AI1 | Pre-Apply CV Coach | F2 (25–29) |
| SV-AI2 | Đổi lịch bằng ngôn ngữ tự nhiên | F3 (26a–26e) |
| SV-AI3 | Chatbot RAG tư vấn quy trình | F2 (20–24) |

### Đơn vị tiếp nhận

| Mã | Tính năng | Flow (bước) |
|---|---|---|
| DN-01 | Đăng ký tài khoản đơn vị | F1 (13–16) |
| DN-02 | Quản lý tin tuyển dụng (quota, hạn nộp) | F2 (1–4, 9–11) |
| DN-03 | Tự đóng tin hết hạn | F2 (12–14) |
| DN-04 | Xem danh sách ứng viên | F3 (2) |
| DN-05 | Chuyển trạng thái xét duyệt | F3 (13a, 14–16) |
| DN-06 | Đề xuất và chốt ca, kiểm tra trùng lịch | F3 (22–25) |
| DN-07 | Ghi kết quả phỏng vấn | F3 (32–35) |
| DN-08 | Gửi Offer có hạn phản hồi | F4 (1) |
| DN-09 | Theo dõi vị trí đã xác nhận | F4 (13–17) |
| DN-10 | Thu hồi Offer quá hạn | F4 (8a, 9a) |
| DN-AI1 | Evidence-Grounded Matching | F3 (6–9) |
| DN-AI2 | Đánh giá JD so với thông tin SV | F2 (5–8) |
| DN-AI3 | GitHub Verification Agent | F3 (10–13) |
| DN-AI4 | Interview Assistant | F3 (17–21) |
| DN-AI5 | Bộ câu hỏi, rubric, email phản hồi | F3 (13b–13f, 17–21) |

### Quản trị viên và nghiệp vụ nền

| Mã | Tính năng | Flow (bước) |
|---|---|---|
| AD-01 | Phê duyệt tài khoản doanh nghiệp | F1 (17–20) |
| AD-02 | Quản lý người dùng | F1 (9–12) |
| AD-03 | Quản lý danh mục, kỳ OJT | F1 (1–5b) |
| AD-04 | Thống kê tổng quan | F4 (18–23) |
| AD-05 | Thống kê thiếu hụt kỹ năng | F4 (18–23) |
| SYS-01 | Nhắc lịch phỏng vấn (24h, 1h) | F3 (31) |
| SYS-02 | Nhắc hạn Offer (24h, 1h) | F4 (Time Event) |
| SYS-03 | Chống gửi trùng thông báo | F3 (31), F4 (Time Event) |
| SYS-04 | Tự đóng tin hết hạn | F2 (12–14) |
| SYS-05 | Thu hồi Offer quá hạn, giải phóng chỉ tiêu | F4 (8a) |

### Business Rules

| BR | Quy tắc | Flow |
|---|---|---|
| BR-01 | Mỗi SV chốt một vị trí trong kỳ | F4 (10–11b) |
| BR-02 | Số đơn nộp cùng lúc là tham số `MAX_CONCURRENT_APPLICATIONS` (mặc định 1 theo P. QHDN) | F2 (30–33) |
| BR-03 | Tin hết hạn thì ngừng nhận đơn | F2 (12–14, 30–33) |
| BR-04 | Offer có TTL, quá hạn thì giải phóng chỉ tiêu | F4 (1, 3, 8a) |
| BR-05 | Ca phỏng vấn không trùng lịch | F3 (22–25, 27) |
| BR-06 | Đơn vị chỉ xem ứng viên của tin mình | F3 (1–2) |
| BR-07 | Tài khoản doanh nghiệp phải được duyệt | F1 (15–20) |
| BR-08 | AI chỉ gợi ý, đơn vị thấy CV gốc | F2 (25–29), F3 (6–9, 13e) |
| BR-09 | Ngày tháng, ngưỡng lấy từ cấu hình, không do AI sinh | F1 (1–5b), F2 (20–24) |
| BR-10 | Không đủ điều kiện thì chặn / hủy đơn | F1 (6–8, 21–24a), F2 (30–33) |

---

## 7. Ma trận bao phủ Actor và hệ thống ngoài

| Actor / hệ thống | F1 | F2 | F3 | F4 | Vai trò chính |
|---|:-:|:-:|:-:|:-:|---|
| **Student** (chính) | ● | ● | ● | ● | Đăng nhập, CV, tìm và nộp đơn, phỏng vấn, chốt Offer |
| **Recruiter** (chính) | ● | ● | ● | ● | Đăng ký, đăng tin, sàng lọc, phỏng vấn, gửi Offer, theo dõi |
| **Admin / OJT Office** (phụ) | ● | ● | | ● | Danh mục kỳ, duyệt tài khoản, trả lời câu hỏi rủi ro, thống kê, xuất kết quả |
| **Backend ASP.NET Core (.NET C#) + Scheduler** | ● | ● | ● | ● | Kiểm tra quy tắc, transaction, đóng tin, nhắc hạn, thu hồi Offer |
| Google OAuth 2.0 | ● | | | | Xác thực đăng nhập |
| AI Service | | ● | ● | | CV Coach, RAG, JD review, matching, câu hỏi, gợi ý ca |
| Object Storage | ● | | ● | | Lưu CV, cấp signed URL cho CV gốc |
| FAP (giả lập) | ● | | | ● | Nhận danh sách SV đủ điều kiện, nhận file kết quả OJT |
| Email / Push | | | ● | ● | Nhắc lịch phỏng vấn và hạn Offer |

Vì Admin chỉ là Actor phụ, Admin xuất hiện ở F1 (cấu hình, duyệt), F2 (trả lời câu hỏi rủi ro của chatbot) và F4 (thống kê, xuất kết quả). FLOW-03 thuộc về Recruiter và Student.

## 8. Truy vết pain point

| Pain point | Giải quyết trong flow |
|---|---|
| P1, P2 | F2: lọc vị trí, chỉ tiêu còn lại, đếm ngược hạn |
| P3 | F2–F4: trạng thái riêng từng đơn |
| P4, P6 | F2, F3, F4: thông báo, nhắc lịch, chatbot RAG có trích nguồn |
| P7 | F1: danh sách đủ điều kiện từ FAP, hiển thị điều kiện |
| P8 | F1: kiểm tra CV tự động |
| P9 | F3: quản lý ứng viên, kiểm tra trùng lịch hai chiều |
| P10 | Ngoài phạm vi (đề xuất DN ngoài danh sách) |
| P12 | F4: thống kê cho Admin |

## 9. Điểm cần xác nhận

1. **Số đơn nộp cùng lúc (BR-02):** mặc định 1 theo FAQ 10 của P. QHDN, cấu hình ở `TermSetting`. Còn hỏi P. QHDN có cho đa nguyện vọng không (xem `docs/01. Business Rules.docx`, Phụ lục C, C-03).
2. **Admin duyệt tin:** đã chốt 02/12/2026, mặc định Admin duyệt cả tài khoản đơn vị (AD-01) lẫn từng tin (cờ `POSTING_REQUIRES_ADMIN_APPROVAL` trong `SystemConfig`, tắt được). F2 bước 10–10b vẽ theo đó.
3. **GitHub Verification (DN-AI3):** ở mức Could, và GitHub chưa có trong Context Diagram nên không vẽ thành hệ thống ngoài riêng.
4. **Tác vụ theo thời gian:** đang gộp vào lane System. Nếu giảng viên yêu cầu thì tách thành Actor "Time/System".
5. **FAP giả lập:** F1 và F4 dùng FAP nét đứt, tức chỉ mô phỏng nhập danh sách và xuất file.
