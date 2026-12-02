#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dựng Conceptual ERD cho SmartOJT (23 thực thể, Pure Crow's Foot, giữ M:N trực tiếp).

Dùng skill `conceptual-data-modeling` (quy tắc) và `conceptual-ERD` (ErdDiagram sinh .drawio).
Bố cục được tìm bằng tìm kiếm ngẫu nhiên (--search) để đường nối không cắt nhau, kết quả chốt ở LAYOUT.

Chạy:  python3 build_conceptual_erd.py            # dựng .drawio + .svg + kiểm tra Quality Gates
       python3 build_conceptual_erd.py --search   # tìm lại bố cục (chậm), in ra LAYOUT mới
"""
import os, sys, math, random, re, html
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".agent", "skills", "conceptual-ERD", "scripts"))
sys.path.insert(0, SKILL)
from erd_generator import ErdDiagram  # noqa: E402

# ----------------------------------------------------------------------------- dữ liệu
ENTITIES = [
    "Account", "StudentProfile", "Organization", "OrganizationMember", "Major", "Skill",
    "OjtTerm", "TermMilestone", "TermSetting", "TermEnrollment", "SystemConfig",
    "JobPosting", "CV", "Application", "ApplicationStatusHistory",
    "Interview", "Offer",
    "AiAnalysis", "AiAnalysisItem", "KnowledgeDocument", "ChatSession", "ChatMessage",
    "Notification",
]
# (nguồn, đích, nhãn, bản số tại đầu nguồn, bản số tại đầu đích)
# Bản số tại một đầu = số thể hiện của thực thể Ở ĐẦU ĐÓ ứng với MỘT thể hiện của thực thể kia.
EDGES = [
    ("Account", "StudentProfile", "has", "1", "0..1"),
    ("StudentProfile", "TermEnrollment", "enrolls in", "1", "0..N"),
    ("OjtTerm", "TermEnrollment", "includes", "1", "0..N"),
    ("OjtTerm", "TermMilestone", "schedules", "1", "0..N"),
    ("OjtTerm", "TermSetting", "configures", "1", "0..N"),
    ("Organization", "OrganizationMember", "employs", "1", "1..N"),
    ("Account", "OrganizationMember", "acts as", "0..1", "0..N"),
    ("Organization", "JobPosting", "posts", "1", "0..N"),
    ("OjtTerm", "JobPosting", "opens", "1", "0..N"),
    ("JobPosting", "Skill", "requires", "0..N", "0..N"),
    ("JobPosting", "Major", "suits", "0..N", "0..N"),
    ("Major", "StudentProfile", "majors in", "1", "0..N"),
    ("StudentProfile", "CV", "owns", "1", "0..N"),
    ("CV", "Skill", "lists", "0..N", "0..N"),
    ("TermEnrollment", "Application", "submits", "1", "0..N"),
    ("JobPosting", "Application", "receives", "1", "0..N"),
    ("CV", "Application", "attached to", "1", "0..N"),
    ("Application", "ApplicationStatusHistory", "logs", "1", "1..N"),
    ("Application", "Interview", "schedules", "1", "0..N"),
    ("Interview", "OrganizationMember", "conducted by", "0..N", "1..N"),
    ("Application", "Offer", "results in", "1", "0..N"),
    ("Application", "AiAnalysis", "evaluated by", "0..1", "0..N"),
    ("JobPosting", "AiAnalysis", "reviewed by", "0..1", "0..N"),
    ("CV", "AiAnalysis", "scored by", "0..1", "0..N"),
    ("AiAnalysis", "AiAnalysisItem", "contains", "1", "0..N"),
    ("StudentProfile", "ChatSession", "opens", "1", "0..N"),
    ("ChatSession", "ChatMessage", "contains", "1", "1..N"),
    ("ChatMessage", "KnowledgeDocument", "cites", "0..N", "0..N"),
    ("Account", "Notification", "receives", "1", "0..N"),
    ("Application", "TermEnrollment", "confirms", "0..1", "0..1"),   # BR-01: đơn đã chốt của SV trong kỳ (D2)
    ("Account", "SystemConfig", "updates", "0..1", "0..N"),
]
ARROW = {"1": "ERmandOne", "0..1": "ERzeroToOne", "0..N": "ERzeroToMany", "1..N": "ERoneToMany"}

# Bố cục chốt (cột, hàng). Sinh bởi --search.
LAYOUT = None  # được điền ở dưới

W, H = 190, 44          # kích thước hộp thực thể
PX, PY = 340, 150       # bước lưới
X0, Y0 = 130, 160
TITLE = "SMARTOJT PLATFORM  —  CONCEPTUAL Data Modeling (23 ENTITIES)"
COLS, ROWS = 4, 6
IDX = {n: i for i, n in enumerate(ENTITIES)}

# ----------------------------------------------------------------------------- định tuyến trực giao
SLOTS = [0.5, 0.25, 0.75, 0.12, 0.88]
DIRV = {"L": (-1, 0), "R": (1, 0), "T": (0, -1), "B": (0, 1)}

def center(cell):
    return X0 + cell[0] * PX, Y0 + cell[1] * PY

def rect_of(cell, pad=0):
    cx, cy = center(cell)
    return cx - W / 2 - pad, cy - H / 2 - pad, cx + W / 2 + pad, cy + H / 2 + pad

def port(cell, side, f):
    cx, cy = center(cell)
    if side == "L": return cx - W / 2, cy - H / 2 + f * H
    if side == "R": return cx + W / 2, cy - H / 2 + f * H
    if side == "T": return cx - W / 2 + f * W, cy - H / 2
    return cx - W / 2 + f * W, cy + H / 2

def path_len(pts):
    return sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(pts, pts[1:]))

def sgn(v): return (v > 1e-6) - (v < -1e-6)

def valid(pts, sa, sb):
    segs_ = [(p, q) for p, q in zip(pts, pts[1:]) if abs(p[0]-q[0]) + abs(p[1]-q[1]) > 1e-6]
    if not segs_: return False
    p, q = segs_[0]
    if (sgn(q[0]-p[0]), sgn(q[1]-p[1])) != DIRV[sa]: return False
    p, q = segs_[-1]
    dx, dy = DIRV[sb]
    if (sgn(q[0]-p[0]), sgn(q[1]-p[1])) != (-dx, -dy): return False
    return True

def build(kind, a, b, sa, sb, fa, fb, mid):
    pa, pb = port(a, sa, fa), port(b, sb, fb)
    if kind == "S":
        pb = (pb[0], pa[1]) if sa in "LR" else (pa[0], pb[1])
        pts = [pa, pb]
    elif kind == "LH": pts = [pa, (pb[0], pa[1]), pb]
    elif kind == "LV": pts = [pa, (pa[0], pb[1]), pb]
    elif kind == "ZH":
        mx = X0 + mid * PX
        pts = [pa, (mx, pa[1]), (mx, pb[1]), pb]
    else:
        my = Y0 + mid * PY
        pts = [pa, (pa[0], my), (pb[0], my), pb]
    pts = [pts[0]] + [p for i, p in enumerate(pts[1:], 1) if abs(p[0]-pts[i-1][0]) + abs(p[1]-pts[i-1][1]) > 1e-6]
    return pts

_cand_cache = {}
def candidates(ca, cb):
    key = (ca, cb)
    if key in _cand_cache: return _cand_cache[key]
    out = []
    mids_h = sorted({k + 0.5 for k in range(-1, COLS)}, key=lambda m: abs(m - (ca[0] + cb[0]) / 2))[:5]
    mids_v = sorted({k + 0.5 for k in range(-1, ROWS)}, key=lambda m: abs(m - (ca[1] + cb[1]) / 2))[:5]
    for sa in "LRTB":
        for sb in "LRTB":
            specs = []
            if (ca[1] == cb[1] and sa in "LR" and sb in "LR") or (ca[0] == cb[0] and sa in "TB" and sb in "TB"):
                specs.append(("S", None))
            if sa in "LR" and sb in "TB": specs.append(("LH", None))
            if sa in "TB" and sb in "LR": specs.append(("LV", None))
            if sa in "LR" and sb in "LR": specs += [("ZH", m) for m in mids_h]
            if sa in "TB" and sb in "TB": specs += [("ZV", m) for m in mids_v]
            for kind, m in specs:
                pts = build(kind, ca, cb, sa, sb, 0.5, 0.5, m)
                if valid(pts, sa, sb):
                    out.append((len(pts) - 2, path_len(pts), kind, sa, sb, m))
    out.sort(key=lambda t: (t[0], t[1]))
    _cand_cache[key] = out[:40]
    return _cand_cache[key]

def seg_hits_rect(p, q, r):
    x1, y1, x2, y2 = r
    lx, hx = sorted((p[0], q[0])); ly, hy = sorted((p[1], q[1]))
    return not (hx < x1 or lx > x2 or hy < y1 or ly > y2)

def box_hits(pts, pos, a, b):
    n = 0
    for name, cell in pos.items():
        r = rect_of(cell, -2 if name in (a, b) else 5)
        for p, q in zip(pts, pts[1:]):
            if seg_hits_rect(p, q, r): n += 1
    return n

def seg_cross(s, t):
    (p, q), (r, u) = s, t
    ph = abs(p[1]-q[1]) < 1e-6; rh = abs(r[1]-u[1]) < 1e-6
    if ph and rh:
        if abs(p[1]-r[1]) > 1e-6: return False
        a1, a2 = sorted((p[0], q[0])); b1, b2 = sorted((r[0], u[0]))
        return min(a2, b2) - max(a1, b1) >= -6
    if (not ph) and (not rh):
        if abs(p[0]-r[0]) > 1e-6: return False
        a1, a2 = sorted((p[1], q[1])); b1, b2 = sorted((r[1], u[1]))
        return min(a2, b2) - max(a1, b1) >= -6
    h, v = ((p, q), (r, u)) if ph else ((r, u), (p, q))
    hx1, hx2 = sorted((h[0][0], h[1][0])); vy1, vy2 = sorted((v[0][1], v[1][1]))
    return hx1 <= v[0][0] <= hx2 and vy1 <= h[0][1] <= vy2

def conflicts(pts, placed):
    n = 0
    for p, q in zip(pts, pts[1:]):
        for other in placed:
            for s in zip(other, other[1:]):
                if seg_cross((p, q), s): n += 1
    return n

def build_paths(pos):
    order = sorted(range(len(EDGES)), key=lambda i: abs(pos[EDGES[i][0]][0]-pos[EDGES[i][1]][0]) + abs(pos[EDGES[i][0]][1]-pos[EDGES[i][1]][1]))
    used = {}      # (entity, side) -> số khe đã dùng
    placed, result, bad = [], {}, 0
    for i in order:
        a, b = EDGES[i][0], EDGES[i][1]
        ca, cb = pos[a], pos[b]
        best = None
        for (bends, ln, kind, sa, sb, m) in candidates(ca, cb):
            ka, kb = used.get((a, sa), 0), used.get((b, sb), 0)
            fa, fb = SLOTS[min(ka, len(SLOTS)-1)], SLOTS[min(kb, len(SLOTS)-1)]
            if kind == "S":
                k = max(ka, kb); fa = fb = SLOTS[min(k, len(SLOTS)-1)]
            pts = build(kind, ca, cb, sa, sb, fa, fb, m)
            if not valid(pts, sa, sb): continue
            c = 1000 * box_hits(pts, pos, a, b) + conflicts(pts, placed)
            score = (c, bends, path_len(pts))
            if best is None or score < best[0]:
                best = (score, pts, kind, sa, sb, fa, fb, ka, kb)
            if c == 0: break
        score, pts, kind, sa, sb, fa, fb, ka, kb = best
        bad += score[0]
        used[(a, sa)] = ka + 1 if kind != "S" else max(ka, kb) + 1
        used[(b, sb)] = kb + 1 if kind != "S" else max(ka, kb) + 1
        placed.append(pts)
        result[i] = {"pts": pts, "v": (kind, sa, sb), "fa": fa, "fb": fb, "bends": len(pts) - 2}
    return [result[i] for i in range(len(EDGES))], bad

def find_crossings(paths):
    pts_ = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            for s in zip(paths[i]["pts"], paths[i]["pts"][1:]):
                for t in zip(paths[j]["pts"], paths[j]["pts"][1:]):
                    if seg_cross(s, t):
                        h, v = (s, t) if abs(s[0][1]-s[1][1]) < 1e-6 else (t, s)
                        if abs(h[0][1]-h[1][1]) < 1e-6 and abs(v[0][0]-v[1][0]) < 1e-6:
                            pts_.append((v[0][0], h[0][1]))
    return pts_

def cost(pos):
    paths, bad = build_paths(pos)
    hits, cross = bad // 1000, bad % 1000
    length = sum(path_len(p["pts"]) for p in paths)
    bends = sum(p["bends"] for p in paths)
    return 8000 * hits + 700 * cross + length / 40.0 + 12 * bends, hits, cross

def col_counts_ok(pos):
    cnt = [0] * COLS
    for c, r in pos.values(): cnt[c] += 1
    return all(x in (5, 6) for x in cnt)

def search(seed, iters=30000):
    """Lưới 4 cột: mỗi cột thẳng hàng 5 hoặc 6 thực thể. Chỉ dùng nước đi giữ nguyên số thực thể mỗi cột."""
    rnd = random.Random(seed)
    cells = [(c, r) for c in range(COLS) for r in range(ROWS)]
    if os.environ.get('INIT') and LAYOUT and col_counts_ok(LAYOUT):
        pos = dict(LAYOUT); T0 = float(os.environ.get('T0', 400))
    else:
        T0 = 3000.0
        counts = [5, 6, 6, 6]; rnd.shuffle(counts)
        names = ENTITIES[:]; rnd.shuffle(names); pos = {}
        for c, k in enumerate(counts):
            for r in sorted(rnd.sample(range(ROWS), k)):
                pos[names.pop()] = (c, r)
    cur, hits, cross = cost(pos)
    best = (cur, dict(pos), hits, cross)
    for it in range(iters):
        T = T0 * (1 - it / iters) + 1
        new = dict(pos)
        a = rnd.choice(ENTITIES)
        if rnd.random() < 0.5:
            free = [c for c in cells if c not in new.values() and c[0] == new[a][0]]
            if not free: continue
            new[a] = rnd.choice(free)
        else:
            b = rnd.choice(ENTITIES)
            new[a], new[b] = new[b], new[a]
        c2, h2, x2 = cost(new)
        if c2 < cur or rnd.random() < math.exp((cur - c2) / T):
            pos, cur, hits, cross = new, c2, h2, x2
            if cur < best[0]:
                best = (cur, dict(pos), hits, cross)
    return best

# ----------------------------------------------------------------------------- xuất file
def label_anchor(pts):
    """Điểm giữa theo chiều dài đường, nằm trên đoạn dài nhất để nhãn không đè đầu nối."""
    best = max(zip(pts, pts[1:]), key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
    return (best[0][0] + best[1][0]) / 2, (best[0][1] + best[1][1]) / 2

def esc(s): return html.escape(str(s), quote=True)

def style_port(side, f, exit_=True):
    pre = "exit" if exit_ else "entry"
    x, y = {"L": (0, f), "R": (1, f), "T": (f, 0), "B": (f, 1)}[side]
    return f"{pre}X={x:.4f};{pre}Y={y:.4f};{pre}Dx=0;{pre}Dy=0;"

def make(pos, out_dir=HERE, prefix="OJT_Conceptual_ERD"):
    paths, bad = build_paths(pos)
    hits, cr = bad // 1000, bad % 1000
    xs = [center(c)[0] for c in pos.values()]; ys = [center(c)[1] for c in pos.values()]
    erd = ErdDiagram(name="OJT_Conceptual_ERD", width=int(max(xs) + W), height=int(max(ys) + 2 * H))
    ids = {}
    for n in ENTITIES:
        cx, cy = center(pos[n])
        ids[n] = erd.add_entity(n, cx - W / 2, cy - H / 2, W, H, eid="E_" + n)
    for i, (a, b, lab, ca, cb) in enumerate(EDGES):
        p = paths[i]
        v = p["v"]
        wps = [tuple(map(float, q)) for q in p["pts"][1:-1]]
        erd.add_relationship(ids[a], ids[b], start_arrow=ARROW[ca], end_arrow=ARROW[cb],
                             exit_pos=style_port(v[1], p["fa"], True),
                             entry_pos=style_port(v[2], p["fb"], False),
                             label=lab, eid=f"R_{i+1:02d}", waypoints=wps)
    xml = erd.to_standalone_xml()
    xml = xml.replace("strokeWidth=1.3;fontFamily=Helvetica;startArrow",
                      "strokeWidth=1.3;fontFamily=Helvetica;fontSize=11;labelBackgroundColor=#ffffff;jumpStyle=arc;jumpSize=10;startArrow")
    bw = int(max(xs) + W / 2 + 70 - 40)
    banner = (f'        <mxCell id="BANNER" value="{esc(TITLE)}" style="rounded=0;whiteSpace=wrap;html=1;fontSize=14;fontStyle=1;fontFamily=Helvetica;strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;" vertex="1" parent="1">\n'
              f'          <mxGeometry x="20" y="20" width="{bw}" height="44" as="geometry" />\n        </mxCell>\n')
    xml = xml.replace("      </root>", banner + "      </root>", 1) if "      </root>" in xml else xml.replace("</root>", banner + "</root>", 1)
    ET.fromstring(xml)
    with open(os.path.join(out_dir, prefix + ".drawio"), "w", encoding="utf-8") as f:
        f.write(xml)
    # SVG: dùng định nghĩa marker của skill, tự vẽ đường theo đúng điểm đã định tuyến
    base = erd.to_svg()
    defs = re.search(r"<defs>.*?</defs>", base, re.S).group(0)
    vw = int(max(xs) + W / 2 + 70); vh = int(max(ys) + H / 2 + 60)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" '
           f'style="background-color:#ffffff;font-family:Helvetica,Arial,sans-serif;">', defs]
    labels = []
    out.append(f'  <rect x="20" y="20" width="{bw}" height="44" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
    bridges = find_crossings(paths)
    out.append(f'  <text x="{20 + bw/2}" y="48" font-size="15" font-weight="700" fill="#000000" text-anchor="middle">{esc(TITLE)}</text>')
    for i, (a, b, lab, ca, cb) in enumerate(EDGES):
        pts = paths[i]["pts"]
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        mk = f' marker-start="url(#{ARROW[ca]}_start)" marker-end="url(#{ARROW[cb]}_end)"'
        out.append(f'  <path d="{d}" fill="none" stroke="#000000" stroke-width="1.3"{mk} />')
        lx, ly = label_anchor(pts)
        w = 6.0 * len(lab) + 10
        labels.append(f'  <rect x="{lx - w/2:.1f}" y="{ly - 9:.1f}" width="{w:.1f}" height="17" fill="#ffffff" stroke="none" />'
                      f'<text x="{lx:.1f}" y="{ly + 4:.1f}" font-size="11" fill="#333333" text-anchor="middle">{esc(lab)}</text>')
    for (hx, hy) in bridges:      # cầu nhảy: đồ thị không phẳng nên giữ tối đa 1 giao cắt
        out.append(f'  <line x1="{hx-8:.1f}" y1="{hy:.1f}" x2="{hx+8:.1f}" y2="{hy:.1f}" stroke="#ffffff" stroke-width="4" />')
        out.append(f'  <path d="M {hx-8:.1f} {hy:.1f} A 8 8 0 0 1 {hx+8:.1f} {hy:.1f}" fill="none" stroke="#000000" stroke-width="1.3" />')
    out += labels
    for n in ENTITIES:
        cx, cy = center(pos[n])
        out.append(f'  <rect x="{cx - W/2}" y="{cy - H/2}" width="{W}" height="{H}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
        out.append(f'  <text x="{cx}" y="{cy + 4}" font-size="13" font-weight="700" fill="#000000" text-anchor="middle">{esc(n)}</text>')
    out.append("</svg>")
    svg = "\n".join(out)
    ET.fromstring(svg)
    with open(os.path.join(out_dir, prefix + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    return cr, hits, paths

def quality_gates(cr, hits):
    hits = hits
    drawio = open(os.path.join(HERE, "OJT_Conceptual_ERD.drawio"), encoding="utf-8").read()
    svg = open(os.path.join(HERE, "OJT_Conceptual_ERD.svg"), encoding="utf-8").read()
    g = []
    g.append(("G1 0 bảng trung gian (không thực thể kiểu A_B)", not any("_" in n for n in ENTITIES)))
    g.append(("G2 23 thực thể + 1 banner là hình chữ nhật 1 nét (rounded=0)", drawio.count("rounded=0;whiteSpace=wrap") == 24))
    g.append(("G3 đường nối trực giao, liền nét, đen", "dashed=1" not in drawio and "curved=1" not in drawio and drawio.count("edgeStyle=orthogonalEdgeStyle") == len(EDGES)))
    g.append(("G4 0 hình thoi", "rhombus" not in drawio and "polygon" not in svg))
    g.append(("G5 .drawio và .svg parse được", True))
    g.append((f"Bổ sung: 0 đường đè hộp ({hits}); giao cắt {cr} (đồ thị không phẳng) vẽ bằng cầu nhảy; 4 cột, mỗi cột 5-6 thực thể", hits == 0 and col_counts_ok(LAYOUT)))
    return g

LAYOUT = {
    "Account": (2, 5),
    "StudentProfile": (1, 3),
    "Organization": (3, 4),
    "OrganizationMember": (2, 4),
    "Major": (3, 3),
    "Skill": (2, 0),
    "OjtTerm": (3, 1),
    "TermMilestone": (2, 2),
    "TermSetting": (3, 2),
    "TermEnrollment": (1, 2),
    "SystemConfig": (1, 5),
    "JobPosting": (3, 0),
    "CV": (1, 0),
    "Application": (1, 1),
    "ApplicationStatusHistory": (2, 1),
    "Interview": (2, 3),
    "Offer": (0, 1),
    "AiAnalysis": (0, 0),
    "AiAnalysisItem": (0, 2),
    "KnowledgeDocument": (0, 5),
    "ChatSession": (0, 3),
    "ChatMessage": (0, 4),
    "Notification": (3, 5),
}

if __name__ == "__main__":
    if "--search" in sys.argv:
        best = None
        seeds = [int(a) for a in sys.argv if a.isdigit()] or list(range(1, 7))
        for s in seeds:
            r = search(s, iters=int(os.environ.get("ITERS", 20000)))
            print("seed", s, "cost", round(r[0]), "hits", r[2], "crossings", r[3], flush=True)
            if best is None or r[0] < best[0]:
                best = r
        print("LAYOUT = {")
        for n in ENTITIES:
            print(f'    "{n}": {best[1][n]},')
        print("}")
        sys.exit(0)
    if not LAYOUT:
        sys.exit("LAYOUT trống: chạy với --search trước.")
    cr, hits, _ = make(LAYOUT)
    ok = True
    for name, passed in quality_gates(cr, hits):
        print(("PASS " if passed else "FAIL ") + name)
        ok &= passed
    print("Entities:", len(ENTITIES), "Relationships:", len(EDGES))
    sys.exit(0 if ok else 1)
