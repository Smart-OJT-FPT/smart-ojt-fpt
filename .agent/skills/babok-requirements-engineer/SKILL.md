---
name: babok-requirements-engineer
description: >-
  Use this skill during Hackathon Part 2 (Idea) and Part 3 (Target User & Scope Cutting) to apply
  BABOK v3 and Software Requirements principles for stakeholder analysis, user persona modeling,
  acceptance criteria drafting, and ruthless scope cutting (MUST-BUILD vs DONT-BUILD).
---

# BABOK Requirements Engineering & Scope Cutting Skill

Dành riêng cho **Giai đoạn 2 (Định nghĩa ý tưởng)** và **Giai đoạn 3 (Xác định đối tượng & Cắt giảm phạm vi)** dựa trên chuẩn **BABOK® Guide v3** và cẩm nang **Software Requirements (Karl Wiegers)**.

---

## 1. Mục đích cốt lõi
1. **Chuyển hóa Ý tưởng thô thành Yêu cầu kỹ thuật chuẩn (Requirements Elicitation & Analysis)**: Tách bạch rõ ràng giữa Business Requirements, Stakeholder Requirements, và Solution Requirements (Functional & Non-Functional).
2. **Kỷ luật Cắt giảm phạm vi (Ruthless Scope Cutting)**: Lập danh sách phân loại tính năng theo mô hình MoSCoW (Must have, Should have, Could have, Won't have). Trong 48h, **chỉ giữ lại Must-have** và kiên quyết loại bỏ phần còn lại.
3. **Mô hình hóa Người dùng & Ngữ cảnh (User Persona & Use Cases)**: Xác định người dùng cuối, tần suất sử dụng, mục tiêu và rào cản hành vi để thiết kế luồng Zero-Friction.

---

## 2. Quy trình phân tích theo chuẩn BABOK v3

### Bước 1: Xác định Business Need & Problem Statement (BABOK Chapter 3 & 4)
- **Vấn đề thực tế (Problem)**: Mô tả chính xác tổn thất hoặc sự bức xúc mà khách hàng đang chịu đựng.
- **Tác động (Impact)**: Đo lường mức độ ảnh hưởng (thời gian lãng phí, chi phí, cơ hội bị bỏ lỡ).
- **Mục tiêu thành công (Success Criteria)**: Định lượng được (Ví dụ: Giảm thời gian phản biện từ 4 giờ xuống còn 7 giây).

### Bước 2: Phân loại Yêu cầu (Requirements Classification Schema)
- **Business Requirements**: Mục tiêu cấp cao của giải pháp hackathon (Sản phẩm làm ra để chứng minh điều gì?).
- **User Requirements**: Người dùng cần làm gì trên hệ thống (Nhập ý tưởng -> Bấm nút -> Nhận báo cáo).
- **Functional Requirements**: Các hàm xử lý (Orchestrator phân loại, 4 Specialist chạy song song, tính điểm toán học).
- **Non-Functional Requirements (Quality Attributes)**:
  - *Performance*: Kết quả phân tích phải trả về trong vòng 7–10 giây.
  - *Usability*: Mobile-first, quét mã QR dùng ngay, không cần đăng nhập/đăng ký.
  - *Reliability*: Khả năng chịu tải tối thiểu 50 người bấm đồng thời qua cơ chế Queue.

### Bước 3: Lập ma trận Cắt giảm phạm vi (Scope Cutting Matrix)

| Tiêu chí | MUST BUILD (Bắt buộc trong 48h) | DONT BUILD (Tuyệt đối không làm trong 48h) |
| :--- | :--- | :--- |
| **Authentication** | ❌ Không làm (Zero-friction, không login) | Đăng nhập Google/Facebook, Quên mật khẩu, JWT Session phức tạp |
| **Thanh toán & Ví** | ❌ Không làm | Cổng thanh toán Stripe/VNPAY, mua gói Pro, hóa đơn |
| **Quản trị dữ liệu** | In-memory Queue hoặc file JSON đơn giản | Database PostgreSQL/MongoDB phức tạp, Migration, CMS Admin |
| **Giao diện** | Giao diện Single Page Mobile-first tinh gọn | Dark mode switch, cài đặt Profile, tùy biến giao diện |
| **Agent Core** | 1 luồng duy nhất: Input -> 6 Agents -> Report | Cho phép người dùng tùy biến prompt hoặc chat qua lại vô tận |

---

## 3. Mẫu Prompt Phân tích Yêu cầu BABOK (Prompt Template)

```markdown
Bạn là một Chuyên gia Kỹ nghệ Yêu cầu (Lead Business Analyst) theo chuẩn BABOK v3.
Hãy phân tích và cấu trúc lại yêu cầu cho sản phẩm sau đây phục vụ cuộc thi Hackathon 48 giờ:

SẢN PHẨM: [Mô tả sản phẩm]

HÃY XUẤT RA BÁO CÁO YÊU CẦU TINH GỌN:
1. PROBLEM & OBJECTIVE:
   - Business Need: Vấn đề cốt lõi.
   - Success Metric: Chỉ số thành công đo lường được trong 48h.
2. STAKEHOLDER & USER PERSONA:
   - Đối tượng người dùng mục tiêu (Persona, bối cảnh, rào cản).
   - Quy tắc thiết kế (Ví dụ: Mobile-first, No-login).
3. SCOPE DEFINITION (BẮT BUỘC):
   - Danh sách 3 tính năng BẮT BUỘC PHẢI CÓ (Must-Have).
   - Danh sách 5 tính năng TUYỆT ĐỐI NÓI "KHÔNG" (Won't-Have) và lý do cắt giảm.
4. ACCEPTANCE CRITERIA:
   - Tiêu chí nghiệm thu rõ ràng (Gherkin format: Given - When - Then) cho luồng chạy chính.
```
