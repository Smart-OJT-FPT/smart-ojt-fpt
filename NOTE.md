# SmartOJT — Sổ theo dõi Amendment (Thay đổi nằm ngoài tài liệu `docs/` & `plan/`)

> Mọi thay đổi nghiệp vụ, dữ liệu, API hoặc giao diện được bổ sung ngoài bộ tài liệu chuẩn (`docs/01..10`, `plan/1..9`) đều được ghi nhận theo số thứ tự **Amendment** để rà soát và đồng bộ ngược lại tài liệu khi hoàn tất.

---

## Amendment #001 — Bổ sung Schema DB & DAL cho nghiệp vụ Đề xuất Doanh nghiệp OJT ngoài danh sách

- **Ngày ghi nhận:** 2026-12-03
- **Nguồn nghiệp vụ:** `plan/0. Current Bussiness/2. Drive/OJT UPDATE/FORM ĐƠN ĐỀ XUẤT DOANH NGHIỆP/` (`HƯỚNG DẪN ĐỀ XUẤT DOANH NGHIỆP.jpg`, `ĐƠN ĐỀ XUẤT DOANH NGHIỆP OJT.docx`, `BIÊN BẢN THỎA THUẬN OJT- MOU.docx`).
- **Lý do:** Trước đây `plan/1. Bussiness Requirement/README.md` (Mục 6) và `plan/2. Scope - Context Diagram/README.md` (Mục 2.2) đặt nghiệp vụ Đề xuất DN ngoài danh sách ra ngoài phạm vi MVP; nay bổ sung để hoàn thiện vòng đời OJT của Sinh viên và P. QHDN.

### Chi tiết thay đổi (Bước 1: Database & DAL)

1. **Thêm 2 bảng mới trong `database/schema/01_create_tables.sql`:**
   - `dbo.EnterpriseProposal` (30 cột): lưu điều kiện đề xuất (Mục 5.1: `Condition_Type` ∈ `ACTIVE_PROJECT`, `VNR500_OR_MNC`; `Time_Condition_Confirmed`, `Mou_Agreement_Confirmed`, `Defer_Mou`, `Student_Commitment_Confirmed`), thông tin vị trí & doanh nghiệp (theo mẫu `ĐƠN ĐỀ XUẤT DOANH NGHIỆP OJT.docx`), trạng thái thẩm định (`Proposal_Status` ∈ `DRAFT`, `SUBMITTED`, `NEED_SUPPLEMENT`, `APPROVED_PENDING_HARDCOPY`, `COMPLETED`, `REJECTED`, `WITHDRAWN`), ghi chú & người thẩm định (`Reviewed_By_Account_ID`), và mốc thời gian SLA 7 ngày làm việc (`Submitted_At`, `Sla_Deadline_At`, `Reviewed_At`, `Hardcopy_Received_At`).
   - `dbo.EnterpriseProposalDocument` (9 cột): lưu tệp đính kèm theo `Document_Type` ∈ `PROPOSAL_FORM`, `MOU`, `EVIDENCE` (giới hạn `File_Size_Byte <= 10MB`).
2. **Cập nhật bảng `dbo.TermEnrollment` (`database/schema/01_create_tables.sql` & `02_constraints_and_indexes.sql`):**
   - Thêm cột `Placed_Proposal_ID INT NULL` và khóa ngoại `FK_TermEnrollment_PlacedProposal`.
   - Cập nhật `CK_TermEnrollment_Placed` để đảm bảo khi `Enrollment_Status = 'PLACED'`, sinh viên chỉ được chốt **duy nhất 1 nguồn**: hoặc `Placed_Application_ID` (Offer nội bộ) hoặc `Placed_Proposal_ID` (Đề xuất DN ngoài), không đồng thời cả hai (mở rộng BR-01).
   - Bổ sung filtered unique index `UQ_TermEnrollment_PlacedProposal`, `UQ_EnterpriseProposal_Active` (tối đa 1 đề xuất đang hiệu lực mỗi SV/kỳ), và `IX_EnterpriseProposal_Status_Sla`.
3. **Cập nhật `SmartOjt.DAL`:**
   - Thêm enum `ProposalConditionType`, `EnterpriseProposalStatus`, `ProposalDocumentType` vào `backend/src/SmartOjt.DAL/Enums/OjtEnums.cs`.
   - Thêm entity `EnterpriseProposal`, `EnterpriseProposalDocument` và configuration tương ứng; cập nhật `TermEnrollment`, `TermEnrollmentConfiguration`, `AppDbContext`.

### Tài liệu `docs/` cần đồng bộ sau khi hoàn tất
- `docs/01. Business Rules.docx` (cập nhật BR-01 cho phép chốt từ Proposal ngoài, thêm quy tắc 3 điều kiện & SLA 7 ngày).
- `docs/06. Logical Data Model Specification.docx` & `plan/4. Data Modeling/` (từ 28 bảng → 30 bảng, cập nhật `TermEnrollment`).
- `docs/02. Use Case Specification.docx`, `docs/03. Functional Requirements.docx`, `docs/07. API Specification.docx`, `docs/08. OpenAPI Specification.yaml`, `docs/09. UI Screen Specification.docx`, `docs/10. SRS: SmartOJT System.docx` (sẽ cập nhật khi hoàn tất Bước 2–4).

---

## Amendment #002 — Bổ sung Backend API & Business Logic cho nghiệp vụ Đề xuất Doanh nghiệp OJT (Bước 2)

- **Ngày ghi nhận:** 2026-12-03
- **Lý do:** Triển khai các endpoint RESTful, quy tắc kiểm tra 3 điều kiện (Mục 5.1), SLA 7 ngày làm việc (Mục 5.2), upload tài liệu đính kèm và khóa chéo giữa Đề xuất DN ngoài với Đơn ứng tuyển chung.

### Chi tiết thay đổi (Bước 2: BLL & API)

1. **Contracts & Service (`SmartOjt.BLL`):**
   - Thêm [`ProposalContracts.cs`](backend/src/SmartOjt.BLL/Contracts/ProposalContracts.cs) (`EnterpriseProposalDto`, `EnterpriseProposalSummaryDto`, `ProposalDocumentDto`, `ProposalDocumentSignedUrlDto`, `SaveEnterpriseProposalRequest`, `AdminProposalDecisionRequest`).
   - Thêm `IEnterpriseProposalService` vào `IBusinessServices.cs` và triển khai `EnterpriseProposalService.cs` (đăng ký trong `DependencyInjection.cs`):
     - Quản lý vòng đời hồ sơ: `DRAFT` → `SUBMITTED` (tính `Sla_Deadline_At` +7 ngày làm việc) → `NEED_SUPPLEMENT` / `APPROVED_PENDING_HARDCOPY` / `REJECTED` → `COMPLETED` (xác nhận đã nhận bản cứng, chuyển `TermEnrollment.EnrollmentStatus = PLACED` với `PlacedProposalId`, tự động `VOIDED` đơn ứng tuyển & thu hồi Offer đang mở theo BR-01).
     - Kiểm tra đủ 3 điều kiện Mục 5.1, bắt buộc có `PROPOSAL_FORM` + `EVIDENCE`, và `MOU` (hoặc `DeferMou = true`).
     - Gửi `Notification` (`RelatedEntityType = "PROPOSAL"`) cho sinh viên khi Admin ra quyết định.
   - Cập nhật `ApplicationService.SubmitApplicationAsync`: chặn sinh viên nộp đơn qua danh sách chung nếu đã có đề xuất ở trạng thái `APPROVED_PENDING_HARDCOPY` hoặc `COMPLETED`.
2. **API Controllers (`SmartOjt.API`):**
   - Thêm [`ProposalsController.cs`](backend/src/SmartOjt.API/Controllers/ProposalsController.cs) với 11 endpoints:
     - Student: `GET /api/v1/students/me/proposals`, `POST /api/v1/students/me/proposals`, `GET /api/v1/proposals/{id}`, `PUT /api/v1/proposals/{id}`, `POST /api/v1/proposals/{id}/documents`, `DELETE /api/v1/proposals/{id}/documents/{docId}`, `GET /api/v1/proposals/{id}/documents/{docId}/signed-url`, `POST /api/v1/proposals/{id}/submit`, `POST /api/v1/proposals/{id}/withdraw`.
     - Admin: `GET /api/v1/admin/proposals`, `PATCH /api/v1/admin/proposals/{id}/decision`.
   - Thêm policy `RolePolicies.StudentOrAdmin` trong `RolePolicies.cs` & `Program.cs`.
   - Cập nhật `FilesController.cs` để trả đúng MIME type cho ảnh `.png`, `.jpg`, `.jpeg` bên cạnh `.pdf`.

### Tài liệu `docs/` cần đồng bộ sau khi hoàn tất
- `docs/03. Functional Requirements.docx`, `docs/07. API Specification.docx`, `docs/08. OpenAPI Specification.yaml` (bổ sung nhóm thẻ `PRP` và 11 endpoints đề xuất doanh nghiệp).

---

## Amendment #003 — Bổ sung Tab "Đề xuất OJT" và giao diện Student FE (Bước 3)

- **Ngày ghi nhận:** 2026-12-03
- **Lý do:** Bổ sung tab điều hướng `Đề xuất OJT` trên Student topbar và 3 màn hình nghiệp vụ Đề xuất Doanh nghiệp OJT ngoài danh sách theo Mục 5 Tài liệu hướng dẫn OJT.

### Chi tiết thay đổi (Bước 3: Student Frontend)

1. **Biểu mẫu chính thức (`frontend/public/templates/`):**
   - Sao chép 2 biểu mẫu gốc sang `don-de-xuat-doanh-nghiep-ojt.docx` và `mau-bien-ban-thoa-thuan-ojt-mou.docx` để sinh viên tải trực tiếp.
2. **Màn hình Student mới ([`frontend/src/features/student/proposals.tsx`](frontend/src/features/student/proposals.tsx)):**
   - `ProposalsPage` (`/student/proposals`): hiển thị hạn nộp (Thứ Sáu tuần 12), SLA thẩm định 7 ngày làm việc, 3 điều kiện Mục 5.1, link tải 2 file mẫu `.docx`, và danh sách hồ sơ đề xuất của sinh viên.
   - `ProposalEditorPage` (`/student/proposals/new`, `/student/proposals/:proposalId/edit`): Wizard 4 bước (Kiểm tra 3 điều kiện 5.1 → Phiếu đề xuất DN OJT đầy đủ trường theo mẫu `.docx` → Upload `PROPOSAL_FORM`, `EVIDENCE`, `MOU` hoặc chọn `DeferMou` → Xem lại, Lưu nháp & Nộp).
   - `ProposalDetailPage` (`/student/proposals/:proposalId`): xem chi tiết hồ sơ, hạn SLA 7 ngày làm việc, phản hồi của P. QHDN, hướng dẫn nộp bản cứng tại Phòng 801, xem PDF/ảnh đính kèm qua signed URL, bổ sung MOU/minh chứng và rút hồ sơ.
3. **Điều hướng & Tích hợp:**
   - [`Shells.tsx`](frontend/src/components/layout/Shells.tsx): thêm tab `Đề xuất OJT` (`/student/proposals`) vào `NAV.STUDENT`.
   - [`App.tsx`](frontend/src/app/App.tsx): khai báo 4 route `/student/proposals*`.
   - [`format.ts`](frontend/src/lib/format.ts): thêm nhãn trạng thái `NEED_SUPPLEMENT`, `APPROVED_PENDING_HARDCOPY`.
   - [`pages.tsx`](frontend/src/features/student/pages.tsx): thêm banner dẫn sang `/student/proposals` ở `JobSearchPage` và điều hướng thông báo `PROPOSAL` ở `NotificationsPage`.

### Tài liệu `docs/` cần đồng bộ sau khi hoàn tất
- `docs/09. UI Screen Specification.docx` & `docs/10. SRS: SmartOJT System.docx` (bổ sung 3 màn hình Student mới `SCR-33..35`).

---

## Amendment #004 — Migration SQL tăng dần & sửa lỗi hiển thị nút Tạo mới khi API lỗi

- **Ngày ghi nhận:** 2026-12-03
- **Nguyên nhân lỗi đã phát hiện:**
  1. Tiến trình `SmartOjt.API` đang chạy bản build cũ chưa có `ProposalsController` nên `GET /api/v1/students/me/proposals` trả `404`.
  2. Database `SmartOjt` trên container `prototype-sqlserver-1` (`localhost,11433`) chưa được chạy script cập nhật thêm 2 bảng `EnterpriseProposal`, `EnterpriseProposalDocument` và cột `TermEnrollment.Placed_Proposal_ID`.
  3. Tại `ProposalsPage` (`frontend/src/features/student/proposals.tsx`), nút `Tạo đề xuất mới` vẫn hiển thị khi query `my-proposals` đang lỗi (`q.isSuccess` chưa được kiểm tra).
- **Đã xử lý:**
  - Tạo script migration idempotent [`database/schema/03_add_enterprise_proposal.sql`](database/schema/03_add_enterprise_proposal.sql) (có `SET QUOTED_IDENTIFIER ON`) và thực thi thành công trên `prototype-sqlserver-1`.
  - Cập nhật `canCreate` trong [`ProposalsPage`](frontend/src/features/student/proposals.tsx) yêu cầu `q.isSuccess`.
  - Khởi động lại `SmartOjt.API` ở chế độ `Development` trên port `5000`; kiểm tra log thực tế `GET /api/v1/students/me/proposals` đã trả `200 OK`.
