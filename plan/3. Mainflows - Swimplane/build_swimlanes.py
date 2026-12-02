#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dựng 4 Swimlane Mainflow của SmartOJT bằng skill `swimlane-diagram` (.agent/skills/swimlane-diagram).

Chuẩn: UML 2.0/2.5, 4 làn (Actor | Giao diện | Backend .NET C# | SQL DB & bên thứ 3),
decision rỗng + [guard] trên đường nối, node 8-10 từ, không mã BR/AD/SV/DN trong node,
Fork/Join, Send Signal, Accept Event, Time Event, Object Node, Merge, Flow Final vs Activity Final.

Chạy: python3 build_swimlanes.py
Sinh: OJT_Mainflows_Swimlane.drawio (4 trang) + OJT_FLOW_01..04.svg
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, '..', '..', '.agent', 'skills', 'swimlane-diagram', 'scripts'))
sys.path.insert(0, SKILL)
from drawio_swimlane_generator import SwimlaneDiagram, build_master_swimlane_drawio  # noqa: E402
import qa_verify_swimlanes as qa  # noqa: E402

LANES = ['Actor§Sinh viên (Student)§Đơn vị tiếp nhận (Recruiter)§Admin / P. QHDN',
         'Giao diện§Web Client (React / Web)§Form, hiển thị, kiểm tra sơ bộ',
         'Backend§ASP.NET Core (.NET C#)§Nghiệp vụ, transaction, Scheduler',
         'CSDL và Bên thứ 3§SQL DB, Vector DB, Google OAuth§Gemini AI, Object Storage, Email/Push, FAP']
LANE_HDR = 80
LW, OX, HDR = 280, 40, 40 + 32 + LANE_HDR   # độ rộng làn, gốc X, gốc Y tuyệt đối (pool 40 + header 32 + lane header)


def N(spec):
    rows = []
    for ln in spec.strip().split('\n'):
        p = ln.split('|')
        rows.append(dict(id=p[0].strip(), t=p[1].strip(), lane=int(p[2]), text=p[3].strip() if len(p) > 3 else '',
                         same=len(p) > 4 and p[4].strip() == 'same'))
    return rows


FLOWS = []

# =============================== FLOW-01
FLOWS.append(dict(
    tid='OJT-FLOW-01', fname='OJT_FLOW_01',
    title='Admin thiết lập kỳ OJT, Đơn vị đăng ký, Sinh viên đăng nhập và nộp CV để có người dùng hợp lệ sẵn sàng',
    nodes=N(r'''
s|start|0
a1|act|0|1. [Admin] Mở trang cấu hình kỳ OJT
a2|act|1|2. Hiển thị form kỳ OJT và danh mục ngành
a3|act|0|3. [Admin] Nhập ngày mở đóng và danh mục ngành
a4|act|2|4. Kiểm tra dữ liệu cấu hình kỳ OJT
f1|fork|2
a5|act|2|5a. Cập nhật bộ nhớ đệm cấu hình kỳ OJT
a6|act|3|5b. Lưu cấu hình kỳ và ngành vào SQL DB|same
j1|join|2
a7|sig|2|6. Gửi yêu cầu danh sách sinh viên tới FAP
a8|evt|3|7. Nhận danh sách sinh viên đủ điều kiện từ FAP
a9|act|2|8. Nhập danh sách vào hệ thống quản lý
u1|act|0|9. [Admin] Chọn khóa hoặc phân quyền người dùng
u2|act|1|10. Gửi yêu cầu đổi trạng thái tài khoản
u3|act|2|11. Cập nhật trạng thái và vai trò tài khoản
u4|act|3|12. Lưu trạng thái và vai trò vào SQL DB
r1|act|0|13. [Đơn vị] Điền form đăng ký tài khoản đơn vị
r2|act|1|14. Kiểm tra form và gửi yêu cầu đăng ký
r3|act|2|15. Tạo tài khoản đơn vị trạng thái chờ duyệt
r4|act|3|16. Lưu hồ sơ đơn vị chờ duyệt vào SQL DB
r5|act|0|17. [Admin] Mở danh sách đơn vị chờ duyệt
r6|act|1|18. Hiển thị hồ sơ đơn vị chờ duyệt
rd|dec|0
r7|act|2|18a. Đặt trạng thái từ chối và ghi lý do
r8|sig|3|18b. Gửi email lý do từ chối cho đơn vị
ff2|ff|3|Dừng nhánh: đơn vị bị từ chối
r9|act|2|19. Kích hoạt tài khoản đơn vị
r10|sig|3|20. Gửi thông báo kích hoạt cho đơn vị
o2|obj|0|Tài khoản đơn vị\n[Đã kích hoạt]
st1|act|0|21. [Sinh viên] Bấm đăng nhập bằng tài khoản Google
st2|act|1|22. Chuyển hướng sang trang xác thực Google
st3|evt|3|23. Nhận mã xác thực người dùng từ Google
st4|act|2|24. Kiểm tra token và danh sách đủ điều kiện
sd1|dec|2
sf1|act|1|24a. Hiển thị thông báo chưa đủ điều kiện
ff1|ff|0|Dừng nhánh: sinh viên chưa đủ điều kiện
st5|act|2|25. Tạo tài khoản sinh viên và cấp token JWT
st6|act|3|26. Lưu tài khoản và vai trò vào SQL DB
st7|act|1|27. Hiển thị hồ sơ và trạng thái điều kiện
st8|act|0|28. [Sinh viên] Cập nhật ngành, GPA, ngoại ngữ, chứng chỉ
st9|act|0|29. [Sinh viên] Chọn file CV để tải lên
st10|act|1|30. Kiểm tra sơ bộ định dạng PDF và dung lượng
sd2|dec|2
sf2|act|1|30a. Hiển thị lỗi và yêu cầu chọn lại
ff3|ff|1|Dừng nhánh: CV không hợp lệ
st11|act|3|31. Lưu file CV vào kho Object Storage
st12|act|3|32. Lưu thông tin hồ sơ và CV vào SQL DB
o1|obj|0|Tài khoản sinh viên\n[Sẵn sàng ứng tuyển]
e1|fin|0|Kết thúc: người dùng sẵn sàng cho FLOW-02
'''),
    edges=[
        ('s', 'a1'), ('a1', 'a2'), ('a2', 'a3'), ('a3', 'a4'), ('a4', 'f1'),
        ('f1', 'a5', '', 'bottom', 'top'), ('f1', 'a6', '', 'bottom_right', 'top'),
        ('a5', 'j1', '', 'bottom', 'top_left'), ('a6', 'j1', '', 'bottom', 'top_right'),
        ('j1', 'a7'), ('a7', 'a8'), ('a8', 'a9'), ('a9', 'u1'), ('u1', 'u2'), ('u2', 'u3'), ('u3', 'u4'),
        ('u4', 'r1'), ('r1', 'r2'), ('r2', 'r3'), ('r3', 'r4'), ('r4', 'r5'), ('r5', 'r6'), ('r6', 'rd'),
        ('rd', 'r7', '[Admin từ chối]'), ('rd', 'r9', '[Admin duyệt]', 'gutter'),
        ('r7', 'r8'), ('r8', 'ff2'), ('r9', 'r10'), ('r10', 'o2'), ('o2', 'st1'), ('st1', 'st2'), ('st2', 'st3'),
        ('st3', 'st4'), ('st4', 'sd1'),
        ('sd1', 'sf1', '[Chưa đủ điều kiện]'), ('sd1', 'st5', '[Đủ điều kiện]'), ('sf1', 'ff1'),
        ('st5', 'st6'), ('st6', 'st7'), ('st7', 'st8'), ('st8', 'st9'), ('st9', 'st10'), ('st10', 'sd2'),
        ('sd2', 'sf2', '[CV không hợp lệ]'), ('sd2', 'st11', '[CV hợp lệ]'), ('sf2', 'ff3'),
        ('st11', 'st12'), ('st12', 'o1'), ('o1', 'e1'),
    ]))

# =============================== FLOW-02
FLOWS.append(dict(
    tid='OJT-FLOW-02', fname='OJT_FLOW_02',
    title='Đơn vị đăng tin, Sinh viên tìm vị trí, soát CV bằng AI và nộp đơn để có đơn ứng tuyển hợp lệ',
    nodes=N(r'''
s|start|0
b1|act|0|1. [Đơn vị] Nhập yêu cầu, chỉ tiêu và hạn nộp
b2|act|1|2. Kiểm tra form và gửi yêu cầu lưu nháp
b3|act|2|3. Lưu tin tuyển dụng ở trạng thái nháp
b4|act|3|4. Lưu tin nháp vào SQL DB
b5|act|0|5. [Đơn vị] Bấm đánh giá JD bằng AI (tùy chọn)
b6|sig|2|6. Gửi JD và thống kê sinh viên tới AI
b7|evt|3|7. Nhận nhận xét về JD từ Gemini AI
b8|act|1|8. Hiển thị nhận xét để đơn vị chỉnh sửa
b9|act|0|9. [Đơn vị] Bấm công bố tin tuyển dụng
bd|dec|2
b9a|act|1|9a. Báo lỗi và yêu cầu sửa tin
ffc|ff|1|Dừng nhánh: tin chưa hợp lệ
b10|act|2|10. Kiểm tra cờ duyệt tin của Admin
b10d|dec|2
b10a|act|0|10a. [Admin] Xem xét và duyệt tin chờ duyệt
b10b|act|2|10b. Đặt tin PENDING_APPROVAL rồi Published khi được duyệt
mg|merge|2
b11|act|3|11. Lưu trạng thái tin vào SQL DB
b11v|act|3|11a. Lập chỉ mục vector JD khi tin Published
f1|fork|2
t1|time|2|Đến hạn nộp\nhoặc đủ chỉ tiêu
c0|act|1|12. Hiển thị danh sách vị trí đang mở|same
b13|act|2|13. Tự đóng tin tuyển dụng
b14|act|3|14. Lưu trạng thái đóng vào SQL DB
ffa|ff|3|Dừng nhánh: tin đã đóng
c1|act|0|15. [Sinh viên] Tìm kiếm và lọc vị trí tuyển dụng
c2|act|1|16. Gửi truy vấn tìm kiếm và bộ lọc
c3|act|2|17. Truy vấn tin đang mở và chỉ tiêu còn lại
c4|act|3|18. Lấy danh sách vị trí từ SQL DB
c5|act|1|19. Hiển thị chi tiết, chỉ tiêu còn lại, hạn nộp
q1|act|0|20. [Sinh viên] Hỏi chatbot về quy trình OJT
q2|act|1|21. Gửi câu hỏi tới chatbot
q3|sig|2|22. Gửi câu hỏi tới chatbot AI
qv|act|3|22a. Truy xuất tài liệu OJT liên quan từ Vector DB
q4|evt|3|23. Nhận câu trả lời kèm trích nguồn từ AI
qd|dec|2
q5|act|0|23a. [Admin] Nhận câu hỏi chuyển lên và trả lời
m1|merge|2
q6|act|1|24. Hiển thị câu trả lời kèm trích nguồn
v1|act|0|25. [Sinh viên] Dán CV và bấm chấm điểm
v2|act|1|26. Gửi CV và JD để chấm điểm
v3|sig|2|27. Gửi CV đã che thông tin cá nhân tới AI
vv|act|3|27a. Tìm vector JD tương đồng trong Vector DB
v4|evt|3|28. Nhận điểm khớp và gợi ý chỉnh CV
v5|act|1|29. Hiển thị điểm khớp, kỹ năng thiếu, gợi ý
a1|act|0|30. [Sinh viên] Chọn CV và bấm nộp đơn
a2|act|1|31. Gửi yêu cầu nộp đơn
ad|dec|2
a2a|act|1|31a. Hiển thị lý do bị chặn
ffb|ff|1|Dừng nhánh: không nộp được
a3|act|2|32. Lưu đơn ứng tuyển ở trạng thái SUBMITTED
a4|act|3|33. Lưu đơn và thông báo vào SQL DB
a4v|act|3|33a. Lưu vector CV ứng viên vào Vector DB
o1|obj|0|Đơn ứng tuyển\n[SUBMITTED]
a5|act|1|34. Hiển thị thông báo đã nhận đơn
a6|act|0|35. [Sinh viên] Theo dõi trạng thái từng đơn
e|fin|0|Kết thúc: sang FLOW-03
'''),
    edges=[
        ('s', 'b1'), ('b1', 'b2'), ('b2', 'b3'), ('b3', 'b4'), ('b4', 'b5'), ('b5', 'b6'), ('b6', 'b7'),
        ('b7', 'b8'), ('b8', 'b9'), ('b9', 'bd'),
        ('bd', 'b9a', '[Hạn nộp hoặc chỉ tiêu sai]'), ('bd', 'b10', '[Hợp lệ]'), ('b9a', 'ffc'),
        ('b10', 'b10d'), ('b10d', 'b10a', '[Cờ duyệt tin bật]'), ('b10d', 'mg', '[Cờ duyệt tin tắt]'), ('b10a', 'b10b'), ('b10b', 'mg'), ('mg', 'b11'), ('b11', 'b11v'), ('b11v', 'f1'),
        ('f1', 't1', '', 'bottom', 'top'), ('f1', 'c0', '', 'bottom_left', 'top'),
        ('t1', 'b13'), ('b13', 'b14'), ('b14', 'ffa'), ('c0', 'c1'),
        ('c1', 'c2'), ('c2', 'c3'), ('c3', 'c4'), ('c4', 'c5'), ('c5', 'q1'), ('q1', 'q2'), ('q2', 'q3'), ('q3', 'qv'), ('qv', 'q4'),
        ('q4', 'qd'),
        ('qd', 'q5', '[Rủi ro hoặc thiếu nguồn]'), ('qd', 'm1', '[Có nguồn rõ ràng]'), ('q5', 'm1', '', 'side'),
        ('m1', 'q6'), ('q6', 'v1'), ('v1', 'v2'), ('v2', 'v3'), ('v3', 'vv'), ('vv', 'v4'), ('v4', 'v5'), ('v5', 'a1'), ('a1', 'a2'),
        ('a2', 'ad'),
        ('ad', 'a2a', '[Không hợp lệ]'), ('ad', 'a3', '[Hợp lệ]'),
        ('a2a', 'ffb'), ('a3', 'a4'), ('a4', 'a4v'), ('a4v', 'o1'), ('o1', 'a5'), ('a5', 'a6'), ('a6', 'e'),
    ]))

# =============================== FLOW-03
FLOWS.append(dict(
    tid='OJT-FLOW-03', fname='OJT_FLOW_03',
    title='Đơn vị sàng lọc bằng AI và đặt lịch, Sinh viên xác nhận ca để có kết quả phỏng vấn không trùng',
    nodes=N(r'''
s|start|2
c1|act|2|1. Chuyển đơn sang UNDER_REVIEW và gom theo chủ tin
c2|act|0|2. [Đơn vị] Mở danh sách ứng viên của tin
c3|act|1|3. Gửi yêu cầu lấy danh sách ứng viên
c4|act|2|4. Lọc ứng viên thuộc tin của đơn vị
c5|act|3|5. Lấy đơn ứng tuyển và CV từ SQL DB
c6|sig|2|6. Gửi CV đã che thông tin tới AI
c6v|act|3|6a. Truy vấn vector CV và JD từ Vector DB
c7|evt|3|7. Nhận điểm khớp và dẫn chứng từ AI
c8|act|1|8. Hiển thị xếp hạng và highlight trên CV gốc
c9|act|0|9. [Đơn vị] Xem CV gốc và đối chiếu điểm AI
g1|act|0|10. [Đơn vị] Bấm kiểm chứng mã nguồn GitHub (tùy chọn)
g2|sig|2|11. Gửi yêu cầu đối chiếu công nghệ tới GitHub
g3|evt|3|12. Nhận kết quả đối chiếu commit từ GitHub
g4|act|1|13. Hiển thị kết quả đối chiếu công nghệ
d1|dec|0
x1|act|1|13a. Gửi quyết định loại ứng viên
x2|act|2|13b. Đặt REJECTED và yêu cầu AI soạn email
x3|evt|3|13c. Nhận bản nháp email phản hồi từ AI
x4|act|1|13d. Hiển thị bản nháp email để duyệt
x5|act|0|13e. [Đơn vị] Duyệt email rồi bấm gửi
x6|sig|2|13f. Gửi email phản hồi tới sinh viên
ff1|ff|2|Dừng nhánh: ứng viên bị loại
y1|act|1|14. Gửi quyết định đưa vào shortlist
y2|act|2|15. Đặt SHORTLISTED và tạo thông báo cho sinh viên
y3|act|3|16. Lưu trạng thái và thông báo vào SQL DB
i1|act|0|17. [Đơn vị] Mở trợ lý chuẩn bị phỏng vấn
i2|act|1|18. Gửi yêu cầu tạo câu hỏi và rubric
i3|sig|2|19. Gửi CV đã che thông tin tới AI
i4|evt|3|20. Nhận câu hỏi xoáy điểm mờ và rubric
i5|act|1|21. Hiển thị bộ câu hỏi và rubric chấm điểm
mp|merge|0
p1|act|0|22. [Đơn vị] Chọn ca và đề xuất lịch phỏng vấn
p2|act|1|23. Gửi đề xuất ca phỏng vấn
pd|dec|2
p2a|act|1|23a. Báo trùng lịch và yêu cầu chọn ca khác
p3|act|2|24. Lưu ca trạng thái Proposed và tạo thông báo
p4|act|3|25. Lưu ca phỏng vấn vào SQL DB
p5|act|1|26. Hiển thị ca đề xuất cho sinh viên
sd|dec|0
r1|act|0|26a. [Sinh viên] Nhập giờ bận và giờ rảnh
r2|act|1|26b. Gửi yêu cầu gợi ý ca thay thế
r3|sig|2|26c. Gửi khung giờ đã che dữ liệu tới AI
r4|evt|3|26d. Nhận các ca rảnh thay thế từ AI
r5|act|1|26e. Hiển thị các ca gợi ý thay thế
k1|act|0|27. [Sinh viên] Xác nhận ca phỏng vấn
k2|act|1|28. Gửi xác nhận ca phỏng vấn
k3|act|2|29. Chốt ca Confirmed trong một giao dịch
k4|act|3|30. Lưu ca đã chốt vào SQL DB
k5|time|2|Hẹn nhắc lịch trước\n24 giờ và 1 giờ
k6|sig|2|31. Gửi nhắc lịch phỏng vấn qua Email/Push
w1|act|0|32. [Đơn vị] Phỏng vấn và ghi kết quả
w2|act|1|33. Gửi kết quả phỏng vấn
wd|dec|2
w3|act|1|33a. Thông báo kết quả không đạt
ff2|ff|0|Dừng nhánh: phỏng vấn không đạt
w4|act|2|34. Đặt INTERVIEWED với kết quả PASSED
w5|act|3|35. Lưu kết quả phỏng vấn vào SQL DB
o1|obj|0|Đơn ứng tuyển\n[PASSED]
e|fin|0|Kết thúc: sang FLOW-04
'''),
    edges=[
        ('s', 'c1'), ('c1', 'c2'), ('c2', 'c3'), ('c3', 'c4'), ('c4', 'c5'), ('c5', 'c6'), ('c6', 'c6v'), ('c6v', 'c7'), ('c7', 'c8'),
        ('c8', 'c9'), ('c9', 'g1'), ('g1', 'g2'), ('g2', 'g3'), ('g3', 'g4'), ('g4', 'd1'),
        ('d1', 'x1', '[Loại ứng viên]'), ('d1', 'y1', '[Đưa vào shortlist]', 'gutter'),
        ('x1', 'x2'), ('x2', 'x3'), ('x3', 'x4'), ('x4', 'x5'), ('x5', 'x6'), ('x6', 'ff1'),
        ('y1', 'y2'), ('y2', 'y3'), ('y3', 'i1'), ('i1', 'i2'), ('i2', 'i3'), ('i3', 'i4'), ('i4', 'i5'),
        ('i5', 'mp'), ('mp', 'p1'), ('p1', 'p2'), ('p2', 'pd'),
        ('pd', 'p2a', '[Trùng lịch]'), ('pd', 'p3', '[Không trùng]'), ('p2a', 'mp', '', 'gutter'),
        ('p3', 'p4'), ('p4', 'p5'), ('p5', 'sd'),
        ('sd', 'r1', '[Cần đổi ca]', 'bottom', 'top'), ('sd', 'k1', '[Xác nhận ca]', 'gutter'),
        ('r1', 'r2'), ('r2', 'r3'), ('r3', 'r4'), ('r4', 'r5'), ('r5', 'mp', '', 'gutter'),
        ('k1', 'k2'), ('k2', 'k3'), ('k3', 'k4'), ('k4', 'k5'), ('k5', 'k6'), ('k6', 'w1'), ('w1', 'w2'), ('w2', 'wd'),
        ('wd', 'w3', '[Kết quả FAILED]'), ('wd', 'w4', '[Kết quả PASSED]'), ('w3', 'ff2'),
        ('w4', 'w5'), ('w5', 'o1'), ('o1', 'e'),
    ]))

# =============================== FLOW-04
FLOWS.append(dict(
    tid='OJT-FLOW-04', fname='OJT_FLOW_04',
    title='Đơn vị gửi Offer, Sinh viên Accept hoặc Decline, Admin theo dõi để chốt đúng một vị trí OJT',
    nodes=N(r'''
s|start|0
o1|act|0|1. [Đơn vị] Soạn Offer kèm hạn phản hồi
o2|act|1|2. Kiểm tra form và gửi yêu cầu tạo Offer
od|dec|2
o2a|act|1|2a. Báo lỗi và yêu cầu sửa Offer
ffd|ff|1|Dừng nhánh: Offer chưa hợp lệ
o3|act|2|3. Tạo Offer OFFERED và bắt đầu tính hạn
o4|act|3|4. Lưu Offer vào SQL DB
o5|sig|2|5. Gửi Offer cho sinh viên qua Email/Push
o6|time|2|Hẹn nhắc trước hạn\n24 giờ và 1 giờ
o7|act|1|6. Hiển thị Offer với đồng hồ đếm ngược
o8|act|0|7. [Sinh viên] Xem Offer và chọn Accept hoặc Decline
o9|act|1|8. Gửi phản hồi Offer của sinh viên
t1|dec|2
u2|act|2|8a. Đặt EXPIRED và thu hồi Offer, giải phóng chỉ tiêu
u3|act|3|8b. Lưu trạng thái Offer vào SQL DB
ffa|ff|3|Dừng nhánh: Offer hết hạn
t2|dec|2
u1|act|2|9a. Đặt DECLINED và thu hồi Offer, giải phóng chỉ tiêu
u4|act|3|9b. Lưu trạng thái Offer vào SQL DB
ffb|ff|3|Dừng nhánh: sinh viên từ chối
t3|act|2|10. Mở giao dịch chốt vị trí cho sinh viên
f1|fork|2
t4|act|2|11a. Vô hiệu các Offer và đơn còn lại
t5|act|3|11b. Lưu ACCEPTED và kết quả vô hiệu vào SQL DB|same
j1|join|2
p1|obj|0|Vị trí OJT\n[ACCEPTED]
m1|act|1|12. Hiển thị thông báo đã chốt vị trí
m2|act|0|13. [Đơn vị] Mở danh sách sinh viên đã xác nhận
m3|act|1|14. Gửi yêu cầu lấy danh sách xác nhận
m4|act|2|15. Truy vấn sinh viên ACCEPTED và chỉ tiêu còn lại
m5|act|3|16. Lấy dữ liệu xác nhận từ SQL DB
m6|act|1|17. Hiển thị sinh viên đã xác nhận và chỉ tiêu
z1|act|0|18. [Admin] Mở bảng thống kê tổng quan
z2|act|1|19. Gửi yêu cầu thống kê và thiếu hụt kỹ năng
z3|act|2|20. Tổng hợp số đơn và tỷ lệ chốt vị trí
z4|sig|2|21. Gửi dữ liệu kỹ năng tới AI phân tích
zv|act|3|21a. Truy vấn vector kỹ năng từ Vector DB
z5|evt|3|22. Nhận kết quả thiếu hụt kỹ năng từ AI
z6|act|1|23. Hiển thị biểu đồ thống kê và kỹ năng thiếu
z7|act|0|24. [Admin] Bấm xuất file kết quả OJT
z8|act|2|25. Tạo file kết quả OJT
z9|sig|3|26. Gửi file kết quả OJT sang FAP
e|fin|0|Kết thúc: sinh viên đã chốt một vị trí OJT
'''),
    edges=[
        ('s', 'o1'), ('o1', 'o2'), ('o2', 'od'),
        ('od', 'o2a', '[Chưa PASSED hoặc hạn sai]'), ('od', 'o3', '[Hợp lệ]'), ('o2a', 'ffd'),
        ('o3', 'o4'), ('o4', 'o5'), ('o5', 'o6'), ('o6', 'o7'), ('o7', 'o8'), ('o8', 'o9'), ('o9', 't1'),
        ('t1', 'u2', '[Quá hạn không phản hồi]'), ('t1', 't2', '[Có phản hồi]'),
        ('u2', 'u3'), ('u3', 'ffa'),
        ('t2', 'u1', '[Decline]'), ('t2', 't3', '[Accept]'),
        ('u1', 'u4'), ('u4', 'ffb'),
        ('t3', 'f1'), ('f1', 't4', '', 'bottom', 'top'), ('f1', 't5', '', 'bottom_right', 'top'),
        ('t4', 'j1', '', 'bottom', 'top_left'), ('t5', 'j1', '', 'bottom', 'top_right'),
        ('j1', 'p1'), ('p1', 'm1'), ('m1', 'm2'), ('m2', 'm3'), ('m3', 'm4'), ('m4', 'm5'), ('m5', 'm6'), ('m6', 'z1'),
        ('z1', 'z2'), ('z2', 'z3'), ('z3', 'z4'), ('z4', 'zv'), ('zv', 'z5'), ('z5', 'z6'), ('z6', 'z7'), ('z7', 'z8'), ('z8', 'z9'),
        ('z9', 'e'),
    ]))

# ------------------------------------------------------------------ bố cục tự động
H = dict(act=48, sig=46, evt=46, obj=44, dec=32, merge=32, fork=6, join=6, time=48, start=24, fin=26, ff=26)


def balanced(text, maxc=27):
    """Ngắt dòng cân đối theo từ (tối đa 3 dòng), không để từ mồ côi."""
    text = text.replace('\\n', '\n')
    if '\n' in text or len(text) <= maxc:
        return text
    words = text.split()
    best = None
    for nl in (2, 3):
        # thử mọi cách chia nl dòng, chọn cách có dòng dài nhất ngắn nhất
        import itertools
        for cuts in itertools.combinations(range(1, len(words)), nl - 1):
            parts, prev = [], 0
            for c in cuts + (len(words),):
                parts.append(' '.join(words[prev:c])); prev = c
            m = max(len(x) for x in parts)
            if m <= maxc + 4 and (best is None or m < best[0]):
                best = (m, parts)
        if best:
            break
    return '\n'.join(best[1]) if best else text


def node_h(n):
    if n['t'] == 'act':
        return 48 if n['text'].count('\n') < 2 else 62
    return H[n['t']]


def assign_y(nodes):
    rows = []
    for n in nodes:
        if n['same'] and rows:
            rows[-1].append(n)
        else:
            rows.append([n])
    y, prev = 20, None
    for row in rows:
        first = row[0]['t']
        if prev is not None:
            gap = {'dec': 74, 'fork': 52, 'join': 52, 'ff': 62, 'fin': 62, 'time': 70}.get(prev, 44)
            if first == 'join':
                gap = 58
            elif first == 'fork':
                gap = max(gap, 46)
            elif first == 'merge':
                gap = max(gap, 48)
            y += gap
        for n in row:
            n['y'] = y
            n['h'] = node_h(n)
        y += max(n['h'] for n in row)
        prev = row[-1]['t']
    return y


def build(flow):
    d = SwimlaneDiagram(ticket_id=flow['tid'], title=flow['title'], actor_name='Actor', ext_name='EXT', height=900)
    d.lane_names = LANES
    d.lane_header_h = LANE_HDR
    nodes = flow['nodes']
    for n in nodes:
        if n['t'] in ('act', 'sig', 'evt'):
            n['text'] = balanced(n['text'])
    total = assign_y(nodes)
    d.pool_height = int(total + 190)
    ids = {}
    for n in nodes:
        t, lane, y, tx = n['t'], n['lane'], n['y'], n['text'].replace('\\n', '\n')
        if t == 'start': i = d.add_initial_node(lane, y)
        elif t == 'act': i = d.add_action(tx, lane, y, w=214, h=n['h'])
        elif t == 'sig': i = d.add_send_signal(tx, lane, y, w=206)
        elif t == 'evt': i = d.add_accept_event(tx, lane, y, w=206)
        elif t == 'obj': i = d.add_object_node(tx, lane, y)
        elif t == 'dec': i = d.add_decision('', lane, y)
        elif t == 'merge': i = d.add_merge('', lane, y)
        elif t == 'fork': i = d.add_fork(lane, y, w=200)
        elif t == 'join': i = d.add_join(lane, y, w=200)
        elif t == 'time': i = d.add_time_event(tx, lane, y)
        elif t == 'fin': i = d.add_final_node(lane, y, text=tx)
        elif t == 'ff': i = d.add_flow_final(lane, y, text=tx)
        else: raise ValueError(t)
        ids[n['id']] = i

    taken, gused = set(), {}

    def rect(i):
        nd = d.node_map[i]
        return OX + nd.lane_idx * LW + nd.rel_x, HDR + nd.rel_y, nd.w, nd.h

    queue = list(flow['edges'])
    while queue:
        e = queue.pop(0)
        a, b = ids[e[0]], ids[e[1]]
        label = (e[2] if len(e) > 2 else '') or None
        mode = e[3] if len(e) > 3 else 'auto'
        entry = e[4] if len(e) > 4 else None
        sn, tn = d.node_map[a], d.node_map[b]
        sx, sy, sw, sh = rect(a)
        tx_, ty, tw, th = rect(b)
        scx, scy, tcx = sx + sw / 2, sy + sh / 2, tx_ + tw / 2

        if mode == 'side':
            mode = 'auto'
        if mode in ('bottom', 'bottom_right', 'bottom_left'):
            d.add_edge(a, b, label=label, exit_pos=mode, entry_pos=entry or 'top')
            continue

        if mode == 'auto':
            if sn.lane_idx == tn.lane_idx and tn.rel_y > sn.rel_y:
                blocked = any(m.lane_idx == sn.lane_idx and sn.rel_y < m.rel_y < tn.rel_y for m in d.nodes)
                if not blocked:
                    d.add_edge(a, b, label=label, exit_pos='bottom', entry_pos=entry or 'top')
                    continue
                mode = 'gutter'
            elif sn.lane_idx != tn.lane_idx and tn.rel_y > sn.rel_y + 15:
                side = 'right' if tn.lane_idx > sn.lane_idx else 'left'
                if (a, side) in taken:
                    yb = sy + sh + 22
                    d.add_edge(a, b, label=label, exit_pos='bottom', entry_pos='top', waypoints=[(scx, yb), (tcx, yb)])
                else:
                    taken.add((a, side))
                    d.add_edge(a, b, label=label, exit_pos=side, entry_pos=entry or 'top')
                continue
            else:
                mode = 'gutter'

        # gutter: đường vòng/nhảy cóc đi dọc lề trong của làn đích (xen kẽ phải, trái)
        k = gused.get(tn.lane_idx, 0)
        gused[tn.lane_idx] = k + 1
        L = OX + tn.lane_idx * LW
        right = [L + LW - 12, L + LW - 20, L + LW - 28]
        left = [L + 12, L + 20, L + 28]
        order = (left + right) if tcx > scx else (right + left)
        if tn.lane_idx == sn.lane_idx:
            order = right + left
        gx = order[k % len(order)]
        side = 'right' if gx > scx else 'left'
        yy = ty - 22
        if (a, side) not in taken:
            taken.add((a, side))
            d.add_edge(a, b, label=label, exit_pos=side, entry_pos='top', waypoints=[(gx, scy), (gx, yy), (tcx, yy)])
        else:
            yb = sy + sh + 22
            d.add_edge(a, b, label=label, exit_pos='bottom', entry_pos='top',
                       waypoints=[(scx, yb), (gx, yb), (gx, yy), (tcx, yy)])
    return d


# ------------------------------------------------------------------ kiểm tra hình học
def polyline(d, e):
    p1, p2, wps = d._calc_edge_waypoints(e)
    return [p1] + list(wps) + [p2]


def check(d):
    problems = []
    rects = {}
    for n in d.nodes:
        x, y, w, h = OX + n.lane_idx * LW + n.rel_x, HDR + n.rel_y, n.w, n.h
        extra = 30 if n.type in ('flow_final', 'final') else (24 if n.type == 'time_event' else 0)
        rects[n.id] = (x, y, w, h + extra)
    for e in d.edges:
        pts = polyline(d, e)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            for nid, (rx, ry, rw, rh) in rects.items():
                if nid in (e.source, e.target):
                    continue
                m = 3
                if max(min(x1, x2), rx + m) <= min(max(x1, x2), rx + rw - m) and max(min(y1, y2), ry + m) <= min(max(y1, y2), ry + rh - m):
                    problems.append(f'{d.node_map[e.source].text[:24]!r} -> {d.node_map[e.target].text[:24]!r} cắt {d.node_map[nid].text[:24]!r}')
    return problems


def node_rects(d):
    out = []
    for n in d.nodes:
        extra = 30 if n.type in ('flow_final', 'final') else (24 if n.type == 'time_event' else 0)
        out.append((OX + n.lane_idx * LW + n.rel_x, HDR + n.rel_y, n.w, n.h + extra))
    return out


def place_label(d, e, rects):
    """Chọn điểm đặt nhãn [guard]: trên đoạn thẳng đủ dài, không đè node, không đè vách ngăn làn.
    Trả về (x, y, t) với t là vị trí theo chiều dài đường nối (0..1)."""
    pts = polyline(d, e)
    w = len(e.label) * 5.9 + 14
    segs, total = [], 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = abs(x2 - x1) + abs(y2 - y1)
        segs.append((L, x1, y1, x2, y2, total))
        total += L
    cands = []
    for L, x1, y1, x2, y2, before in segs:
        if L < 10:
            continue
        for frac in ('start', 'mid', 'end'):
            off = {'start': min(w / 2 + 10, L / 2), 'mid': L / 2, 'end': max(L - w / 2 - 10, L / 2)}[frac]
            f = off / L
            cands.append((x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, (before + off) / total, L))
    def clear(c):
        x, y = c[0], c[1]
        lx0, lx1, ly0, ly1 = x - w / 2, x + w / 2, y - 9, y + 9
        for rx, ry, rw, rh in rects:
            if lx0 < rx + rw and lx1 > rx and ly0 < ry + rh and ly1 > ry:
                return False
        for k in range(1, 4):
            dx = OX + k * LW
            if lx0 < dx < lx1:
                return False
        return True
    ok = [c for c in cands if clear(c) and c[3] >= w * 0.6]
    pick = ok[0] if ok else max(cands, key=lambda c: c[3])
    return pick[0], pick[1], pick[2], w


def svg_with_labels(d, rects):
    labels = {e.id: e.label for e in d.edges}
    for e in d.edges:
        e.label = None
    svg = d.to_svg()
    parts = []
    for e in d.edges:
        e.label = labels[e.id]
    for e in d.edges:
        if not e.label:
            continue
        x, y, _, w = place_label(d, e, rects)
        parts.append(f'<rect x="{x - w / 2:.0f}" y="{y - 8:.0f}" width="{w:.0f}" height="16" fill="#ffffff"/>')
        parts.append(f'<text x="{x:.0f}" y="{y + 4:.0f}" font-size="10.5" font-weight="bold" fill="#000000" text-anchor="middle">{e.label.replace("&", "&amp;")}</text>')
    import re
    def multiline(m):
        x, y, txt = float(m.group(1)), float(m.group(2)), m.group(3).split('§')
        out = []
        for k, ln in enumerate(txt):
            fs, fw = (12.5, 'bold') if k == 0 else (10.5, 'normal')
            out.append(f'<text x="{x}" y="{y + k * 16 - 2:.0f}" font-size="{fs}" font-weight="{fw}" fill="#3c4043" text-anchor="middle">{ln}</text>')
        return ''.join(out)
    svg = re.sub(r'<text x="([\d.]+)" y="([\d.]+)" font-size="11.5" font-weight="bold" fill="#3c4043" text-anchor="middle">([^<]*§[^<]*)</text>', multiline, svg)
    return svg.replace('</svg>', '\n'.join(parts) + '\n</svg>')


def drawio_page_with_labels(d, rects):
    import re
    xml = d.to_diagram_xml().replace('§', '&lt;br&gt;').replace('collapsible=0;', 'collapsible=0;whiteSpace=wrap;verticalAlign=middle;')
    for e in d.edges:
        if not e.label:
            continue
        t = place_label(d, e, rects)[2]
        xml = re.sub(r'(<mxCell id="%s"[^>]*>\s*<mxGeometry )relative="1"' % re.escape(e.id),
                     r'\1x="%.3f" relative="1"' % (t * 2 - 1), xml, count=1)
    return xml


def main():
    ds, ok = [], True
    for f in FLOWS:
        d = build(f)
        ds.append(d)
        for p in check(d):
            print(f['tid'], 'VA CHẠM:', p)
            ok = False
        with open(os.path.join(HERE, f['fname'] + '.svg'), 'w', encoding='utf-8') as fh:
            fh.write(svg_with_labels(d, node_rects(d)))
    pages = [drawio_page_with_labels(d, node_rects(d)) for d in ds]
    master = ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="Antigravity" version="24.7.5">\n'
              + '\n'.join(pages) + '\n</mxfile>')
    import xml.etree.ElementTree as ET
    ET.fromstring(master)
    with open(os.path.join(HERE, 'OJT_Mainflows_Swimlane.drawio'), 'w', encoding='utf-8') as fh:
        fh.write(master)
    for d in ds:
        try:
            qa.verify_diagram_topology(d)
        except AssertionError as ex:
            print('QA FAIL', d.ticket_id, ex)
            ok = False
    print('OK' if ok else 'CÓ LỖI')


if __name__ == '__main__':
    main()
