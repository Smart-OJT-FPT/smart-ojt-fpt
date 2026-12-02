# Brief chung cho agent sinh tài liệu docs/ (SmartOJT)

Đọc trước: `plan/8. Docs Generators/README.md` (mục 1 quyết định DOC-01..09, mục 2 bảng định dạng, mục 3 nội dung từng file).

## Quy tắc bắt buộc
1. **Định dạng giống hệt file mẫu** tại `/Users/nguyenvanminhtam/Documents/AI-Modern/docs/<cùng tên>`: khổ giấy, hướng, lề, font, cỡ chữ, màu chữ (đen), viền bảng, độ rộng cột, header/footer, kiểu tiêu đề, thứ tự mục. Cách làm: mở chính file mẫu làm gốc (`docx_kit.open_template` + `clear_body`, giữ sectPr/styles/footer), clone bảng mẫu (`docx_kit.clone_table`) rồi thay chữ. Không tự đặt style mới. Riêng 05 và 09 (mẫu làm bằng pandoc): sinh Markdown rồi `pandoc -f markdown -t docx --reference-doc="<mẫu>" -o <out>`, sau đó đặt lại khổ A4 ngang như mẫu.
2. **Chỉ thay nội dung**: mọi chữ VeggieLife (Veggie, MoMo, payOS, Goong, Whisper, Group 7, SWP391, VIP, công thức chay...) phải thay bằng nội dung SmartOJT. Footer/tiêu đề dùng `SmartOJT Core Platform | <tên tài liệu như mẫu>`. Trang bìa, Revision History, "Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)", "Nhóm 2 · VETERAN", "Môn học: AI Modern — Fall 2026", Ban Thẩm định: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương; ngày 02/12/2026, Version 1.0. Lấy khuôn trang bìa từ `docs/01. Business Rules.docx` nếu mẫu có trang bìa.
3. **Không bịa**: ID, tên bảng, tên cột, route, mã lỗi, mã BR, tham số, trạng thái chỉ lấy từ:
   - `plan/8. Docs Generators/master_spec/` (catalog UC/FN/SCR, errors; import qua `master_spec.catalog`, `master_spec.errors`, `master_spec.shared`)
   - `plan/4. Data Modeling/2. Logical ERD/model_data.py` (28 bảng, 273 cột)
   - `docs/01. Business Rules.docx` / `generate_01_business_rules.py` (78 BR, mã lỗi mục 3) và `appendix_data_01.py` (APPX_A tham số, APPX_B trạng thái)
   - `plan/0..9` README (nghiệp vụ, flow, kiến trúc, cấu trúc source), `.env.example`, `docker-compose.yml`
   Thiếu dữ liệu thì ghi vào mục Open Issues/Phụ lục của tài liệu, không tự chế.
4. **Văn phong**: tiếng Việt học thuật (riêng file 10 tiếng Anh), không emoji, không callout màu, chữ đen.
5. **Chỗ cần ảnh màn hình / dữ liệu UI chưa có**: giữ đúng vị trí Figure của mẫu, chèn đoạn in nghiêng "[Screen mockup will be added after UI implementation — SCR-xx]" (09, 10) và liệt kê vào phụ lục "Nội dung cần bổ sung" ở cuối file.
6. **Phạm vi**: chỉ tạo/sửa generator của mình `plan/8. Docs Generators/generate_<NN>_*.py` (+ file dữ liệu riêng `master_spec/data_<NN>_*.py` nếu cần) và file đầu ra trong `docs/`. **Không sửa** catalog_*.py, errors.py, shared.py, docx_kit.py, model_data.py, generate_01 (agent khác dùng chung); cần đổi thì báo trong report. Không git commit.
7. **Tiết kiệm token**: đừng đọc toàn bộ file mẫu lớn. Chuyển mẫu sang markdown bằng pandoc rồi chỉ đọc dàn ý (`grep '^#\|^\*\*'`) và 1–2 đơn vị mẫu đầy đủ (một UC, một thẻ FN...). Dùng python-docx để đọc cấu trúc bảng mẫu (số cột, độ rộng) thay vì đọc XML.
8. **Kiểm tra trước khi báo xong**: chạy generator bằng `python3` (không dùng -I); mở lại docx bằng python-docx; quét chuỗi cấm ở quy tắc 2 và emoji (0 kết quả); so khổ giấy, footer, font chính với mẫu; báo số mục/bảng sinh ra và danh sách "Nội dung cần bổ sung".
