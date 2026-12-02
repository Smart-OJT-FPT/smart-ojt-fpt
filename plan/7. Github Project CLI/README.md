# Kế hoạch triển khai và đồng bộ GitHub Project (SmartOJT)

> **Mục tiêu:** Một danh sách task chi tiết đi từ **SRS → Thiết kế → Code → Test → Deploy → Present** để Agent bám theo từng bước. Task lưu trước dưới dạng **CSV** trong thư mục này, sau đó đồng bộ lên GitHub Project bằng `gh` CLI.
>
> - Project: <https://github.com/orgs/Smart-OJT-FPT/projects/1> (org `Smart-OJT-FPT`, project số `1`)
> - Repo chứa Issue: `Smart-OJT-FPT/smart-ojt-fpt`
> - Mốc cứng: **04/12/2026 là ngày present** (có slide bằng web và demo live).

## 1. File trong thư mục

| File | Vai trò |
|---|---|
| `README.md` | Tài liệu này: quy ước, lịch, cách đồng bộ |
| `tasks.csv` | **Nguồn sự thật** của toàn bộ task (UTF-8 BOM, mở được bằng Excel/Numbers) |
| `sync_github_project.py` | Script dùng `gh` CLI để tạo label, milestone, field, Issue và gắn vào Project. Chạy lại nhiều lần không tạo trùng |
| `sync_state.json` | Ánh xạ `Task ID → số Issue / item Project` do script sinh ra (không sửa tay) |

## 2. Lịch 3 ngày

| Ngày | Ngày tháng | Mục tiêu cuối ngày | Milestone |
|---|---|---|---|
| **D1** | Thứ Tư 02/12 | SRS v1.0 + API spec + ERD chốt; khung 3 service chạy được bằng docker compose; DAL, Auth, Tin tuyển dụng xong; khung slide web | `D1 – 02/12 · SRS + Thiết kế + Nền tảng` |
| **D2** | Thứ Năm 03/12 | Toàn bộ chức năng Must chạy end-to-end; 3 tính năng AI Must; test; **deploy production**; kịch bản demo | `D2 – 03/12 · Build + Test + Deploy` |
| **D3** | Thứ Sáu 04/12 | Code freeze, slide web lên Vercel, video dự phòng, tổng duyệt, **present** | `D3 – 04/12 · Present` |

Ưu tiên khi thiếu thời gian: **Must trước, Should sau, Could chỉ làm khi thừa** (xem `plan/1`). Nếu trễ, cắt từ task `P3 Low` trở lên, không cắt task `P0 Critical`.

## 3. Các Phase

| Phase | Nội dung | Ngày chính |
|---|---|---|
| `P0 SRS & Chốt yêu cầu` | Chốt câu hỏi mở, viết SRS (FR, NFR, Use Case Spec), Traceability | D1 |
| `P1 Thiết kế` | Logical ERD, OpenAPI, state machine, wireframe, contract AI | D1 |
| `P2 Nền tảng & Hạ tầng` | Quy ước nhánh/PR, CI, scaffold backend/frontend/ai-service, docker compose, secrets | D1 |
| `P3 Backend` | DAL, Auth, Posting, Application, Interview, Offer, Admin, Thông báo, Background Jobs, test BR | D1–D2 |
| `P4 Frontend` | Auth/guard, UI kit, màn hình Student/Recruiter/Admin/AI | D1–D2 |
| `P5 AI Service` | CV Coach, Matching, NL Reschedule, RAG Chat, Interview Assistant, evaluation | D2 |
| `P6 Tích hợp & Kiểm thử` | Tích hợp local, E2E 4 flow, bảo mật, hiệu năng, báo cáo test | D2 |
| `P7 Deploy` | Chọn hạ tầng, Dockerfile prod, deploy, CD, smoke test, giám sát | D2 |
| `P8 Slide web & Demo` | Storyline, khung slide, từng nhóm slide, kịch bản demo, video dự phòng, deploy Vercel | D1–D3 |
| `P9 Ngày present 04/12` | Code freeze, kiểm tra cuối, rehearsal, Q&A, present, retrospective | D3 |

## 4. Cột của `tasks.csv`

| Cột | Ý nghĩa |
|---|---|
| `id` | `T-001`… duy nhất, dùng làm khóa đồng bộ. Issue có tiêu đề `[T-001] …` |
| `title`, `description` | Tên và mô tả ngắn |
| `phase`, `area` | Phase (mục 3) và khu vực: Docs, Data, Backend, Frontend, AI, DevOps, QA, Present |
| `type` | `Feature`, `Task` |
| `priority` | `P0 Critical`, `P1 High`, `P2 Medium`, `P3 Low` |
| `size` | `XS`, `S`, `M`, `L`, `XL` (ước lượng độ lớn) |
| `day`, `start_date`, `target_date` | `D1`/`D2`/`D3` và ngày thực hiện |
| `depends` | Danh sách ID phải xong trước, phân tách bằng `;` |
| `refs` | Mã nghiệp vụ liên quan (SV-xx, DN-xx, BR-xx, FLOW-xx, đường dẫn plan) |
| `steps` | Các bước thực hiện, phân tách bằng ` \| ` |
| `acceptance` | Tiêu chí nghiệm thu (Definition of Done), phân tách bằng ` \| ` |
| `deliverable` | Đường dẫn file/thư mục kết quả |
| `skill` | Skill trong `.agent/skills` nên dùng, phân tách bằng `;` |

## 5. Trường trong GitHub Project

Script tạo thêm các field (nếu chưa có) và điền cho mỗi item:

| Field | Loại | Nguồn |
|---|---|---|
| `Status` | Single select (có sẵn: Todo / In progress / Done) | Mặc định `Todo` |
| `Size` | Single select (có sẵn) | cột `size` |
| `Start date`, `Target date` | Date, là *issue field* của org (cập nhật bằng `updateIssueFieldValue`) | cột `start_date`, `target_date` |
| `Priority` | Issue field của org: P0→Urgent, P1→High, P2→Medium, P3→Low | cột `priority` |
| `Phase`, `Area`, `Day` | Single select (tạo mới) | cột tương ứng |
| `Task ID` | Text (tạo mới) | cột `id` |
| `Depends on` | Text (tạo mới) | cột `depends` |

Label của Issue: `phase:*`, `area:*`, `prio:*`, `day:D1|D2|D3`. Milestone: một cái cho mỗi ngày.

## 6. Cách đồng bộ

Yêu cầu: `gh` đã đăng nhập với scope `repo`, `project`, `read:org` (kiểm tra bằng `gh auth status`).

```bash
cd "plan/7. Github Project CLI"
python3 -I sync_github_project.py --dry-run     # chỉ in ra việc sẽ làm
python3 -I sync_github_project.py               # tạo/cập nhật thật
```

Script an toàn khi chạy lại: Issue đã có (theo `[T-xxx]`) chỉ được cập nhật nội dung và field, không tạo trùng.

## 7. Quy tắc cho Agent khi làm theo task

1. Lấy task `Todo` có `priority` cao nhất mà mọi ID trong `depends` đã `Done`.
2. Nhánh: `<type>/<số-issue>-<slug>` (ví dụ `feat/12-auth-google-jwt`); PR phải ghi `Closes #<số-issue>`.
3. Đọc `refs`, `skill` và thư mục `plan/` liên quan **trước khi** code; không tự đổi nghiệp vụ, mọi thay đổi ghi vào Decision Log (`plan/1`).
4. Chỉ chuyển `Done` khi **mọi mục trong `acceptance`** có bằng chứng (test, PR, ảnh chụp). Mỗi lần đổi trạng thái comment theo mẫu: `Progress / Summary / Evidence / Branch/PR / Next / Blocker`.
5. Không commit secret; biến môi trường đi qua `.env` và GitHub Secrets.
6. Nếu CSV đổi, sửa `tasks.csv` rồi chạy lại script, không sửa tay Issue về phần mô tả.

## 8. Việc ngoài phạm vi

Script không tự bật Iteration (cần tạo thủ công trên giao diện nếu muốn); lịch D1–D3 đã thể hiện qua milestone và field `Day`.
