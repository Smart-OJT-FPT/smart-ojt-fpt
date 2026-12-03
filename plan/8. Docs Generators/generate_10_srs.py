#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_10_srs.py - Generate docs/10. SRS: SmartOJT System.docx (Academic English, DOC-07).

Opens /Users/nguyenvanminhtam/Documents/AI-Modern/docs/10. SRS: VeggieLife System.docx as the exact template,
preserves Cover Page FPT logo drawing (P1), section break (Section 0 vs Section 1), styles, header/footer,
and cloned table layouts (T0..T8), sanitizes float w:pgMar attributes, embeds all 9 PNG diagrams from
diagrams_png/, and populates 100% of SmartOJT data from master_spec/ + model_data.py + generate_01_business_rules.py.
"""
import copy
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "plan", "4. Data Modeling", "2. Logical ERD"))

import docx_kit as K  # noqa: E402
import generate_01_business_rules as G01  # noqa: E402
import model_data as M  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import nsdecls, qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402
from docx.table import Table, _Row  # noqa: E402
from master_spec import catalog as C  # noqa: E402
from master_spec import data_srs_en as E  # noqa: E402
from master_spec import data_uc  # noqa: E402
from master_spec.errors import ERRORS  # noqa: E402

TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/10. SRS: VeggieLife System.docx"
OUT = os.path.join(ROOT, "docs", "10. SRS: SmartOJT System.docx")
DIAG_DIR = os.path.join(HERE, "diagrams_png")

DOC_DATE = "02/12/2026"
REVIEWER = "Nguyễn Văn Minh Tâm (Tech Lead)"
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY_CAPTION = RGBColor(0x44, 0x44, 0x44)

HTTP_REASON = {
    101: "Switching Protocols",
    200: "OK",
    201: "Created",
    204: "No Content",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    409: "Conflict",
    410: "Gone",
    422: "Unprocessable Entity",
    423: "Locked",
    429: "Too Many Requests",
    500: "Internal Server Error",
    502: "Bad Gateway",
    503: "Service Unavailable",
}


# ------------------------------------------------------------------ XML & Formatting Helpers
def sanitize_pgmar(root_el):
    """Round any float attributes in w:pgMar (e.g. '1417.3228...') to integer twip strings."""
    for pgmar in root_el.iter(qn("w:pgMar")):
        for attr_name, val in list(pgmar.attrib.items()):
            if "." in val:
                try:
                    pgmar.set(attr_name, str(int(round(float(val)))))
                except ValueError:
                    pass


def clone(el):
    return copy.deepcopy(el)


def insert_el(doc, el):
    """Insert an XML element before the trailing w:sectPr of doc.element.body."""
    body = doc.element.body
    body.insert(len(body) - 1, el)


def ensure_table_borders(table, outer_sz="12", inner_sz="6"):
    """Apply clean 1.5pt outer / 0.75pt inner black borders while preserving cloned tblGrid widths."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblPr = table._tbl.tblPr
    for tag in ("w:tblBorders", "w:tblLayout"):
        old = tblPr.find(qn(tag))
        if old is not None:
            tblPr.remove(old)
    tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls("w")))
    edge = lambda n, sz: '<w:%s w:val="single" w:sz="%s" w:space="0" w:color="000000"/>' % (n, sz)
    tblPr.append(parse_xml('<w:tblBorders %s>%s</w:tblBorders>' % (nsdecls("w"), "".join(
        [edge("top", outer_sz), edge("left", outer_sz), edge("bottom", outer_sz), edge("right", outer_sz),
         edge("insideH", inner_sz), edge("insideV", inner_sz)]))))
    # Remove any 0-size cell border overrides inherited from Google Docs export
    for tc in table._tbl.iter(qn("w:tc")):
        tcPr = tc.find(qn("w:tcPr"))
        if tcPr is not None:
            tcb = tcPr.find(qn("w:tcBorders"))
            if tcb is not None:
                tcPr.remove(tcb)


def set_cell_text(cell, text, font="Times New Roman", size=9.5, bold=False, italic=False,
                  align=WD_PARAGRAPH_ALIGNMENT.LEFT, color=BLACK, fill=None):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    if fill is not None:
        old_shd = tcPr.find(qn("w:shd"))
        if old_shd is not None:
            tcPr.remove(old_shd)
        tcPr.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls("w"), fill)))
    ps = tc.findall(qn("w:p"))
    for extra in ps[1:]:
        tc.remove(extra)
    p_el = ps[0]
    for child in list(p_el):
        if child.tag != qn("w:pPr"):
            p_el.remove(child)
    from docx.text.paragraph import Paragraph
    p_obj = Paragraph(p_el, cell)
    p_obj.alignment = align
    pf = p_obj.paragraph_format
    pf.space_before = Pt(1.5)
    pf.space_after = Pt(1.5)
    pf.line_spacing = 1.12
    run = p_obj.add_run(text)
    K.set_run_font(run, font, size, bold=bold, italic=italic, color=color)


def set_cell_lines(cell, lines, font="Times New Roman", size=9.5, bold=False, color=BLACK):
    if not lines:
        lines = ["(none)"]
    tc = cell._tc
    ps = tc.findall(qn("w:p"))
    proto_p = clone(ps[0])
    for extra in ps[1:]:
        tc.remove(extra)
    from docx.text.paragraph import Paragraph
    for idx, line in enumerate(lines):
        if idx == 0:
            p_el = ps[0]
        else:
            p_el = clone(proto_p)
            tc.append(p_el)
        for child in list(p_el):
            if child.tag != qn("w:pPr"):
                p_el.remove(child)
        p_obj = Paragraph(p_el, cell)
        p_obj.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
        pf = p_obj.paragraph_format
        pf.space_before = Pt(1.5)
        pf.space_after = Pt(1.5)
        pf.line_spacing = 1.12
        run = p_obj.add_run(line)
        K.set_run_font(run, font, size, bold=bold, color=color)


def prepare_cloned_table(doc, tbl_xml, row_data_idx=1, header_texts=None):
    """Clone sample table, keep row 0 (header) and return (tbl, proto_data_tr)."""
    tbl = K.clone_table(doc, tbl_xml)
    ensure_table_borders(tbl)
    t_el = tbl._tbl
    trs = t_el.findall(qn("w:tr"))
    proto_data = clone(trs[min(row_data_idx, len(trs) - 1)])
    for tr in trs[1:]:
        t_el.remove(tr)
    K.set_row_flags(tbl.rows[0], is_header=True, cant_split=True)
    if header_texts:
        for idx, htxt in enumerate(header_texts):
            set_cell_text(tbl.rows[0].cells[idx], htxt, bold=True, size=9.5)
    return tbl, proto_data


def append_row(tbl, proto_tr):
    tr = clone(proto_tr)
    tbl._tbl.append(tr)
    row = _Row(tr, tbl)
    K.set_row_flags(row, is_header=False, cant_split=True)
    return row


def add_heading(doc, text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        K.set_run_font(r, "Arial", 16, bold=True, color=RGBColor(0xC0, 0x00, 0x00))
    elif level == 2:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        K.set_run_font(r, "Arial", 13, bold=True, color=BLACK)
    elif level == 3:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        K.set_run_font(r, "Arial", 12, bold=True, color=RGBColor(0x1E, 0x4D, 0x78))
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        K.set_run_font(r, "Arial", 11, bold=True, color=BLACK)
    return p


def add_body_p(doc, text, bold=False, italic=False, size=10.5, align=WD_PARAGRAPH_ALIGNMENT.LEFT,
               sb=2, sa=4, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = keep_with_next
    if text:
        r = p.add_run(text)
        K.set_run_font(r, "Times New Roman", size, bold=bold, italic=italic, color=BLACK)
    return p


def add_bullet_p(doc, label, text, size=10.5):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    r1 = p.add_run("• " + label + (": " if text else ""))
    K.set_run_font(r1, "Times New Roman", size, bold=True, color=BLACK)
    if text:
        r2 = p.add_run(text)
        K.set_run_font(r2, "Times New Roman", size, bold=False, color=BLACK)
    return p


def add_figure(doc, img_filename, caption_text, width_in=6.2):
    img_path = os.path.join(DIAG_DIR, img_filename)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p_cap.paragraph_format.space_before = Pt(1)
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption_text)
    K.set_run_font(rc, "Times New Roman", 9.5, italic=True, color=GRAY_CAPTION)
    return p_img, p_cap


def add_page_break(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    r._element.append(br)
    return p


# ------------------------------------------------------------------ FN Card Helpers
def load_all_fn_details():
    details = {}
    for mod in C.MODULES:
        m_obj = importlib.import_module("master_spec.data_fn_%s" % mod["id"].lower())
        details.update(m_obj.FN_DETAILS)
    return details


def load_br_map():
    return dict(E.BR_DESCRIPTIONS_EN)


def _json_lines(obj):
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return [line.replace("  ", "\xa0\xa0") for line in raw.splitlines()]


def _format_method_route(fn):
    m, r = fn["http_method"], fn["route"]
    if m == "JOB":
        return f"JOB (HostedService) {r}"
    if m == "WS":
        return f"WS (SignalR Hub) {r}"
    return f"{m} {r}"


def _format_roles(fn):
    roles = fn["roles"]
    if roles == ["PUBLIC"]:
        return "Public (Anonymous)"
    if roles == ["SYSTEM"]:
        return "System (Background HostedService)"
    return "Bearer JWT (%s)" % ", ".join(roles)


def _format_request_lines_en(fn, d, ov):
    req = d.get("request")
    if req is None:
        if fn["http_method"] == "JOB":
            return ["Format: No external input payload (periodic Background Job scheduled via SystemConfig)"]
        return ["Format: No Request Body (parameterless endpoint)"]

    lines = []
    params = req.get("params") or []
    body = req.get("body") or []
    ct = req.get("content_type") or "application/json"
    lines.append(f"Format: {ct}" if body else "Format: No Request Body (Path / Query / Header parameters)")

    idx = 1
    p_ov = ov.get("params", {})
    b_ov = ov.get("body", {})
    for p in params:
        req_tag = "REQUIRED" if p["required"] else "OPTIONAL"
        rule, desc = p_ov.get(p["name"], (p["rule"], p["desc"]))
        lines.append(f"{idx}. {p['name']} ({p['type']}, {p['in']}, [{req_tag}]): {rule}. {desc}")
        idx += 1
    for b in body:
        req_tag = "REQUIRED" if b["required"] else "OPTIONAL"
        rule, desc = b_ov.get(b["name"], (b["rule"], b["desc"]))
        lines.append(f"{idx}. {b['name']} ({b['type']}, body, [{req_tag}]): {rule}. {desc}")
        idx += 1

    ex = ov.get("req_example", req.get("example"))
    if ex is not None:
        lines.append("Sample Request Payload (JSON):")
        lines.extend(_json_lines(ex))
    return lines


def _format_success_lines_en(d, ov):
    suc = d["success"]
    status = suc["status"]
    reason = HTTP_REASON.get(status, "")
    lines = [f"Response Code: HTTP {status} {reason}".strip()]
    f_ov = ov.get("res_fields", {})
    fields = suc.get("data_fields") or []
    if fields:
        lines.append("Response Data Fields:")
        for fld in fields:
            desc = f_ov.get(fld["name"], fld["desc"])
            lines.append(f"• {fld['name']} ({fld['type']}): {desc}")
    envelope = {
        "statusCode": status,
        "message": suc["message_en"],
        "data": ov.get("res_example", suc.get("data_example")),
    }
    lines.append("Response Body Structure (Envelope):")
    lines.extend(_json_lines(envelope))
    return lines


def _format_error_lines_en(d, err_by_code):
    lines = []
    for err in d.get("errors", []):
        code = err["code"]
        meta = err_by_code[code]
        st = meta["http_status"]
        reason = HTTP_REASON.get(st, "")
        br_tags = meta.get("brs_detailed") or ([meta["br"]] if meta.get("br") else [])
        br_suffix = f" ({', '.join(br_tags)})" if br_tags else ""
        lines.append(f"• HTTP {st} {reason}: Error Code {code} -> {err['when_en']}{br_suffix}")
    return lines or ["• No endpoint-specific exceptions (standard ERR_INTERNAL infrastructure error handling applies)."]


def _format_br_lines_en(fn, br_map):
    lines = []
    for br_id in fn.get("brs_detailed", []):
        desc = br_map.get(br_id)
        lines.append(f"• {br_id}: {desc}" if desc else f"• {br_id}")
    if fn.get("config_keys"):
        lines.append(f"• Configuration Parameters (SystemConfig / TermSetting): {', '.join(fn['config_keys'])}")
    return lines or ["• (Governed by general platform RBAC & integrity rules)"]


def _format_db_lines_en(fn, d, ov):
    tables = fn.get("tables") or []
    lines = [f"• Affected Tables (Model): {', '.join(tables) if tables else '(none)'}"]
    for item in ov.get("db", d.get("db", [])):
        lines.append(f"• {item}")
    return lines


def _format_notes_lines_en(fn, d, ov):
    integ = ", ".join(fn["integrations"]) if fn.get("integrations") else "Internal (SQL Server / Redis)"
    cfgs = ", ".join(fn["config_keys"]) if fn.get("config_keys") else "(none)"
    lines = [
        f"• Specification Author: {d['created_by']}",
        f"• Integrations / Dependencies: {integ}",
        f"• Configuration Keys: {cfgs}",
    ]
    if d.get("ai_call"):
        ai = d["ai_call"]
        fb = ov.get("ai_fallback", ai["fallback_vi"])
        lines.append(f"• Internal AI Service Call: {ai['endpoint']} (timeout: {ai['timeout_s']}s; fallback: {fb})")
    if fn.get("phase") == "PHASE2":
        lines.append("• Scope Status: Phase 2 extension (Could priority, excluded from MVP release per DOC-01).")
    else:
        lines.append("• Performance & SLA: Standard REST operations target < 500 ms p95; AI calls bounded by AI_CALL_TIMEOUT_SECONDS with graceful fallback.")
    return lines


def fill_fn_card_en(tbl, fn, d, ov, err_by_code, br_map, status_text="Approved for implementation"):
    # Enforce crisp black TNR 9.5pt labels on column 0/2 and fill content on column 1/3
    set_cell_text(tbl.rows[0].cells[0], "Function ID & Name:", bold=True, size=9.5, fill="ffe8e1")
    set_cell_text(tbl.rows[0].cells[1], f"{fn['id']}: {fn['name_en']}", bold=True, size=9.5, fill="ffe8e1")

    set_cell_text(tbl.rows[1].cells[0], "Created By:", bold=True, size=9.5)
    set_cell_text(tbl.rows[1].cells[1], d["created_by"], size=9.5)
    set_cell_text(tbl.rows[1].cells[2], "Date Created:", bold=True, size=9.5)
    set_cell_text(tbl.rows[1].cells[3], DOC_DATE, size=9.5)

    set_cell_text(tbl.rows[2].cells[0], "Reviewed By:", bold=True, size=9.5)
    set_cell_text(tbl.rows[2].cells[1], REVIEWER, size=9.5)
    set_cell_text(tbl.rows[2].cells[2], "Approval Status:", bold=True, size=9.5)
    set_cell_text(tbl.rows[2].cells[3], status_text, size=9.5)

    set_cell_text(tbl.rows[3].cells[0], "HTTP Method & Route:", bold=True, size=9.5)
    set_cell_text(tbl.rows[3].cells[1], _format_method_route(fn), bold=True, size=9.5)
    set_cell_text(tbl.rows[3].cells[2], "Module / Controller:", bold=True, size=9.5)
    set_cell_text(tbl.rows[3].cells[3], f"{fn['controller']} -> {fn['service']}", size=9.5)

    ucs = ", ".join(fn["use_cases"])
    if fn.get("biz_codes"):
        ucs = f"{ucs} ({', '.join(fn['biz_codes'])} | {fn['priority']})"
    else:
        ucs = f"{ucs} ({fn['priority']})"
    set_cell_text(tbl.rows[4].cells[0], "Authorization Role:", bold=True, size=9.5)
    set_cell_text(tbl.rows[4].cells[1], _format_roles(fn), size=9.5)
    set_cell_text(tbl.rows[4].cells[2], "Related Use Case:", bold=True, size=9.5)
    set_cell_text(tbl.rows[4].cells[3], ucs, size=9.5)

    set_cell_text(tbl.rows[5].cells[0], "Function Description:", bold=True, size=9.5)
    set_cell_lines(tbl.rows[5].cells[1], [d["description_en"]], size=9.5)

    set_cell_text(tbl.rows[6].cells[0], "Preconditions & Postconditions:", bold=True, size=9.5)
    pre_post = list(ov.get("preconditions", d.get("preconditions", []))) + list(ov.get("postconditions", d.get("postconditions", [])))
    set_cell_lines(tbl.rows[6].cells[1], pre_post, size=9.5)

    set_cell_text(tbl.rows[7].cells[0], "Input Parameters (Request DTO):", bold=True, size=9.5)
    set_cell_lines(tbl.rows[7].cells[1], _format_request_lines_en(fn, d, ov), size=9.5)

    set_cell_text(tbl.rows[8].cells[0], "Processing Logic (Internal Steps):", bold=True, size=9.5)
    steps = list(ov.get("steps_en_override", d.get("steps_en", [])))
    if d.get("ai_call"):
        ai = d["ai_call"]
        fb = ov.get("ai_fallback", ai["fallback_vi"])
        steps.append(f"Internal AI-Service Call: {ai['endpoint']} (timeout {ai['timeout_s']}s; fallback: {fb})")
    set_cell_lines(tbl.rows[8].cells[1], steps, size=9.5)

    set_cell_text(tbl.rows[9].cells[0], "Success Response (200/201 DTO):", bold=True, size=9.5)
    set_cell_lines(tbl.rows[9].cells[1], _format_success_lines_en(d, ov), size=9.5)

    set_cell_text(tbl.rows[10].cells[0], "Error Responses Matrix:", bold=True, size=9.5)
    set_cell_lines(tbl.rows[10].cells[1], _format_error_lines_en(d, err_by_code), size=9.5)

    set_cell_text(tbl.rows[11].cells[0], "Business Rules Applied:", bold=True, size=9.5)
    set_cell_lines(tbl.rows[11].cells[1], _format_br_lines_en(fn, br_map), size=9.5)

    set_cell_text(tbl.rows[12].cells[0], "Database Interaction:", bold=True, size=9.5)
    set_cell_lines(tbl.rows[12].cells[1], _format_db_lines_en(fn, d, ov), size=9.5)

    set_cell_text(tbl.rows[13].cells[0], "Notes & Performance Constraint:", bold=True, size=9.5)
    set_cell_lines(tbl.rows[13].cells[1], _format_notes_lines_en(fn, d, ov), size=9.5)

    for row in tbl.rows:
        K.set_row_flags(row, is_header=(row == tbl.rows[0]), cant_split=True)


# ------------------------------------------------------------------ Build Document
def build():
    fn_details = load_all_fn_details()
    br_map = load_br_map()
    err_by_code = {e["code"]: e for e in ERRORS}
    fn_by_id = {f["id"]: f for f in C.FUNCTIONS}
    scr_by_id = {s["id"]: s for s in C.SCREENS}

    # 1. Snapshot template parts before clearing body
    src = Document(TEMPLATE)
    sanitize_pgmar(src.element.body)
    src_body = list(src.element.body)
    tpl_tables = [copy.deepcopy(t._tbl) for t in src.tables]

    # Snapshot Cover Page P0..P21 and Section 0 sectPr (body[187])
    cover_els = [clone(src_body[i]) for i in range(0, 22)]
    sec0_sect_pr = clone(src_body[187].find(qn("w:pPr") + "/" + qn("w:sectPr")))
    toc_title_proto = clone(src_body[22])

    # 2. Open template & clear body (retains Section 1 trailing sectPr, styles, media rels & footers)
    doc = Document(TEMPLATE)
    sanitize_pgmar(doc.element.body)
    K.clear_body(doc)

    # ---------------------------------------------------------------- Cover Page (Section 0)
    from docx.text.paragraph import Paragraph
    for idx, p_el in enumerate(cover_els):
        insert_el(doc, p_el)
        p_obj = Paragraph(p_el, doc._body)
        if idx == 8:
            for r in list(p_obj.runs):
                r._element.getparent().remove(r._element)
            r = p_obj.add_run(E.PROJECT_NAME)
            K.set_run_font(r, "Times New Roman", 28, bold=True, color=BLACK)
        elif idx == 9:
            for r in list(p_obj.runs):
                r._element.getparent().remove(r._element)
            r = p_obj.add_run(E.DOC_TITLE)
            K.set_run_font(r, "Times New Roman", 22, bold=True, color=BLACK)
        elif idx in (12, 13, 14, 15):
            meta_txt = E.COVER_METADATA[idx - 12]
            for r in list(p_obj.runs):
                r._element.getparent().remove(r._element)
            r = p_obj.add_run(meta_txt)
            K.set_run_font(r, "Times New Roman", 12, bold=(idx == 12), color=BLACK)
    add_page_break(doc)

    # ---------------------------------------------------------------- Table of Contents (Section 0)
    insert_el(doc, toc_title_proto)
    toc_entries = [
        ("I. Overview", 0, True),
        ("1. Introduction", 1, False),
        ("2. Business Main Flows", 1, False),
        ("3. Business Rules", 1, False),
        ("4. Use Cases", 1, False),
        ("5. System Functions", 1, False),
        ("II. System High Level Design", 0, True),
        ("1. Conceptual Entity Relationship Diagram", 1, False),
        ("2. Logical Entity Relationship Diagram", 1, False),
        ("3. Database Design", 1, False),
        ("III. Functional Requirements", 0, True),
    ]
    for mod in E.MODULE_META_EN:
        toc_entries.append((mod["title"], 1, False))
        toc_entries.append(("a. Screen Specifications & Mockups", 2, False))
        toc_entries.append(("b. Backend Technical Specifications", 2, False))
    toc_entries.append((E.PHASE2_META_EN["title"], 1, False))
    toc_entries.append(("Appendix A: Open Issues & Missing Artifacts to Supplement", 0, True))

    for title, indent_lvl, is_bold in toc_entries:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25 * indent_lvl)
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(title)
        K.set_run_font(r, "Times New Roman", 11 if indent_lvl == 0 else 10, bold=is_bold, color=BLACK)

    # End Section 0 with sanitized Section 0 sectPr (A4 portrait, top=1132, left=1417, right=1416)
    p_sec0 = doc.add_paragraph()
    pPr = p_sec0._element.get_or_add_pPr()
    pPr.append(sec0_sect_pr)

    # ---------------------------------------------------------------- Section I: Overview
    add_heading(doc, "I. Overview", 1)
    add_heading(doc, "1. Introduction", 2)

    add_heading(doc, "1.1. High-Level Product Overview", 4)
    add_body_p(doc, E.INTRO_OVERVIEW)

    add_heading(doc, "1.2. Operating Environment", 4)
    for item in E.OPERATING_ENV:
        head, rest = item.split(": ", 1)
        add_bullet_p(doc, head, rest)
    add_figure(doc, "system_arch.png", "Figure 1.1: SmartOJT System Architecture (6-Layer Topology)")

    add_heading(doc, "1.3. User Classes & Characteristics", 4)
    add_body_p(doc, E.USER_CLASSES_INTRO)
    t0, p0 = prepare_cloned_table(doc, tpl_tables[0], row_data_idx=1,
                                  header_texts=["User Role", "System Code", "Authority & Interaction Scope"])
    for role_name, sys_code, scope in E.USER_CLASSES_ROWS:
        r = append_row(t0, p0)
        set_cell_text(r.cells[0], role_name, bold=True, size=9.5)
        set_cell_text(r.cells[1], sys_code, bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[2], scope, size=9.5)

    add_heading(doc, "1.4. Assumptions, Dependencies & Constraints", 4)
    for item in E.ASSUMPTIONS_CONSTRAINTS:
        head, rest = item.split(": ", 1)
        add_bullet_p(doc, head, rest)

    add_heading(doc, "1.5. System Context Diagram (DFD Level 0)", 4)
    add_body_p(doc, E.CONTEXT_DESC)
    add_figure(doc, "context.png", "Figure 1.2: SmartOJT System Context Diagram (DFD Level 0)")
    t1, p1 = prepare_cloned_table(doc, tpl_tables[1], row_data_idx=1,
                                  header_texts=["EE Code", "External Entity", "Inflow Data (to System)", "Outflow Data (from System)"])
    for code, name, inflow, outflow in E.EXTERNAL_ENTITIES_ROWS:
        r = append_row(t1, p1)
        set_cell_text(r.cells[0], code, bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[1], name, bold=True, size=9.5)
        set_cell_text(r.cells[2], inflow, size=9.5)
        set_cell_text(r.cells[3], outflow, size=9.5)

    # ---- I.2 Business Main Flows
    add_heading(doc, "2. Business Main Flows", 2)
    add_body_p(doc, E.MAIN_FLOWS_INTRO)
    for fl in E.MAIN_FLOWS:
        add_heading(doc, fl["title"], 4)
        add_figure(doc, fl["image"], fl["caption"])
        add_bullet_p(doc, "Business Objective & Scope", fl["objective"])
        add_bullet_p(doc, "Responsibility Allocation (4 UML 2.0 Swimlanes)", fl["lanes"])
        add_bullet_p(doc, "Step-by-Step Execution", fl["steps"])
        add_bullet_p(doc, "Business Rules & Prerequisites", fl["rules"])
        add_bullet_p(doc, "Exception Handling & Edge Cases", fl["exceptions"])

    # ---- I.3 Business Rules (78 BRs)
    add_heading(doc, "3. Business Rules", 2)
    add_body_p(
        doc,
        "SmartOJT enforces 78 granular Business Rules grouped across 6 functional subsystems (synchronized 1:1 with "
        "01. Business Rules.docx). All quantitative thresholds and state transitions trace to SystemConfig, TermSetting "
        "(Appendix A), and the entity state machines (Appendix B).",
    )
    t2, p2 = prepare_cloned_table(doc, tpl_tables[2], row_data_idx=2,
                                  header_texts=["Business Rule ID", "Business Rule Description"])
    proto_sub_hdr = clone(Document(TEMPLATE).tables[2].rows[1]._tr)
    for sub_idx, (_vi_title, rows) in enumerate(G01.SUBSYSTEMS):
        sub_tr = clone(proto_sub_hdr)
        t2._tbl.append(sub_tr)
        sub_row = _Row(sub_tr, t2)
        K.set_row_flags(sub_row, is_header=False, cant_split=True)
        set_cell_text(sub_row.cells[0], E.BR_SUBSYSTEMS_EN[sub_idx], bold=True, size=9.5, fill="e7e6e6")
        for br_row in rows:
            br_id = br_row[0]
            r = append_row(t2, p2)
            set_cell_text(r.cells[0], br_id, bold=True, size=9.5)
            set_cell_text(r.cells[1], E.BR_DESCRIPTIONS_EN[br_id], size=9.5)

    # ---- I.4 Use Cases (42 UCs)
    add_heading(doc, "4. Use Cases", 2)
    add_heading(doc, "4.1. Use Case Diagram", 4)
    add_figure(doc, "use_case.png", "Figure 1.7: SmartOJT Use Case Diagram (42 Use Cases)")
    add_heading(doc, "4.2. Descriptions", 4)
    add_body_p(
        doc,
        "Table 1.3 catalogs all 42 Use Cases of SmartOJT (41 MVP Use Cases: 32 Must, 9 Should; plus 1 Phase 2 Could "
        "Use Case UC-26; UC-16 omitted per DOC-09). Primary actors comprise User (abstract), Student, Recruiter, "
        "Admin, and Scheduler.",
    )
    t3, p3 = prepare_cloned_table(doc, tpl_tables[3], row_data_idx=1,
                                  header_texts=["ID", "Feature", "Use Case", "Use Case Description"])
    for uc in C.USE_CASES:
        uc_id = uc["id"]
        uc_d = data_uc.UC_DETAILS[uc_id]
        name_txt = uc["name_en"] + (" [Phase 2 - Could]" if uc["phase"] == "PHASE2" else f" [{uc['priority']}]")
        r = append_row(t3, p3)
        set_cell_text(r.cells[0], uc_id, bold=True, size=9.5)
        set_cell_text(r.cells[1], uc["group"], bold=True, size=9.5)
        set_cell_text(r.cells[2], name_txt, bold=True, size=9.5)
        set_cell_text(r.cells[3], uc_d["description_en"], size=9.5)

    # ---- I.5 System Functions
    add_heading(doc, "5. System Functions", 2)
    add_heading(doc, "5.1. Screen Flow", 4)
    add_body_p(
        doc,
        "The React SPA organizes 32 screens (SCR-01 through SCR-32) behind role-based route guards: PublicOnly "
        "(SCR-01 Login, SCR-14 Organization Registration), RequireAuth with mandatory FEID password-change redirect "
        "(SCR-02), Student Portal (SCR-03..SCR-13), Recruiter Portal (SCR-15..SCR-21), and Admin Portal (SCR-22..SCR-32).",
    )
    add_body_p(doc, "[Screen flow diagram will be added after UI implementation]", italic=True,
               align=WD_PARAGRAPH_ALIGNMENT.CENTER, sb=6, sa=2)
    add_body_p(doc, "Figure 1.8: Screen Flow Diagram — SmartOJT (32 Screens, SCR-01 through SCR-32) [Pending UI Implementation]",
               italic=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER, sb=1, sa=6)

    add_heading(doc, "5.2. Screen Details", 4)
    t4, p4 = prepare_cloned_table(doc, tpl_tables[4], row_data_idx=1,
                                  header_texts=["#", "Feature", "Screen", "Description"])
    for idx, scr in enumerate(C.SCREENS, 1):
        r = append_row(t4, p4)
        set_cell_text(r.cells[0], str(idx), bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[1], scr["feature"].title(), bold=True, size=9.5)
        set_cell_text(r.cells[2], f"{scr['id']}: {scr['name']}", bold=True, size=9.5)
        set_cell_text(r.cells[3], E.SCREEN_DESC_EN[scr["id"]], size=9.5)

    add_heading(doc, "5.3. User Authorization", 4)
    add_body_p(doc, E.ROLE_SCOPE_EN["intro"])
    t5, p5 = prepare_cloned_table(doc, tpl_tables[5], row_data_idx=1,
                                  header_texts=["Screen / Functional Activity", "Public", "Student", "Recruiter", "Admin"])
    for scr in C.SCREENS:
        g = scr["guard"]
        r = append_row(t5, p5)
        set_cell_text(r.cells[0], f"{scr['id']}: {scr['name']} ({scr['route']})", size=9.5)
        set_cell_text(r.cells[1], "X" if g == "PUBLIC" else "", bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[2], "X" if g in ("STUDENT", "AUTHENTICATED") else "", bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[3], "X" if g == "RECRUITER" else "", bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[4], "X" if g == "ADMIN" else "", bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)

    add_body_p(doc, "Operational scopes and security boundaries across the four access tiers:", sb=4, sa=2)
    for role_bullet in E.ROLE_SCOPE_EN["roles"]:
        head, rest = role_bullet.split(": ", 1)
        add_bullet_p(doc, head, rest)
    add_body_p(doc, E.ROLE_SCOPE_EN["security_note"], sb=4, sa=6)

    add_heading(doc, "5.4. Non-Screen Functions", 4)
    t6, p6 = prepare_cloned_table(doc, tpl_tables[6], row_data_idx=1,
                                  header_texts=["#", "Feature", "System Function", "Description"])
    for num, feat, fn_lbl, desc in E.NON_SCREEN_ROWS_EN:
        r = append_row(t6, p6)
        set_cell_text(r.cells[0], num, bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[1], feat, bold=True, size=9.5)
        set_cell_text(r.cells[2], fn_lbl, bold=True, size=9.5)
        set_cell_text(r.cells[3], desc, size=9.5)

    # ---------------------------------------------------------------- Section II: High Level Design
    add_heading(doc, "II. System High Level Design", 1)

    add_heading(doc, "1. Conceptual Entity Relationship Diagram", 2)
    add_body_p(doc, E.DESIGN_PROSE["conceptual_intro"])
    add_figure(doc, "conceptual_erd.png", "Figure 2.1: SmartOJT Conceptual Entity Relationship Diagram (23 Entities — Pure Crow's Foot Notation)")

    add_heading(doc, "2. Logical Entity Relationship Diagram", 2)
    add_body_p(doc, E.DESIGN_PROSE["logical_intro"])
    add_figure(doc, "logical_erd.png", "Figure 2.2: SmartOJT Logical Entity Relationship Diagram (28 Tables — 3NF Standard)")

    add_heading(doc, "3. Database Design", 2)
    add_heading(doc, "a. Database Schema", 3)
    add_body_p(doc, E.DESIGN_PROSE["schema_intro"])
    add_figure(doc, "logical_erd.png", "Figure 2.3: SmartOJT Relational Schema Reference (28 Physical Tables on SQL Server 2022)")
    add_body_p(doc, "[Physical DDL diagram will be generated from EF Core migrations]", italic=True,
               align=WD_PARAGRAPH_ALIGNMENT.CENTER, sb=1, sa=6)

    add_heading(doc, "b. Table Descriptions", 3)
    add_body_p(doc, E.DESIGN_PROSE["tables_intro"])
    t7, p7 = prepare_cloned_table(doc, tpl_tables[7], row_data_idx=1,
                                  header_texts=["No", "Table Name", "Description (Storage Purpose, Primary Keys, Foreign Keys)"])
    for idx, tbl_obj in enumerate(M.TABLES, 1):
        r = append_row(t7, p7)
        set_cell_text(r.cells[0], f"{idx:02d}", bold=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER)
        set_cell_text(r.cells[1], tbl_obj.name, bold=True, size=9.5)
        set_cell_text(r.cells[2], E.TABLE_DESC_EN[tbl_obj.name], size=9.5)

    # ---------------------------------------------------------------- Section III: Functional Requirements
    add_heading(doc, "III. Functional Requirements", 1)
    add_body_p(
        doc,
        "Section III specifies all Functional Requirements across 11 MVP modules (Sections 3.1 through 3.11, covering "
        "32 Frontend Screens SCR-01..SCR-32 and 90 MVP Backend Functions) plus Section 3.12 (Phase 2 Extensions, "
        "covering UC-26 / FN-AI-11). Each Backend Function follows the 14-row x 4-column Karl Wiegers technical template.",
    )

    fig_counter = 1
    for mod_meta in E.MODULE_META_EN:
        mod_id = mod_meta["id"]
        add_heading(doc, mod_meta["title"], 2)
        add_body_p(doc, mod_meta["intro"])

        add_heading(doc, "a. Screen Specifications & Mockups", 3)
        if mod_meta["screens"]:
            for scr_id in mod_meta["screens"]:
                scr = scr_by_id[scr_id]
                add_bullet_p(doc, f"{scr_id}: {scr['name']} ({scr['route']})", E.SCREEN_DESC_EN[scr_id])
                add_body_p(doc, f"[Screen mockup will be added after UI implementation — {scr_id}]",
                           italic=True, align=WD_PARAGRAPH_ALIGNMENT.CENTER, sb=3, sa=1)
                add_body_p(doc, f"Figure 3.{fig_counter}: Screen Mockup — {scr_id} ({scr['name']}) [Pending UI Implementation]",
                           italic=True, size=9.5, align=WD_PARAGRAPH_ALIGNMENT.CENTER, sb=0, sa=4)
                fig_counter += 1
        else:
            add_body_p(
                doc,
                "No standalone UI screens are assigned to Background Jobs (SYS); automated outcomes and alerts surface "
                "through the Notification Center (SCR-13) and Admin Executive Dashboard (SCR-22).",
            )

        add_heading(doc, "b. Backend Technical Specifications (Karl Wiegers Standard)", 4)
        mod_fns = [f for f in C.FUNCTIONS if f["module"] == mod_id and f["phase"] == "MVP"]
        for fn in mod_fns:
            fid = fn["id"]
            d = fn_details[fid]
            ov = E.FN_EN[fid]
            tbl = K.clone_table(doc, tpl_tables[8])
            ensure_table_borders(tbl)
            fill_fn_card_en(tbl, fn, d, ov, err_by_code, br_map, status_text="Approved for implementation")
            add_body_p(doc, "", sb=0, sa=4)

    # ---- III.12 Phase 2 Extensions
    add_heading(doc, E.PHASE2_META_EN["title"], 2)
    add_body_p(doc, E.PHASE2_META_EN["intro"])
    p2_fn = fn_by_id["FN-AI-11"]
    tbl_p2 = K.clone_table(doc, tpl_tables[8])
    ensure_table_borders(tbl_p2)
    fill_fn_card_en(tbl_p2, p2_fn, fn_details["FN-AI-11"], E.FN_EN["FN-AI-11"],
                    err_by_code, br_map, status_text="Deferred to Phase 2 (Could)")

    # ---------------------------------------------------------------- Appendix A
    add_heading(doc, "Appendix A: Open Issues & Missing Artifacts to Supplement", 1)

    add_heading(doc, "A.1. Open Issues Requiring Stakeholder Confirmation", 2)
    t_oi, p_oi = prepare_cloned_table(doc, tpl_tables[0], row_data_idx=1,
                                      header_texts=["Issue ID", "Open Question & Decision Context", "Source Reference"])
    for oi_id, ctx, src_ref in E.APPENDIX_A_OPEN_ISSUES:
        r = append_row(t_oi, p_oi)
        set_cell_text(r.cells[0], oi_id, bold=True, size=9.5)
        set_cell_text(r.cells[1], ctx, size=9.5)
        set_cell_text(r.cells[2], src_ref, size=9.5)

    add_heading(doc, "A.2. Missing UI Mockups & Diagrams to Supplement", 2)
    t_ma, p_ma = prepare_cloned_table(doc, tpl_tables[0], row_data_idx=1,
                                      header_texts=["Section", "Missing Artifact", "Placeholder / Follow-Up Action"])
    for sec, art, note in E.APPENDIX_A_MISSING_ARTIFACTS:
        r = append_row(t_ma, p_ma)
        set_cell_text(r.cells[0], sec, bold=True, size=9.5)
        set_cell_text(r.cells[1], art, bold=True, size=9.5)
        set_cell_text(r.cells[2], note, size=9.5)
    for scr in C.SCREENS:
        r = append_row(t_ma, p_ma)
        set_cell_text(r.cells[0], f"Section III ({scr['id']})", bold=True, size=9.5)
        set_cell_text(r.cells[1], f"UI Mockup Screenshot — {scr['id']}: {scr['name']}", size=9.5)
        set_cell_text(r.cells[2], f"Placeholder inserted: [Screen mockup will be added after UI implementation — {scr['id']}]", size=9.5)

    # Final margin sanitization safety pass and save
    sanitize_pgmar(doc.element.body)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print(f"Generated: {OUT}")


if __name__ == "__main__":
    build()
