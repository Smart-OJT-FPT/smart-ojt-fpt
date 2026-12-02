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
    """System Architecture: dựng trong arch_ojt.py (cùng mô hình xuất cả SVG lẫn .drawio)."""
    from arch_ojt import build
    return build()[0]


# ======================= USE CASE =======================
def usecase():
    W, H = 1200, 1400
    o = [f'<svg class="dg dg--uc" viewBox="0 0 {W} {H}" role="img" aria-label="Use case diagram SmartOJT: Sinh viên, Đơn vị tiếp nhận và Phòng QHDN ở bên trái; Google OAuth, Gemini AI, Scheduler và Gmail SMTP ở bên phải; các use case chính kèm quan hệ include, extend và generalization.">',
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
        'login': (C1, 100, R1, 'Log in'), 'loginG': (C2, 100, R2, 'Log in with Google'),
        'cv': (C1, 165, R1, 'Manage multi-version CVs'), 'search': (C1, 230, R1, 'Search & filter OJT positions'),
        'apply': (C1, 300, R1, 'Submit application'), 'chk': (C2, 262, R2, 'Check deadline & duplicates'),
        'match': (C2, 335, R2, 'Check CV–JD match (AI)'), 'track': (C1, 370, R1, 'Track application status'),
        'confirm': (C1, 440, R1, 'Confirm / change interview slot'), 'slot': (C2, 440, R2, 'AI free-slot suggestion'),
        'offer': (C1, 510, R1, 'Accept / decline offer'), 'lock': (C2, 510, R2, 'Accept position, withdraw others'),
        'job': (C1, 590, R1, 'Manage job postings'), 'review': (C1, 655, R1, 'Review applications'),
        'aiview': (C2, 630, R2, 'View match score & AI summary'), 'propose': (C1, 720, R1, 'Propose interview slot'),
        'conflict': (C2, 720, R2, 'Check two-sided conflicts'), 'result': (C1, 785, R1, 'Record result & send offer'),
        'placed': (C1, 850, R1, 'Track confirmed students'),
        'close': (C2, 810, R2, 'Auto-close expired postings'), 'expire': (C2, 875, R2, 'Auto-expire offers'),
        'remind': (C2, 940, R2, 'Interview & offer reminders'),
        'approve': (C1, 935, R1, 'Approve organizations & postings'), 'term': (C1, 1000, R1, 'Import students & issue FEID'),
        'stats': (C1, 1065, R1, 'View statistics, export Excel'), 'change': (C1, 1130, R1, 'Approve placement change'),
        'kb': (C1, 1195, R1, 'Answer chatbot escalations'), 'export': (C1, 1260, R1, 'Export OJT results to FAP'),
    }
    # dời toàn bộ xuống 65 để chèn "Change password" ngay dưới Log in
    for k in list(uc):
        if k not in ('login', 'loginG'):
            cx_, cy_, rx_, t_ = uc[k]
            uc[k] = (cx_, cy_ + 65, rx_, t_)
    uc['cpw'] = (C1, 165, R1, 'Change password')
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
    # actor trừu tượng "User" giữ quan hệ Đăng nhập; 3 actor kế thừa (generalization)
    link(120, 112, 'login', 'L')
    link(120, 112, 'cpw', 'L')
    for ay in (395, 785, 1095):
        A(f'<path class="uc-line" d="M76 {ay - 16}H30V138H74" marker-end="url(#ucG)"/>')
    for k in ('cv', 'search', 'apply', 'track', 'confirm', 'offer'):
        link(120, 395, k, 'L')
    for k in ('job', 'review', 'propose', 'result', 'placed'):
        link(120, 785, k, 'L')
    for k in ('approve', 'term', 'stats', 'change', 'kb', 'export'):
        link(120, 1095, k, 'L')
    link(1080, 92, 'loginG', 'R')
    for k in ('match', 'slot', 'aiview'):
        link(1080, 535, k, 'R')
    for k in ('close', 'expire', 'remind'):
        link(1080, 895, k, 'R')
    link(1080, 1125, 'remind', 'R')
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
    actor(95, 112, 'User', 'logged in')
    actor(95, 395, 'Student', 'Student')
    actor(95, 785, 'Host organization', 'Recruiter')
    actor(95, 1095, 'Business Relations Office', 'Admin OJT')
    actor(1105, 92, 'Google OAuth', 'Identity Provider')
    actor(1105, 535, 'Gemini AI', 'LLM + Embedding')
    actor(1105, 895, 'Scheduler', 'system clock')
    actor(1105, 1125, 'Gmail SMTP', 'Email')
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
