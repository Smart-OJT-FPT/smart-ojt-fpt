#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_logical_erd.py - Dựng OJT_Logical_ERD.drawio + OJT_Logical_ERD.svg (28 bảng, Crow's Foot thuần).

Nguồn dữ liệu: model_data.py. Bố cục: LAYOUT (đã chốt). Định tuyến: layout_router.Router (xác định,
cùng đầu vào cho cùng kết quả).

Chạy:
  python3 build_logical_erd.py              dựng .drawio + .svg từ LAYOUT đã chốt, in số liệu hình học
  python3 build_logical_erd.py --search N   tìm bố cục mới bằng annealing với seed N (chậm), in LAYOUT
  python3 build_logical_erd.py --route-seeds 1-40   thử nhiều thứ tự định tuyến cho LAYOUT hiện tại
"""
import os
import sys
import html
import math
import random
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_data as M          # noqa: E402
import layout_router as LR      # noqa: E402

G, BOX_W = LR.G, LR.BOX_W
HEADER_H, ROW_H, KEY_W = LR.HEADER_H, LR.ROW_H, 44
OUT_PREFIX = "OJT_Logical_ERD"

# ----------------------------------------------------------------------------- bố cục đã chốt
COL_GAP = 240
ROW_GAP = 240
LAYOUT = None          # tên -> (cột, hàng); điền bởi --search
ROUTE_SEED = 1         # seed thứ tự định tuyến; 0 = thứ tự theo khoảng cách
ALLOW_CROSS = 8        # số lần bắc cầu tối đa (ngoại lệ phi phẳng, skill mục 4.5)

LAYOUT = {
    "Account": (2, 7),
    "StudentProfile": (3, 5),
    "Organization": (1, 6),
    "OrganizationMember": (1, 7),
    "Major": (2, 5),
    "Skill": (2, 4),
    "OjtTerm": (1, 3),
    "TermMilestone": (1, 4),
    "TermSetting": (2, 3),
    "SystemConfig": (3, 7),
    "TermEnrollment": (1, 2),
    "JobPosting": (0, 5),
    "CV": (2, 1),
    "Application": (0, 2),
    "ApplicationStatusHistory": (2, 2),
    "Interview": (0, 6),
    "Offer": (0, 1),
    "AiAnalysis": (1, 1),
    "AiAnalysisItem": (1, 0),
    "KnowledgeDocument": (3, 0),
    "ChatSession": (3, 3),
    "ChatMessage": (3, 2),
    "Notification": (3, 6),
    "JobPosting_Skill": (1, 5),
    "JobPosting_Major": (2, 6),
    "CV_Skill": (3, 1),
    "Interview_OrganizationMember": (0, 7),
    "ChatMessage_KnowledgeDocument": (2, 0),
}

NAMES = [t.name for t in M.TABLES]
HEIGHTS = dict((t.name, LR.box_height(len(t.cols))) for t in M.TABLES)
EDGES = M.LOGICAL_EDGES  # (cha, con, nhãn, bản số đầu cha, bản số đầu con)


def label_size(text):
    return int(8.4 * len(text) + 18), 24


# ----------------------------------------------------------------------------- định tuyến toàn bộ
def compress(pts):
    out = []
    for p in pts:
        if out and out[-1] == p:
            continue
        out.append(p)
    i = 1
    res = [out[0]] if out else []
    for i in range(1, len(out) - 1):
        a, b, c = res[-1], out[i], out[i + 1]
        if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
            continue
        res.append(b)
    if len(out) > 1:
        res.append(out[-1])
    return res


def route_all(cells, seed=ROUTE_SEED, allow_cross=ALLOW_CROSS):
    grid = LR.Grid(NAMES, HEIGHTS, [(a, b) for a, b, *_ in EDGES], COL_GAP, ROW_GAP)
    pos = grid.coords(cells)
    router = LR.Router(pos, HEIGHTS, allow_cross=allow_cross)
    cen = dict((n, (pos[n][0] + BOX_W / 2.0, pos[n][1] + HEIGHTS[n] / 2.0)) for n in NAMES)
    rnd = random.Random(seed)
    order = list(range(len(EDGES)))

    def dist(i):
        a, b = EDGES[i][0], EDGES[i][1]
        return abs(cen[a][0] - cen[b][0]) + abs(cen[a][1] - cen[b][1])
    if seed == 0:
        order.sort(key=dist)
    else:
        order.sort(key=lambda i: dist(i) * (0.4 + 1.2 * rnd.random()))
    routes = [None] * len(EDGES)
    failed = []
    for i in order:
        a, b = EDGES[i][0], EDGES[i][1]
        r = router.route(i, a, b)
        if r is None:
            failed.append(i)
            continue
        router.commit(i, r)
        pts = [r["src_anchor"]] + [(ix * G, iy * G) for ix, iy in r["grid"]] + [r["dst_anchor"]]
        routes[i] = {"pts": compress(pts), "src_dir": r["src_dir"], "dst_dir": r["dst_dir"]}
    return pos, routes, failed, router


# ----------------------------------------------------------------------------- kiểm tra hình học
def segs_of(pts):
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if pts[i] != pts[i + 1]]


def is_h(s):
    return abs(s[0][1] - s[1][1]) < 1e-6


def seg_intersect(s, t):
    """Trả về 'cross' (cắt vuông góc ở phần trong), 'overlap' (chồng/chạm), hoặc None."""
    (p, q), (r, u) = s, t
    if is_h(s) and is_h(t):
        if abs(p[1] - r[1]) > 1e-6:
            return None
        a1, a2 = sorted((p[0], q[0]))
        b1, b2 = sorted((r[0], u[0]))
        return "overlap" if min(a2, b2) - max(a1, b1) >= 0 else None
    if (not is_h(s)) and (not is_h(t)):
        if abs(p[0] - r[0]) > 1e-6:
            return None
        a1, a2 = sorted((p[1], q[1]))
        b1, b2 = sorted((r[1], u[1]))
        return "overlap" if min(a2, b2) - max(a1, b1) >= 0 else None
    h, v = (s, t) if is_h(s) else (t, s)
    hx1, hx2 = sorted((h[0][0], h[1][0]))
    vy1, vy2 = sorted((v[0][1], v[1][1]))
    vx, hy = v[0][0], h[0][1]
    if hx1 <= vx <= hx2 and vy1 <= hy <= vy2:
        inner = hx1 < vx < hx2 and vy1 < hy < vy2
        return "cross" if inner else "overlap"
    return None


def analyze(routes, pos):
    """Đếm giao cắt giữa các đường và số đoạn đè lên hộp. Độc lập với router."""
    crosses, overlaps, pts_x = 0, 0, []
    for i in range(len(routes)):
        for j in range(i + 1, len(routes)):
            for s in segs_of(routes[i]["pts"]):
                for t in segs_of(routes[j]["pts"]):
                    k = seg_intersect(s, t)
                    if k == "cross":
                        crosses += 1
                        h, v = (s, t) if is_h(s) else (t, s)
                        pts_x.append((i, j, v[0][0], h[0][1]))
                    elif k == "overlap":
                        overlaps += 1
    box_hits = 0
    for i, r in enumerate(routes):
        for s in segs_of(r["pts"]):
            for n in NAMES:
                x0, y0 = pos[n]
                rc = (x0 + 1, y0 + 1, x0 + BOX_W - 1, y0 + HEIGHTS[n] - 1)
                if LR.seg_hits_rect(s[0], s[1], rc, 0):
                    box_hits += 1
    return crosses, overlaps, box_hits, pts_x


# ----------------------------------------------------------------------------- nhãn quan hệ
def place_labels(routes, pos):
    boxes = [(pos[n][0], pos[n][1], pos[n][0] + BOX_W, pos[n][1] + HEIGHTS[n]) for n in NAMES]
    all_segs = []
    for i, r in enumerate(routes):
        for s in segs_of(r["pts"]):
            all_segs.append((i, s))
    # vùng ký hiệu chân chim ở hai đầu mỗi đường
    zones = []
    for r in routes:
        for k in (0, -1):
            p = r["pts"][k]
            q = r["pts"][1] if k == 0 else r["pts"][-2]
            if p[0] == q[0]:
                sgn = 1 if q[1] > p[1] else -1
                zones.append((p[0] - 12, min(p[1], p[1] + sgn * 30), p[0] + 12, max(p[1], p[1] + sgn * 30)))
            else:
                sgn = 1 if q[0] > p[0] else -1
                zones.append((min(p[0], p[0] + sgn * 30), p[1] - 12, max(p[0], p[0] + sgn * 30), p[1] + 12))

    def rect_hits_seg(rc, s, pad):
        return LR.seg_hits_rect(s[0], s[1], rc, pad)

    def overlap(a, b):
        return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

    placed = [None] * len(routes)
    placed_rects = []
    order = sorted(range(len(routes)), key=lambda i: -sum(abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]) for s in segs_of(routes[i]["pts"])))
    order = sorted(range(len(routes)), key=lambda i: len(EDGES[i][2]), reverse=True)
    failures = []
    for i in order:
        text = EDGES[i][2]
        w, h = label_size(text)
        cands = []
        for si, s in enumerate(segs_of(routes[i]["pts"])):
            length = abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1])
            span = (w if is_h(s) else h) + 8
            if length < span + 10:
                continue
            n_steps = int((length - span) // 6)
            mid = length / 2.0
            for k in range(n_steps + 1):
                d = span / 2.0 + 5 + k * 6
                if d > length - span / 2.0 - 5:
                    break
                for dd in (d, length - d):
                    cands.append((abs(dd - mid) - 0.25 * length, si, dd))
        cands.sort()
        ok = None
        segi = segs_of(routes[i]["pts"])
        for _, si, dd in cands:
            s = segi[si]
            length = abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1])
            t = dd / float(length)
            cx = s[0][0] + (s[1][0] - s[0][0]) * t
            cy = s[0][1] + (s[1][1] - s[0][1]) * t
            rc = (cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0)
            bad = False
            for b in boxes:
                if overlap(rc, (b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4)):
                    bad = True
                    break
            if bad:
                continue
            for z in zones:
                if overlap(rc, z):
                    bad = True
                    break
            if bad:
                continue
            for pr in placed_rects:
                if overlap((rc[0] - 4, rc[1] - 4, rc[2] + 4, rc[3] + 4), pr):
                    bad = True
                    break
            if bad:
                continue
            for j, s2 in all_segs:
                if j == i and s2 == s:
                    continue
                if rect_hits_seg(rc, s2, 3):
                    bad = True
                    break
            if bad:
                continue
            ok = (cx, cy, si, dd)
            placed_rects.append(rc)
            break
        if ok is None:
            failures.append(i)
        placed[i] = ok
    return placed, failures


# ----------------------------------------------------------------------------- vẽ SVG
def esc(s):
    return html.escape(str(s), quote=True)


def entity_svg(t, x, y):
    h = HEIGHTS[t.name]
    out = []
    out.append('<g id="ent_%s">' % t.name)
    out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#ffffff" stroke="#000000" stroke-width="1.5"/>' % (x, y, BOX_W, h))
    out.append('<text x="%.1f" y="%.1f" font-size="12" font-weight="700" fill="#000000" text-anchor="middle">%s</text>' % (x + BOX_W / 2.0, y + 20, esc(t.name)))
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000000" stroke-width="1.5"/>' % (x, y + HEADER_H, x + BOX_W, y + HEADER_H))
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000000" stroke-width="1.5"/>' % (x + KEY_W, y + HEADER_H, x + KEY_W, y + h))
    n_pk = sum(1 for c in t.cols if "PK" in c.key)
    ly = y + HEADER_H + n_pk * ROW_H
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000000" stroke-width="1.5"/>' % (x, ly, x + BOX_W, ly))
    for i, c in enumerate(t.cols):
        ry = y + HEADER_H + i * ROW_H + 17
        if c.key:
            out.append('<text x="%.1f" y="%d" font-size="11" font-weight="700" fill="#000000" text-anchor="middle">%s</text>' % (x + KEY_W / 2.0, ry, esc(c.key)))
        if "PK" in c.key:
            out.append('<text x="%d" y="%d" font-size="12" font-weight="700" text-decoration="underline" fill="#000000">%s</text>' % (x + KEY_W + 8, ry, esc(c.name)))
        else:
            out.append('<text x="%d" y="%d" font-size="12" fill="#000000">%s</text>' % (x + KEY_W + 8, ry, esc(c.name)))
    out.append('</g>')
    return "\n".join(out)


def crow_svg(p, q, card):
    """Ký hiệu Crow's Foot tại p; q là điểm kế tiếp trên đường (để biết hướng ra khỏi hộp)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n            # hướng ra xa hộp
    px, py = -uy, ux                   # vuông góc

    def at(d, o=0.0):
        return p[0] + ux * d + px * o, p[1] + uy * d + py * o

    def bar(d, half=7):
        a, b = at(d, -half), at(d, half)
        return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000000" stroke-width="1.5"/>' % (a[0], a[1], b[0], b[1])

    def circle(d, r=4):
        c = at(d)
        return '<circle cx="%.1f" cy="%.1f" r="%d" fill="#ffffff" stroke="#000000" stroke-width="1.5"/>' % (c[0], c[1], r)

    def foot():
        tip = at(14)
        a, b, m = at(0, -7), at(0, 7), at(0, 0)
        return ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000000" stroke-width="1.5"/>' % (tip[0], tip[1], z[0], z[1]) for z in (a, m, b))
    if card == "1":
        return bar(7) + bar(13)
    if card == "0..1":
        return bar(7) + circle(15.5)
    if card == "0..N":
        return foot() + circle(19)
    return foot() + bar(18)    # 1..N


def path_d_with_jumps(pts, jumps):
    """Đường SVG; jumps: danh sách điểm (x, y) cần vẽ cầu nhảy bán nguyệt trên đoạn ngang."""
    d = "M %.1f %.1f" % pts[0]
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        if a[1] == b[1]:
            hits = sorted([j for j in jumps if abs(j[1] - a[1]) < 1e-6 and min(a[0], b[0]) < j[0] < max(a[0], b[0])],
                          key=lambda j: j[0], reverse=(b[0] < a[0]))
            for j in hits:
                r = 9
                s = -1 if b[0] < a[0] else 1
                d += " L %.1f %.1f A %d %d 0 0 %d %.1f %.1f" % (j[0] - s * r, a[1], r, r, 1 if s > 0 else 0, j[0] + s * r, a[1])
        d += " L %.1f %.1f" % b
    return d


def build_svg(pos, routes, labels, jumps_by_edge, W, H):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
           'style="background-color:#ffffff;font-family:Helvetica,Arial,sans-serif;">' % (W, H, W, H)]
    for i, (a, b, lab, ca, cb) in enumerate(EDGES):
        pts = routes[i]["pts"]
        d = path_d_with_jumps(pts, jumps_by_edge.get(i, []))
        out.append('<path id="rel_%02d" d="%s" fill="none" stroke="#000000" stroke-width="1.5" stroke-linejoin="miter"/>' % (i + 1, d))
        out.append(crow_svg(pts[0], pts[1], ca))
        out.append(crow_svg(pts[-1], pts[-2], cb))
    for n in NAMES:
        out.append(entity_svg(M.BY_NAME[n], pos[n][0], pos[n][1]))
    for i, (a, b, lab, ca, cb) in enumerate(EDGES):
        pl = labels[i]
        if pl is None:
            continue
        w, h = label_size(lab)
        out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="#ffffff" stroke="#000000" stroke-width="1"/>' % (pl[0] - w / 2.0, pl[1] - h / 2.0, w, h))
        out.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="#000000" text-anchor="middle">%s</text>' % (pl[0], pl[1] + 4.6, esc(lab)))
    out.append('</svg>')
    return "\n".join(out)


# ----------------------------------------------------------------------------- vẽ drawio
SWIMLANE_STYLE = ("fontColor=#000000;swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;"
                  "horizontal=1;startSize=30;horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;"
                  "collapsible=1;marginBottom=0;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1.5;fontSize=12;"
                  "fontFamily=Helvetica;rounded=0;shadow=0;")
ROW_STYLE = ("text;html=1;fontColor=#000000;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
             "spacing=0;spacingTop=0;spacingBottom=0;spacingLeft=0;spacingRight=0;overflow=hidden;rotatable=0;"
             "points=[[0,0.5],[1,0.5]];portConstraint=eastwest;whiteSpace=wrap;")
EDGE_STYLE = ("startSize=10;endSize=10;html=1;strokeColor=#000000;strokeWidth=1.5;rounded=0;edgeStyle=orthogonalEdgeStyle;"
              "dashed=0;curved=0;jumpStyle=arc;jumpSize=14;labelBackgroundColor=#ffffff;labelBorderColor=#000000;"
              "fontStyle=1;fontColor=#000000;fontSize=13;fontFamily=Helvetica;")


def row_html(key, name, is_pk, bottom):
    bb = "border-bottom:1.5px solid #000000;" if bottom else "border-bottom:none;"
    disp = ("<b><u>%s</u></b>" % html.escape(name)) if is_pk else html.escape(name)
    badge = ("<b>%s</b>" % html.escape(key)) if key else "&nbsp;"
    w2 = BOX_W - KEY_W
    return ('<table style="width:%dpx; min-width:%dpx; max-width:%dpx; height:26px; border-collapse:collapse; margin:0; padding:0; '
            'border:none; box-sizing:border-box; table-layout:fixed;"><tr style="height:26px; margin:0; padding:0;">'
            '<td style="width:44px; min-width:44px; max-width:44px; border-right:1.5px solid #000000; text-align:center; '
            'vertical-align:middle; font-size:11px; color:#000000; margin:0; padding:0; box-sizing:border-box; %s">%s</td>'
            '<td style="width:%dpx; min-width:%dpx; max-width:%dpx; padding-left:8px; text-align:left; vertical-align:middle; '
            'font-size:12px; color:#000000; margin:0; box-sizing:border-box; white-space:nowrap; %s">%s</td></tr></table>'
            % (BOX_W, BOX_W, BOX_W, bb, badge, w2, w2, w2, bb, disp))


def build_drawio(pos, routes, labels, W, H):
    cells = []
    for n in NAMES:
        t = M.BY_NAME[n]
        x, y = pos[n]
        h = HEIGHTS[n]
        eid = "ent_" + n
        cells.append('<mxCell id="%s" parent="1" style="%s" value="%s" vertex="1"><mxGeometry x="%d" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                     % (eid, SWIMLANE_STYLE, esc(n), x, y, BOX_W, h))
        last_pk = max(i for i, c in enumerate(t.cols) if "PK" in c.key)
        for i, c in enumerate(t.cols):
            val = row_html(c.key, c.name, "PK" in c.key, i == last_pk)
            cells.append('<mxCell id="%s_row_%d" parent="%s" style="%s" value="%s" vertex="1"><mxGeometry x="0" y="%d" width="%d" height="%d" as="geometry"/></mxCell>'
                         % (eid, i + 1, eid, ROW_STYLE, esc(val), HEADER_H + i * ROW_H, BOX_W, ROW_H))
    for i, (a, b, lab, ca, cb) in enumerate(EDGES):
        pts = routes[i]["pts"]
        ax, ay = pos[a]
        bx, by = pos[b]
        p0, p1 = pts[0], pts[-1]
        ex, ey = (p0[0] - ax) / float(BOX_W), (p0[1] - ay) / float(HEIGHTS[a])
        nx_, ny_ = (p1[0] - bx) / float(BOX_W), (p1[1] - by) / float(HEIGHTS[b])
        style = (EDGE_STYLE + "startArrow=%s;endArrow=%s;exitX=%.7f;exitY=%.7f;exitDx=0;exitDy=0;entryX=%.7f;entryY=%.7f;entryDx=0;entryDy=0;"
                 % (M.ARROW[ca], M.ARROW[cb], ex, ey, nx_, ny_))
        # chiều dài đường và vị trí nhãn (-1..1) theo quy ước mxGraph
        segl = [abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]) for s in segs_of(pts)]
        total = float(sum(segl)) or 1.0
        lx = 0.0
        pl = labels[i]
        if pl is not None:
            acc = 0.0
            for k, s in enumerate(segs_of(pts)):
                if k == pl[2]:
                    acc += pl[3]
                    break
                acc += segl[k]
            lx = 2.0 * acc / total - 1.0
        wp = "".join('<mxPoint x="%.1f" y="%.1f"/>' % q for q in pts[1:-1])
        cells.append('<mxCell id="rel_%02d" edge="1" parent="1" source="ent_%s" target="ent_%s" style="%s" value="%s">'
                     '<mxGeometry relative="1" x="%.4f" y="0" as="geometry"><Array as="points">%s</Array></mxGeometry></mxCell>'
                     % (i + 1, a, b, style, esc(lab), lx, wp))
    xml = ('<mxfile host="app.diagrams.net" agent="SmartOJT build_logical_erd.py" version="24.7.5">\n'
           '  <diagram id="diag_OJT_Logical" name="OJT Logical ERD">\n'
           '    <mxGraphModel dx="%d" dy="%d" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
           'pageScale="1" pageWidth="%d" pageHeight="%d" math="0" shadow="0" lineJumps="1">\n'
           '      <root>\n        <mxCell id="0"/>\n        <mxCell id="1" parent="0"/>\n'
           % (W, H, W, H) + "\n".join("        " + c for c in cells) +
           '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>')
    ET.fromstring(xml)
    return xml



# ----------------------------------------------------------------------------- tinh chỉnh bố cục bằng router thật
def layout_cost(cells, seeds=(0, 1), allow_cross=8):
    best = None
    for sd in seeds:
        r = build(cells, sd, write=False, allow_cross=allow_cross)
        if not r["ok"]:
            c = 1e5 * len(r["failed"])
            res = (c, r)
        else:
            L = sum(sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in segs_of(x["pts"])) for x in r["routes"])
            c = (1000 * r["crosses"] + 5000 * (r["overlaps"] + r["box_hits"]) + 400 * len(r["label_fail"])
                 + L / 100.0 + (r["W"] * r["H"]) / 1e6 * 20)
            res = (c, r)
        if best is None or res[0] < best[0]:
            best = res
    return best


def refine(cells, seconds, rseed, cols=None, rows=None):
    cols = cols or int(os.environ.get("COLS", 6))
    rows = rows or int(os.environ.get("ROWS", 5))
    import time
    rnd = random.Random(rseed)
    cur, r = layout_cost(cells)
    cellset = [(c, rr) for c in range(cols) for rr in range(rows)]
    t0 = time.time()
    best = (cur, dict(cells))
    while time.time() - t0 < seconds:
        new = dict(cells)
        pool = list(NAMES)
        if r["ok"] and r["cross_points"] and rnd.random() < 0.75:
            pool = sorted(set(EDGES[i][k] for (i, j, x, y) in r["cross_points"] for i in (i, j) for k in (0, 1)))
        a = rnd.choice(pool)
        if rnd.random() < 0.4:
            free = [c for c in cellset if c not in new.values()]
            if free:
                new[a] = rnd.choice(free)
        else:
            b = rnd.choice(NAMES)
            if a != b:
                new[a], new[b] = new[b], new[a]
        c2, r2 = layout_cost(new)
        if c2 <= cur:
            cells, cur, r = new, c2, r2
            if cur < best[0]:
                best = (cur, dict(cells))
    return best


def _refine_worker(args):
    cells, seconds, rseed = args
    return refine(cells, seconds, rseed)

# ----------------------------------------------------------------------------- chạy chính
def build(cells, seed=ROUTE_SEED, write=True, quiet=False, allow_cross=ALLOW_CROSS):
    pos, routes, failed, router = route_all(cells, seed, allow_cross)
    if failed:
        return {"ok": False, "failed": failed}
    crosses, overlaps, box_hits, pts_x = analyze(routes, pos)
    labels, lab_fail = place_labels(routes, pos)
    xs = [pos[n][0] + BOX_W for n in NAMES]
    ys = [pos[n][1] + HEIGHTS[n] for n in NAMES]
    W, H = int(max(xs) + 6 * G), int(max(ys) + 6 * G)
    res = {"ok": True, "crosses": crosses, "overlaps": overlaps, "box_hits": box_hits, "label_fail": lab_fail,
           "cross_points": pts_x, "W": W, "H": H, "pos": pos, "routes": routes, "labels": labels}
    if write:
        jumps = {}
        for (i, j, x, y) in pts_x:      # đường ngang là đường nhảy
            for e in (i, j):
                for s in segs_of(routes[e]["pts"]):
                    if is_h(s) and abs(s[0][1] - y) < 1e-6 and min(s[0][0], s[1][0]) < x < max(s[0][0], s[1][0]):
                        jumps.setdefault(e, []).append((x, y))
        svg = build_svg(pos, routes, labels, jumps, W, H)
        ET.fromstring(svg)
        drawio = build_drawio(pos, routes, labels, W, H)
        with open(os.path.join(HERE, OUT_PREFIX + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        with open(os.path.join(HERE, OUT_PREFIX + ".drawio"), "w", encoding="utf-8") as f:
            f.write(drawio)
    return res


def main(argv):
    if "--search" in argv:
        seed = int(argv[argv.index("--search") + 1])
        iters = int(os.environ.get("ITERS", 40000))
        grid = LR.Grid(NAMES, HEIGHTS, [(a, b) for a, b, *_ in EDGES], COL_GAP, ROW_GAP)
        best = LR.anneal(grid, int(os.environ.get("COLS", 6)), int(os.environ.get("ROWS", 5)), seed, iters)
        print("# seed", seed, "cost", round(best[0], 1), "crossings", best[2], "hits", best[3])
        print("LAYOUT = {")
        for n in NAMES:
            print('    "%s": %s,' % (n, best[1][n]))
        print("}")
        return 0
    if "--refine" in argv:
        import ast
        from multiprocessing import Pool
        secs = int(argv[argv.index("--refine") + 1])
        starts = argv[argv.index("--refine") + 2:]
        jobs = []
        for k, f in enumerate(starts):
            cells = ast.literal_eval(open(f).read().split("\n")[1])
            jobs.append((cells, secs, 100 + k))
        with Pool(len(jobs)) as pool:
            res = pool.map(_refine_worker, jobs)
        res.sort(key=lambda x: x[0])
        for c, cl in res:
            print("# cost", round(c, 1))
            print(repr(cl))
        return 0
    if not LAYOUT:
        sys.exit("LAYOUT trống: chạy --search / --refine trước.")
    if "--route-seeds" in argv:
        lo, hi = argv[argv.index("--route-seeds") + 1].split("-")
        best = None
        for sd in range(int(lo), int(hi) + 1):
            r = build(LAYOUT, sd, write=False)
            if not r["ok"]:
                print("seed", sd, "FAILED edges", r["failed"])
                continue
            score = (r["crosses"] + r["overlaps"] + r["box_hits"], len(r["label_fail"]))
            print("seed", sd, "cross", r["crosses"], "overlap", r["overlaps"], "boxhit", r["box_hits"], "labelfail", len(r["label_fail"]), "size", r["W"], r["H"], flush=True)
        return 0
    r = build(LAYOUT, ROUTE_SEED)
    if not r["ok"]:
        print("Định tuyến thất bại, cạnh:", [(EDGES[i][0], EDGES[i][1]) for i in r["failed"]])
        return 1
    print("Kích thước canvas %dx%d | giao cắt %d | chồng đoạn %d | đè hộp %d | nhãn không đặt được %d"
          % (r["W"], r["H"], r["crosses"], r["overlaps"], r["box_hits"], len(r["label_fail"])))
    for (i, j, x, y) in r["cross_points"]:
        print("  điểm giao cắt:", EDGES[i][:3], "x", EDGES[j][:3], "tại", (x, y))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
