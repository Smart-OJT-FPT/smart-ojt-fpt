---
name: project-analysis-site
description: Dựng trang web "phân tích đề tài" kiểu landing page cho đồ án / checkpoint môn học (FPT, SWP391, OJT, AI Modern…), gồm 6 mục Group & Project Topic, Actors & Features (use case diagram), Main-flows (swimlane UML), Technologies (System Architecture có logo thật), Scope (context diagram DFD mức 0), Business Rules, rồi deploy lên Vercel. Dùng skill này mỗi khi người dùng muốn trình bày, tổng hợp hay "đưa lên web" phần phân tích yêu cầu / SRS / checkpoint của đề tài, cần vẽ swimlane, use case, context diagram, system architecture, hoặc nói "làm giống trang SmartOJT", "phong cách slide website", "trang phân tích đề tài", kể cả khi họ chỉ đưa tài liệu khảo sát (.docx, .md) và bảo "tìm điểm chung rồi đưa lên web".
---

# Trang phân tích đề tài (phong cách SmartOJT)

Mẫu đã chạy thật: https://smartojt-veteran.vercel.app (bản đầy đủ trong `assets/example/index.html`).

Trang là **một file HTML tự chứa**: một màn hình mở đầu kiểu landing page, sau đó là 6 mục đánh số theo khung checkpoint. Mọi sơ đồ là SVG sinh bằng Python (không cần draw.io, không cần thư viện JS), nên sửa dữ liệu rồi chạy lại là ra sơ đồ mới, đồng thời xuất được file `.svg` riêng để chèn vào báo cáo.

## Những điều người dùng đã chốt (giữ nguyên khi làm trang mới)

Các quy tắc này đến từ phản hồi thật trong quá trình làm, hiểu lý do để áp dụng đúng:

- **Ít chữ, để sơ đồ nói.** Cái gì sơ đồ đã thể hiện thì không viết lại bằng chữ: không chú thích dưới sơ đồ, không thẻ actor khi đã có use case, không thẻ công nghệ khi đã có sơ đồ kiến trúc, không bảng tính năng, không hàng số liệu (3 actor / 4 flow…). Chỉ giữ chữ cho thứ sơ đồ không chứa được: thông tin nhóm, vấn đề / mục tiêu, phạm vi trong/ngoài, quy tắc nghiệp vụ.
- **Đúng 10 Business Rules quan trọng nhất** và **4 main flow**. Nhiều hơn thì gộp; nội dung mỗi BR ngắn, chỉ cột Mã + Quy tắc.
- **Logo thật của bên thứ ba** trong sơ đồ kiến trúc (Next.js, NestJS, PostgreSQL, Google, Gemini…). Không tự vẽ icon giả. Thứ không có logo công khai (hệ thống nội bộ như FAP, code tự viết) mới dùng ô chữ viết tắt.
- **Landing dàn hai bên:** header có logo sự kiện bên trái, logo trường bên phải, tên nhóm ở giữa; hero 2 cột (trái: tiêu đề + mô tả + nút "Xem phân tích ↓"; phải: thẻ 4 main flow đánh số 01–04). Trên điện thoại tự xếp 1 cột.
- **Bỏ actor không có trong tài liệu của nhóm.** Khi người dùng bỏ một actor, bỏ luôn các tính năng / flow / BR chỉ phục vụ actor đó và chuyển chúng sang "Ngoài phạm vi".
- **Giữ thông tin hiện có, chỉ bổ sung** khi người dùng đưa tài liệu mới, trừ khi họ nói rõ là thay thế.
- Viết tiếng Việt, câu ngắn, giọng tự nhiên. Con số trong BR là đề xuất thì ghi một dòng lưu ý cần xác nhận.

## Phong cách thiết kế

- Nền trắng / off-white, chữ `#1F2937`, cam nhấn `#F7863B` cho nút và trạng thái chọn (chữ trên nút cam là nâu đậm `#3A1A06` để đạt AA), cam đậm `#C2410C` cho chữ nhấn, xanh `#2563EB` cho "hệ thống tự làm". Token đầy đủ (cả dark mode) ở đầu `<style>` của `assets/template.html`.
- Font Be Vietnam Pro (Google Fonts) + system fallback.
- Mục = thẻ trắng bo 16px, số mục trong ô cam; mục lục dạng pill dính trên đầu khi cuộn.
- Sơ đồ đen trắng kiểu sách giáo khoa (giống mẫu draw.io của môn), điểm nhấn màu rất ít: lane Sinh viên cam nhạt, lane Backend xanh nhạt, hình thoi rẽ nhánh cam.

## Quy trình

1. **Đọc tài liệu nguồn** (docx: `textutil -convert txt -stdout file.docx` trên macOS). Nếu có nhiều bản, lập bảng điểm chung: chủ đề, actor, flow, BR, công nghệ, phạm vi; chọn cái xuất hiện ở ≥2 tài liệu, ghi lại điểm khác nhau cần chốt.
2. **Sao chép** `assets/template.html` và cả thư mục `scripts/` sang thư mục làm việc (vd `plan/<slug>/src/`). Đừng sửa trực tiếp trong skill.
3. **Sửa nội dung chữ** trong template: header (logo, tên nhóm), hero, 4 thẻ flow bên phải, mục 1 (thành viên, tên đề tài, vấn đề, mục tiêu), mục 5 (phạm vi), mục 6 (10 BR). Giữ nguyên các placeholder `{{USECASE}} {{FLOW1}}…{{FLOW4}} {{ARCH}} {{CONTEXT}} {{STATE}}`.
4. **Sửa dữ liệu sơ đồ** — xem `references/diagrams.md` để biết từng hàm nhận dữ liệu gì và quy tắc đi dây:
   - Swimlane: `lanes1/nodes1/edges1 … lanes4/nodes4/edges4` trong `scripts/build.py`.
   - Vòng đời trạng thái: `names`, `trans` trong `build.py`.
   - Context DFD: các lệnh `line(...)` và `ent(...)` trong `scripts/context_dfd.py`.
   - Use case + kiến trúc: `uc = {...}`, `rel(...)`, `actor(...)`, `tiles`, `svcs` trong `scripts/arch_usecase.py`.
   - Logo mới: `scripts/add_logos.py` (hỏi người dùng trước khi tải gói `@iconify-json/logos`, CC0).
5. **Build:**
   ```bash
   python3 -I scripts/build.py template.html ../index.html ../diagrams ../site/index.html
   ```
   Ra 3 thứ: `index.html` (dạng fragment, dùng cho Artifact claude.ai), `diagrams/*.svg` (file riêng có style, nền trắng, mở được bằng draw.io / trình duyệt), `site/index.html` (HTML đầy đủ để deploy). Chép logo vào `site/assets/` và `diagrams/` vào `site/diagrams/`.
6. **Kiểm tra bằng mắt từng sơ đồ** trước khi đưa người dùng: `qlmanage -t -s 1200 -o <dir> diagrams/X.svg` rồi xem ảnh PNG. Tìm chữ tràn hộp, nhãn đè đường, đường cắt ngang hộp, logo lệch. Sửa tọa độ rồi build lại. Đây là bước hay bị bỏ sót nhất và là nơi lỗi hay nằm nhất.
7. **Xuất bản:**
   - Vercel (công khai): trong thư mục `site/`: `npx -y vercel@latest link --yes --project <tên>` rồi `npx -y vercel@latest deploy --prod --yes`. Hỏi tên project nếu người dùng chưa nói; nhắc rằng trang công khai (có tên thành viên).
   - Artifact claude.ai (riêng tư): publish `index.html` kèm `files` cho `assets/*.png`.
   - Kiểm tra trang thật ở 1440px và 375px (không tràn ngang).

## Mẹo làm nhanh

Khi người dùng muốn nhanh, chia việc song song: một luồng vẽ swimlane (chỉ sửa `build.py`), một luồng sửa kiến trúc / use case / context (chỉ sửa `arch_usecase.py`, `context_dfd.py`), còn luồng chính viết nội dung template. Mỗi luồng chỉ đụng file của mình, rồi build một lần ở cuối.
