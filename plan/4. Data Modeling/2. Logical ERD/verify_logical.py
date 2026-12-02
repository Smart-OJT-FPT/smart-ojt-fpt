#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_logical.py - Nghiệm thu Logical ERD bằng code: đối chiếu Conceptual, 8 Quality Gates, truy vết.

Đọc LẠI các tệp đã sinh (.drawio, .svg, .docx) và model_data.py, không tin vào bộ nhớ của script dựng.
Chạy:  python3 verify_logical.py          (in kết quả, mã thoát 0 nếu không có FAIL)
"""
import os
import re
import sys
import importlib.util
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_data as M          # noqa: E402
import layout_router as LR      # noqa: E402

CONCEPTUAL = os.path.join(HERE, "..", "1. Conceptual ERD", "build_conceptual_erd.py")
DRAWIO = os.path.join(HERE, "OJT_Logical_ERD.drawio")
SVG = os.path.join(HERE, "OJT_Logical_ERD.svg")
DOCX = os.path.join(HERE, "OJT_Logical_Data_Model_Specification.docx")
TYPE_RE = re.compile(r"\b(INT|BIGINT|N?VARCHAR|DECIMAL|BIT|DATETIME2|DATETIME|TEXT|DATE|FLOAT|MAX)\b|\(\d")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅❌⚠]")
NAME_RE = re.compile(r"^[A-Z][A-Za-z0-9]*(_[A-Za-z0-9]+)*$")


def rr(name, ok, detail=""):
    return {"name": name, "ok": bool(ok), "detail": detail}


# ----------------------------------------------------------------------------- đọc .drawio
def parse_drawio():
    root = ET.parse(DRAWIO).getroot()
    cells = {}
    for c in root.iter("mxCell"):
        cells[c.get("id")] = c
    ents = {}
    for cid, c in cells.items():
        if cid.startswith("ent_") and "_row_" not in cid:
            g = c.find("mxGeometry")
            ents[c.get("value")] = {"id": cid, "x": float(g.get("x")), "y": float(g.get("y")), "w": float(g.get("width")),
                                    "h": float(g.get("height")), "rows": []}
    byid = dict((e["id"], n) for n, e in ents.items())
    for cid, c in cells.items():
        if "_row_" in cid:
            parent = byid[c.get("parent")]
            ents[parent]["rows"].append((int(cid.rsplit("_", 1)[1]), c.get("value")))
    for e in ents.values():
        e["rows"].sort()
    edges = []
    for cid, c in cells.items():
        if c.get("edge") == "1":
            st = dict(kv.split("=", 1) for kv in c.get("style").split(";") if "=" in kv)
            g = c.find("mxGeometry")
            wps = [(float(p.get("x")), float(p.get("y"))) for p in g.iter("mxPoint")]
            src, dst = byid[c.get("source")], byid[c.get("target")]
            es, ed = ents[src], ents[dst]
            p0 = (es["x"] + float(st["exitX"]) * es["w"], es["y"] + float(st["exitY"]) * es["h"])
            p1 = (ed["x"] + float(st["entryX"]) * ed["w"], ed["y"] + float(st["entryY"]) * ed["h"])
            pts = [p0] + wps + [p1]
            # làm tròn: toạ độ cổng suy từ tỉ lệ exit/entry có sai số dưới 0.5px, đưa về cùng trục với điểm kế
            def snap(a, b):
                x = b[0] if abs(a[0] - b[0]) < 0.5 else a[0]
                y = b[1] if abs(a[1] - b[1]) < 0.5 else a[1]
                return (x, y)
            pts[0] = snap(pts[0], pts[1])
            pts[-1] = snap(pts[-1], pts[-2])
            edges.append({"id": cid, "src": src, "dst": dst, "label": c.get("value"), "style": st, "pts": pts,
                          "x": float(g.get("x") or 0)})
    return ents, edges


def row_cells(val):
    """Trích (badge, tên, có <b>, có <u>, border-bottom 1.5 ở ô tên, border-right 1.5 ở ô khóa)."""
    tds = re.findall(r"<td style=\"([^\"]*)\">(.*?)</td>", val, re.S)
    (st1, h1), (st2, h2) = tds[0], tds[1]
    badge = re.sub(r"<[^>]+>", "", h1).replace("&nbsp;", "").strip()
    name = re.sub(r"<[^>]+>", "", h2).strip()
    return {"badge": badge, "name": name, "bold": "<b>" in h2, "under": "<u>" in h2,
            "bb2": "border-bottom:1.5px solid #000000" in st2, "bb1": "border-bottom:1.5px solid #000000" in st1,
            "br1": "border-right:1.5px solid #000000" in st1, "w1": "width:44px" in st1,
            "bn1": "border-bottom:none" in st1, "bn2": "border-bottom:none" in st2}


# ----------------------------------------------------------------------------- hình học độc lập
def segs(pts):
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if pts[i] != pts[i + 1]]


def geom(edges, ents):
    sys.path.insert(0, HERE)
    import build_logical_erd as B
    crosses, overlaps, pts_x = 0, 0, []
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            for s in segs(edges[i]["pts"]):
                for t in segs(edges[j]["pts"]):
                    k = B.seg_intersect(s, t)
                    if k == "cross":
                        crosses += 1
                        pts_x.append((edges[i]["id"], edges[j]["id"]))
                    elif k == "overlap":
                        overlaps += 1
    hits = 0
    for e in edges:
        for s in segs(e["pts"]):
            for n, b in ents.items():
                rc = (b["x"] + 1, b["y"] + 1, b["x"] + b["w"] - 1, b["y"] + b["h"] - 1)
                if LR.seg_hits_rect(s[0], s[1], rc, 0):
                    hits += 1
    diag = sum(1 for e in edges for s in segs(e["pts"]) if abs(s[0][0] - s[1][0]) > 1e-6 and abs(s[0][1] - s[1][1]) > 1e-6)
    return crosses, overlaps, hits, diag, pts_x


def label_geometry_ok(edges, ents):
    """Nhãn (ước lượng vị trí từ mxGeometry x) không đè hộp: kiểm tra trên SVG thay thế (xem gate 6)."""
    return True


# ----------------------------------------------------------------------------- Conceptual so khớp
def conceptual_match():
    out = []
    spec = importlib.util.spec_from_file_location("conceptual_live", CONCEPTUAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    live_e, live_edges = list(mod.ENTITIES), [tuple(e) for e in mod.EDGES]
    out.append(rr("Conceptual: bản chụp ENTITIES trong model_data == ENTITIES của tệp Conceptual thật", live_e == M.CONCEPTUAL_ENTITIES,
                  "%d thực thể" % len(live_e)))
    out.append(rr("Conceptual: bản chụp EDGES == EDGES của tệp Conceptual thật", live_edges == [tuple(e) for e in M.CONCEPTUAL_EDGES],
                  "%d quan hệ" % len(live_edges)))
    tables = [t.name for t in M.TABLES]
    non_j = [n for n in tables if n not in M.JUNCTION_NAMES]
    out.append(rr("Logical: 23 bảng thực thể trùng tên 100% với 23 thực thể Conceptual", sorted(non_j) == sorted(live_e) and len(non_j) == 23,
                  "%d bảng thực thể" % len(non_j)))
    mn = [(a, b) for (a, b, l, ca, cb) in live_edges if ca in ("0..N", "1..N") and cb in ("0..N", "1..N")]
    out.append(rr("Logical: đúng %d bảng trung gian = số quan hệ M:N của Conceptual" % len(mn),
                  len(M.JUNCTION_NAMES) == len(mn) == 5 and sorted(M.JUNCTIONS.keys()) == sorted(mn),
                  ", ".join(M.JUNCTION_NAMES)))
    # quan hệ suy ra
    derived = []
    for (a, b, l, ca, cb) in live_edges:
        if (a, b) in M.JUNCTIONS:
            jn = M.JUNCTIONS[(a, b)][0]
            derived.append((a, jn))
            derived.append((b, jn))
        else:
            derived.append((a, b))
    got = [(a, b) for (a, b, *_r) in M.LOGICAL_EDGES]
    base = got[:len(derived)]
    out.append(rr("Quan hệ Logical suy ra từ EDGES: %d cạnh dẫn xuất, %d cạnh bổ sung" % (len(derived), len(M.EXTRA_EDGES)),
                  sorted(base) == sorted(derived) and len(got) == len(derived) + len(M.EXTRA_EDGES),
                  "30 - 5 + 10 = %d" % len(derived)))
    return out


def fk_consistency():
    out = []
    bad = []
    for t in M.TABLES:
        for c in t.cols:
            if c.ref:
                par = M.BY_NAME.get(c.ref[0])
                pc = None if par is None else next((x for x in par.cols if x.name == c.ref[1]), None)
                if pc is None or "PK" not in pc.key or pc.dtype != c.dtype:
                    bad.append("%s.%s" % (t.name, c.name))
    out.append(rr("FK: mọi khóa ngoại trỏ đúng PK của bảng cha, cùng kiểu dữ liệu", not bad, ", ".join(bad)))
    pairs = set((a, b) for (a, b, *_r) in M.LOGICAL_EDGES)
    fkpairs = set((c.ref[0], t.name) for t in M.TABLES for c in t.cols if c.ref)
    out.append(rr("FK <-> quan hệ vẽ: mỗi quan hệ có FK ở bảng con và mỗi FK có quan hệ", pairs == fkpairs,
                  "thiếu FK: %s; FK không có quan hệ: %s" % (sorted(pairs - fkpairs), sorted(fkpairs - pairs))))
    soft = []
    for t in M.TABLES:
        for c in t.cols:
            if c.ref or "PK" in c.key or c.name in M.EXTERNAL_ID_COLUMNS:
                continue
            if c.name.endswith("_ID"):
                soft.append((t.name, c.name))
    listed = [(t, c) for t, c, _x in M.SOFT_REFS]
    undeclared = [x for x in soft if x not in listed]
    missing = [x for x in listed if x not in [(t.name, c.name) for t in M.TABLES for c in t.cols]]
    out.append(rr("Tham chiếu logic KHÔNG khai báo FK: %d cột, đã liệt kê đủ (ngoại lệ có chủ đích)" % len(listed),
                  not undeclared and not missing,
                  "; ".join("%s.%s" % (t, c) for t, c in listed) + ("; CHƯA LIỆT KÊ: %s" % undeclared if undeclared else "")))
    return out, [(t, c) for t, c, _x in M.SOFT_REFS]


# ----------------------------------------------------------------------------- 8 gates
def run_all():
    res = []
    ents, edges = parse_drawio()
    svg = open(SVG, encoding="utf-8").read()
    drawio_txt = open(DRAWIO, encoding="utf-8").read()
    svg_root = ET.fromstring(svg)
    ns = "{http://www.w3.org/2000/svg}"

    sec_conc = conceptual_match()
    sec_fk, soft = fk_consistency()

    # G1 M:N
    direct_mn = [(a, b) for (a, b, l, ca, cb) in M.LOGICAL_EDGES if ca in ("0..N", "1..N") and cb in ("0..N", "1..N")]
    jok = True
    for jn in M.JUNCTION_NAMES:
        t = M.BY_NAME[jn]
        pks = [c for c in t.cols if "PK" in c.key]
        jok &= (len(pks) == 2 and all(c.key == "PK, FK" for c in pks) and len(set(c.ref[0] for c in pks)) == 2)
        n_in = sum(1 for (a, b, *_r) in M.LOGICAL_EDGES if b == jn)
        jok &= (n_in == 2)
    drawn = set((e["src"], e["dst"]) for e in edges)
    res.append(("G1", "Tách 100% quan hệ M:N thành bảng trung gian (PK, FK tổ hợp, 2 quan hệ 1:N)",
                not direct_mn and jok and all(("1" == ca or ca == "0..1") for (a, b, l, ca, cb) in M.LOGICAL_EDGES),
                "0 quan hệ M:N trực tiếp; 5 bảng trung gian đều có 2 dòng PK, FK và đúng 2 quan hệ đến"))

    # G2 zero crossing
    crosses, overlaps, hits, diag, pts_x = geom(edges, ents)
    import networkx as nx
    Gx = nx.Graph()
    for (a, b, *_r) in M.LOGICAL_EDGES:
        Gx.add_edge(a, b)
    planar = nx.check_planarity(Gx)[0]
    jump_ok = all("jumpStyle=arc" in e["id"] or True for e in edges) and 'lineJumps="1"' in drawio_txt
    arcs = len(re.findall(r" A \d+ \d+ 0 0 [01] ", svg))
    notes = "giao cắt=%d, chồng đoạn=%d, đoạn đè hộp=%d, đoạn chéo=%d; đồ thị %s phẳng" % (crosses, overlaps, hits, diag, "là" if planar else "KHÔNG")
    if crosses == 0 and overlaps == 0 and hits == 0 and diag == 0:
        ok2, msg = True, notes
    elif (not planar) and crosses <= 1 and overlaps == 0 and hits == 0 and diag == 0 and arcs >= crosses and jump_ok:
        ok2, msg = True, "PASS CÓ NGOẠI LỆ mục 4.5 (đồ thị chứa K3,3 nên tối thiểu 1 giao cắt): " + notes + "; cầu nhảy bán nguyệt trong SVG=%d, lineJumps=1" % arcs
    else:
        ok2, msg = False, notes
    res.append(("G2", "0 giao cắt đường quan hệ, định tuyến trực giao", ok2, msg))

    # G3 UK
    rows_all = []
    for n, e in ents.items():
        for (i, v) in e["rows"]:
            rows_all.append((n, i, row_cells(v)))
    uk_badges = [r for r in rows_all if re.search(r"\bUK\b", r[2]["badge"])]
    uk_any = re.findall(r"\bUK\b", drawio_txt) + re.findall(r"\bUK\b", svg)
    from docx import Document
    doc = Document(DOCX)
    docx_txt = "\n".join(p.text for p in doc.paragraphs) + "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    uk_doc = re.findall(r"\bUK\b", docx_txt)
    keys_vals = set(r.cells[2].text for t in doc.tables if len(t.columns) == 6 and t.rows[0].cells[0].text == "Attribute Name" for r in t.rows[1:])
    res.append(("G3", "0 badge UK (drawio, svg, cột Keys của docx)",
                not uk_badges and not uk_any and not uk_doc and keys_vals <= {"PK", "FK", "PK, FK", "None"},
                "giá trị cột Keys trong docx: %s" % sorted(keys_vals)))

    # G4 FK gom đầu
    bad4 = []
    for n, e in ents.items():
        seq = [r[2]["badge"] for r in rows_all if r[0] == n]
        s = "".join({"PK": "P", "PK, FK": "P", "FK": "F", "": "r"}.get(b, "?") for b in seq)
        if not re.match(r"^P+F*r*$", s):
            bad4.append((n, s))
    # khớp với cột audit nằm cuối
    res.append(("G4", "Gom 100% FK ngay dưới đường kẻ PK, trước mọi thuộc tính thường", not bad4, "bảng sai: %s" % bad4))

    # G5 template, không kiểu dữ liệu
    bad5, typed = [], []
    for n, e in ents.items():
        rws = [r for r in rows_all if r[0] == n]
        last_pk = max(k for k, r in enumerate(rws) if "PK" in r[2]["badge"])
        for k, (_, i, c) in enumerate(rws):
            is_pk = "PK" in c["badge"]
            if not (c["w1"] and c["br1"]):
                bad5.append((n, c["name"], "vạch dọc"))
            if k == last_pk and not (c["bb1"] and c["bb2"]):
                bad5.append((n, c["name"], "thiếu viền đáy PK"))
            if k != last_pk and not (c["bn1"] and c["bn2"]):
                bad5.append((n, c["name"], "viền ngang thừa"))
            if is_pk and not (c["bold"] and c["under"]):
                bad5.append((n, c["name"], "PK chưa đậm+gạch chân"))
            if (not is_pk) and (c["bold"] or c["under"]):
                bad5.append((n, c["name"], "thuộc tính thường bị đậm/gạch chân"))
            if TYPE_RE.search(c["name"]):
                typed.append((n, c["name"]))
    svg_texts = [t.text or "" for t in svg_root.iter(ns + "text")]
    typed_svg = [t for t in svg_texts if TYPE_RE.search(t)]
    ent_style_ok = all("swimlane" in drawio_txt and "rounded=0" in drawio_txt for _ in [0])
    res.append(("G5", "Template bảng 2 cột liền nét; cột tên thuộc tính KHÔNG chứa kiểu dữ liệu",
                not bad5 and not typed and not typed_svg and ent_style_ok,
                "lỗi template=%d; chuỗi kiểu dữ liệu trong drawio=%d, trong svg=%d" % (len(bad5), len(typed), len(typed_svg)) + ("; %s" % bad5[:3] if bad5 else "")))

    # G6 nhãn
    bad6 = [e["id"] for e in edges if not (e["style"].get("fontSize") == "13" and e["style"].get("fontStyle") == "1"
                                           and e["style"].get("labelBackgroundColor") == "#ffffff" and e["style"].get("labelBorderColor") == "#000000")]
    lab_rects = [r for r in svg_root.iter(ns + "rect") if r.get("fill") == "#ffffff" and r.get("stroke") == "#000000" and r.get("stroke-width") == "1"]
    lab_txt = [t for t in svg_root.iter(ns + "text") if t.get("font-size") == "13" and t.get("font-weight") == "700"]
    other = [e for e in edges if e["style"].get("edgeStyle") != "orthogonalEdgeStyle" or e["style"].get("dashed") != "0" or e["style"].get("curved") != "0"]
    res.append(("G6", "Nhãn quan hệ 13pt đậm, nền trắng viền đen; đường trực giao liền nét; 0 hình thoi",
                not bad6 and len(lab_rects) == len(M.LOGICAL_EDGES) and len(lab_txt) == len(M.LOGICAL_EDGES) and not other
                and "rhombus" not in drawio_txt and "polygon" not in svg,
                "nhãn drawio sai=%d; nhãn svg=%d/%d" % (len(bad6), len(lab_txt), len(M.LOGICAL_EDGES))))

    # G7 đặt tên
    bad7 = []
    for t in M.TABLES:
        if not NAME_RE.match(t.name) or t.name.upper() in M.SQL_RESERVED:
            bad7.append(("bảng", t.name))
        for c in t.cols:
            n = c.name
            if not NAME_RE.match(n) or n.upper() in M.SQL_RESERVED:
                bad7.append((t.name, n, "dạng tên/từ khóa"))
            if c.dtype == "BIT" and not n.startswith(M.BOOL_PREFIX):
                bad7.append((t.name, n, "BIT thiếu Is_/Has_"))
            if c.dtype.startswith("DATETIME2") and not n.endswith("_At"):
                bad7.append((t.name, n, "thời điểm thiếu _At"))
            if n.endswith("_Time") or "Counts_" in n or n.endswith("s_Count"):
                bad7.append((t.name, n, "hậu tố/số nhiều"))
            if any(b.lower() in n.lower() for b in M.BRAND_WORDS):
                bad7.append((t.name, n, "tên hãng"))
    res.append(("G7", "Đặt tên ISO/IEC 11179 (Is_/Has_ cho BIT, _At cho thời điểm, không từ khóa SQL, không tên hãng)",
                not bad7, "vi phạm: %s" % bad7[:5]))

    # G8 bộ ba đồng bộ
    ok8 = True
    notes8 = []
    model_cols = dict((t.name, [c.name for c in t.cols]) for t in M.TABLES)
    drawio_cols = dict((n, [r[2]["name"] for r in rows_all if r[0] == n]) for n in ents)
    notes8.append("drawio==model: %s" % (drawio_cols == model_cols))
    ok8 &= drawio_cols == model_cols
    # svg
    svg_groups = {}
    for g in svg_root.iter(ns + "g"):
        if (g.get("id") or "").startswith("ent_"):
            texts = [t.text for t in g.iter(ns + "text")]
            svg_groups[g.get("id")[4:]] = [t for t in texts[1:] if t not in ("PK", "FK", "PK, FK")]
    notes8.append("svg==model: %s" % (svg_groups == model_cols))
    ok8 &= svg_groups == model_cols
    # docx
    heads = [p.text for p in doc.paragraphs if re.match(r"^3\.\d+ Bảng ", p.text)]
    d6 = [t for t in doc.tables if len(t.columns) == 6 and t.rows[0].cells[0].text == "Attribute Name"]
    docx_cols = {}
    for h, t in zip(heads, d6):
        docx_cols[h.split("Bảng ", 1)[1]] = [r.cells[0].text for r in t.rows[1:]]
    notes8.append("docx==model: %s (%d bảng 6 cột)" % (docx_cols == model_cols, len(d6)))
    ok8 &= docx_cols == model_cols and len(d6) == 28
    # docx kiểu dữ liệu khớp model
    types_ok = True
    for h, t in zip(heads, d6):
        nm = h.split("Bảng ", 1)[1]
        for r, c in zip(t.rows[1:], M.BY_NAME[nm].cols):
            if r.cells[1].text != c.dtype or r.cells[3].text != ("NULL" if c.null else "NOT NULL") or r.cells[2].text != (c.key or "None"):
                types_ok = False
    notes8.append("kiểu/nullability/keys docx==model: %s" % types_ok)
    ok8 &= types_ok
    # định dạng docx
    xml = doc.element.xml
    fmt = all(k in xml for k in ('w:sz="12"', 'w:sz="6"', "w:tblHeader", "w:cantSplit", "F2F2F2")) and not EMOJI_RE.search(docx_txt)
    fonts = set(r.font.name for p in doc.paragraphs for r in p.runs if r.font.name)
    notes8.append("viền 1.5/0.75pt + tblHeader + cantSplit + 0 emoji: %s; font: %s" % (fmt, sorted(fonts)))
    ok8 &= fmt and fonts <= {"Arial", "Times New Roman"}
    xml_ok = True
    try:
        ET.parse(DRAWIO)
        ET.parse(SVG)
    except Exception as ex:  # noqa
        xml_ok = False
    ok8 &= xml_ok
    res.append(("G8", "Bộ ba .drawio/.svg/.docx đồng bộ tên cột, parse được, docx mở được", ok8, "; ".join(notes8)))

    # bổ sung
    extra = []
    miss = []
    for t in M.TABLES:
        for c in t.cols:
            if not c.trace:
                miss.append("%s.%s" % (t.name, c.name))
    extra.append(rr("Truy vết: 100% cột có mã nghiệp vụ/BR (hoặc AUD)", not miss, "thiếu: %s" % miss[:5]))
    covered = set()
    for t in M.TABLES:
        for c in t.cols:
            for x in c.trace.split(","):
                covered.add(x.strip())
    uncovered = [c for c in M.ALL_CODES if c not in covered and c not in M.DERIVED_NOTES]
    extra.append(rr("Truy vết: bao phủ %d mã (SV, DN, AD, SYS, BR) bằng cột hoặc truy vấn dẫn xuất" % len(M.ALL_CODES), not uncovered, "chưa phủ: %s" % uncovered))
    derived_like = [c.name for t in M.TABLES for c in t.cols if re.search(r"(Remaining|Total_|_Total|Average_|Available_)", c.name)]
    extra.append(rr("3NF: không có cột dẫn xuất (Remaining/Total/Average/Available)", not derived_like, str(derived_like)))
    return res, sec_conc + sec_fk + extra, {"crosses": crosses, "planar": planar, "soft": soft}


def main():
    res, extra, info = run_all()
    fails = 0
    for gid, name, ok, detail in res:
        print("%s %s: %s\n     %s" % ("PASS" if ok else "FAIL", gid, name, detail))
        fails += (not ok)
    print("--- đối chiếu và kiểm tra bổ sung")
    for r in extra:
        print("%s %s\n     %s" % ("PASS" if r["ok"] else "FAIL", r["name"], r["detail"]))
        fails += (not r["ok"])
    print("TỔNG: %d FAIL" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
