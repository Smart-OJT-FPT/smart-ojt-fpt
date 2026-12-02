"""Context DFD mức 0 kiểu đường gấp khúc (theo mẫu VeggieLife)."""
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
    line([(300, 86), (300, 130), (560, 130), (560, circ_y(560, -1))], 'CV, applications, schedule confirmations, offer replies', 430, 124)
    line([(540, circ_y(540, -1)), (540, 160), (250, 160), (250, 88)], 'positions, application status, interview schedule, offers', 395, 154)
    line([(900, 86), (900, 130), (640, 130), (640, circ_y(640, -1))], 'approve orgs/postings, eligible student list', 770, 124)
    line([(660, circ_y(660, -1)), (660, 160), (950, 160), (950, 88)], 'statistics, placement list', 805, 154)
    # ---- trái: Google OAuth (trên) & AI Service (dưới) ----
    line([(130, 286), (130, 364), (circ_x(364, -1), 364)], 'ID token & profile', 310, 358)
    line([(circ_x(336, -1), 336), (180, 336), (180, 288)], 'auth request', 340, 330)
    line([(130, 500), (130, 416), (circ_x(416, -1), 416)], 'CV–JD match score, free slots', 310, 410)
    line([(circ_x(444, -1), 444), (180, 444), (180, 498)], 'PII-masked CV, JD, time slots', 340, 462)
    # ---- phải: Recruiter (trên) & Cloudinary (dưới) ----
    line([(1070, 286), (1070, 364), (circ_x(364, 1), 364)], 'postings & deadlines, interview slots, results, offers', 880, 358)
    line([(circ_x(336, 1), 336), (1020, 336), (1020, 288)], 'candidates, AI scores, conflict alerts', 855, 330)
    line([(1070, 500), (1070, 416), (circ_x(416, 1), 416)], 'signed URL', 880, 410)
    line([(circ_x(444, 1), 444), (1020, 444), (1020, 498)], 'file CV (PDF)', 855, 462)
    # ---- dưới: FAP (trái) & Gmail SMTP (phải) ----
    line([(450, 650), (450, 590), (570, 590), (570, circ_y(570, 1))], 'eligible student list', 510, 610)
    line([(550, circ_y(550, 1)), (550, 560), (350, 560), (350, 648)], 'OJT result file', 430, 554)
    line([(750, 650), (750, 590), (630, 590), (630, circ_y(630, 1))], 'delivery status', 690, 610)
    line([(650, circ_y(650, 1)), (650, 560), (850, 560), (850, 648)], 'interview & offer reminders', 770, 554)
    o += paths + labels

    def ent(x, y, name, sub, kind=''):
        w, h = 200, 56
        o.append(f'<rect class="c2-ent {kind}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                 f'<text class="c2-name" x="{x + w / 2}" y="{y + 25}" text-anchor="middle">{esc(name)}</text>'
                 f'<text class="c2-sub" x="{x + w / 2}" y="{y + 43}" text-anchor="middle">({esc(sub)})</text>')

    ent(150, 30, 'Student', 'OJT intern')
    ent(850, 30, 'OJT Office', 'Business Relations Office · OJT Admin')
    ent(30, 230, 'Google OAuth 2.0', 'Identity Provider')
    ent(30, 500, 'AI Service', 'Gemini LLM + Embedding')
    ent(970, 230, 'Recruiter', 'Host organization')
    ent(970, 500, 'Cloudinary', 'CV PDF · signed URL')
    ent(300, 650, 'FAP', 'Academic system · mock', 'c2-ent--ext')
    ent(700, 650, 'Gmail SMTP', 'Email notifications')
    o.append(f'<circle class="c2-sys" cx="{CX}" cy="{CY}" r="{R}"/>'
             f'<text class="c2-sysname" x="{CX}" y="{CY - 14}" text-anchor="middle">SmartOJT</text>'
             f'<text class="c2-sysname" x="{CX}" y="{CY + 10}" text-anchor="middle">System</text>'
             f'<text class="c2-syssub" x="{CX}" y="{CY + 36}" text-anchor="middle">(Context Level DFD)</text>')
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
