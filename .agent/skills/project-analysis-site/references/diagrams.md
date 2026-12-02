# Bộ sinh sơ đồ

Tất cả sơ đồ là SVG inline, tô màu bằng class CSS có sẵn trong template (`.uml-*`, `.c2-*`, `.a-*`, `.uc-*`, `.dg-*`), nên hợp cả light và dark mode. Khi build với thư mục `diagrams`, mỗi sơ đồ còn được xuất thành file `.svg` riêng có CSS nhúng sẵn, nền trắng.

Sau mỗi lần sửa tọa độ, render ra PNG và nhìn lại (`qlmanage -t -s 1200 -o out file.svg` trên macOS). Ước lượng độ rộng chữ: khoảng 6,5 px mỗi ký tự ở cỡ 11,5px đậm, khoảng 7,5 px ở cỡ 12,5px đậm.

## 1. Swimlane (UML activity, lane dọc): `scripts/build.py`

Theo mẫu SWP391: khung có tiêu đề `[MÃ-FLOW] Tên luồng`, lane là cột dọc, nút bắt đầu ●, bước bo tròn đánh số, hình thoi rẽ nhánh `[điều kiện]`, dừng nhánh ⊗, kết thúc ◎.

```python
lanes = [('Sinh viên (Actor)', 'sv'), ('Web Client', 'client'),
         ('NestJS Backend + DB', 'sys'), ('Đơn vị tiếp nhận (Actor)', 'org')]
# kind 'sv' tô header cam nhạt, 'sys' tô header + hộp xanh nhạt (bước hệ thống tự làm)
nodes = {
  's':  ('start', lane, row, ''),
  'n1': ('action', lane, row, '1. Dòng một|dòng hai'),   # '|' = xuống dòng, tối đa ~28 ký tự/dòng
  'd1': ('decision', lane, row, 'Hợp lệ?'),               # chữ ngắn, ≤ 12 ký tự
  'ff': ('flowfinal', lane, row, 'Dừng: lý do'),
  'e':  ('end', lane, row, 'Kết quả'),
}
edges = [(src, dst, '[nhãn]', route), ...]
flow = swimlane('markerId-duy-nhat', 'OJT-FLOW-01', 'Tên luồng', lanes, nodes, edges, 'mô tả cho trình đọc màn hình')
```

Mỗi `row` cao 76px. Hai nút cùng lane thì phải khác row.

Các kiểu `route`:
- `auto`: cùng lane thì đi thẳng xuống. Khác lane thì đi ngang từ cạnh bên của nút nguồn sang tâm lane đích, rồi đi xuống đỉnh nút đích. **Đích phải ở row thấp hơn nguồn.** Đường ngang chạy ở row của nguồn, nên các lane nó đi qua tại row đó phải trống.
- `down-first`: đi xuống trước đến row của đích, rồi ngang vào cạnh bên của đích. Dùng khi đường ngang theo `auto` sẽ cắt qua một hộp khác.
- `loop-right` / `loop-left`: đi ra cạnh phải (hoặc trái), sang lane đích rồi đi **lên** vào đáy nút đích. Dùng cho vòng lặp, ví dụ "trùng lịch thì chọn ca khác".

Từ một hình thoi có hai nhánh: một nhánh `auto` đi ngang sang bên, nhánh kia đi thẳng xuống hoặc dùng `down-first`. Không để hai nhánh cùng ra một cạnh.

Ghép vào trang: placeholder `{{FLOW1}}…{{FLOW4}}` ở cuối `build.py`. Danh sách file xuất riêng cũng nằm ở đó.

## 2. Vòng đời trạng thái: `build.py`, biến `names`, `trans`

Sáu trạng thái chạy ngang. Đường gạch ngang bên dưới gom các trạng thái giữa và rẽ xuống hai trạng thái kết thúc (Bị từ chối, Rút / Hết hạn). Đổi chữ trong `names`, `trans` và hai nhãn nhánh.

## 3. Context diagram (DFD mức 0, đường gấp khúc): `scripts/context_dfd.py`

Theo mẫu VeggieLife:
- Hệ thống là hình tròn ở tâm (600, 390), bán kính 100, chữ "<Tên> System (Context Level DFD)".
- Tám ô thực thể kích thước 200×56: hai ô trên (x=150 và x=850, y=30), hai ô bên trái (y=230 và y=500), hai ô bên phải (x=970), hai ô dưới (x=300 và x=700, y=650).
- Thực thể là hệ thống ngoài thì truyền `'c2-ent--ext'` để có viền nét đứt.

Mỗi thực thể có hai lệnh `line([...điểm], 'nhãn', lx, ly)`, một chiều vào và một chiều ra. Điểm cuối nằm trên đường tròn, tính bằng `circ_x(y, ±1)` hoặc `circ_y(x, ±1)`.

Quy tắc lồng để hai đường không cắt nhau:
- Đường có đoạn ngang **gần hình tròn hơn** thì đi cùng đoạn dọc **xa thực thể hơn**.
- Bộ tọa độ đang có đã được kiểm tra là không cắt nhau. Muốn thay thực thể thì chỉ đổi chữ, giữ nguyên tọa độ.

Nhãn đặt nằm ngang ngay trên đoạn ngang, mỗi nhãn tối đa khoảng 35 ký tự. Bớt thực thể thì xóa cả `ent` lẫn hai `line` của nó.

## 4. Use case: `scripts/arch_usecase.py`, hàm `usecase()`

- Khung hệ thống từ x=240 đến x=960. Cột 1 (`C1` = 400) chứa use case mà actor bên trái dùng trực tiếp. Cột 2 (`C2` = 720) chứa use case được «include» hoặc «extend», và use case của actor bên phải.
- `uc = {'id': (cx, cy, rx, 'Tên')}`. Các use case cách nhau 65px theo chiều dọc. Tên tối đa khoảng 30 ký tự.
- `rel(a, b, 'include')`: a luôn gọi b. `rel(ext, base, 'extend')`: ext là bước tùy chọn của base. `rel(con, cha, 'gen')`: quan hệ generalization.
- Actor người dùng ở bên trái, kế thừa actor chung "Người dùng" bằng một đường generalization dọc. Nhờ vậy chỉ cần nối "Đăng nhập" một lần.
- Actor hệ thống ngoài (OAuth, AI, Scheduler, Email) ở bên phải, nối vào use case ở cột 2.
- `link(ax, ay, 'id', 'L' | 'R')` nối actor với use case. Nhiều use case quá thì tăng `H` và giãn `cy`.

## 5. System Architecture: `scripts/arch_usecase.py`, hàm `arch()`

Các tầng cố định:
- User → Frontend (lưới 2×4 ô, `tiles`).
- Backend: tên framework kèm 4 ô API / Business Logic / Data Access / Background Jobs.
- Third-Party (`svcs`, tối đa 7 dòng, mỗi dòng cách 70px).
- Data (3 thẻ).
- Hosting (3 dòng).

Cách khai báo:
- `tiles`: `(tên_logo_hoặc_chữ_viết_tắt, 'Tên', 'mô tả')`. Nếu giá trị đầu là tên có trong `logos.json` thì vẽ logo thật, còn lại vẽ ô chữ viết tắt.
- `svcs`: `(logo, 'Tên', 'mô tả', 'browser direct' hoặc None, 'nhãn mũi tên')`. Nhãn mũi tên là cách backend gọi dịch vụ đó: verify token, gửi email, signed URL…

Logo hiện có trong `logos.json`: nextjs-icon, react, typescript-icon, tailwindcss-icon, zod, nestjs, jwt, prisma, postgresql, redis, google-icon, google-gemini-icon, aws-s3, resend-icon, firebase-icon, vercel-icon, github-actions, jest, playwright, nodejs-icon, google-drive.

Cần thêm logo thì dùng `scripts/add_logos.py` (đọc docstring của file). Một số công nghệ không có logo trong gói, ví dụ FullCalendar, react-pdf. Khi đó bỏ ô đó hoặc dùng ô chữ, và nói rõ với người dùng.

Lưu ý: `context_dfd.py` còn một hàm `arch()` cũ dùng ô chữ. Hàm này không được dùng nữa; bản dùng thật là `arch_usecase.arch()`.
