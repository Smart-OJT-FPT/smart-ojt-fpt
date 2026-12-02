---
name: hackathon-ideation-blindspot
description: >-
  Use this skill during Hackathon Part 1 (Brainstorm) and Part 2 (Idea Definition) to discover
  fatal blind spots in AI product ideas, enforce strict anti-sycophancy critique, screen for
  Responsible AI high-risk domains, and distill the concept into an authoritative 1-sentence definition.
---

# Hackathon Ideation & BlindSpot Detection Skill

Dành riêng cho **Giai đoạn 1 (Brainstorm - 2h)** và **Giai đoạn 2 (Định nghĩa ý tưởng - 1h)** trong khuôn khổ phát triển sản phẩm AI 48 giờ.

---

## 1. Mục đích cốt lõi
1. **Chống khen xã giao (*Anti-Sycophancy*)**: Ép AI từ bỏ thói quen vuốt ve ý tưởng của người dùng. AI đóng vai nhà phê bình phản biện gay gắt nhất.
2. **Tìm 3 điểm mù chí tử (*Top 3 Fatal Blind Spots*)**: Lỗ hổng khiến sản phẩm chắc chắn gãy khi đem ra thị trường hoặc trình bày trước giám khảo.
3. **Sàng lọc miền rủi ro cao (*Responsible AI Domain Gate*)**: Cảnh báo bắt buộc Human-in-the-loop nếu thuộc các lĩnh vực nhạy cảm.
4. **Công thức định nghĩa sản phẩm trong đúng 1 câu**: Tiêu chuẩn vàng để loại bỏ mọi tính năng phát sinh làm vỡ timeline 48h.

---

## 2. Quy trình thực hiện từng bước

### Bước 1: Thu thập 10 nỗi đau & Lọc bài toán (Part 1 - Brainstorm)
Yêu cầu người dùng liệt kê tối thiểu 10 sự bức xúc lặp lại hàng tuần. Chọn 1 sự bức xúc thoả mãn:
- Có người thật để phỏng vấn/kiểm chứng ngay ngày mai.
- Đi qua bộ lọc 3 câu hỏi **Yes/No**:
  1. *Có giải quyết trực tiếp nỗi bức xúc không?* (Nếu gián tiếp -> LOẠI)
  2. *Đây là một sản phẩm độc lập hay chỉ là một tính năng của app khác?* (Nếu chỉ là tính năng phụ -> LOẠI)
  3. *Có thể lập trình xong bản chạy được trong 48 giờ không?* (Nếu cần train lại model lớn hoặc backend phức tạp -> LOẠI)

### Bước 2: Kiểm tra Danh sách Miền rủi ro cao (Responsible AI Screening)
Nếu ý tưởng thuộc một trong các lĩnh vực sau, **bắt buộc đánh dấu nhãn cảnh báo đỏ** và thêm cơ chế Human-in-the-loop:
- Y tế / Chẩn đoán sức khỏe
- Tài chính / Tín dụng / Đầu tư tiền bạc
- Tuyển dụng / Đánh giá nhân sự
- Pháp lý / Tư vấn luật
- Chấm điểm thi cử / Học thuật
- Sinh trắc học / Nhận diện danh tính
- Dữ liệu liên quan đến Trẻ em

### Bước 3: Đóng vai 4 Chuyên gia Phản biện (Specialists)
Phân tích ý tưởng dưới 4 góc nhìn độc lập:
1. **User Advocate**: Người dùng có thực sự chịu bỏ công cụ cũ sang dùng cái này không? Động lực quay lại là gì?
2. **Market Analyst**: Đối thủ sừng sỏ đã có giải pháp này chưa? Tại sao họ không làm?
3. **Lead Engineer**: Điểm kỹ thuật nào dễ vỡ nhất trong 48 giờ? API nào dễ nghẽn?
4. **Responsible AI Auditor**: Hệ thống có khả năng thiên vị (bias), ảo giác (hallucination) hay gây tổn hại dữ liệu người dùng không?

### Bước 4: Công thức Định nghĩa Sản phẩm 1 Câu (Part 2 - Idea)
Bắt buộc người dùng và Agent tuân thủ cú pháp chuẩn:

> **"[Tên sản phẩm]** giúp **[Đối tượng mục tiêu cụ thể]** làm **[Nhiệm vụ cốt lõi]** bằng cách **[Cơ chế AI hoạt động]**, và mang lại cho họ **[Kết quả đo lường được]**."

*Cấm tuyệt đối các từ ngữ sáo rỗng (buzzwords):* `smart`, `platform`, `ecosystem`, `cutting-edge`, `optimize`, `next-generation`.

---

## 3. Mẫu Prompt Phản biện Thực chiến (Copy-Paste Template)

```markdown
Bạn là một Giám khảo Hackathon AI cực kỳ khó tính và là một Product Lead kỳ cựu.
Nhiệm vụ của bạn là bẻ gãy ý tưởng sau đây để giúp đội thi không lãng phí 48 giờ:

Ý TƯỞNG: [Điền ý tưởng sơ bộ ở đây]

YÊU CẦU:
1. TUYỆT ĐỐI KHÔNG KHEN NGỢI, không dùng các câu mào đầu lịch sự như "Đây là ý tưởng tuyệt vời...".
2. Chỉ ra TOP 3 ĐIỂM MÙ CHÍ TỬ (Blind Spots) có thể khiến sản phẩm thất bại ngay khi demo.
3. Đánh giá rủi ro Responsible AI: Có thuộc High-risk Domain không? Cần cơ chế giám sát con người nào?
4. Viết lại ý tưởng này thành ĐÚNG 1 CÂU theo mẫu: "[Sản phẩm] giúp [ai] làm [gì] bằng cách [AI làm gì], mang lại [kết quả gì]".
5. Đề xuất 3 thứ CẦN LÀM và 4 thứ TUYỆT ĐỐI KHÔNG LÀM trong 48 giờ tới.
```
