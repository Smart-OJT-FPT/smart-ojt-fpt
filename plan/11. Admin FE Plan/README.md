# Kế hoạch triển khai Admin Frontend (SmartOJT)

**Nhánh làm việc:** `feat/Nanh/Admin_FE`  
**Ngày lập:** 2026-12-03  
**Thứ tự triển khai:** `6 → 1 → 2 → 3 → 5 → 4 → 7 → 8 → 10 → 9/11`

---

## 1. Các quyết định nghiệp vụ đã chốt

| Hạng mục | Quyết định đã duyệt |
| :--- | :--- |
| **Mục 8 — Tài liệu bắt buộc đọc** | Dùng chung bảng `KnowledgeDocument` (thêm cờ/nhãn bắt buộc đọc). **Không bắt buộc** làm màn hình theo dõi danh sách sinh viên đã đọc / chưa đọc ở giai đoạn này. |
| **Mục 10 — Quy tắc nguyện vọng** | Mỗi sinh viên tối đa **3 nguyện vọng**. Nếu **trượt hết 3 nguyện vọng**, hệ thống tự động đẩy vào **FPT Software** (có lịch phỏng vấn). |
| **Mục 7 — AI duyệt hồ sơ sơ bộ** | AI chấm điểm phù hợp dựa trên **tất cả tiêu chí**: kỹ năng CV vs JD, ngành học, GPA, thứ tự nguyện vọng. Admin là người quyết định cuối cùng. |
| **Mục 9/11 — Thiết lập cuộc họp & Trùng lịch học FAP** | Ưu tiên các màn hình duyệt đơn trước; phần lịch họp Google Meet & kiểm tra trùng lịch học FAP dùng adapter/mock tách biệt (`// TODO: waiting for backend ...`) để nối API sau. |
| **Quy tắc Backend & OpenAPI** | Không tự viết backend mới; dùng adapter tách biệt trong `frontend/src/features/admin/adminAdapter.ts` với ghi chú `// TODO: waiting for backend <endpoint>` cho các API chưa có/lệch. Cập nhật `docs/08. OpenAPI Specification.yaml` cho các endpoint đã có ở Backend nhưng thiếu trong spec (ví dụ `ProposalsController`). |

---

## 2. Lộ trình từng màn hình & Commit/Push

1. **Bước 6 — Dashboard tổng quan** (`/admin` — `AdminDashboardPage`)
   - Sửa mapping khớp với `DashboardStatisticsDto` thực tế (`enrollments`, `postings`, `applications`).
   - Bổ sung adapter cho `totalOrganizations`, `pendingOrganizations`, `pendingPostings`, `pendingProposals` nếu backend chưa trả trong `/admin/statistics/overview`.
   - Push lên `feat/Nanh/Admin_FE`.

2. **Bước 1 — Duyệt sinh viên** (`/admin/students` & `AdminEligiblePage`)
   - Danh sách hồ sơ sinh viên đăng ký kỳ OJT; xem chi tiết hồ sơ + CV; Duyệt / Từ chối kèm lý do (qua adapter `// TODO` cho phần duyệt từng SV).

3. **Bước 2 — Duyệt doanh nghiệp** (`/admin/organizations` — `AdminOrganizationsPage`)
   - Rà soát luồng duyệt/từ chối/tạm ngưng hiện có, bổ sung xem nhanh chi tiết doanh nghiệp.

4. **Bước 3 — Duyệt đề xuất doanh nghiệp** (`/admin/proposals` — `AdminProposalsPage`)
   - Nối trực tiếp API thật đã có trong `ProposalsController.cs` (`GET /admin/proposals`, `GET /proposals/{id}`, `GET /proposals/{id}/documents/{docId}/signed-url`, `PATCH /admin/proposals/{id}/decision`).
   - Cập nhật `docs/08. OpenAPI Specification.yaml`.
   - Push lên `feat/Nanh/Admin_FE`.

5. **Bước 5 — Thống kê vị trí tuyển dụng** (`/admin/quotas` — `AdminQuotasPage`)
   - Hiển thị theo doanh nghiệp & vị trí: Tổng chỉ tiêu, Đã nhận/Giữ chỗ, Còn lại, trạng thái `Còn chỗ` / `Đã kín` (adapter bổ sung `heldOffersCount` / `remainingQuota` chờ backend).

6. **Bước 4 — Trả lời chatbot** (`/admin/knowledge-base` — tab `Escalations`)
   - Rà soát hàng chờ câu hỏi chuyển tiếp RAG, trả lời gửi thông báo cho SV và tùy chọn lưu vào Knowledge Base.
   - Push lên `feat/Nanh/Admin_FE`.

7. **Bước 7 — AI duyệt hồ sơ sơ bộ** (`/admin/ai-screening` — `AdminAiScreeningPage`)
   - Hiển thị điểm phù hợp tổng hợp (Kỹ năng, Ngành, GPA, Nguyện vọng) + lý do ngắn; Admin là người bấm xác nhận cuối cùng (adapter `// TODO`).

8. **Bước 8 — Tài liệu bắt buộc đọc** (`/admin/knowledge-base` — `KnowledgeDocs`)
   - Mở rộng form upload & bảng danh sách với cờ/nhãn **Bắt buộc đọc** (`isMandatory`) dùng chung `KnowledgeDocument` (adapter `// TODO` cho field `isMandatory`).

9. **Bước 10 — Quy tắc 3 nguyện vọng & Phân bổ FPT Software** (`/admin/wishes` — `AdminWishesPage`)
   - Hiển thị cấu hình rule tối đa 3 nguyện vọng, danh sách sinh viên trượt hết 3 nguyện vọng và thao tác đẩy tự động/xác nhận vào FPT Software (có phỏng vấn).

10. **Bước 9 & 11 — Thiết lập cuộc họp Google Meet & Kiểm tra trùng lịch học FAP** (`/admin/interviews` — `AdminInterviewsPage`)
    - Chọn lịch doanh nghiệp & sinh viên, gắn link Google Meet, kiểm tra trùng lịch học FAP (cảnh báo & đề xuất khung giờ thay thế), gửi thông báo cho sinh viên (adapter `// TODO`).
    - Push lên `feat/Nanh/Admin_FE`.

---

## 3. Danh sách Endpoint cần Backend bổ sung (tổng hợp theo dõi)

- `GET /api/v1/admin/statistics/overview`: bổ sung `totalOrganizations`, `pendingOrganizations`, `pendingPostings`, `pendingProposals` (hoặc giữ nguyên và thêm endpoint summary).
- `GET /api/v1/admin/students/{studentProfileId}` & `PATCH /api/v1/admin/enrollments/{termEnrollmentId}/status`: xem chi tiết hồ sơ/CV sinh viên và Duyệt / Từ chối kèm lý do.
- `GET /api/v1/admin/job-postings` (hoặc `GET /api/v1/admin/statistics/quotas`): bổ sung `heldOffersCount`, `acceptedCount`, `remainingQuota`, `availabilityStatus`.
- `POST /api/v1/admin/ai/student-recommendations`: AI chấm điểm phù hợp (Kỹ năng, Ngành, GPA, Nguyện vọng) + lý do cho Admin.
- `POST/GET /api/v1/admin/knowledge-documents`: bổ sung trường `isMandatory` (bool) & `mandatoryTag` trên `KnowledgeDocument`.
- `GET/POST /api/v1/admin/terms/{termId}/fpt-software-assignments`: lấy danh sách SV trượt hết 3 nguyện vọng & đẩy vào FPT Software kèm lịch phỏng vấn.
- `GET/POST /api/v1/admin/interviews` & `POST /api/v1/admin/interviews/fap-conflict-check`: tạo cuộc họp Google Meet & kiểm tra trùng lịch học FAP + gợi ý slot rảnh.
