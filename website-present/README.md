# SmartOJT · Trang phân tích đề tài

Trang web trình bày phân tích đề tài **SmartOJT** (Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI) của Nhóm 2 · VETERAN, AI Modern Fall 2026.

- **Trang chạy thật:** https://smartojt-veteran.vercel.app (công khai)
- **Bản riêng tư trên claude.ai:** https://claude.ai/artifact/QrPi8SDenHU2zoUv9uotor
- **Project Vercel:** `smartojt-veteran` (liên kết lưu trong `site/.vercel/project.json`)

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `src/template.html` | Khung trang và toàn bộ nội dung chữ (header, giới thiệu, mục 1–6). Có các chỗ giữ chỗ `{{USECASE}} {{FLOW1}}…{{FLOW4}} {{ARCH}} {{CONTEXT}} {{STATE}}` |
| `src/build.py` | Ghép template với sơ đồ; chứa luôn 4 swimlane và sơ đồ vòng đời đơn |
| `src/context_dfd.py` | Vẽ context diagram (DFD mức 0) |
| `src/arch_usecase.py` | Vẽ System Architecture (có logo thật) và Use case diagram |
| `src/add_logos.py`, `src/logos.json` | Bộ 21 logo công nghệ (Iconify logos, CC0) và công cụ thêm logo mới |
| `index.html`, `assets/` | Bản nhúng cho claude.ai (HTML rút gọn, không có khung `<html>`) |
| `diagrams/` | 7 sơ đồ `.svg` đứng riêng, nền trắng, để chèn vào báo cáo |
| `site/` | Thư mục deploy Vercel: `index.html` đầy đủ, `assets/`, `diagrams/`, `.vercel/` |

## Build

Chạy trong thư mục `src/`:

```bash
python3 -I build.py template.html ../index.html ../diagrams ../site/index.html
```

Lệnh ghi đè ba thứ: `../index.html`, `../diagrams/*.svg` và `../site/index.html`. Sau đó chép sơ đồ sang bản deploy:

```bash
cp ../diagrams/*.svg ../site/diagrams/
```

Khi chuyển thư mục, mình đã build lại từ `src/` và so từng file với bản đang chạy: cả 9 file giống hệt.

## Deploy

Chạy trong thư mục `site/`:

```bash
npx -y vercel@latest deploy --prod --yes
```

Chú ý:
- Trang **công khai**, có tên 5 thành viên nhóm.
- `site/.env.local` do Vercel CLI tạo (chứa token), đã nằm trong `site/.gitignore`. Không đẩy lên git.
- Logo AI Modern và FPT nằm ở `assets/` và `site/assets/`. Nếu đổi logo thì chép vào cả hai chỗ.

## Sửa nội dung

1. Sửa chữ trong `src/template.html`. Sơ đồ chỉnh trong `src/build.py`, `src/context_dfd.py`, `src/arch_usecase.py`.
2. Build, chép sơ đồ sang `site/`, deploy (các lệnh ở trên).
3. Xem lại từng sơ đồ bằng cách xuất ra PNG: `qlmanage -t -s 1200 -o <thư mục> diagrams/<tên>.svg` (macOS).

## Quy ước nội dung đã chốt

Giữ nguyên khi sửa tiếp (chi tiết trong skill `project-analysis-site`):
- Ít chữ, sơ đồ nói thay chữ; không có chú thích dưới sơ đồ.
- Đúng 10 quy tắc nghiệp vụ và 4 main flow.
- Chỉ có 3 actor người dùng: Sinh viên, Đơn vị tiếp nhận, Phòng QHDN. Không có HR riêng, Giảng viên, Mentor.
- Logo thật của bên thứ ba trong sơ đồ kiến trúc, không tự vẽ icon.
- Nền trắng, màu cam nhạt cho nút và nhấn.

## Nguồn tài liệu

Nội dung tổng hợp từ hai file Word của nhóm trong `../research/`: `Assessment_01_Checkpoint_OJT_System.docx` và `Soạn nội dung.docx` (file này gồm bản SmartOJT và bản Business Analysis & AI Implementation Plan).

Skill tạo trang kiểu này: `.agent/skills/project-analysis-site/` (cùng mã nguồn, thêm hướng dẫn trong `SKILL.md`).
