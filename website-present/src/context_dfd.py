"""Context DFD mức 0 kiểu đường gấp khúc (theo mẫu VeggieLife) + System Architecture theo tầng."""
import math


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


MARK = lambda mid: (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                    f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')

CX, CY, R = 600, 390, 100


def circ_x(y, side):  # điểm trên đường tròn ở độ cao y, side=-1 trái, +1 phải
    return CX + side * math.sqrt(R * R - (y - CY) ** 2)


def circ_y(x, side):  # side=-1 trên, +1 dưới
    return CY + side * math.sqrt(R * R - (x - CX) ** 2)


def context_ortho():
    o = ['<svg class="dg dg--ctx2" viewBox="0 0 1200 730" role="img" aria-label="Context diagram mức 0 của SmartOJT: 8 thực thể ngoài, mỗi thực thể có một luồng dữ liệu vào và một luồng ra, vẽ bằng đường gấp khúc vuông góc.">',
         MARK('cx2')]
    paths, labels = [], []

    def line(pts, text, lx, ly, anchor='middle'):
        d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        paths.append(f'<path class="c2-edge" d="{d}" marker-end="url(#cx2)"/>')
        labels.append(f'<text class="c2-label" x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{esc(text)}</text>')

    # ---- trên: Student & OJT Office ----
    line([(300, 86), (300, 130), (560, 130), (560, circ_y(560, -1))], 'CV, đơn, xác nhận lịch, phản hồi offer', 430, 124)
    line([(540, circ_y(540, -1)), (540, 160), (250, 160), (250, 88)], 'vị trí, tiến độ đơn, lịch PV, offer', 395, 154)
    line([(900, 86), (900, 130), (640, 130), (640, circ_y(640, -1))], 'duyệt DN/tin, DS SV đủ ĐK', 770, 124)
    line([(660, circ_y(660, -1)), (660, 160), (950, 160), (950, 88)], 'thống kê, DS phân công', 805, 154)
    # ---- trái: Google OAuth (trên) & AI Service (dưới) ----
    line([(130, 286), (130, 364), (circ_x(364, -1), 364)], 'ID token & hồ sơ', 310, 358)
    line([(circ_x(336, -1), 336), (180, 336), (180, 288)], 'yêu cầu xác thực', 340, 330)
    line([(130, 500), (130, 416), (circ_x(416, -1), 416)], 'điểm khớp CV–JD, giờ rảnh', 310, 410)
    line([(circ_x(444, -1), 444), (180, 444), (180, 498)], 'CV đã che PII, JD, khung giờ', 340, 462)
    # ---- phải: Recruiter (trên) & Object Storage (dưới) ----
    line([(1070, 286), (1070, 364), (circ_x(364, 1), 364)], 'tin & hạn, ca PV, kết quả, offer', 880, 358)
    line([(circ_x(336, 1), 336), (1020, 336), (1020, 288)], 'hồ sơ, điểm AI, cảnh báo trùng', 855, 330)
    line([(1070, 500), (1070, 416), (circ_x(416, 1), 416)], 'signed URL', 880, 410)
    line([(circ_x(444, 1), 444), (1020, 444), (1020, 498)], 'file CV (PDF)', 855, 462)
    # ---- dưới: FAP (trái) & Email / Push (phải) ----
    line([(450, 650), (450, 590), (570, 590), (570, circ_y(570, 1))], 'DS SV đủ ĐK', 510, 610)
    line([(550, circ_y(550, 1)), (550, 560), (350, 560), (350, 648)], 'file kết quả OJT', 430, 554)
    line([(750, 650), (750, 590), (630, 590), (630, circ_y(630, 1))], 'trạng thái gửi', 690, 610)
    line([(650, circ_y(650, 1)), (650, 560), (850, 560), (850, 648)], 'nhắc lịch PV & hạn offer', 770, 554)
    o += paths + labels

    def ent(x, y, name, sub, kind=''):
        w, h = 200, 56
        o.append(f'<rect class="c2-ent {kind}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                 f'<text class="c2-name" x="{x + w / 2}" y="{y + 25}" text-anchor="middle">{esc(name)}</text>'
                 f'<text class="c2-sub" x="{x + w / 2}" y="{y + 43}" text-anchor="middle">({esc(sub)})</text>')

    ent(150, 30, 'Student', 'Sinh viên')
    ent(850, 30, 'OJT Office', 'Phòng QHDN · Admin OJT')
    ent(30, 230, 'Google OAuth 2.0', 'Identity Provider', 'c2-ent--ext')
    ent(30, 500, 'AI Service', 'Gemini LLM + Embedding', 'c2-ent--ext')
    ent(970, 230, 'Recruiter', 'Đơn vị tiếp nhận')
    ent(970, 500, 'Object Storage', 'CV PDF · private bucket', 'c2-ent--ext')
    ent(300, 650, 'FAP', 'Hệ thống học vụ · file', 'c2-ent--ext')
    ent(700, 650, 'Email / Push', 'Resend · FCM', 'c2-ent--ext')
    o.append(f'<circle class="c2-sys" cx="{CX}" cy="{CY}" r="{R}"/>'
             f'<text class="c2-sysname" x="{CX}" y="{CY - 14}" text-anchor="middle">SmartOJT</text>'
             f'<text class="c2-sysname" x="{CX}" y="{CY + 10}" text-anchor="middle">System</text>'
             f'<text class="c2-syssub" x="{CX}" y="{CY + 36}" text-anchor="middle">(Context Level DFD)</text>')
    o.append('</svg>')
    return '\n'.join(o)


def arch():
    o = ['<svg class="dg dg--arch" viewBox="0 0 1200 800" role="img" aria-label="Kiến trúc hệ thống OJT Hub: người dùng qua HTTPS tới Frontend Next.js, Frontend gọi NestJS REST API, API có 4 lớp và gọi 5 dịch vụ ngoài, lưu dữ liệu ở PostgreSQL, toàn bộ chạy trên Vercel.">',
         MARK('ar')]
    A = o.append
    A('<rect class="a-frame" x="1" y="1" width="1198" height="798"/>'
      '<rect class="a-titlebar" x="1" y="1" width="1198" height="46"/>'
      '<text class="a-title" x="600" y="31" text-anchor="middle">OJT Hub — System Architecture</text>')

    def layer(x, y, w, h, title, kind):
        A(f'<rect class="a-layer" x="{x}" y="{y}" width="{w}" height="{h}"/>'
          f'<rect class="a-lhead a-lhead--{kind}" x="{x}" y="{y}" width="{w}" height="26"/>'
          f'<text class="a-lt" x="{x + w / 2}" y="{y + 18}" text-anchor="middle">{esc(title)}</text>')

    def card(x, y, w, h, title, sub, badge=None, kind='', tag=None):
        A(f'<rect class="a-card {kind}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        tx = x + 14
        if badge:
            A(f'<rect class="a-badge" x="{x + 12}" y="{y + h / 2 - 17}" width="34" height="34" rx="9"/>'
              f'<text class="a-badget" x="{x + 29}" y="{y + h / 2 + 5}" text-anchor="middle">{esc(badge)}</text>')
            tx = x + 58
        ty = y + h / 2 - (6 if sub else -5)
        A(f'<text class="a-ct" x="{tx}" y="{ty}">{esc(title)}</text>')
        if sub:
            A(f'<text class="a-cs" x="{tx}" y="{ty + 18}">{esc(sub)}</text>')
        if tag:
            A(f'<text class="a-tag" x="{x + w - 8}" y="{y + 14}" text-anchor="end">{esc(tag)}</text>')

    def arrow(pts, label=None, lx=0, ly=0, anchor='middle', both=False, cls=''):
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        st = ' marker-start="url(#ar)"' if both else ''
        A(f'<path class="a-edge {cls}" d="{d}" marker-end="url(#ar)"{st}/>')
        if label:
            A(f'<text class="a-el" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(label)}</text>')

    # ---- User layer ----
    layer(40, 70, 320, 104, 'User Layer', 'user')
    card(56, 106, 288, 56, 'Người dùng · 5 vai trò', 'SV, DN, Mentor, QHDN, GV · trình duyệt', 'U')
    arrow([(200, 174), (200, 218)], 'HTTPS', 208, 201, 'start')
    # ---- Frontend layer ----
    layer(40, 220, 320, 300, 'Frontend Layer', 'fe')
    tiles = [('Next.js (React)', 'màn hình theo vai trò', 'N'), ('TypeScript', 'kiểu chung với API', 'TS'),
             ('Design tokens', 'kế thừa app voting', 'DT'), ('TanStack Query', 'cache, gọi API', 'Q'),
             ('Zod', 'kiểm tra form', 'Z'), ('xlsx.js', 'xuất Excel tại máy', 'XL')]
    for i, (t, s, b) in enumerate(tiles):
        cx_, cy_ = 54 + (i % 2) * 150, 256 + (i // 2) * 86
        A(f'<rect class="a-card" x="{cx_}" y="{cy_}" width="142" height="76"/>'
          f'<rect class="a-badge" x="{cx_ + 54}" y="{cy_ + 8}" width="34" height="26" rx="8"/>'
          f'<text class="a-badget" x="{cx_ + 71}" y="{cy_ + 26}" text-anchor="middle">{esc(b)}</text>'
          f'<text class="a-ct a-ct--sm" x="{cx_ + 71}" y="{cy_ + 52}" text-anchor="middle">{esc(t)}</text>'
          f'<text class="a-cs" x="{cx_ + 71}" y="{cy_ + 67}" text-anchor="middle">{esc(s)}</text>')
    arrow([(362, 330), (418, 330)], 'REST', 390, 320, both=True)
    A('<text class="a-el" x="390" y="348" text-anchor="middle">JWT</text>')
    # ---- Backend layer ----
    layer(420, 70, 360, 450, 'Backend Layer', 'be')
    A('<text class="a-big" x="440" y="128">NestJS 11 REST API</text>'
      '<text class="a-cs" x="440" y="148">TypeScript · CommonJS · module theo nghiệp vụ</text>')
    card(440, 166, 320, 72, 'API', 'REST · JWT · Guard phân quyền theo vai trò')
    card(440, 250, 320, 72, 'Business Logic', 'state machine đơn / lịch / offer · BR-01…10')
    card(440, 334, 320, 72, 'Data Access', 'Prisma ORM · repositories · transaction')
    card(440, 418, 320, 84, 'Background Jobs', 'Vercel Cron: nhắc hạn báo cáo, tự đóng tin,')
    A('<text class="a-cs" x="454" y="484">gửi email hàng loạt</text>')
    # ---- Third-party layer ----
    layer(860, 70, 300, 450, 'Third-Party Layer · 5 dịch vụ', 'tp')
    svcs = [('Google OAuth', 'đăng nhập @fpt.edu.vn', 'G', 'browser direct', 'verify token'),
            ('Resend', 'email thông báo', 'R', None, 'gửi email'),
            ('Vercel Blob', 'lưu CV, file báo cáo', 'B', 'browser direct', 'upload file'),
            ('Google Sheets', 'CSV danh sách SV', 'S', None, 'đọc CSV'),
            ('FAP (file)', 'nhập / xuất Excel', 'F', None, 'nhập · xuất')]
    for i, (t, s, b, tag, el) in enumerate(svcs):
        y = 108 + i * 80
        card(876, y, 268, 66, t, s, b, 'a-card--svc', tag)
        cy_ = y + 33
        arrow([(780, cy_), (874, cy_)], el, 827, cy_ - 7)
    # ---- Data layer ----
    layer(420, 574, 740, 196, 'Data Layer', 'data')
    for (x, w, b, t, s1, s2) in ((440, 230, 'PG', 'PostgreSQL (Neon)', 'SV, tin, đơn, báo cáo, điểm', 'quan hệ · transaction'),
                                  (684, 230, 'AL', 'Audit log', 'lịch sử trạng thái', 'chỉ ghi thêm'),
                                  (928, 212, 'C', 'Cache 60 giây', 'danh sách SV từ Sheet', 'tái dùng GroupsService')):
        m = x + w / 2
        A(f'<rect class="a-card" x="{x}" y="614" width="{w}" height="136"/>'
          f'<rect class="a-badge" x="{m - 20}" y="630" width="40" height="30" rx="9"/>'
          f'<text class="a-badget" x="{m}" y="650" text-anchor="middle">{b}</text>'
          f'<text class="a-ct" x="{m}" y="688" text-anchor="middle">{esc(t)}</text>'
          f'<text class="a-cs" x="{m}" y="710" text-anchor="middle">{esc(s1)}</text>'
          f'<text class="a-cs" x="{m}" y="728" text-anchor="middle">{esc(s2)}</text>')
    arrow([(600, 520), (600, 572)], 'Prisma · SQL', 608, 551, 'start')
    # ---- Hosting ----
    layer(40, 574, 320, 196, 'Hosting & DevOps', 'host')
    card(56, 610, 288, 44, 'Vercel', 'web + serverless API + cron')
    card(56, 662, 288, 44, 'GitHub', 'mã nguồn, preview deploy mỗi nhánh')
    card(56, 714, 288, 44, 'Jest · supertest · Playwright', 'chạy trước mỗi lần deploy')
    o.append('</svg>')
    return '\n'.join(o)


ARCH_CSS = """
.dg--ctx2 { min-width: 900px; max-width: 1120px; margin: 0 auto; color: var(--ink); }
.c2-edge { fill: none; stroke: var(--ink); stroke-width: 1.4; }
.c2-label { font-size: 11.5px; font-weight: 700; fill: var(--ink); paint-order: stroke; stroke: var(--surface); stroke-width: 4px; stroke-linejoin: round; }
.c2-ent { fill: var(--surface); stroke: var(--ink); stroke-width: 1.5; }
.c2-ent--ext { stroke-dasharray: 6 4; }
.c2-name { font-size: 14px; font-weight: 700; fill: var(--ink); }
.c2-sub { font-size: 11px; fill: var(--ink-3); }
.c2-sys { fill: var(--surface-2); stroke: var(--ink); stroke-width: 2; }
.c2-sysname { font-size: 19px; font-weight: 800; font-style: italic; fill: var(--ink); }
.c2-syssub { font-size: 14px; fill: var(--ink-3); }
.dg--arch { min-width: 940px; max-width: 1120px; margin: 0 auto; color: var(--ink); }
.a-frame { fill: var(--surface); stroke: var(--ink); stroke-width: 2; }
.a-titlebar { fill: var(--surface); stroke: var(--ink); stroke-width: 2; }
.a-title { font-size: 20px; font-weight: 800; fill: var(--ink); }
.a-layer { fill: var(--surface); stroke: var(--line-strong); stroke-width: 1.5; }
.a-lhead { stroke: var(--line-strong); stroke-width: 1.5; fill: var(--surface-2); }
.a-lhead--fe { fill: var(--blue-tint); stroke: var(--blue); }
.a-lhead--be { fill: var(--good-bg); stroke: var(--good); }
.a-lhead--tp { fill: var(--accent-tint); stroke: var(--accent-strong); }
.a-lhead--data { fill: var(--warn-bg); stroke: var(--warn); }
.a-lt { font-size: 13.5px; font-weight: 800; fill: var(--ink); }
.a-card { fill: var(--surface); stroke: var(--ink); stroke-width: 1.2; }
.a-badge { fill: var(--accent-tint); stroke: var(--accent-line); }
.a-badget { font-size: 11.5px; font-weight: 800; fill: var(--accent-strong); font-family: var(--mono); }
.a-ct { font-size: 14px; font-weight: 700; fill: var(--ink); }
.a-ct--sm { font-size: 12.5px; }
.a-cs { font-size: 11.5px; fill: var(--ink-3); }
.a-big { font-size: 17px; font-weight: 800; fill: var(--ink); }
.a-tag { font-size: 10px; font-weight: 700; fill: var(--blue); }
.a-edge { fill: none; stroke: var(--ink); stroke-width: 1.3; }
.a-el { font-size: 10.5px; font-weight: 600; fill: var(--ink-2); paint-order: stroke; stroke: var(--surface); stroke-width: 4px; stroke-linejoin: round; }
"""
