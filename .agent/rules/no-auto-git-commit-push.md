# Quy tắc: Tuyệt đối không tự động Commit và Push lên Git / GitHub

> **Mức độ ưu tiên:** BẮT BUỘC (CRITICAL / BLOCKER)  
> **Áp dụng cho:** Tất cả các Agent (Antigravity Assistant, Subagents, Tools)

---

## 1. Mục đích & Phạm vi
Nhằm đảm bảo an toàn tuyệt đối cho kho mã nguồn (repository), ngăn ngừa các rủi ro phát sinh commit rác, push nhầm nhánh, ghi đè lịch sử git hoặc đưa mã nguồn chưa qua kiểm duyệt lên remote repository (GitHub / GitLab).

---

## 2. Các quy định nghiêm ngặt (Strict Rules)

### Điều 1: CẤM TỰ ĐỘNG CHẠY `git commit`
- **Agent tuyệt đối không được tự ý thực thi lệnh `git commit`** sau khi chỉnh sửa code, fix bug hay tạo mới tính năng.
- Lệnh `git commit` CHỈ được phép thực hiện khi và chỉ khi **User đưa ra chỉ thị rõ ràng, tường minh bằng lời** (Ví dụ: *"tiến hành commit"*, *"chia nhỏ commit giúp mình"*, *"commit code lại"*).
- Nếu User chỉ yêu cầu: *"sửa lỗi X"*, *"viết tính năng Y"*, *"tạo nhánh Z và điều chỉnh"*, Agent **CHỈ chỉnh sửa file trong working tree**, chạy test/build xác minh và **DỪNG LẠI** ở bước báo cáo kết quả.

### Điều 2: CẤM TỰ ĐỘNG CHẠY `git push`
- **Agent tuyệt đối không được tự ý thực thi lệnh `git push`** (bao gồm cả `git push origin <branch>`, `git push --force`, `git push --force-with-lease`).
- Thao tác đẩy mã nguồn lên GitHub/remote phải luôn luôn do **User trực tiếp thực hiện** hoặc **User yêu cầu rõ ràng từng lệnh bằng văn bản** trong hội thoại.

### Điều 3: Trách nhiệm khi hoàn tất chỉnh sửa code
Sau khi hoàn tất chỉnh sửa hoặc viết mới mã nguồn:
1. Kiểm tra biên dịch (`build`) và chạy kiểm thử (`test`) nội bộ để đảm bảo không gãy ứng dụng.
2. Kiểm tra `git status` để xác nhận danh sách các tệp đã thay đổi.
3. Để nguyên mã nguồn ở trạng thái **chưa commit (unstaged / uncommitted changes)** trong thư mục làm việc để User tự review trực quan (qua git diff, VSCode, GitLens, GitHub Desktop, v.v.).
4. Báo cáo rõ ràng:
   - Các file đã chỉnh sửa / tạo mới.
   - Kết quả biên dịch và unit test.
   - Nhắc User tự kiểm tra và chủ động thực hiện commit / push theo ý muốn.
