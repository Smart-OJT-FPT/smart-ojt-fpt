#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_07_08_api.py - sinh dong thoi docs/07. API Specification.docx va docs/08. OpenAPI Specification.yaml
tu cung mot nguon su that master_spec/ (catalog, errors, data_fn_*), appendix_data_01 va generate_01_business_rules.

Cach dung:
  python3 "plan/8. Docs Generators/generate_07_08_api.py"
"""
import collections
import copy
import importlib
import json
import os
import re
import sys

import yaml
from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT as AL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt
from docx.table import Table, _Row

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import docx_kit as K  # noqa: E402
from master_spec import catalog as C  # noqa: E402
from master_spec.errors import ERRORS  # noqa: E402
from master_spec import shared  # noqa: E402

TEMPLATE_07 = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/07. API Specification.docx"
OUT_07 = os.path.join(ROOT, "docs", "07. API Specification.docx")
OUT_08 = os.path.join(ROOT, "docs", "08. OpenAPI Specification.yaml")

MODULE_DATA_NAMES = ["auth", "prof", "org", "post", "app", "int", "ofr", "ai", "noti", "sys", "adm"]

HTTP_REASONS = {
    101: "Switching Protocols",
    200: "OK",
    201: "Created",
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

TEAM_ROLES = {
    "Nguyễn Văn Minh Tâm": "Tech Lead & Business Analyst",
    "Nguyễn Lê Kỳ Thư": "SRS & Backend Lead",
    "Nguyễn Ngọc Anh": "AI & Data Specialist",
    "Quách Thế Dương": "UI & Integration Specialist",
}
TEAM_ORDER = [
    "Nguyễn Văn Minh Tâm",
    "Nguyễn Lê Kỳ Thư",
    "Nguyễn Ngọc Anh",
    "Quách Thế Dương",
]


class NoAliasSafeDumper(yaml.SafeDumper):
    """PyYAML dumper tat YAML anchors/aliases de file OpenAPI sach va de sinh ma."""

    def ignore_aliases(self, data):
        return True


def load_all_fn_details():
    details = {}
    for mod_name in MODULE_DATA_NAMES:
        mod = importlib.import_module("master_spec.data_fn_%s" % mod_name)
        details.update(mod.FN_DETAILS)
    missing = [f["id"] for f in C.FUNCTIONS if f["id"] not in details]
    if missing:
        raise RuntimeError("Thieu chi tiet FN trong data_fn_*: %s" % missing)
    return details


def load_br_definitions():
    """Doc dinh nghia BR chi tiet (78 ma BR-XXX-NNN) tu generate_01_business_rules.SUBSYSTEMS."""
    mod = shared._load(os.path.join(HERE, "generate_01_business_rules.py"), "_ojt_gen01_for_api")
    br_map = {}
    for _title, rows in mod.SUBSYSTEMS:
        for r in rows:
            br_map[r[0]] = r[1]
    return br_map


def load_config_defaults():
    """Doc gia tri mac dinh tham so tu Phụ lục A (appendix_data_01.APPX_A)."""
    appx = shared.appendix()
    return {r[0]: (r[1], r[2], r[3]) for r in appx.APPX_A}


def short_text(text, max_len=200):
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


# ------------------------------------------------------------------ XML / Docx helpers
def clone(el):
    return copy.deepcopy(el)


def runs_of(p_el):
    return [r for r in p_el.findall(qn("w:r")) if r.find(qn("w:t")) is not None]


def fill_p(proto, texts, keep_next=None):
    el = clone(proto)
    rs = runs_of(el)
    if not rs:
        return el
    while len(rs) < len(texts):
        n = clone(rs[-1])
        rs[-1].addnext(n)
        rs.append(n)
    for i, r in enumerate(rs):
        if i < len(texts):
            t = r.find(qn("w:t"))
            t.text = texts[i]
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        else:
            el.remove(r)
    if keep_next is not None:
        ppr = el.find(qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr")
            el.insert(0, ppr)
        kn = ppr.find(qn("w:keepNext"))
        if keep_next and kn is None:
            ppr.append(OxmlElement("w:keepNext"))
        elif not keep_next and kn is not None:
            ppr.remove(kn)
    return el


def fill_code_p(proto, code_text):
    """Dien van ban code nhieu dong vao doan mau Consolas (dung <w:br/> nhu mau 07)."""
    el = clone(proto)
    for r in list(el.findall(qn("w:r"))):
        el.remove(r)
    lines = code_text.splitlines()
    r = OxmlElement("w:r")
    rPr = parse_xml(
        '<w:rPr %s><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas" w:eastAsia="Consolas"/>'
        '<w:b/><w:color w:val="000000"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>' % nsdecls("w")
    )
    r.append(rPr)
    for idx, line in enumerate(lines):
        t = OxmlElement("w:t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = line
        r.append(t)
        if idx < len(lines) - 1:
            r.append(OxmlElement("w:br"))
    el.append(r)
    return el


def set_cell_text(cell, text, font="Times New Roman", size=10, bold=False, italic=False, align=None):
    """Ghi noi dung 1 dong vao o, giu nguyen width/shading/margin cua o mau."""
    ps = cell.paragraphs
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)
    p = ps[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    if align is not None:
        p.alignment = align
    if text:
        run = p.add_run(text)
        K.set_run_font(run, font, size, bold=bold, italic=italic)


def set_cell_lines(cell, lines):
    """Ghi nhieu doan van vao o. Moi phan tu trong lines co the la:
       - str -> TNR 10 thuong
       - (text, is_code, bold) -> Consolas 8.5 neu is_code=True, nguoc lai TNR 10.
    """
    ps = cell.paragraphs
    first_p = ps[0]
    first_pPr = clone(first_p._p.find(qn("w:pPr"))) if first_p._p.find(qn("w:pPr")) is not None else None
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)
    for r in list(first_p.runs):
        r._r.getparent().remove(r._r)

    if not lines:
        lines = ["—"]

    for idx, item in enumerate(lines):
        if isinstance(item, str):
            text, is_code, bold = item, False, False
        else:
            text, is_code, bold = item
        if idx == 0:
            p = first_p
        else:
            p = cell.add_paragraph()
            if first_pPr is not None:
                cur_pPr = p._p.find(qn("w:pPr"))
                if cur_pPr is not None:
                    p._p.remove(cur_pPr)
                p._p.insert(0, clone(first_pPr))
        font_name = "Consolas" if is_code else "Times New Roman"
        font_size = 8.5 if is_code else 10
        run = p.add_run(text)
        K.set_run_font(run, font_name, font_size, bold=bold)


def reset_table_data_rows(tbl, proto_row_indices):
    t_el = tbl._tbl
    trs = t_el.findall(qn("w:tr"))
    protos = [clone(trs[i]) for i in proto_row_indices]
    for tr in trs[1:]:
        t_el.remove(tr)
    return protos


def append_table_row(tbl, proto_tr, cell_values):
    t_el = tbl._tbl
    tr = clone(proto_tr)
    t_el.append(tr)
    row = _Row(tr, tbl)
    for c, val in zip(row.cells, cell_values):
        set_cell_text(c, val)
    return row


def unique_row_cells(row):
    """Tra ve cac o khong bi gop ngang theo thu tu trai -> phai."""
    seen = set()
    out = []
    for c in row.cells:
        if id(c._tc) not in seen:
            seen.add(id(c._tc))
            out.append(c)
    return out


# ------------------------------------------------------------------ Formatters cho the FN trong 07
def format_role_label(roles):
    if roles == ["PUBLIC"]:
        return "Public (không yêu cầu JWT)"
    if len(roles) == 3:
        return "Bearer JWT (STUDENT, RECRUITER, ADMIN)"
    return "Bearer JWT (%s)" % ", ".join(roles)


def format_input_lines(fn, det):
    req = det["request"]
    if not req:
        return ["Không có tham số đầu vào (Path / Query / Body)."]
    lines = []
    ct = req.get("content_type")
    params = req.get("params") or []
    body = req.get("body") or []
    example = req.get("example")
    if body:
        lines.append(("Format: %s" % (ct or "application/json"), False, True))
    else:
        lines.append(("Format: Không có Request Body (Path / Query / Header)", False, True))

    if params:
        lines.append(("A. Tham số URL / Header:", False, True))
        for idx, p in enumerate(params, 1):
            req_tag = "[REQUIRED]" if p.get("required") else "[OPTIONAL]"
            rule = p.get("rule") or ""
            desc = p.get("desc") or ""
            tail = (rule + ". " + desc).strip() if rule else desc
            lines.append("%d. %s (%s, %s, %s): %s" % (idx, p["name"], p["type"], p["in"], req_tag, tail))

    if body:
        lines.append(("B. Thân yêu cầu (Request Body):", False, True))
        for idx, b in enumerate(body, 1):
            req_tag = "[REQUIRED]" if b.get("required") else "[OPTIONAL]"
            rule = b.get("rule") or ""
            desc = b.get("desc") or ""
            tail = (rule + ". " + desc).strip() if rule else desc
            lines.append("%d. %s (%s, body, %s): %s" % (idx, b["name"], b["type"], req_tag, tail))

    if example is not None:
        lines.append(("Ví dụ Request Payload (JSON):", False, True))
        for json_line in json.dumps(example, ensure_ascii=False, indent=2).splitlines():
            lines.append((json_line, True, False))
    elif not params and not body:
        lines.append("Không yêu cầu tham số bổ sung.")
    return lines


def format_success_lines(det):
    suc = det["success"]
    status = suc["status"]
    reason = HTTP_REASONS.get(status, "")
    lines = [("Mã phản hồi: HTTP %d %s" % (status, reason), False, True)]
    lines.append(("Cấu trúc Response Body (Unified Envelope):", False, True))
    envelope = {
        "statusCode": status,
        "message": suc["message_vi"],
        "data": suc["data_example"],
    }
    for json_line in json.dumps(envelope, ensure_ascii=False, indent=2).splitlines():
        lines.append((json_line, True, False))
    fields = suc.get("data_fields") or []
    if fields:
        lines.append(("Trường dữ liệu chính trong data:", False, True))
        for df in fields:
            lines.append("• %s (%s): %s" % (df["name"], df["type"], df["desc"]))
    return lines


def format_error_lines(det, err_by_code):
    lines = []
    seen_codes = set()
    for er in det["errors"]:
        code = er["code"]
        seen_codes.add(code)
        info = err_by_code[code]
        st = info["http_status"]
        reason = HTTP_REASONS.get(st, "")
        lines.append("• HTTP %d %s: Mã lỗi %s -> %s" % (st, reason, code, er["when_vi"]))
    if "ERR_INTERNAL" not in seen_codes:
        lines.append("• HTTP 500 Internal Server Error: Mã lỗi ERR_INTERNAL -> Lỗi hệ thống chưa lường trước (middleware ExceptionHandling).")
    return lines


def format_br_lines(fn, br_map):
    lines = []
    for br_id in fn["brs_detailed"]:
        desc = br_map.get(br_id, "")
        if desc:
            lines.append("• %s: %s" % (br_id, short_text(desc, 190)))
        else:
            lines.append("• %s" % br_id)
    if not lines:
        lines.append("• (Không có quy tắc riêng; tuân thủ BR chung về xác thực và toàn vẹn dữ liệu).")
    return lines


def format_db_lines(fn, det):
    lines = []
    for item in det["db"]:
        lines.append("• %s" % item)
    if det.get("ai_call"):
        ai = det["ai_call"]
        lines.append("• AI-Service: %s (timeout %ss; fallback: %s)" % (ai["endpoint"], ai["timeout_s"], ai["fallback_vi"]))
    if fn.get("integrations"):
        lines.append("• Dịch vụ tích hợp: %s" % ", ".join(fn["integrations"]))
    return lines


def format_sla_lines(fn, det, cfg_defaults):
    lines = []
    if fn["http_method"] == "WS":
        sla = "Bắt tay WebSocket <= 500 ms; độ trễ đẩy thông báo <= 2 giây."
    elif fn["module"] == "AI" or det.get("ai_call"):
        ai_to = cfg_defaults.get("AI_CALL_TIMEOUT_SECONDS", ("", "", "15"))[2]
        sla = "Ngưỡng timeout gọi AI-Service: %s giây (hoặc theo cấu hình); trả fallback khi quá hạn." % ai_to
    elif fn["http_method"] in ("POST", "PUT", "PATCH", "DELETE"):
        sla = "Thời gian phản hồi <= 800 ms (p95); giao dịch SQL Server đảm bảo ACID."
    else:
        sla = "Thời gian phản hồi <= 500 ms (p95); truy vấn có chỉ mục."
    lines.append(sla)
    if fn["config_keys"]:
        cfg_txt = ", ".join("%s (mặc định: %s)" % (k, cfg_defaults[k][2]) if k in cfg_defaults else k for k in fn["config_keys"])
        lines.append("Tham số cấu hình liên quan: %s." % cfg_txt)
    lines.append("Nguồn gốc: %s (%s). Approval Status: Approved (02/12/2026)." % (det["created_by"], TEAM_ROLES[det["created_by"]]))
    return lines


# ------------------------------------------------------------------ Build 07. API Specification.docx
def build_docx(fn_details, br_map, cfg_defaults):
    snap = Document(TEMPLATE_07)
    body = list(snap.element.body)
    P = lambda i: body[i]

    proto = {
        "cover": [clone(P(i)) for i in range(0, 13)],
        "pb1": clone(P(13)),
        "rev_h": clone(P(14)),
        "team_h": clone(P(16)),
        "pb2": clone(P(18)),
        "phan": clone(P(19)),
        "lead": clone(P(20)),
        "bullet": clone(P(21)),
        "h2": clone(P(26)),
        "code": clone(P(28)),
        "bold_note": clone(P(29)),
        "bullet_kv": clone(P(31)),
        "fn_title": clone(P(50)),
        "spacer": clone(P(52)),
        "p2_h": clone(P(306)),
    }

    tables = K.snapshot_tables(TEMPLATE_07)
    T_rev = tables[0]
    T_team = tables[1]
    T_blank = tables[2]
    T_card = tables[6]
    T_phase2 = tables[85]
    T_err = tables[86]
    T_sign = tables[87]

    doc = K.open_template(TEMPLATE_07)
    sect = doc.element.body.find(qn("w:sectPr"))

    def emit(el):
        sect.addprevious(el)
        return el

    def emit_tbl(tbl_xml):
        t_el = clone(tbl_xml)
        emit(t_el)
        return Table(t_el, doc._body)

    # Counts
    http_ws_fns = [f for f in C.FUNCTIONS if f["http_method"] != "JOB"]
    mvp_http_fns = [f for f in http_ws_fns if f["phase"] == "MVP" and f["http_method"] != "WS"]
    ws_fns = [f for f in http_ws_fns if f["http_method"] == "WS"]
    phase2_fns = [f for f in http_ws_fns if f["phase"] == "PHASE2"]
    job_fns = [f for f in C.FUNCTIONS if f["http_method"] == "JOB"]

    # ---- Trang bia
    cover_texts = [
        ["RESTful API Specification and Contract Engineering Guide"],
        ["for"],
        [""],
        ["SmartOJT — AI-Powered OJT Application & "],
        ["Placement Confirmation System, Release "],
        ["1.0"],
        ["Version 1.0 (Approved for implementation) — Tài liệu Quy chuẩn Thiết kế & Đặc tả Hợp đồng API"],
        ["Dự án: SmartOJT — Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI (Đề tài 05)"],
        ["Môn học: AI Modern — Fall 2026 | Nhóm: Nhóm 2 · VETERAN"],
        ["Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)"],
        ["Ban Thẩm định Kỹ thuật: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương"],
        ["Căn cứ tiêu chuẩn: Karl Wiegers (Process Impact), OpenAPI 3.0.3, RESTful API & ISO/IEC/IEEE 29148:2018"],
        ["December 2, 2026"],
    ]
    for p_el, tx in zip(proto["cover"], cover_texts):
        if tx == [""]:
            emit(clone(p_el))
        else:
            emit(fill_p(p_el, tx))
    emit(clone(proto["pb1"]))

    # ---- Revision History
    emit(fill_p(proto["rev_h"], ["Revision History"]))
    rt = emit_tbl(T_rev)
    r_protos = reset_table_data_rows(rt, [1])
    rev_rows = [
        (
            "Nguyễn Văn Minh Tâm",
            "02/12/2026",
            "Khởi tạo đặc tả hợp đồng API và OpenAPI 3.0.3 đồng bộ 100%% từ master_spec (%d hàm HTTP MVP, %d SignalR Hub, %d Phase 2), %d bảng dữ liệu (model_data.py) và %d mã lỗi."
            % (len(mvp_http_fns), len(ws_fns), len(phase2_fns), len(shared.table_columns()), len(ERRORS)),
            "1.0",
        ),
    ]
    for rd in rev_rows:
        append_table_row(rt, r_protos[0], rd)

    # ---- Team API Responsibility Matrix
    emit(fill_p(proto["team_h"], ["Bảng Phân Công Trách Nhiệm Kỹ Thuật API (Team API Responsibility Matrix)"]))
    tt = emit_tbl(T_team)
    t_protos = reset_table_data_rows(tt, [1])
    by_author = collections.defaultdict(list)
    for f in http_ws_fns:
        by_author[fn_details[f["id"]]["created_by"]].append(f)
    for member in TEAM_ORDER:
        fns_m = by_author.get(member, [])
        mods_m = sorted({f["module"] for f in fns_m}, key=lambda m: [x["id"] for x in C.MODULES].index(m))
        desc_m = "%d endpoint HTTP/WS thuộc các phân hệ %s; đã tổng hợp & chuẩn hóa đồng bộ với OpenAPI 3.0.3." % (
            len(fns_m),
            ", ".join(mods_m),
        )
        append_table_row(tt, t_protos[0], (member, TEAM_ROLES[member], desc_m))

    emit(clone(proto["pb2"]))

    # ---- PHẦN 1
    emit(fill_p(proto["phan"], ["PHẦN 1: TỔNG QUAN VÀ PHƯƠNG PHÁP LUẬN THIẾT KẾ API"]))
    emit(fill_p(proto["lead"], [
        "Tài liệu này là Hợp đồng Kỹ thuật Duy nhất (Single Source of Truth) cho toàn bộ tầng giao tiếp API của hệ thống SmartOJT, "
        "được sinh đồng thời cùng tệp 08. OpenAPI Specification.yaml từ cùng một nguồn master_spec/."
    ]))
    emit(fill_p(proto["bullet"], [
        "1. Triết lý API Design-First:",
        " Thiết kế và thẩm định hợp đồng OpenAPI 3.0.3 trước khi triển khai ASP.NET Core 8 Web API (Backend), React 18 TypeScript (Frontend) và FastAPI (AI-Service). Mọi route, DTO và mã lỗi trong tài liệu này khớp 1:1 với 08. OpenAPI Specification.yaml.",
    ]))
    emit(fill_p(proto["bullet"], [
        "2. Chuẩn Karl Wiegers (Process Impact):",
        " Áp dụng mô hình truy xuất hai chiều chặt chẽ: Use Case (02. Use Case Specification.docx) -> Function Backend (03. Functional Requirements.docx) -> API Endpoint (07 & 08) -> Lược đồ dữ liệu 28 bảng (06. Logical Data Model Specification.docx) và 78 Business Rules (01. Business Rules.docx).",
    ]))
    emit(fill_p(proto["bullet"], [
        "3. Tiêu chuẩn Học thuật & Kiểm định Tự động:",
        " Mỗi endpoint được đặc tả bằng thẻ chuẩn 12 dòng x 4 cột, không sử dụng emoji, không suy đoán ngoài nguồn master_spec, và bắt buộc vượt qua cổng kiểm tra tự động verify_docs.py (OpenAPI 3.0.3 validator, đối chiếu bảng/cột model_data.py, BR 01, tham số Phụ lục A và mã lỗi).",
    ]))

    # ---- PHẦN 2
    emit(fill_p(proto["phan"], ["PHẦN 2: NĂM QUY TẮC KIẾN TRÚC TOÀN CỤC (GLOBAL ARCHITECTURAL RULES)"]))
    emit(fill_p(proto["lead"], [
        "Năm quy tắc kiến trúc toàn cục áp dụng bắt buộc cho toàn bộ %d endpoint MVP và kênh thời gian thực của SmartOJT:" % (len(mvp_http_fns) + len(ws_fns))
    ]))

    # 2.1
    emit(fill_p(proto["h2"], ["2.1. Quy tắc 1: Cấu trúc Vỏ bọc Phản hồi Đồng nhất (Unified JSON Response Envelope)"]))
    emit(fill_p(proto["lead"], [
        "Mọi HTTP endpoint đều trả về JSON theo một trong hai vỏ bọc chuẩn: vỏ bọc thành công {statusCode, message, data} "
        "(với danh sách phân trang, data chứa {items, page, pageSize, totalItems, totalPages}) và vỏ bọc lỗi {statusCode, errorCode, message, details[], correlationId}."
    ]))
    envelope_snippet = "\n".join([
        "// Phản hồi thành công (HTTP 200 OK / 201 Created):",
        "{",
        '  "statusCode": 200,',
        '  "message": "Thao tác thực hiện thành công.",',
        '  "data": { "id": 101, "status": "ACTIVE" }',
        "}",
        "// Phản hồi danh sách phân trang (PagedResult trong data):",
        "{",
        '  "statusCode": 200,',
        '  "message": "OK",',
        '  "data": {',
        '    "items": [ { "postingId": 2001, "postingTitle": "Thực tập sinh Backend .NET" } ],',
        '    "page": 1, "pageSize": 20, "totalItems": 45, "totalPages": 3',
        "  }",
        "}",
        "// Phản hồi lỗi (HTTP 4xx / 5xx):",
        "{",
        '  "statusCode": 422,',
        '  "errorCode": "ERR_POS_EXPIRED_OR_NO_QUOTA",',
        '  "message": "Tin tuyển dụng đã đóng, hết hạn hoặc hết chỉ tiêu.",',
        '  "details": [ { "field": "postingId", "message": "RemainingQuota = 0" } ],',
        '  "correlationId": "0HN7K8Q9A1B2C"',
        "}",
    ])
    emit(fill_code_p(proto["code"], envelope_snippet))
    generic_errs = [e for e in ERRORS if e["generic"]]
    emit(fill_p(proto["bold_note"], [
        "Mã lỗi hạ tầng dùng chung toàn hệ thống (middleware ExceptionHandling): "
        + ", ".join("%s (HTTP %d)" % (e["code"], e["http_status"]) for e in generic_errs)
        + "."
    ]))

    # 2.2
    emit(fill_p(proto["h2"], ["2.2. Quy tắc 2: Định tuyến URL RESTful & Khóa chính (Routing & ID Format)"]))
    emit(fill_p(proto["bullet_kv"], [
        "Cú pháp Route:",
        " Mọi REST endpoint bắt đầu bằng tiền tố phiên bản '/api/v1/', dùng danh từ số nhiều chữ thường nối gạch ngang (kebab-case) như /api/v1/job-postings, /api/v1/admin/knowledge-documents.",
    ]))
    emit(fill_p(proto["bullet_kv"], [
        "Sub-resources & Actions:",
        " Quan hệ cha - con và chuyển trạng thái rõ nghĩa: /api/v1/job-postings/{postingId}/applications, /api/v1/applications/{applicationId}/interviews, /api/v1/offers/{offerId}/accept.",
    ]))
    emit(fill_p(proto["bullet_kv"], [
        "Kiểu Khóa chính & Dịch vụ nội bộ:",
        " Khóa chính là số nguyên (INT/BIGINT trong SQL Server) dạng {xxxId}. Các route nội bộ /internal/* của AI-Service (FastAPI) chỉ nhận gọi từ Backend qua header X-Internal-Api-Key, không công khai qua Swagger bên ngoài.",
    ]))

    # 2.3
    emit(fill_p(proto["h2"], ["2.3. Quy tắc 3: Phân trang (Pagination), Bộ lọc & Sắp xếp (Sorting)"]))
    emit(fill_p(proto["bullet_kv"], [
        "Tham số Query:",
        " page (>= 1, mặc định 1) và pageSize (1..100, mặc định 20), kết hợp bộ lọc nghiệp vụ (keyword, majorId, skillId, status, termId).",
    ]))
    emit(fill_p(proto["bullet_kv"], [
        "Envelope Danh sách:",
        " Kết quả phân trang nằm trong data dưới dạng {items, page, pageSize, totalItems, totalPages}; các danh sách nhỏ thuộc phạm vi hẹp (như thành viên đơn vị, lịch phỏng vấn theo vai trò) trả mảng trực tiếp trong data.",
    ]))

    # 2.4
    emit(fill_p(proto["h2"], ["2.4. Quy tắc 4: Quy trình Quản lý Hợp đồng API Design-First qua Git PR"]))
    emit(fill_p(proto["bullet_kv"], [
        "Quy trình Git & Đồng bộ:",
        " Mọi thay đổi endpoint, DTO hoặc mã lỗi phải cập nhật nguồn master_spec/ trước, chạy generate_07_08_api.py để tái sinh đồng thời 07. API Specification.docx và 08. OpenAPI Specification.yaml, sau đó qua kiểm định verify_docs.py (C1..C14, F6).",
    ]))
    emit(fill_p(proto["bullet_kv"], [
        "Tích hợp Frontend & Backend:",
        " Frontend (React + TanStack Query) sinh kiểu TypeScript từ docs/08. OpenAPI Specification.yaml; Backend (ASP.NET Core 8) đối chiếu 1:1 với 10 Controller và SignalR NotificationHub.",
    ]))

    # 2.5
    emit(fill_p(proto["h2"], ["2.5. Quy tắc 5: Cơ chế Xác thực & Phân quyền (Stateless JWT Bearer)"]))
    emit(fill_p(proto["bullet_kv"], [
        "Cơ chế & Vai trò:",
        " Token gửi qua header 'Authorization: Bearer <accessToken>' với các vai trò STUDENT, RECRUITER, ADMIN (khớp Account.Account_Role). Sinh viên đăng nhập qua Google OAuth (FN-AUTH-01) hoặc FEID nội bộ (FN-AUTH-02, bắt buộc đổi mật khẩu lần đầu qua FN-AUTH-05); Recruiter và Admin đăng nhập qua Google OAuth.",
    ]))
    emit(fill_p(proto["bullet_kv"], [
        "Thời hạn & Bảo vệ:",
        " Access Token sống JWT_ACCESS_EXPIRY_MINUTES (%s phút mặc định); Refresh Token sống JWT_REFRESH_EXPIRY_DAYS (%s ngày), lưu băm trong Redis (auth:refresh:{accountId}:{tokenId}). Sai mật khẩu FEID vượt LOGIN_MAX_FAILED_ATTEMPTS (%s lần) bị khóa tạm LOGIN_LOCKOUT_MINUTES (%s phút) qua Account.Lockout_Ends_At (HTTP 423 ERR_AUTH_TEMPORARILY_LOCKED); truy cập chéo tenant trả HTTP 403 ERR_AUTH_CROSS_TENANT_ACCESS."
        % (
            cfg_defaults["JWT_ACCESS_EXPIRY_MINUTES"][2],
            cfg_defaults["JWT_REFRESH_EXPIRY_DAYS"][2],
            cfg_defaults["LOGIN_MAX_FAILED_ATTEMPTS"][2],
            cfg_defaults["LOGIN_LOCKOUT_MINUTES"][2],
        ),
    ]))

    # ---- PHẦN 3: KHUNG BIỂU MẪU ĐẶC TẢ API KIỂU MẪU
    emit(fill_p(proto["phan"], ["PHẦN 3: KHUNG BIỂU MẪU ĐẶC TẢ API KIỂU MẪU (BLANK TEMPLATE)"]))
    emit(fill_p(proto["lead"], [
        "Mỗi endpoint trong Phần 4 được trình bày theo khung chuẩn 12 dòng x 4 cột bên dưới để đảm bảo tính nhất quán khi thiết kế, lập trình và kiểm thử tích hợp:"
    ]))
    blank_tbl = emit_tbl(T_blank)
    # Cap nhat 1 vai vi du trong T_blank cho dung quy uoc SmartOJT
    set_cell_text(unique_row_cells(blank_tbl.rows[2])[1], "Public / Bearer JWT (STUDENT / RECRUITER / ADMIN)")
    set_cell_text(unique_row_cells(blank_tbl.rows[2])[3], "UC-XX")
    set_cell_text(unique_row_cells(blank_tbl.rows[6])[1], "\n".join([
        "1. Input Validation: Kiểm tra DTO và tham số URL; lỗi trả HTTP 400 (ERR_VALIDATION).",
        "2. Auth & Role Check: Xác thực JWT Bearer, trạng thái Account và quyền sở hữu/tenant (HTTP 401/403).",
        "3. Existence & State Check: Kiểm tra bản ghi SQL Server và máy trạng thái hợp lệ (HTTP 404/409/422).",
        "4. Core Business / AI Call: Thực thi BR-01..BR-10 hoặc gọi AI-Service qua X-Internal-Api-Key.",
        "5. Database Persistence: Ghi SQL Server trong transaction; cập nhật ApplicationStatusHistory nếu đổi trạng thái.",
        "6. Response Formatting: Bọc Unified Envelope {statusCode, message, data} và trả HTTP 200/201.",
    ]))
    set_cell_text(unique_row_cells(blank_tbl.rows[8])[1], "\n".join([
        "• 400 Bad Request (ERR_VALIDATION): dữ liệu sai định dạng hoặc thiếu trường bắt buộc.",
        "• 401 Unauthorized (ERR_UNAUTHORIZED): thiếu/sai/hết hạn JWT.",
        "• 403 Forbidden (ERR_FORBIDDEN, ERR_AUTH_CROSS_TENANT_ACCESS, ERR_AUTH_PASSWORD_CHANGE_REQUIRED).",
        "• 404 Not Found (ERR_NOT_FOUND): không tìm thấy bản ghi.",
        "• 409 / 422 / 410 / 423 (mã nghiệp vụ riêng theo từng FN trong Phần 5).",
        "• 429 Too Many Requests (ERR_RATE_LIMITED, ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED).",
        "• 500 / 502 / 503 (ERR_INTERNAL, ERR_FAP_UNAVAILABLE, ERR_FILE_STORAGE_UNAVAILABLE, ERR_AI_UNAVAILABLE).",
    ]))

    # ---- PHẦN 4: ĐẶC TẢ CHI TIẾT CÁC ENDPOINT SMARTOJT
    emit(fill_p(proto["phan"], [
        "PHẦN 4: ĐẶC TẢ CHI TIẾT %d ENDPOINT HTTP/WS CỦA SMARTOJT (MVP)" % (len(mvp_http_fns) + len(ws_fns))
    ]))
    emit(fill_p(proto["lead"], [
        "Mỗi chức năng sử dụng đúng một bảng 12 dòng x 4 cột theo khung Phần 3. "
        "Các tác vụ nền HostedService (%s) không mở HTTP route công khai nên được đặc tả tại 03. Functional Requirements.docx."
        % ", ".join(f["id"] for f in job_fns)
    ]))

    err_by_code = {e["code"]: e for e in ERRORS}

    def emit_fn_card(fn):
        det = fn_details[fn["id"]]
        emit(fill_p(proto["fn_title"], ["%s — %s" % (fn["id"], fn["name_vi"])], keep_next=True))
        card = emit_tbl(T_card)
        rows = card.rows

        # R0: Function ID & Name
        c0 = unique_row_cells(rows[0])
        set_cell_text(c0[1], "%s %s (%s)" % (fn["id"], fn["name_vi"], fn["name_en"]), bold=True)

        # R1: HTTP Method & Route | Module / Controller
        c1 = unique_row_cells(rows[1])
        set_cell_text(c1[1], "%s %s" % (fn["http_method"], fn["route"]), bold=True)
        set_cell_text(c1[3], "%s -> %s" % (fn["controller"], fn["service"]))

        # R2: Authorization Role | Related Use Case
        c2 = unique_row_cells(rows[2])
        set_cell_text(c2[1], format_role_label(fn["roles"]))
        set_cell_text(c2[3], ", ".join(fn["use_cases"]))

        # R3: Function Description
        c3 = unique_row_cells(rows[3])
        set_cell_text(c3[1], det["description_vi"])

        # R4: Preconditions
        c4 = unique_row_cells(rows[4])
        set_cell_lines(c4[1], det["preconditions"] or ["Không yêu cầu điều kiện tiên quyết bổ sung."])

        # R5: Input Parameters (DTO)
        c5 = unique_row_cells(rows[5])
        set_cell_lines(c5[1], format_input_lines(fn, det))

        # R6: Processing Logic
        c6 = unique_row_cells(rows[6])
        set_cell_lines(c6[1], det["steps_vi"])

        # R7: Success Response
        c7 = unique_row_cells(rows[7])
        set_cell_lines(c7[1], format_success_lines(det))

        # R8: Error Responses Matrix
        c8 = unique_row_cells(rows[8])
        set_cell_lines(c8[1], format_error_lines(det, err_by_code))

        # R9: Business Rules Applied
        c9 = unique_row_cells(rows[9])
        set_cell_lines(c9[1], format_br_lines(fn, br_map))

        # R10: Database Interaction
        c10 = unique_row_cells(rows[10])
        set_cell_lines(c10[1], format_db_lines(fn, det))

        # R11: Performance & SLA
        c11 = unique_row_cells(rows[11])
        set_cell_lines(c11[1], format_sla_lines(fn, det, cfg_defaults))

        emit(clone(proto["spacer"]))

    # 4.1 .. 4.10: HTTP MVP modules
    http_modules = [m for m in C.MODULES if m["id"] != "SYS"]
    sec_num = 0
    for mod in http_modules:
        mod_http_mvp = [f for f in mvp_http_fns if f["module"] == mod["id"]]
        if not mod_http_mvp:
            continue
        sec_num += 1
        emit(fill_p(proto["h2"], [
            "4.%d. Module %s — %s (%d endpoint HTTP)" % (sec_num, mod["id"], mod["name_vi"], len(mod_http_mvp))
        ]))
        for fn in mod_http_mvp:
            emit_fn_card(fn)

    # 4.11: Realtime SignalR Hub (/hubs/notifications)
    sec_num += 1
    emit(fill_p(proto["h2"], [
        "4.%d. Kênh Thời gian thực — SignalR WebSocket Hub (/hubs/notifications)" % sec_num
    ]))
    emit(fill_p(proto["lead"], [
        "Giao thức SignalR WebSocket không biểu diễn dưới dạng đường dẫn REST trong OpenAPI 3.0.3 (08. OpenAPI Specification.yaml) nên được đặc tả đầy đủ tại tiểu mục này."
    ]))
    for fn in ws_fns:
        emit_fn_card(fn)

    # 4.12: Phase 2 (ngoài phạm vi MVP)
    sec_num += 1
    emit(fill_p(proto["p2_h"], ["4.%d. Phase 2 (ngoài phạm vi MVP)" % sec_num]))
    emit(fill_p(proto["lead"], [
        "Các chức năng dưới đây thuộc mức ưu tiên Could hoặc ngoài phạm vi MVP, không đưa vào tập endpoint MVP của 08. OpenAPI Specification.yaml."
    ]))
    p2_tbl = emit_tbl(T_phase2)
    p2_protos = reset_table_data_rows(p2_tbl, [1])
    p2_rows = [
        (
            "FN-AI-11",
            "Đối chiếu công nghệ trên CV với repository GitHub công khai (POST /api/v1/ai/github-verifications, UC-26, ưu tiên Could)",
            ", ".join(phase2_fns[0]["brs_detailed"]),
            "Phase 2 (ngoài phạm vi MVP theo quyết định DOC-01)",
        ),
        (
            "OJT-EXT",
            "Quản lý hồ sơ OJT nước ngoài qua P. IC-PDP (xử lý ngoài hệ thống SmartOJT)",
            "BR-POL-TRK-001",
            "Ngoài phạm vi hệ thống SmartOJT",
        ),
    ]
    for rd in p2_rows:
        append_table_row(p2_tbl, p2_protos[0], rd)
    emit(clone(proto["spacer"]))
    for fn in phase2_fns:
        emit_fn_card(fn)

    # ---- PHẦN 5: MA TRẬN MÃ LỖI TOÀN HỆ THỐNG
    emit(fill_p(proto["phan"], ["PHẦN 5: MA TRẬN MÃ LỖI TOÀN HỆ THỐNG (GLOBAL ERROR CODE DICTIONARY)"]))
    emit(fill_p(proto["lead"], [
        "Tổng hợp toàn bộ %d mã lỗi chuẩn hóa từ master_spec/errors.py (khớp 01. Business Rules.docx mục 3); "
        "vỏ bọc lỗi thống nhất {statusCode, errorCode, message, details[], correlationId}." % len(ERRORS)
    ]))
    et = emit_tbl(T_err)
    e_protos = reset_table_data_rows(et, [1])
    sorted_errs = sorted(ERRORS, key=lambda e: (e["http_status"], e["code"]))
    for e in sorted_errs:
        used = "Toàn hệ thống (middleware)" if e["used_by"] == ["*"] else ", ".join(e["used_by"])
        br_suffix = (" (%s)" % ", ".join(e["brs_detailed"])) if e["brs_detailed"] else ""
        append_table_row(et, e_protos[0], (
            e["code"],
            str(e["http_status"]),
            e["message_vi"] + br_suffix,
            used,
        ))

    # ---- PHẦN 6: SIGN-OFF BLOCK
    emit(fill_p(proto["phan"], ["PHẦN 6: KÝ TÊN PHÊ DUYỆT HỢP ĐỒNG KỸ THUẬT (SIGN-OFF BLOCK)"]))
    emit(fill_p(proto["lead"], [
        "Hợp đồng API này ở trạng thái Approved for implementation, đồng bộ 100% với 08. OpenAPI Specification.yaml. TP. Hồ Chí Minh, ngày 02/12/2026."
    ]))
    st = emit_tbl(T_sign)
    s_protos = reset_table_data_rows(st, [1])
    append_table_row(st, s_protos[0], ("Tech Lead & Business Analyst", "Nguyễn Văn Minh Tâm", "02/12/2026"))
    append_table_row(st, s_protos[0], ("SRS & Backend Lead", "Nguyễn Lê Kỳ Thư", "02/12/2026"))
    append_table_row(st, s_protos[0], ("AI & Data Specialist", "Nguyễn Ngọc Anh", "02/12/2026"))
    append_table_row(st, s_protos[0], ("UI & Integration Specialist", "Quách Thế Dương", "02/12/2026"))

    K.replace_text_in_header_footer(doc, {"VeggieLife": "SmartOJT"})
    doc.save(OUT_07)
    return len(mvp_http_fns), len(ws_fns), len(phase2_fns)


# ------------------------------------------------------------------ Build 08. OpenAPI Specification.yaml
def to_pascal(text):
    words = re.findall(r"[A-Za-z0-9]+", text)
    return "".join(w[0].upper() + w[1:] for w in words if w)


def to_camel(text):
    p = to_pascal(text)
    return (p[0].lower() + p[1:]) if p else "operation"


def make_unique_op_id(fn, used_ids):
    base = to_camel(fn["name_en"])
    if base not in used_ids:
        used_ids.add(base)
        return base
    # Disambiguate with module or FN suffix
    alt = to_camel(fn["module"] + " " + fn["name_en"])
    if alt not in used_ids:
        used_ids.add(alt)
        return alt
    idx = 2
    while "%s%d" % (alt, idx) in used_ids:
        idx += 1
    res = "%s%d" % (alt, idx)
    used_ids.add(res)
    return res


def type_str_to_schema(type_str):
    t = (type_str or "string").strip()
    nullable = "| null" in t or "|null" in t
    base = t.replace("| null", "").replace("|null", "").strip()

    if "/" in base:
        parts = [p.strip() for p in base.split("/")]
        opts = [type_str_to_schema(p) for p in parts if p]
        sch = {"oneOf": opts}
        return sch

    if base == "file":
        sch = {"type": "string", "format": "binary"}
    elif base == "integer":
        sch = {"type": "integer"}
    elif base == "number":
        sch = {"type": "number"}
    elif base == "boolean":
        sch = {"type": "boolean"}
    elif base == "string (ISO 8601)":
        sch = {"type": "string", "format": "date-time"}
    elif base in ("string[]", "array<string>"):
        sch = {"type": "array", "items": {"type": "string"}}
    elif base == "array<integer>":
        sch = {"type": "array", "items": {"type": "integer"}}
    elif base in ("array", "array<object>"):
        sch = {"type": "array", "items": {"type": "object"}}
    elif base == "object":
        sch = {"type": "object"}
    else:
        sch = {"type": "string"}

    if nullable:
        sch["nullable"] = True
    return sch


def infer_schema_from_example(val, field_hints=None, prefix=""):
    """Suy dien JSON Schema OpenAPI 3.0.3 chuan xac tu data_example va bo sung mo ta tu data_fields."""
    field_hints = field_hints or {}
    if val is None:
        hint = field_hints.get(prefix)
        if hint:
            sch = type_str_to_schema(hint["type"])
            sch["nullable"] = True
            if hint.get("desc"):
                sch["description"] = hint["desc"]
            return sch
        return {"type": "string", "nullable": True}

    if isinstance(val, bool):
        return {"type": "boolean"}
    if isinstance(val, int):
        return {"type": "integer"}
    if isinstance(val, float):
        return {"type": "number"}
    if isinstance(val, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}.*", val):
            return {"type": "string", "format": "date-time"}
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
            return {"type": "string", "format": "date"}
        return {"type": "string"}

    if isinstance(val, list):
        if val:
            item_prefix = (prefix + "[]") if prefix else "items[]"
            item_sch = infer_schema_from_example(val[0], field_hints, item_prefix)
        else:
            item_sch = {"type": "object"}
        return {"type": "array", "items": item_sch}

    if isinstance(val, dict):
        props = {}
        for k, v in val.items():
            key_path = "%s.%s" % (prefix, k) if prefix else k
            sub = infer_schema_from_example(v, field_hints, key_path)
            hint = field_hints.get(key_path) or field_hints.get(k) or field_hints.get(k + "[]")
            if hint and hint.get("desc") and "description" not in sub:
                sub["description"] = hint["desc"]
            props[k] = sub
        return {"type": "object", "properties": props}

    return {"type": "string"}


def build_openapi(fn_details):
    err_by_code = {e["code"]: e for e in ERRORS}
    mvp_http_fns = [f for f in C.FUNCTIONS if f["http_method"] not in ("JOB", "WS") and f["phase"] == "MVP"]

    schemas = {
        "ApiResponse": {
            "type": "object",
            "required": ["statusCode", "message", "data"],
            "properties": {
                "statusCode": {"type": "integer", "example": 200},
                "message": {"type": "string", "example": "Thao tác thực hiện thành công."},
                "data": {"type": "object", "nullable": True},
            },
        },
        "ErrorDetail": {
            "type": "object",
            "required": ["field", "message"],
            "properties": {
                "field": {"type": "string"},
                "message": {"type": "string"},
            },
        },
        "ErrorResponse": {
            "type": "object",
            "required": ["statusCode", "errorCode", "message"],
            "properties": {
                "statusCode": {"type": "integer", "example": 422},
                "errorCode": {"type": "string", "example": "ERR_VALIDATION"},
                "message": {"type": "string"},
                "details": {
                    "type": "array",
                    "items": {"$ref": "#/components/schemas/ErrorDetail"},
                },
                "correlationId": {"type": "string"},
            },
        },
        "PagedResult": {
            "type": "object",
            "required": ["items", "page", "pageSize", "totalItems", "totalPages"],
            "properties": {
                "items": {"type": "array", "items": {"type": "object"}},
                "page": {"type": "integer", "minimum": 1, "example": 1},
                "pageSize": {"type": "integer", "minimum": 1, "maximum": 100, "example": 20},
                "totalItems": {"type": "integer", "minimum": 0, "example": 0},
                "totalPages": {"type": "integer", "minimum": 0, "example": 0},
            },
        },
    }

    tags = []
    for m in C.MODULES:
        if any(f["module"] == m["id"] for f in mvp_http_fns):
            tags.append({"name": m["id"], "description": "%s — %s" % (m["name_en"], m["name_vi"])})

    paths = {}
    used_op_ids = set()

    for fn in mvp_http_fns:
        fid = fn["id"]
        det = fn_details[fid]
        method = fn["http_method"].lower()
        assert fn["route"].startswith("/api/v1/"), "Route khong bat dau bang /api/v1/: %s" % fn["route"]
        rel_path = fn["route"][len("/api/v1"):]

        op_id = make_unique_op_id(fn, used_op_ids)
        op_pascal = to_pascal(op_id)

        op = {
            "tags": [fn["module"]],
            "operationId": op_id,
            "summary": "%s %s" % (fid, fn["name_vi"]),
            "description": "%s\n\nAuth: %s. Use Cases: %s." % (
                det["description_vi"],
                ", ".join(fn["roles"]),
                ", ".join(fn["use_cases"]),
            ),
            "x-fn-id": fid,
            "x-use-cases": list(fn["use_cases"]),
            "x-roles": list(fn["roles"]),
            "security": [] if fn["roles"] == ["PUBLIC"] else [{"bearerAuth": []}],
        }

        req = det.get("request")
        # Parameters (exclude explicit Authorization header because bearerAuth handles it)
        if req and req.get("params"):
            oas_params = []
            for p in req["params"]:
                if p["in"] == "header" and p["name"].lower() == "authorization":
                    continue
                p_sch = type_str_to_schema(p.get("type", "string"))
                oas_p = {
                    "name": p["name"],
                    "in": p["in"],
                    "required": True if p["in"] == "path" else bool(p.get("required")),
                    "schema": p_sch,
                    "description": ("%s — %s" % (p["rule"], p["desc"])).strip(" —") if p.get("rule") else p.get("desc", ""),
                }
                oas_params.append(oas_p)
            if oas_params:
                op["parameters"] = oas_params

        # RequestBody
        if req and req.get("body"):
            ct = req.get("content_type") or "application/json"
            req_schema_name = "%sRequest" % op_pascal
            req_props = {}
            req_required = []
            for b in req["body"]:
                b_sch = type_str_to_schema(b.get("type", "string"))
                rule = b.get("rule") or ""
                desc = b.get("desc") or ""
                b_sch["description"] = ("%s — %s" % (rule, desc)).strip(" —") if rule else desc
                req_props[b["name"]] = b_sch
                if b.get("required"):
                    req_required.append(b["name"])
            req_schema_obj = {"type": "object", "properties": req_props}
            if req_required:
                req_schema_obj["required"] = req_required
            schemas[req_schema_name] = req_schema_obj

            content_entry = {"schema": {"$ref": "#/components/schemas/%s" % req_schema_name}}
            if ct == "application/json" and req.get("example") is not None:
                content_entry["example"] = req["example"]
            op["requestBody"] = {
                "required": bool(req_required) or ct == "multipart/form-data",
                "content": {ct: content_entry},
            }

        # Responses
        suc = det["success"]
        st_str = str(suc["status"])
        resp_schema_name = "%sResponse" % op_pascal

        # Build field hints dict from data_fields
        field_hints = {}
        for df in suc.get("data_fields") or []:
            raw_name = df["name"].strip()
            for part in [p.strip() for p in raw_name.split("/")]:
                clean_k = part.rstrip("[]")
                field_hints[part] = df
                field_hints[clean_k] = df

        data_sch = infer_schema_from_example(suc["data_example"], field_hints)
        schemas[resp_schema_name] = {
            "type": "object",
            "required": ["statusCode", "message", "data"],
            "properties": {
                "statusCode": {"type": "integer", "example": suc["status"]},
                "message": {"type": "string", "example": suc["message_vi"]},
                "data": data_sch,
            },
        }

        responses = {
            st_str: {
                "description": suc["message_vi"],
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/%s" % resp_schema_name},
                        "example": {
                            "statusCode": suc["status"],
                            "message": suc["message_vi"],
                            "data": suc["data_example"],
                        },
                    }
                },
            }
        }

        errs_by_status = collections.defaultdict(list)
        for er in det["errors"]:
            info = err_by_code[er["code"]]
            errs_by_status[str(info["http_status"])].append("%s: %s" % (er["code"], er["when_vi"]))
        if "500" not in errs_by_status:
            errs_by_status["500"].append("ERR_INTERNAL: Lỗi hệ thống chưa lường trước.")

        for err_st, msgs in sorted(errs_by_status.items(), key=lambda x: int(x[0])):
            responses[err_st] = {
                "description": " | ".join(msgs),
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    }
                },
            }

        op["responses"] = responses
        paths.setdefault(rel_path, {})[method] = op

    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "SmartOJT Core Platform API",
            "version": "1.0.0",
            "description": (
                "Approved for implementation. Sinh tự động từ plan/8. Docs Generators/master_spec/ "
                "(đồng bộ 1:1 với docs/07. API Specification.docx). "
                "Unified Success Envelope: {statusCode, message, data} (PagedResult dùng {items, page, pageSize, totalItems, totalPages}). "
                "Unified Error Envelope: {statusCode, errorCode, message, details[], correlationId}. "
                "Roles JWT: STUDENT, RECRUITER, ADMIN."
            ),
            "license": {
                "name": "Proprietary — Nhóm 2 · VETERAN (AI Modern — Fall 2026)",
            },
        },
        "servers": [
            {"url": "/api/v1", "description": "SmartOJT Core Backend REST API v1"},
        ],
        "tags": tags,
        "components": {
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                }
            },
            "schemas": schemas,
        },
        "paths": paths,
    }

    with open(OUT_08, "w", encoding="utf-8") as fh:
        yaml.dump(spec, fh, Dumper=NoAliasSafeDumper, allow_unicode=True, sort_keys=False, width=120)

    return len(mvp_http_fns), len(paths), len(schemas)


def main():
    fn_details = load_all_fn_details()
    br_map = load_br_definitions()
    cfg_defaults = load_config_defaults()

    n_http, n_ws, n_p2 = build_docx(fn_details, br_map, cfg_defaults)
    n_oas_ops, n_oas_paths, n_oas_schemas = build_openapi(fn_details)

    print("Da ghi:", OUT_07)
    print("  07 endpoints: HTTP MVP=%d, SignalR WS=%d, Phase2=%d (tong=%d)" % (n_http, n_ws, n_p2, n_http + n_ws + n_p2))
    print("Da ghi:", OUT_08)
    print("  08 OpenAPI 3.0.3: operations=%d, paths=%d, schemas=%d" % (n_oas_ops, n_oas_paths, n_oas_schemas))


if __name__ == "__main__":
    main()
