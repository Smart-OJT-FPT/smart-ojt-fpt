# Conceptual ERD – SmartOJT (23 thực thể, 31 quan hệ)

> **Skill:** `conceptual-data-modeling` (quy tắc, 5 Quality Gates) và `conceptual-ERD` (`ErdDiagram` sinh `.drawio`). **Nguồn thực thể và bản số:** [README Data Modeling](../README.md) mục 3 (3.1 thực thể, 3.2 bản số, 3.4 quyết định D1–D12).
> **File:** [OJT_Conceptual_ERD.drawio](OJT_Conceptual_ERD.drawio) (mở và sửa bằng draw.io), [OJT_Conceptual_ERD.svg](OJT_Conceptual_ERD.svg), sinh bởi [build_conceptual_erd.py](build_conceptual_erd.py). Chạy `python3 build_conceptual_erd.py` để dựng lại và chạy bộ kiểm tra. Mức tiếp theo: [2. Logical ERD](../2.%20Logical%20ERD/README.md).

![Conceptual ERD SmartOJT](OJT_Conceptual_ERD.svg)

## 1. Quy ước vẽ

- **Pure Crow's Foot**, không hình thoi Chen; thực thể là hình chữ nhật 1 nét, đường nối trực giao liền nét đen trắng; nhãn quan hệ là động từ tiếng Anh trên nền trắng.
- **Giữ nguyên M:N trực tiếp**, không có bảng trung gian ở mức này (5 quan hệ M:N: `JobPosting`–`Skill`, `JobPosting`–`Major`, `CV`–`Skill`, `Interview`–`OrganizationMember`, `ChatMessage`–`KnowledgeDocument`).
- Ký hiệu tại một đầu cho biết **số thể hiện của thực thể ở đầu đó ứng với một thể hiện của thực thể kia**. Ví dụ `Organization` (1) `posts` `JobPosting` (0..N).
- Bố cục lưới thẳng hàng, tìm bằng tìm kiếm ngẫu nhiên có kiểm tra va chạm (`--search`), chốt trong `LAYOUT` nên chạy lại ra cùng hình. Bố cục 4 cột thẳng hàng (mỗi cột 5-6 thực thể) (mỗi cột 4 hoặc 5 thực thể) theo yêu cầu, nên còn 4 giao cắt vẽ bằng cầu nhảy bán nguyệt. 0 đường đè lên hộp thực thể.

## 2. Danh sách 23 thực thể

| Nhóm | Thực thể |
|---|---|
| Danh tính và tổ chức | `Account`, `StudentProfile`, `Organization`, `OrganizationMember`, `Major`, `Skill` |
| Kỳ OJT | `OjtTerm`, `TermMilestone`, `TermSetting`, `TermEnrollment` |
| Cấu hình hệ thống | `SystemConfig` (nối `Account` qua `updates`: người chỉnh gần nhất) |
| Tuyển dụng và ứng tuyển | `JobPosting`, `CV`, `Application`, `ApplicationStatusHistory` |
| Phỏng vấn và Offer | `Interview`, `Offer` |
| AI và hội thoại | `AiAnalysis`, `AiAnalysisItem`, `KnowledgeDocument`, `ChatSession`, `ChatMessage` |
| Thông báo | `Notification` |

Mô tả, thuộc tính chính và mã nghiệp vụ của từng thực thể nằm ở README Data Modeling mục 3.1; thuộc tính chi tiết nằm ở Logical.

## 3. Quan hệ và bản số (30)

| # | Thực thể A | Bản số tại A | Nhãn | Bản số tại B | Thực thể B |
|---|---|:-:|---|:-:|---|
| 1 | `Account` | 1 | has | 0..1 | `StudentProfile` |
| 2 | `StudentProfile` | 1 | enrolls in | 0..N | `TermEnrollment` |
| 3 | `OjtTerm` | 1 | includes | 0..N | `TermEnrollment` |
| 4 | `OjtTerm` | 1 | schedules | 0..N | `TermMilestone` |
| 5 | `OjtTerm` | 1 | configures | 0..N | `TermSetting` |
| 6 | `Organization` | 1 | employs | 1..N | `OrganizationMember` |
| 7 | `Account` | 0..1 | acts as | 0..N | `OrganizationMember` |
| 8 | `Organization` | 1 | posts | 0..N | `JobPosting` |
| 9 | `OjtTerm` | 1 | opens | 0..N | `JobPosting` |
| 10 | `JobPosting` | 0..N | requires | 0..N | `Skill` |
| 11 | `JobPosting` | 0..N | suits | 0..N | `Major` |
| 12 | `Major` | 1 | majors in | 0..N | `StudentProfile` |
| 13 | `StudentProfile` | 1 | owns | 0..N | `CV` |
| 14 | `CV` | 0..N | lists | 0..N | `Skill` |
| 15 | `TermEnrollment` | 1 | submits | 0..N | `Application` |
| 16 | `JobPosting` | 1 | receives | 0..N | `Application` |
| 17 | `CV` | 1 | attached to | 0..N | `Application` |
| 18 | `Application` | 1 | logs | 1..N | `ApplicationStatusHistory` |
| 19 | `Application` | 1 | schedules | 0..N | `Interview` |
| 20 | `Interview` | 0..N | conducted by | 1..N | `OrganizationMember` |
| 21 | `Application` | 1 | results in | 0..N | `Offer` |
| 22 | `Application` | 0..1 | evaluated by | 0..N | `AiAnalysis` |
| 23 | `JobPosting` | 0..1 | reviewed by | 0..N | `AiAnalysis` |
| 24 | `CV` | 0..1 | scored by | 0..N | `AiAnalysis` |
| 25 | `AiAnalysis` | 1 | contains | 0..N | `AiAnalysisItem` |
| 26 | `StudentProfile` | 1 | opens | 0..N | `ChatSession` |
| 27 | `ChatSession` | 1 | contains | 1..N | `ChatMessage` |
| 28 | `ChatMessage` | 0..N | cites | 0..N | `KnowledgeDocument` |
| 29 | `Account` | 1 | receives | 0..N | `Notification` |
| 30 | `Application` | 0..1 | confirms | 0..1 | `TermEnrollment` |
| 31 | `Account` | 0..1 | updates | 0..N | `SystemConfig` |

Ghi chú: quan hệ 30 `Application`–`TermEnrollment` (`confirms`, 0..1 : 0..1) giữ BR-01 (mỗi SV chốt một vị trí mỗi kỳ, quyết định D2). Quan hệ `AiAnalysis` với `Application`/`JobPosting`/`CV` là **đúng một đích**, ràng buộc này ghi ở Logical (CHECK).

## 4. Kiểm tra bẫy dữ liệu

- **Chasm Trap:** chuỗi `StudentProfile → TermEnrollment → Application → Interview / Offer` có đầu cha luôn bắt buộc (1), không đi qua thực thể trung gian tùy chọn.
- **Fan Trap:** `Interview` và `Offer` cùng là con của `Application` nhưng không liên hệ trực tiếp với nhau, nên không phát sinh số liệu sai khi tổng hợp.

## 5. Kết quả Quality Gates

```text
PASS G1 0 bảng trung gian (không thực thể kiểu A_B)
PASS G2 23 thực thể + 1 banner là hình chữ nhật 1 nét (rounded=0)
PASS G3 đường nối trực giao, liền nét, đen
PASS G4 0 hình thoi
PASS G5 .drawio và .svg parse được
PASS Bổ sung: 0 đường đè hộp (0); giao cắt 10 (đồ thị không phẳng) vẽ bằng cầu nhảy; 4 cột, mỗi cột 5-6 thực thể
Entities: 23 Relationships: 31
```
