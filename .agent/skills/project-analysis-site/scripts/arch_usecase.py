"""SmartOJT: kiến trúc với logo thật (Iconify logos, CC0) + use case diagram kiểu UML."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LOGOS = json.load(open(os.path.join(HERE, 'logos.json'), encoding='utf-8'))


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def logo(name, x, y, size):
    """Nhúng logo vuông-vừa trong ô size×size, giữ tỉ lệ."""
    L = LOGOS[name]
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {L["w"]} {L["h"]}" '
            f'preserveAspectRatio="xMidYMid meet">{L["body"]}</svg>')


MARK = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
        'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>')


def arch():
    o = ['<svg class="dg dg--arch" viewBox="0 0 1200 920" role="img" aria-label="Kiến trúc SmartOJT: người dùng qua HTTPS tới frontend Next.js; frontend gọi NestJS REST API; API gồm 4 lớp, gọi 7 dịch vụ ngoài (Google OAuth, Gemini, AWS S3 / Vercel Blob, Resend, Firebase Cloud Messaging, Google Sheets, FAP) và lưu dữ liệu ở PostgreSQL có pgvector cùng Redis.">', MARK]
    A = o.append
    A('<rect class="a-frame" x="1" y="1" width="1198" height="918"/>'
      '<rect class="a-titlebar" x="1" y="1" width="1198" height="46"/>'
      '<text class="a-title" x="600" y="31" text-anchor="middle">SmartOJT — System Architecture</text>')

    def layer(x, y, w, h, title, kind):
        A(f'<rect class="a-layer" x="{x}" y="{y}" width="{w}" height="{h}"/>'
          f'<rect class="a-lhead a-lhead--{kind}" x="{x}" y="{y}" width="{w}" height="26"/>'
          f'<text class="a-lt" x="{x + w / 2}" y="{y + 18}" text-anchor="middle">{esc(title)}</text>')

    def card(x, y, w, h, title, sub, icon=None, tag=None, isize=36, badge=None):
        A(f'<rect class="a-card" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        tx = x + 14
        if icon:
            A(logo(icon, x + 12, y + h / 2 - isize / 2, isize))
            tx = x + 22 + isize
        elif badge:
            A(f'<rect class="a-badge" x="{x + 12}" y="{y + h / 2 - isize / 2}" width="{isize}" height="{isize}" rx="8"/>'
              f'<text class="a-badget" x="{x + 12 + isize / 2}" y="{y + h / 2 + 4}" text-anchor="middle">{esc(badge)}</text>')
            tx = x + 22 + isize
        ty = y + h / 2 - (6 if sub else -5)
        A(f'<text class="a-ct" x="{tx}" y="{ty}">{esc(title)}</text>')
        if sub:
            A(f'<text class="a-cs" x="{tx}" y="{ty + 18}">{esc(sub)}</text>')
        if tag:
            A(f'<text class="a-tag" x="{x + w - 8}" y="{y + h - 7}" text-anchor="end">{esc(tag)}</text>')

    def arrow(pts, label=None, lx=0, ly=0, anchor='middle', both=False):
        d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
        st = ' marker-start="url(#ar)"' if both else ''
        A(f'<path class="a-edge" d="{d}" marker-end="url(#ar)"{st}/>')
        if label:
            A(f'<text class="a-el" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(label)}</text>')

    # User
    layer(40, 70, 320, 104, 'User Layer', 'user')
    A('<rect class="a-card" x="56" y="106" width="288" height="56"/>'
      '<circle class="a-user" cx="86" cy="127" r="9"/><path class="a-user" d="M70 152c2-11 9-16 16-16s14 5 16 16z"/>'
      '<text class="a-ct" x="114" y="128">Người dùng · 3 vai trò</text>'
      '<text class="a-cs" x="114" y="146">SV · Đơn vị tiếp nhận · Phòng QHDN</text>')
    arrow([(200, 174), (200, 218)], 'HTTPS', 208, 201, 'start')
    # Frontend
    layer(40, 220, 320, 386, 'Frontend Layer', 'fe')
    tiles = [('nextjs-icon', 'Next.js 15', 'portal theo vai trò'), ('react', 'React', 'component UI'),
             ('typescript-icon', 'TypeScript', 'kiểu chung với API'), ('tailwindcss-icon', 'Tailwind CSS', 'giao diện thống nhất'),
             ('zod', 'Zod', 'kiểm tra form'), ('firebase-icon', 'FCM Web SDK', 'nhận push'),
             ('XL', 'xlsx.js', 'xuất Excel (tự viết)'), ('DT', 'Design tokens', 'từ app voting')]
    for i, (ic, t, s) in enumerate(tiles):
        tx, ty = 54 + (i % 2) * 150, 256 + (i // 2) * 86
        A(f'<rect class="a-card" x="{tx}" y="{ty}" width="142" height="76"/>')
        if ic in LOGOS:
            A(logo(ic, tx + 55, ty + 7, 32))
        else:
            A(f'<rect class="a-badge" x="{tx + 54}" y="{ty + 9}" width="34" height="28" rx="8"/>'
              f'<text class="a-badget" x="{tx + 71}" y="{ty + 28}" text-anchor="middle">{ic}</text>')
        A(f'<text class="a-ct a-ct--sm" x="{tx + 71}" y="{ty + 54}" text-anchor="middle">{esc(t)}</text>'
          f'<text class="a-cs" x="{tx + 71}" y="{ty + 69}" text-anchor="middle">{esc(s)}</text>')
    arrow([(362, 330), (418, 330)], 'REST', 390, 320, both=True)
    A('<text class="a-el" x="390" y="348" text-anchor="middle">JWT</text>')
    # Backend
    layer(420, 70, 360, 536, 'Backend Layer', 'be')
    A(logo('nestjs', 440, 106, 40))
    A('<text class="a-big" x="492" y="124">NestJS 11 REST API</text>'
      '<text class="a-cs" x="492" y="143">TypeScript · modular monolith</text>')
    card(440, 164, 320, 88, 'API', 'REST · JWT · RBAC theo vai trò', 'jwt', isize=44)
    card(440, 264, 320, 92, 'Business Logic', 'state machine đơn / lịch / offer · BR-01…10')
    card(440, 368, 320, 92, 'Data Access', 'Prisma · transaction · exclusion constraint', 'prisma')
    card(440, 472, 320, 110, 'Background Jobs', 'cron 5 phút: khóa tin, offer Expired', 'redis', isize=32)
    A('<text class="a-cs" x="494" y="558">nhắc lịch · BullMQ + Redis khi cần</text>')
    # Third-party
    layer(860, 70, 300, 536, 'Third-Party Layer · 7 dịch vụ', 'tp')
    svcs = [('google-icon', 'Google OAuth', 'đăng nhập, ID token', 'browser direct', 'verify token'),
            ('google-gemini-icon', 'Gemini API', 'LLM chấm khớp + embedding', None, 'che PII'),
            ('aws-s3', 'AWS S3 / Vercel Blob', 'CV PDF · private bucket', 'browser direct', 'signed URL'),
            ('resend-icon', 'Resend', 'email nhắc lịch, offer', None, 'gửi email'),
            ('firebase-icon', 'Firebase Cloud Messaging', 'push thông báo', None, 'push'),
            ('google-drive', 'Google Sheets', 'CSV danh sách SV', None, 'đọc CSV'),
            ('FAP', 'FAP (file)', 'nhập / xuất Excel', None, 'nhập · xuất')]
    for i, (ic, t, s, tag, el) in enumerate(svcs):
        y = 106 + i * 70
        if ic in LOGOS:
            card(876, y, 268, 60, t, s, ic, tag, isize=32)
        else:
            card(876, y, 268, 60, t, s, None, tag, isize=32, badge=ic)
        arrow([(780, y + 30), (874, y + 30)], el, 827, y + 23)
    # Data
    layer(420, 680, 740, 216, 'Data Layer', 'data')
    for (x, w, ic, t, s1, s2) in ((440, 230, 'postgresql', 'PostgreSQL + pgvector', 'tin, đơn, lịch, offer, placement', 'ACID · tstzrange · vector'),
                                  (684, 230, None, 'Audit log & Notifications', 'lịch sử đổi trạng thái', 'thông báo có dedup key'),
                                  (928, 212, 'redis', 'Redis', 'cache AI · cache Sheet 60s', 'hàng đợi BullMQ')):
        m = x + w / 2
        A(f'<rect class="a-card" x="{x}" y="722" width="{w}" height="150"/>')
        if ic:
            A(logo(ic, m - 22, 736, 44))
        else:
            A(f'<rect class="a-badge" x="{m - 20}" y="742" width="40" height="32" rx="8"/>'
              f'<text class="a-badget" x="{m}" y="763" text-anchor="middle">SQL</text>')
        A(f'<text class="a-ct" x="{m}" y="804" text-anchor="middle">{esc(t)}</text>'
          f'<text class="a-cs" x="{m}" y="826" text-anchor="middle">{esc(s1)}</text>'
          f'<text class="a-cs" x="{m}" y="844" text-anchor="middle">{esc(s2)}</text>')
    arrow([(600, 606), (600, 678)], 'Prisma · SQL', 608, 646, 'start')
    # Hosting
    layer(40, 680, 320, 216, 'Hosting & DevOps', 'host')
    card(56, 718, 288, 52, 'Vercel', 'web + serverless API + cron', 'vercel-icon', isize=26)
    card(56, 778, 288, 52, 'GitHub Actions', 'lint, typecheck, test, deploy', 'github-actions', isize=26)
    A('<rect class="a-card" x="56" y="838" width="288" height="50"/>')
    A(logo('jest', 66, 850, 26))
    A(logo('playwright', 98, 850, 26))
    A('<text class="a-ct" x="134" y="857">Jest · Playwright</text><text class="a-cs" x="134" y="875">unit, transaction, E2E</text>')
    o.append('</svg>')
    return '\n'.join(o)


# ======================= USE CASE =======================
def usecase():
    W, H = 1200, 1200
    o = [f'<svg class="dg dg--uc" viewBox="0 0 {W} {H}" role="img" aria-label="Use case diagram SmartOJT: Sinh viên, Đơn vị tiếp nhận và Phòng QHDN ở bên trái; Google OAuth, Gemini AI, Scheduler và Email/Push ở bên phải; các use case chính kèm quan hệ include, extend và generalization.">',
         '<defs><marker id="ucA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
         '<path d="M0 0L10 5L0 10" fill="none" stroke="currentColor" stroke-width="1.6"/></marker>'
         '<marker id="ucG" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto">'
         '<path d="M0 0L12 6L0 12z" class="uc-gen"/></marker></defs>']
    A = o.append
    BX1, BX2 = 240, 960
    A(f'<rect class="uc-box" x="{BX1}" y="20" width="{BX2 - BX1}" height="{H - 34}"/>'
      f'<rect class="uc-box" x="{BX1}" y="20" width="{BX2 - BX1}" height="30"/>'
      f'<text class="uc-title" x="{(BX1 + BX2) / 2}" y="41" text-anchor="middle">SmartOJT - System</text>')
    C1, C2, R1, R2, RY = 400, 720, 122, 128, 23
    uc = {  # id: (cx, cy, rx, text)
        'login': (C1, 100, R1, 'Đăng nhập'), 'loginG': (C2, 100, R2, 'Đăng nhập bằng Google'),
        'cv': (C1, 165, R1, 'Quản lý CV nhiều phiên bản'), 'search': (C1, 230, R1, 'Tìm & lọc vị trí OJT'),
        'apply': (C1, 300, R1, 'Nộp đơn ứng tuyển'), 'chk': (C2, 262, R2, 'Kiểm tra hạn nộp & đơn trùng'),
        'match': (C2, 335, R2, 'Kiểm tra độ khớp CV–JD (AI)'), 'track': (C1, 370, R1, 'Theo dõi tiến độ đơn'),
        'confirm': (C1, 440, R1, 'Xác nhận / đổi ca phỏng vấn'), 'slot': (C2, 440, R2, 'Gợi ý giờ rảnh bằng AI'),
        'offer': (C1, 510, R1, 'Nhận / từ chối offer'), 'lock': (C2, 510, R2, 'Chốt vị trí, rút đơn khác'),
        'job': (C1, 590, R1, 'Quản lý tin tuyển dụng'), 'review': (C1, 655, R1, 'Xét duyệt hồ sơ'),
        'aiview': (C2, 630, R2, 'Xem điểm khớp & tóm tắt AI'), 'propose': (C1, 720, R1, 'Đề xuất ca phỏng vấn'),
        'conflict': (C2, 720, R2, 'Kiểm tra trùng lịch 2 phía'), 'result': (C1, 785, R1, 'Ghi kết quả & gửi offer'),
        'placed': (C1, 850, R1, 'Theo dõi SV đã chốt vị trí'),
        'close': (C2, 810, R2, 'Tự khóa tin hết hạn'), 'expire': (C2, 875, R2, 'Tự chuyển offer Expired'),
        'remind': (C2, 940, R2, 'Nhắc lịch PV & hạn offer'),
        'approve': (C1, 935, R1, 'Duyệt doanh nghiệp & tin tuyển'), 'term': (C1, 1000, R1, 'Nhập DS SV đủ điều kiện'),
        'stats': (C1, 1065, R1, 'Xem thống kê, xuất Excel'), 'change': (C1, 1130, R1, 'Duyệt đổi nơi thực tập'),
    }
    L = lambda k: (uc[k][0] - uc[k][2], uc[k][1])
    Rr = lambda k: (uc[k][0] + uc[k][2], uc[k][1])

    def rel(a, b, kind):
        """include: a → b; extend: a(extension) → b(base); gen: a(child) → b(parent)"""
        (x1, y1), (x2, y2) = (Rr(a), L(b)) if uc[a][0] < uc[b][0] else (L(a), Rr(b))
        if kind == 'gen':
            A(f'<line class="uc-line" x1="{x1}" y1="{y1}" x2="{x2 + 2}" y2="{y2}" marker-end="url(#ucG)"/>')
            return
        A(f'<line class="uc-dash" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#ucA)"/>')
        A(f'<text class="uc-rel" x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 - 6}" text-anchor="middle">«{kind}»</text>')

    def actor(x, y, name, sub=None):
        A(f'<circle class="uc-actor" cx="{x}" cy="{y - 40}" r="11"/>'
          f'<path class="uc-actor" d="M{x} {y - 29}V{y + 4}M{x - 18} {y - 16}H{x + 18}M{x} {y + 4}L{x - 15} {y + 30}M{x} {y + 4}L{x + 15} {y + 30}"/>'
          f'<text class="uc-aname" x="{x}" y="{y + 50}" text-anchor="middle">{esc(name)}</text>')
        if sub:
            A(f'<text class="uc-asub" x="{x}" y="{y + 66}" text-anchor="middle">({esc(sub)})</text>')

    def link(ax, ay, k, side):
        x, y = (L(k) if side == 'L' else Rr(k))
        A(f'<line class="uc-line" x1="{ax}" y1="{ay}" x2="{x}" y2="{y}"/>')

    # liên kết actor (vẽ trước ellipse)
    # actor trừu tượng "Người dùng" giữ quan hệ Đăng nhập; 3 actor kế thừa (generalization)
    link(120, 112, 'login', 'L')
    for ay in (330, 720, 1030):
        A(f'<path class="uc-line" d="M76 {ay - 16}H30V138H74" marker-end="url(#ucG)"/>')
    for k in ('cv', 'search', 'apply', 'track', 'confirm', 'offer'):
        link(120, 330, k, 'L')
    for k in ('job', 'review', 'propose', 'result', 'placed'):
        link(120, 720, k, 'L')
    for k in ('approve', 'term', 'stats', 'change'):
        link(120, 1030, k, 'L')
    link(1080, 92, 'loginG', 'R')
    for k in ('match', 'slot', 'aiview'):
        link(1080, 470, k, 'R')
    for k in ('close', 'expire', 'remind'):
        link(1080, 830, k, 'R')
    link(1080, 1060, 'remind', 'R')
    # quan hệ
    rel('loginG', 'login', 'gen')
    rel('apply', 'chk', 'include')
    rel('match', 'apply', 'extend')
    rel('slot', 'confirm', 'extend')
    rel('offer', 'lock', 'include')
    rel('review', 'aiview', 'include')
    rel('propose', 'conflict', 'include')
    for k, (cx, cy, rx, t) in uc.items():
        A(f'<ellipse class="uc-ell" cx="{cx}" cy="{cy}" rx="{rx}" ry="{RY}"/>'
          f'<text class="uc-t" x="{cx}" y="{cy + 4.5}" text-anchor="middle">{esc(t)}</text>')
    actor(95, 112, 'Người dùng', 'đã đăng nhập')
    actor(95, 330, 'Sinh viên', 'Student')
    actor(95, 720, 'Đơn vị tiếp nhận', 'Recruiter')
    actor(95, 1030, 'Phòng QHDN', 'Admin OJT')
    actor(1105, 92, 'Google OAuth', 'Identity Provider')
    actor(1105, 470, 'Gemini AI', 'LLM + Embedding')
    actor(1105, 830, 'Scheduler', 'đồng hồ hệ thống')
    actor(1105, 1060, 'Email / Push', 'Resend · FCM')
    o.append('</svg>')
    return '\n'.join(o)


V2_CSS = """
.a-user { fill: var(--blue); }
.dg--uc { min-width: 920px; max-width: 1120px; margin: 0 auto; color: var(--ink); }
.uc-box { fill: none; stroke: var(--ink); stroke-width: 2; }
.uc-title { font-size: 15px; font-weight: 800; fill: var(--ink); }
.uc-ell { fill: var(--surface); stroke: var(--ink); stroke-width: 1.8; }
.uc-t { font-size: 12.5px; font-weight: 700; fill: var(--ink); }
.uc-line { stroke: var(--ink); stroke-width: 1.4; fill: none; }
.uc-dash { stroke: var(--ink); stroke-width: 1.6; stroke-dasharray: 6 5; fill: none; }
.uc-gen { fill: var(--surface); stroke: var(--ink); stroke-width: 1.4; }
.uc-rel { font-size: 11.5px; font-weight: 700; fill: var(--ink); paint-order: stroke; stroke: var(--surface); stroke-width: 4px; stroke-linejoin: round; }
.uc-actor { fill: var(--surface); stroke: var(--ink); stroke-width: 2; }
.uc-aname { font-size: 13px; font-weight: 800; fill: var(--ink); }
.uc-asub { font-size: 11px; fill: var(--ink-3); }
"""
