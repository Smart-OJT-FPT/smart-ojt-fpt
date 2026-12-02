"""SmartOJT System Architecture: MỘT mô hình, hai đầu ra (SVG cho trang web + .drawio sửa được).

Bố cục theo ảnh mẫu VeggieLife: User → Frontend (trái trên), Backend (giữa), Third-Party (phải),
AI-Service (trái dưới), Data (phải dưới). Công nghệ lấy từ ảnh mẫu, chỉ đổi phần nghiệp vụ cho SmartOJT.
Chạy riêng để ghi .drawio:  python3 -I arch_ojt.py <thư mục đích>
"""
import base64
import json
import os
import sys
from xml.sax.saxutils import escape as _x

HERE = os.path.dirname(os.path.abspath(__file__))
LOGOS = json.load(open(os.path.join(HERE, 'logos.json'), encoding='utf-8'))
W, H = 1400, 990
PURPLE = '#7C3AED'

# class SVG -> style draw.io (màu = token bản sáng của trang)
RECT = {
    'a-frame': 'fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=2;',
    'a-titlebar': 'fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=2;',
    'a-layer': 'fillColor=#FFFFFF;strokeColor=#9CA3AF;strokeWidth=1.5;',
    'a-lhead--user': 'fillColor=#F3F4F6;strokeColor=#9CA3AF;strokeWidth=1.5;',
    'a-lhead--fe': 'fillColor=#DBEAFE;strokeColor=#2563EB;strokeWidth=1.5;',
    'a-lhead--be': 'fillColor=#DCFCE7;strokeColor=#16A34A;strokeWidth=1.5;',
    'a-lhead--tp': 'fillColor=#EDE9FE;strokeColor=#7C3AED;strokeWidth=1.5;',
    'a-lhead--ai': 'fillColor=#FFEDD5;strokeColor=#EA8B2C;strokeWidth=1.5;',
    'a-lhead--data': 'fillColor=#FEF3C7;strokeColor=#D97706;strokeWidth=1.5;',
    'a-card': 'fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=1.2;',
    'a-card--dash': 'fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=1.2;dashed=1;dashPattern=6 4;',
    'a-badge': 'fillColor=#FFEDD5;strokeColor=#F7B27A;rounded=1;arcSize=20;',
}
TEXT = {  # class -> (cỡ chữ, đậm, màu)
    'a-title': (20, 1, '#1F2937'), 'a-lt': (13.5, 1, '#1F2937'), 'a-ct': (14, 1, '#1F2937'),
    'a-ct--sm': (12.5, 1, '#1F2937'), 'a-cs': (11.5, 0, '#6B7280'), 'a-big': (17, 1, '#1F2937'),
    'a-tag': (10, 1, '#2563EB'), 'a-el': (10.5, 1, '#374151'), 'a-el--tp': (10.5, 1, PURPLE),
    'a-badget': (11.5, 1, '#C2410C'),
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def logo_uri(name):
    L = LOGOS[name]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {L["w"]} {L["h"]}" width="{L["w"]}" height="{L["h"]}">{L["body"]}</svg>')
    return 'data:image/svg+xml,' + base64.b64encode(svg.encode()).decode()


class Model:
    def __init__(self):
        self.svg, self.dio, self.n = [], [], 1

    def _id(self):
        self.n += 1
        return f'a{self.n}'

    def _cell(self, style, x, y, w, h, value='', vertex=True):
        v = _x(value, {'"': '&quot;'})
        self.dio.append(f'<mxCell id="{self._id()}" value="{v}" style="{style}" vertex="1" parent="1">'
                        f'<mxGeometry x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" as="geometry"/></mxCell>')

    def rect(self, x, y, w, h, cls, extra=''):
        self.svg.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}"{extra}/>')
        self._cell(RECT[cls.split()[-1]], x, y, w, h)

    def text(self, x, y, s, cls, anchor='start'):
        self.svg.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{esc(s)}</text>')
        fs, b, col = TEXT[cls.split()[-1]]
        al = {'start': 'left', 'middle': 'center', 'end': 'right'}[anchor]
        bw = 420
        bx = {'start': x, 'middle': x - bw / 2, 'end': x - bw}[anchor]
        st = (f'text;html=1;whiteSpace=nowrap;align={al};verticalAlign=middle;spacing=0;'
              f'fontSize={fs:g};fontStyle={b};fontColor={col};')
        self._cell(st, bx, y - fs * 0.85 - 3, bw, fs + 6, s)

    def logo(self, name, x, y, size):
        L = LOGOS[name]
        self.svg.append(f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {L["w"]} {L["h"]}" '
                        f'preserveAspectRatio="xMidYMid meet">{L["body"]}</svg>')
        self._cell(f'shape=image;aspect=fixed;imageAspect=1;verticalLabelPosition=bottom;image={logo_uri(name)};', x, y, size, size)

    def badge(self, x, y, w, h, label):
        self.rect(x, y, w, h, 'a-badge', ' rx="8"')
        self.text(x + w / 2, y + h / 2 + 4, label, 'a-badget', 'middle')

    def edge(self, pts, label=None, lx=0, ly=0, anchor='middle', both=False, tp=False, lcls=None):
        d = 'M' + ' L'.join(f'{a} {b}' for a, b in pts)
        cls = 'a-edge a-edge--tp' if tp else 'a-edge'
        mk = 'ar2' if tp else 'ar'
        st = f' marker-start="url(#{mk})"' if both else ''
        self.svg.append(f'<path class="{cls}" d="{d}" marker-end="url(#{mk})"{st}/>')
        col = PURPLE if tp else '#1F2937'
        ds = 'dashed=1;dashPattern=6 5;' if tp else ''
        sa = 'startArrow=block;startFill=1;' if both else ''
        mid = ''.join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts[1:-1])
        arr = f'<Array as="points">{mid}</Array>' if mid else ''
        self.dio.append(
            f'<mxCell id="{self._id()}" style="edgeStyle=none;rounded=0;html=1;endArrow=block;endFill=1;{sa}{ds}'
            f'strokeColor={col};strokeWidth=1.3;" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/><mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/>'
            f'{arr}</mxGeometry></mxCell>')
        if label:
            self.text(lx, ly, label, lcls or ('a-el a-el--tp' if tp else 'a-el'), anchor)

    # ---- khối ghép sẵn ----
    def layer(self, x, y, w, h, title, kind):
        self.rect(x, y, w, h, 'a-layer')
        self.rect(x, y, w, 26, f'a-lhead a-lhead--{kind}')
        self.text(x + w / 2, y + 18, title, 'a-lt', 'middle')

    def card(self, x, y, w, h, title, sub, icon=None, tag=None, isize=36, badge=None, dash=False):
        self.rect(x, y, w, h, 'a-card a-card--dash' if dash else 'a-card')
        tx = x + 14
        if icon:
            self.logo(icon, x + 12, y + h / 2 - isize / 2, isize)
            tx = x + 22 + isize
        elif badge:
            self.badge(x + 12, y + h / 2 - isize / 2, isize, isize, badge)
            tx = x + 22 + isize
        ty = y + h / 2 - (6 if sub else -5)
        self.text(tx, ty, title, 'a-ct')
        if sub:
            self.text(tx, ty + 18, sub, 'a-cs')
        if tag:
            self.text(x + w - 8, y + h - 7, tag, 'a-tag', 'end')


def build():
    m = Model()
    m.svg.append('<rect class="a-frame" x="1" y="1" width="1398" height="988"/>')
    m._cell(RECT['a-frame'], 1, 1, 1398, 988)
    m.rect(1, 1, 1398, 46, 'a-titlebar')
    m.text(700, 31, 'SmartOJT — System Architecture', 'a-title', 'middle')

    # --- User ---
    m.layer(40, 70, 330, 104, 'User Layer', 'user')
    m.rect(56, 106, 298, 56, 'a-card')
    m.logo('user-account', 66, 112, 44)
    m.text(114, 128, 'Users · 3 roles', 'a-ct')
    m.text(114, 146, 'Student · Recruiter · OJT Office', 'a-cs')
    m.edge([(205, 174), (205, 218)], 'HTTPS', 213, 201, 'start')

    # --- Frontend: 2×3 ---
    m.layer(40, 220, 330, 330, 'Frontend Layer', 'fe')
    tiles = [('react', 'React 18'), ('typescript-icon', 'TypeScript'), ('vite-icon', 'Vite'),
             ('tailwindcss-icon', 'Tailwind CSS'), ('react-router', 'React Router'), ('react-query-icon', 'TanStack Query')]
    for i, (ic, t) in enumerate(tiles):
        tx, ty = 54 + (i % 2) * 160, 256 + (i // 2) * 96
        m.rect(tx, ty, 150, 84, 'a-card')
        m.logo(ic, tx + 56, ty + 8, 38)
        m.text(tx + 75, ty + 68, t, 'a-ct--sm', 'middle')
    m.edge([(372, 330), (468, 330)], 'REST', 420, 320, both=True)
    m.text(420, 348, 'SignalR', 'a-el', 'middle')

    # --- Backend ---
    m.layer(470, 70, 380, 520, 'Backend Layer', 'be')
    m.logo('dotnet', 490, 100, 46)
    m.text(548, 124, 'ASP.NET Core 8 Web API', 'a-big')
    m.text(548, 143, 'C# · 3-layer architecture', 'a-cs')
    m.card(490, 164, 340, 86, 'API', 'REST · JWT · SignalR hub · RBAC', 'jwt', isize=40)
    m.card(490, 262, 340, 92, 'Business Logic', 'state machines · BR-01…10 · validation')
    m.card(490, 366, 340, 92, 'Data Access', 'EF Core 8 · repositories · API clients')
    m.card(490, 470, 340, 100, 'Background Jobs', 'close postings · expire offers · reminders 24h / 1h')

    # --- Third-party (5) ---
    m.layer(1030, 70, 320, 520, 'Third-Party Layer · 5 services', 'tp')
    svcs = [('google-icon', 'Google OAuth', 'login · ID token', 'Browser direct', 'Token verify', False),
            ('cloudinary-icon', 'Cloudinary', 'CV PDF · private delivery', 'Browser direct', 'Upload · signed URL', False),
            ('google-gmail', 'Gmail SMTP', 'schedule & offer emails', None, 'SMTP', False),
            ('fpt', 'FAP (simulated)', 'import / export Excel', None, 'Import · Export', True),
            ('google-gemini-icon', 'Gemini 3.8 Flash', 'LLM + embeddings', None, None, False)]
    for i, (ic, t, s, tag, el, dash) in enumerate(svcs):
        y = 108 + i * 94
        if ic in LOGOS:
            m.card(1046, y, 288, 70, t, s, ic, tag, isize=36, dash=dash)
        else:
            m.card(1046, y, 288, 70, t, s, None, tag, isize=36, badge=ic, dash=dash)
        if el:
            m.edge([(850, y + 35), (1044, y + 35)], el, 947, y + 28, tp=True)

    # --- AI-Service ---
    m.layer(40, 640, 560, 300, 'AI-Service Layer', 'ai')
    for ic, cx, cap in (('fastapi-icon', 190, 'FastAPI'), ('python', 320, 'Python'), ('pydantic-icon', 450, 'Pydantic')):
        m.logo(ic, cx - 17, 672, 34)
        m.text(cx, 722, cap, 'a-cs', 'middle')
    mods = [('CV Coach', 'Evidence Matching', 'NL Reschedule'), ('RAG Chat', 'Knowledge Base', 'Interview Assistant')]
    for r, row in enumerate(mods):
        for c, t in enumerate(row):
            x, y = 56 + c * 180, 734 + r * 64
            m.rect(x, y, 168, 54, 'a-card')
            m.text(x + 84, y + 32, t, 'a-ct', 'middle')
    m.card(56, 868, 258, 56, 'PII Masking · Embedding', 'mask CV before LLM', 'pii-shield', isize=30)
    m.card(326, 868, 258, 56, 'LLM client', 'Gemini SDK', 'google-gemini-icon', isize=30)
    m.edge([(200, 640), (200, 560), (468, 560)], None)
    m.text(210, 612, 'HTTP + internal API key', 'a-el', 'start')

    # --- Data ---
    m.layer(680, 640, 670, 300, 'Data Layer', 'data')
    m.logo('db-search', 710, 696, 180)
    dcards = [('redis', 'Redis', 'Cache AI · OTP · queue', 'redis'),
              ('sqlserver', 'SQL Server', 'Relational data', 'SQL'),
              ('qdrant-icon', 'Qdrant', 'Vector database · RAG & CV embeddings', 'qdrant-icon')]
    for i, (ic, t, s, _) in enumerate(dcards):
        y = 674 + i * 88
        if ic:
            m.card(940, y, 394, 78, t, s, ic, isize=40)
        else:
            m.card(940, y, 394, 78, t, s, 'sqlserver', isize=40)
    m.edge([(770, 590), (770, 638)], 'EF Core · SQL', 778, 618, 'start', both=True)
    m.edge([(602, 800), (678, 800)], 'Vector search', 640, 790, both=True)

    # --- AI → Gemini (đường vòng dưới cùng) ---
    m.edge([(320, 942), (320, 968), (1375, 968), (1375, 508), (1336, 508)], 'Gemini API', 850, 972, both=True)

    defs = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" fill="#1F2937"/></marker>'
            f'<marker id="ar2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{PURPLE}"/></marker></defs>')
    label = ('Kiến trúc SmartOJT: người dùng qua HTTPS tới frontend React; frontend gọi ASP.NET Core 8 Web API 3 lớp qua REST và SignalR; '
             'backend gọi dịch vụ AI FastAPI bằng HTTP và khóa nội bộ, gọi Google OAuth, Cloudinary, Gmail SMTP, FAP (giả lập); '
             'dữ liệu lưu ở SQL Server, Redis và Qdrant; AI gọi Gemini 3.8 Flash.')
    svg = (f'<svg class="dg dg--arch" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">{defs}' + ''.join(m.svg) + '</svg>')
    dio = ('<mxfile host="app.diagrams.net"><diagram id="arch" name="System Architecture">'
           f'<mxGraphModel dx="{W}" dy="{H}" grid="1" gridSize="10" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0">'
           '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + ''.join(m.dio) + '</root></mxGraphModel></diagram></mxfile>')
    return svg, dio


if __name__ == '__main__':
    out = sys.argv[1]
    s, d = build()
    open(os.path.join(out, 'OJT_System_Architecture.drawio'), 'w', encoding='utf-8').write(d)
    print('ghi', os.path.join(out, 'OJT_System_Architecture.drawio'), len(d))
