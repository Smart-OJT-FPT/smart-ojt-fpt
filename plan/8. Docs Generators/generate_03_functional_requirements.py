#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_03_functional_requirements.py - sinh docs/03. Functional Requirements.docx (SmartOJT).

Mo chinh file mau /Users/nguyenvanminhtam/Documents/AI-Modern/docs/03. Functional Requirements.docx
lam goc (giu sectPr Letter doc, styles, footer), clone doan/bang mau roi dien du lieu 100% dong
tu master_spec (catalog, data_fn_*, errors) va generate_01_business_rules.py (78 BR chi tiet).
"""
import copy
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import docx_kit as K  # noqa: E402
from docx import Document  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.table import Table, _Row  # noqa: E402

from master_spec import catalog as C  # noqa: E402
from master_spec.errors import ERRORS  # noqa: E402
import generate_01_business_rules as G01  # noqa: E402

TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/03. Functional Requirements.docx"
OUT = os.path.join(ROOT, "docs", "03. Functional Requirements.docx")

DOC_DATE = "02/12/2026"
DOC_DATE_EN = "December 2, 2026"
REVIEWER = "Nguyễn Văn Minh Tâm (Tech Lead)"
FOOTER_TEXT = "SmartOJT Core Platform | Backend Functional Requirements Specification"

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


def load_all_fn_details():
    """Nap FN_DETAILS tu toan bo 11 module data_fn_<module>.py theo thu tu C.MODULES."""
    details = {}
    for mod in C.MODULES:
        m_name = "master_spec.data_fn_%s" % mod["id"].lower()
        m_obj = importlib.import_module(m_name)
        details.update(m_obj.FN_DETAILS)
    return details


def load_br_definitions():
    """Anh xa ma BR chi tiet (BR-XXX-NNN) -> mo ta tu generate_01_business_rules.SUBSYSTEMS."""
    br_map = {}
    for _title, rows in G01.SUBSYSTEMS:
        for row in rows:
            br_map[row[0]] = row[1]
    return br_map


# ------------------------------------------------------------------ XML clone helpers
def clone(el):
    return copy.deepcopy(el)


def runs_of(p_el):
    return [r for r in p_el.findall(qn("w:r")) if r.find(qn("w:t")) is not None]


def fill_p(proto_p, texts, keep_next=None):
    """Clone doan mau va thay text cho tung run (giu nguyen font/size/alignment/spacing)."""
    from docx.oxml import OxmlElement
    el = clone(proto_p)
    rs = runs_of(el)
    if not rs:
        return el
    while len(rs) < len(texts):
        n = clone(rs[-1])
        rs[-1].addnext(n)
        rs.append(n)
    for i, r in enumerate(rs):
        if i < len(texts):
            # Xoa tat ca <w:t> va <w:br> cu ben trong run (tranh trung lap nhu P[309])
            for child in list(r):
                if child.tag in (qn("w:t"), qn("w:br")):
                    r.remove(child)
            parts = texts[i].split("\n")
            for p_idx, part in enumerate(parts):
                if p_idx > 0:
                    br = OxmlElement("w:br")
                    br.set(qn("w:type"), "textWrapping")
                    r.append(br)
                t = OxmlElement("w:t")
                t.text = part
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                r.append(t)
        else:
            el.remove(r)
    if keep_next is not None:
        ppr = el.find(qn("w:pPr"))
        if ppr is not None:
            kn = ppr.find(qn("w:keepNext"))
            if keep_next and kn is None:
                ppr.append(OxmlElement("w:keepNext"))
            elif not keep_next and kn is not None:
                ppr.remove(kn)
    return el


def set_cell_lines(cell, lines, bold=False, font="Times New Roman", size=10):
    """Ghi nhieu dong vao mot o bang, giu pPr goc cua doan dau va ep font TNR den."""
    if not lines:
        lines = ["(không)"]
    tc = cell._tc
    ps = tc.findall(qn("w:p"))
    proto_p = clone(ps[0])
    for extra in ps[1:]:
        tc.remove(extra)
    p0_el = ps[0]
    for idx, line in enumerate(lines):
        if idx == 0:
            p_el = p0_el
        else:
            p_el = clone(proto_p)
            tc.append(p_el)
        for child in list(p_el):
            if child.tag != qn("w:pPr"):
                p_el.remove(child)
        from docx.text.paragraph import Paragraph
        p_obj = Paragraph(p_el, cell)
        run = p_obj.add_run(line)
        K.set_run_font(run, font, size, bold=bold)


def set_cell_single(cell, text, bold=None, font="Times New Roman", size=10):
    """Ghi 1 doan vao o bang (giu pPr goc cua o)."""
    tc = cell._tc
    ps = tc.findall(qn("w:p"))
    for extra in ps[1:]:
        tc.remove(extra)
    p_el = ps[0]
    for child in list(p_el):
        if child.tag != qn("w:pPr"):
            p_el.remove(child)
    from docx.text.paragraph import Paragraph
    p_obj = Paragraph(p_el, cell)
    run = p_obj.add_run(text)
    K.set_run_font(run, font, size, bold=bold)


# ------------------------------------------------------------------ Formatters cho the FN
def _format_json_lines(obj):
    raw = json.dumps(obj, ensure_ascii=False, indent=2)
    return [line.replace("  ", "\xa0\xa0") for line in raw.splitlines()]


def _format_method_route(fn):
    m = fn["http_method"]
    r = fn["route"]
    if m == "JOB":
        return "JOB (HostedService) %s" % r
    if m == "WS":
        return "WS (SignalR Hub) %s" % r
    return "%s %s" % (m, r)


def _format_roles(fn):
    roles = fn["roles"]
    if roles == ["PUBLIC"]:
        return "Public (Anonymous)"
    if roles == ["SYSTEM"]:
        return "System (Background HostedService)"
    return "Bearer JWT (%s)" % ", ".join(roles)


def _format_request_lines(fn, d):
    req = d.get("request")
    if req is None:
        if fn["http_method"] == "JOB":
            return ["Format: Không có dữ liệu đầu vào (Background Job chạy định kỳ theo SystemConfig)"]
        return ["Format: Không có Request Body (GET / không tham số)"]

    lines = []
    params = req.get("params") or []
    body = req.get("body") or []
    ct = req.get("content_type") or "application/json"
    if body:
        lines.append("Format: %s" % ct)
    else:
        lines.append("Format: Không có Request Body (Path/Query/Header)")

    idx = 1
    for p in params:
        req_tag = "REQUIRED" if p["required"] else "OPTIONAL"
        lines.append("%d. %s (%s, %s, [%s]): %s. %s" % (
            idx, p["name"], p["type"], p["in"], req_tag, p["rule"], p["desc"]
        ))
        idx += 1
    for b in body:
        req_tag = "REQUIRED" if b["required"] else "OPTIONAL"
        lines.append("%d. %s (%s, body, [%s]): %s. %s" % (
            idx, b["name"], b["type"], req_tag, b["rule"], b["desc"]
        ))
        idx += 1

    if req.get("example") is not None:
        lines.append("Ví dụ Request Payload (JSON):")
        lines.extend(_format_json_lines(req["example"]))
    return lines


def _format_success_lines(fn, d):
    suc = d["success"]
    status = suc["status"]
    reason = HTTP_REASON.get(status, "")
    lines = ["Mã phản hồi: HTTP %d %s" % (status, reason) if reason else "Mã phản hồi: HTTP %d" % status]
    fields = suc.get("data_fields") or []
    if fields:
        lines.append("Trường dữ liệu trong data:")
        for fld in fields:
            lines.append("• %s (%s): %s" % (fld["name"], fld["type"], fld["desc"]))
    envelope = {
        "statusCode": status,
        "message": suc["message_vi"],
        "data": suc.get("data_example"),
    }
    lines.append("Cấu trúc Response Body (Envelope):")
    lines.extend(_format_json_lines(envelope))
    return lines


def _format_error_lines(d, err_by_code):
    lines = []
    for err in d.get("errors", []):
        code = err["code"]
        meta = err_by_code[code]
        st = meta["http_status"]
        reason = HTTP_REASON.get(st, "")
        br_tags = meta.get("brs_detailed") or ([meta["br"]] if meta.get("br") else [])
        br_suffix = " (%s)" % ", ".join(br_tags) if br_tags else ""
        lines.append("• HTTP %d %s: Mã lỗi %s -> %s%s" % (st, reason, code, err["when_vi"], br_suffix))
    return lines or ["• Không có ngoại lệ nghiệp vụ đặc thù (chỉ áp dụng lỗi hạ tầng chung ERR_INTERNAL)."]


def _format_br_lines(fn, br_map):
    lines = []
    for br_id in fn.get("brs_detailed", []):
        desc = br_map.get(br_id)
        if desc:
            lines.append("• %s: %s" % (br_id, desc))
        else:
            lines.append("• %s" % br_id)
    if fn.get("config_keys"):
        lines.append("• Tham số cấu hình áp dụng (SystemConfig/TermSetting): %s" % ", ".join(fn["config_keys"]))
    return lines or ["• (Chưa gắn mã quy tắc riêng)"]


def _format_db_lines(fn, d):
    tables = fn.get("tables") or []
    lines = ["• Bảng dữ liệu liên quan (Model): %s" % (", ".join(tables) if tables else "(không)")]
    for item in d.get("db", []):
        lines.append("• %s" % item)
    return lines


def _format_notes_lines(fn, d):
    lines = [
        "• Tác giả đặc tả: %s" % d["created_by"],
        "• Tích hợp / Phụ thuộc: %s" % (", ".join(fn["integrations"]) if fn.get("integrations") else "Nội bộ (SQL Server / Redis)"),
        "• Tham số cấu hình: %s" % (", ".join(fn["config_keys"]) if fn.get("config_keys") else "(không)"),
    ]
    if d.get("ai_call"):
        ai = d["ai_call"]
        lines.append("• Dịch vụ AI nội bộ: %s (timeout cấu hình: %ss; fallback: %s)" % (
            ai["endpoint"], ai["timeout_s"], ai["fallback_vi"]
        ))
    if fn.get("note"):
        lines.append("• Ghi chú triển khai: %s" % fn["note"])
    return lines


def fill_fn_card(tbl, fn, d, err_by_code, br_map, status_text="Approved"):
    """Dien day du 14 dong x 4 cot cua the FN da clone tu Table 2 mau."""
    # Row 0: Function ID & Name (col 1 spans 3)
    set_cell_single(tbl.rows[0].cells[1], "%s — %s (%s)" % (fn["id"], fn["name_vi"], fn["name_en"]), bold=True)
    # Row 1: Created By | Date Created
    set_cell_single(tbl.rows[1].cells[1], d["created_by"], bold=False)
    set_cell_single(tbl.rows[1].cells[3], DOC_DATE, bold=False)
    # Row 2: Reviewed By | Approval Status
    set_cell_single(tbl.rows[2].cells[1], REVIEWER, bold=False)
    set_cell_single(tbl.rows[2].cells[3], status_text, bold=False)
    # Row 3: HTTP Method & Route | Module / Controller
    set_cell_single(tbl.rows[3].cells[1], _format_method_route(fn), bold=True)
    set_cell_single(tbl.rows[3].cells[3], "%s -> %s" % (fn["controller"], fn["service"]), bold=False)
    # Row 4: Authorization Role | Related Use Case
    ucs = ", ".join(fn["use_cases"])
    if fn.get("biz_codes"):
        ucs = "%s (%s | %s)" % (ucs, ", ".join(fn["biz_codes"]), fn["priority"])
    else:
        ucs = "%s (%s)" % (ucs, fn["priority"])
    set_cell_single(tbl.rows[4].cells[1], _format_roles(fn), bold=False)
    set_cell_single(tbl.rows[4].cells[3], ucs, bold=False)
    # Row 5: Function Description
    desc_lines = [d["description_vi"]]
    if d.get("description_en"):
        desc_lines.append("English summary: %s" % d["description_en"])
    set_cell_lines(tbl.rows[5].cells[1], desc_lines, bold=False)
    # Row 6: Preconditions & Postconditions
    pre_post = list(d.get("preconditions", [])) + list(d.get("postconditions", []))
    set_cell_lines(tbl.rows[6].cells[1], pre_post, bold=False)
    # Row 7: Input Parameters (Request DTO)
    set_cell_lines(tbl.rows[7].cells[1], _format_request_lines(fn, d), bold=False)
    # Row 8: Processing Logic (Internal Steps)
    steps = list(d.get("steps_vi", []))
    if d.get("ai_call"):
        ai = d["ai_call"]
        steps.append("Gọi AI-Service nội bộ: %s (timeout %ss; fallback: %s)" % (
            ai["endpoint"], ai["timeout_s"], ai["fallback_vi"]
        ))
    set_cell_lines(tbl.rows[8].cells[1], steps, bold=False)
    # Row 9: Success Response (200/201 DTO)
    set_cell_lines(tbl.rows[9].cells[1], _format_success_lines(fn, d), bold=False)
    # Row 10: Error Responses Matrix
    set_cell_lines(tbl.rows[10].cells[1], _format_error_lines(d, err_by_code), bold=False)
    # Row 11: Business Rules Applied
    set_cell_lines(tbl.rows[11].cells[1], _format_br_lines(fn, br_map), bold=False)
    # Row 12: Database Interaction
    set_cell_lines(tbl.rows[12].cells[1], _format_db_lines(fn, d), bold=False)
    # Row 13: Notes & Performance Constraint
    set_cell_lines(tbl.rows[13].cells[1], _format_notes_lines(fn, d), bold=False)


# ------------------------------------------------------------------ Build main document
def build():
    fn_details = load_all_fn_details()
    br_map = load_br_definitions()
    err_by_code = {e["code"]: e for e in ERRORS}

    mvp_fns = [f for f in C.FUNCTIONS if f["phase"] == "MVP"]
    p2_fns = [f for f in C.FUNCTIONS if f["phase"] == "PHASE2"]

    snap = Document(TEMPLATE)
    body = list(snap.element.body)
    P = lambda i: body[i]

    cover_xml = [clone(P(i)) for i in range(0, 11)]  # P[0]..P[9] + P[10] page break
    proto = {
        "rev_h": P(11),
        "spacer": P(13),
        "h1": P(14),       # Arial 16pt bold, keepNext
        "h2": P(15),       # Arial 13pt bold, keepNext
        "body": P(16),     # TNR 11pt normal
        "lead_b": P(17),   # TNR 11pt: run0 bold, run1 normal
        "fn_cap": P(38),   # TNR 11pt bold
        "fn_gap": P(40),   # TNR 11pt spacer after card
        "p5_item": P(302), # TNR 11pt bold item (we can use lead_b for clean lead+normal)
        "sign_date": P(308),
        "sign_team": P(309),
    }

    T_rev = clone(snap.tables[0]._tbl)
    T_tmpl = clone(snap.tables[1]._tbl)
    T_fn_proto = clone(snap.tables[2]._tbl)
    T_p2 = clone(snap.tables[84]._tbl)
    T_wbs = clone(snap.tables[85]._tbl)

    doc = K.open_template(TEMPLATE)
    sect = doc.element.body.find(qn("w:sectPr"))

    def emit(el):
        sect.addprevious(el)
        return el

    def emit_table(t_el):
        emit(t_el)
        return Table(t_el, doc._body)

    # 1. Cover page (P[0]..P[10])
    cover_texts = [
        ["Backend Functional Requirements Specification"],
        ["for"],
        ["SmartOJT — AI-Powered OJT Application & Placement Confirmation System, Release 1.0"],
        ["Version 1.0 (Functional Requirements — %d hàm backend MVP, %d hàm Phase 2; Approval Status: Approved for implementation)" % (len(mvp_fns), len(p2_fns))],
        ["Dự án: SmartOJT — Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI (Đề tài 05)"],
        ["Môn học: AI Modern — Fall 2026 | Nhóm: Nhóm 2 · VETERAN"],
        ["Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)"],
        ["Ban Thẩm định Kỹ thuật: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương"],
        ["Căn cứ tiêu chuẩn: Karl Wiegers (Process Impact), RESTful API & ISO/IEC/IEEE 29148:2018"],
        [DOC_DATE_EN],
        [],
    ]
    for c_el, tx in zip(cover_xml, cover_texts):
        if tx:
            emit(fill_p(c_el, tx))
        else:
            emit(clone(c_el))

    # 2. Revision History
    emit(fill_p(proto["rev_h"], ["Revision History"]))
    rev_tbl_el = clone(T_rev)
    rev_trs = rev_tbl_el.findall(qn("w:tr"))
    rev_row_proto = clone(rev_trs[1])
    for tr in rev_trs[1:]:
        rev_tbl_el.remove(tr)
    rev_tbl = emit_table(rev_tbl_el)
    rev_entries = [
        ("Nguyễn Văn Minh Tâm", DOC_DATE,
         "Khởi tạo đặc tả hàm kỹ thuật Backend SmartOJT từ master_spec (catalog_fn, data_fn_*, errors), model_data.py (28 bảng) và Business Rules (78 BR).",
         "1.0 draft"),
        ("Nhóm 2 · VETERAN", DOC_DATE,
         "Hoàn thiện toàn bộ %d hàm MVP trên %d module và %d hàm Phase 2 (%s); kiểm tra chéo 100%% bảng/cột, mã BR, tham số cấu hình và mã lỗi."
         % (len(mvp_fns), len(C.MODULES), len(p2_fns), ", ".join(f["id"] for f in p2_fns)),
         "1.0"),
    ]
    for r_data in rev_entries:
        tr = clone(rev_row_proto)
        rev_tbl_el.append(tr)
        row = _Row(tr, rev_tbl)
        for cell, val in zip(row.cells, r_data):
            set_cell_single(cell, val, bold=False, font="Times New Roman", size=10)
    emit(clone(proto["spacer"]))

    # 3. Section 1: Tổng quan
    emit(fill_p(proto["h1"], ["1. Tổng Quan Về Đặc Tả Hàm Chức Năng Backend Trong SDLC"]))
    emit(fill_p(proto["h2"], ["1.1 Mục Đích Của Tài Liệu Đặc Tả Hàm Kỹ Thuật Chi Tiết"]))
    emit(fill_p(proto["body"], [
        "Trong giai đoạn chuyển giao từ tài liệu phân tích nghiệp vụ (Business Rules, Use Case Specification) sang giai đoạn thiết kế API và triển khai mã nguồn (ASP.NET Core 8 Web API & FastAPI AI-Service), đội ngũ kỹ sư phần mềm cần một bản đặc tả chi tiết ở cấp độ hàm (Detailed Functional Specification / Backend Function Contract). Tài liệu này trả lời ba câu hỏi kỹ thuật cốt tử cho từng hàm:"
    ]))
    emit(fill_p(proto["lead_b"], [
        "1. Đầu vào (Inputs / Request DTO): ",
        "Hàm hoặc API nhận những tham số nào qua Path, Query, Header hoặc Request Body JSON? Kiểu dữ liệu, tính bắt buộc và quy tắc kiểm tra hợp lệ (validation rules, SystemConfig/TermSetting) ra sao?"
    ]))
    emit(fill_p(proto["lead_b"], [
        "2. Logic xử lý nội bộ (Internal Processing Logic): ",
        "Hàm thực hiện các bước tuần tự nào trong Controller, Service và Repository? Áp dụng những mã quy tắc nghiệp vụ (BR-XXX-NNN) nào, thao tác với bảng/cột nào trong SQL Server hoặc khóa Redis nào, và khi nào gọi nội bộ tới AI-Service (FastAPI + Gemini + Qdrant), Cloudinary, Gmail SMTP hay FAP giả lập?"
    ]))
    emit(fill_p(proto["lead_b"], [
        "3. Đầu ra (Outputs / Response & Error Matrix): ",
        "Khi thành công, hàm trả về mã HTTP và JSON Envelope thống nhất {statusCode, message, data}. Khi vi phạm ràng buộc hoặc gặp sự cố hạ tầng, hàm trả về mã HTTP và mã lỗi chuẩn hóa {statusCode, errorCode, message, details[], correlationId}."
    ]))

    emit(fill_p(proto["h2"], ["1.2 Chuẩn Hóa Cấu Trúc Bảy Thành Phần Kèm Kiểm Soát Phiên Bản"]))
    emit(fill_p(proto["body"], [
        "Toàn thể thành viên Nhóm 2 · VETERAN (Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương) khi biên soạn đặc tả kỹ thuật cho bất kỳ hàm backend nào của hệ thống SmartOJT đều tuân theo khung chuẩn gồm thông tin kiểm soát biên soạn và 7 thành phần kỹ thuật:"
    ]))
    comp_items = [
        ("Thông tin kiểm soát biên soạn (Authorship & Review): ",
         "Ghi rõ Người viết (Created By), Ngày viết (Date Created), Người kiểm duyệt kỹ thuật (Reviewed By / Tech Lead) và Trạng thái phê duyệt (Approval Status: Approved / Phase 2)."),
        ("Thành phần 1: Thông tin định danh hàm (Function Identification): ",
         "Mã hàm (FN-<MODULE>-<NUMBER>), Tên hàm song ngữ, Phương thức HTTP (GET, POST, PUT, PATCH, DELETE, WS, JOB), Đường dẫn tiền tố /api/v1 và Controller -> Service phụ trách."),
        ("Thành phần 2: Phân quyền và Tiền điều kiện (Security & Preconditions): ",
         "Vai trò được phép (PUBLIC, STUDENT, RECRUITER, ADMIN, SYSTEM), Use Case liên quan (UC-01..UC-43), mã nghiệp vụ (SV/DN/AD/SYS), mức ưu tiên và các điều kiện PRE/POST."),
        ("Thành phần 3: Cấu trúc dữ liệu đầu vào (Input Parameters / Request DTO): ",
         "Định dạng nội dung (application/json hoặc multipart/form-data), danh sách tham số Path/Query/Header, các trường Body JSON và ví dụ minh họa."),
        ("Thành phần 4: Các bước xử lý logic tuần tự (Step-by-Step Processing Logic): ",
         "Luồng xử lý chi tiết từ xác thực JWT, kiểm tra phân quyền dữ liệu theo đối tượng/đơn vị, thực thi Business Rules, giao dịch SQL Server, thao tác Redis đến lời gọi AI-Service qua X-Internal-Key."),
        ("Thành phần 5: Cấu trúc dữ liệu đầu ra thành công (Success Response DTO - 200/201): ",
         "Mã HTTP thành công, mô tả từng trường trong đối tượng data và JSON Envelope mẫu."),
        ("Thành phần 6: Ma trận xử lý ngoại lệ và lỗi (Exception Handling Matrix - 4xx/5xx): ",
         "Ánh xạ từng tình huống lỗi với HTTP status, mã lỗi ERR_<NHÓM>_<TÊN> từ master_spec.errors và Business Rule liên quan."),
        ("Thành phần 7: Tác động Cơ sở Dữ liệu (Database Interactions) & Ràng buộc: ",
         "Danh sách bảng/cột đọc ghi trong 28 bảng của model_data.py, khóa Redis, phạm vi Transaction, tham số cấu hình và tích hợp ngoài."),
    ]
    for lead, rest in comp_items:
        emit(fill_p(proto["lead_b"], [lead, rest]))
    emit(clone(proto["spacer"]))

    # 4. Section 2: Template
    emit(fill_p(proto["h1"], ["2. Backend Function Specification Template (The Official Standard Template)"]))
    emit(fill_p(proto["body"], [
        "Dưới đây là khung bảng mẫu chuẩn 14 dòng x 4 cột được định dạng theo phong cách Karl Wiegers (viền ngoài 1.5pt, viền trong 0.75pt, Times New Roman 10pt), bổ sung đầy đủ thông tin kiểm soát biên soạn và kiểm duyệt. KHUÔN MẪU MINH HỌA — KHÔNG dùng để viết mã: mọi giá trị trong bảng mẫu chỉ minh họa định dạng; đặc tả thật của từng hàm nằm ở Phần 3."
    ]))
    tmpl_tbl_el = clone(T_tmpl)
    tmpl_tbl = emit_table(tmpl_tbl_el)
    # Clean illustrative placeholders to SmartOJT terminology (keep template shape 100%)
    set_cell_single(tmpl_tbl.rows[1].cells[3], "[DD/MM/YYYY, ví dụ: 02/12/2026]", bold=False)
    set_cell_single(tmpl_tbl.rows[4].cells[1], "[PUBLIC / Bearer JWT (STUDENT, RECRUITER, ADMIN) / SYSTEM]", bold=False)
    set_cell_single(tmpl_tbl.rows[4].cells[3], "[UC-01 / UC-40]", bold=False)
    set_cell_lines(tmpl_tbl.rows[10].cells[1], [
        "• HTTP 400 Bad Request: Mã lỗi [ERR_VALIDATION] -> [Dữ liệu đầu vào không hợp lệ]",
        "• HTTP 401 Unauthorized: Mã lỗi [ERR_UNAUTHORIZED] -> [Thiếu hoặc sai JWT]",
        "• HTTP 403 Forbidden: Mã lỗi [ERR_FORBIDDEN] -> [Không đủ quyền hoặc vi phạm tenant]",
        "• HTTP 404 Not Found: Mã lỗi [ERR_NOT_FOUND] -> [Không tìm thấy bản ghi]",
        "• HTTP 500 Internal Server Error: Mã lỗi [ERR_INTERNAL] -> [Lỗi hệ thống]",
    ], bold=False)
    set_cell_lines(tmpl_tbl.rows[11].cells[1], [
        "[Danh sách mã quy tắc nghiệp vụ áp dụng trong hàm, ví dụ: BR-AUTH-001, BR-STU-APP-001]"
    ], bold=False)
    set_cell_lines(tmpl_tbl.rows[12].cells[1], [
        "• Bảng đọc (Read): [Tên bảng CSDL, ví dụ: Account, StudentProfile (SELECT)]",
        "• Bảng ghi (Write): [Tên bảng CSDL, ví dụ: Application, ApplicationStatusHistory (INSERT/UPDATE)]",
        "• Giao dịch (Transaction): [Bắt buộc Transaction Scope Rollback khi có lỗi / Không]",
    ], bold=False)
    emit(clone(proto["spacer"]))

    # 5. Section 3: MVP Functions (90 hàm trên 11 module)
    emit(fill_p(proto["h1"], ["3. Backend Function Specifications (MVP — %d hàm)" % len(mvp_fns)]))
    emit(fill_p(proto["body"], [
        "Phần này đặc tả %d hàm backend thuộc phạm vi MVP (Must & Should) trên %d phân hệ, mỗi hàm một bảng 14 dòng x 4 cột theo khung chuẩn ở Phần 2. Mã hàm theo định dạng FN-<MODULE>-<NUMBER>; mã lỗi theo ERR_<NHÓM>_<TÊN>; JSON Envelope {statusCode, message, data}. Toàn bộ ở trạng thái Approved for implementation."
        % (len(mvp_fns), len(C.MODULES))
    ]))

    rendered_mvp = 0
    for mod_idx, mod in enumerate(C.MODULES, start=1):
        mod_fns = [f for f in mvp_fns if f["module"] == mod["id"]]
        emit(fill_p(proto["h2"], [
            "3.%d Module %s — %s (%d hàm)" % (mod_idx, mod["id"], mod["name_vi"], len(mod_fns))
        ], keep_next=True))
        for fn in mod_fns:
            d = fn_details[fn["id"]]
            emit(fill_p(proto["fn_cap"], ["%s — %s" % (fn["id"], fn["name_vi"])], keep_next=True))
            card_tbl = emit_table(clone(T_fn_proto))
            fill_fn_card(card_tbl, fn, d, err_by_code, br_map, status_text="Approved")
            emit(clone(proto["fn_gap"]))
            rendered_mvp += 1

    # 6. Section 4: Phase 2 Functions (Out of MVP Scope) -> FN-AI-11
    emit(fill_p(proto["h1"], ["4. Phase 2 Functions (Out of MVP Scope)"]))
    emit(fill_p(proto["body"], [
        "Các chức năng dưới đây thuộc mức ưu tiên Could (Phase 2), được liệt kê để bảo toàn truy vết kiến trúc và chưa triển khai trong đợt phát hành MVP."
    ]))
    p2_tbl_el = clone(T_p2)
    p2_trs = p2_tbl_el.findall(qn("w:tr"))
    p2_row_proto = clone(p2_trs[1])
    for tr in p2_trs[1:]:
        p2_tbl_el.remove(tr)
    p2_tbl = emit_table(p2_tbl_el)
    for fn in p2_fns:
        d = fn_details[fn["id"]]
        tr = clone(p2_row_proto)
        p2_tbl_el.append(tr)
        row = _Row(tr, p2_tbl)
        vals = [
            fn["id"],
            "%s (%s — %s)" % (fn["name_vi"], ", ".join(fn["use_cases"]), ", ".join(fn["biz_codes"])),
            ", ".join(fn["brs_detailed"]),
            "Ngoài phạm vi MVP (mức ưu tiên %s); endpoint nội bộ %s (%s)." % (
                fn["priority"], fn.get("ai_service_endpoint") or "—", d["created_by"]
            ),
        ]
        for cell, val in zip(row.cells, vals):
            set_cell_single(cell, val, bold=False, font="Times New Roman", size=10)
    emit(clone(proto["fn_gap"]))

    # Also render FN-AI-11 specification card inside Section 4 so all 91 FN cards are complete
    for fn in p2_fns:
        d = fn_details[fn["id"]]
        emit(fill_p(proto["fn_cap"], ["%s — %s" % (fn["id"], fn["name_vi"])], keep_next=True))
        card_tbl = emit_table(clone(T_fn_proto))
        fill_fn_card(card_tbl, fn, d, err_by_code, br_map, status_text="Deferred (Phase 2)")
        emit(clone(proto["fn_gap"]))

    # 7. Section 5: Team Task Assignment
    emit(fill_p(proto["h1"], ["5. Team Task Assignment for Backend Functional Specifications"]))
    emit(fill_p(proto["body"], [
        "Mục này tổng hợp phân công biên soạn đặc tả kỹ thuật cho toàn bộ %d hàm backend (%d hàm MVP và %d hàm Phase 2) của Nhóm 2 · VETERAN, đối chiếu với kế hoạch thực hiện trong plan/7. Github Project CLI/tasks.csv (các task T-003, T-004, T-005, T-011)."
        % (len(C.FUNCTIONS), len(mvp_fns), len(p2_fns))
    ]))
    emit(fill_p(proto["h2"], ["5.1. Nguyên tắc Phân rã Nghiệp vụ & Chiến lược Ưu tiên MVP"]))
    emit(fill_p(proto["body"], [
        "Nhằm bảo đảm hệ thống SmartOJT hoàn thành đúng tiến độ và có sản phẩm khả dụng sớm nhất (Minimum Viable Product - MVP), nhóm áp dụng chiến lược phân kỳ thực thi 2 giai đoạn:"
    ]))
    mod_summary = "; ".join("%s (%d hàm: %s)" % (m["id"], sum(1 for f in mvp_fns if f["module"] == m["id"]), m["name_vi"]) for m in C.MODULES)
    emit(fill_p(proto["lead_b"], [
        "1. Giai đoạn 1: MVP (Must & Should Functions — %d hàm): " % len(mvp_fns),
        "Bao gồm toàn bộ 11 phân hệ nghiệp vụ cốt lõi: %s. Trạng thái phê duyệt: Approved for implementation." % mod_summary
    ]))
    emit(fill_p(proto["lead_b"], [
        "2. Giai đoạn 2 (Phase 2, ngoài phạm vi MVP — %d hàm): " % len(p2_fns),
        "%s (%s — Đối chiếu công nghệ trên CV với repository GitHub công khai, chi tiết ở Phần 4)."
        % (", ".join(f["id"] for f in p2_fns), ", ".join(u for f in p2_fns for u in f["use_cases"]))
    ]))

    emit(fill_p(proto["h2"], ["5.2. Ma trận Phân công Biên soạn Đặc tả Hàm Backend"]))
    emit(fill_p(proto["body"], [
        "Bảng dưới tổng hợp người biên soạn đặc tả từng hàm được trích xuất trực tiếp từ trường created_by trong master_spec/data_fn_*.py:"
    ]))

    # Group functions by created_by
    member_meta = [
        ("Nguyễn Văn Minh Tâm", "Tech Lead & Business Analyst", "T-003, T-005, T-011",
         "Xác thực (AUTH), Hồ sơ/CV (PROF), Đơn ứng tuyển (APP), Offer (OFR), CV Coach/Matching (AI), Quản trị & Báo cáo (ADM)"),
        ("Nguyễn Lê Kỳ Thư", "Backend & AI Engineer", "T-004, T-005",
         "Đơn vị tiếp nhận (ORG), Chatbot RAG & Tri thức (AI/ADM), Phiên xác thực (AUTH), Danh mục & Kỳ OJT (ADM)"),
        ("Nguyễn Ngọc Anh", "Backend & Frontend Engineer", "T-003, T-004",
         "Hồ sơ sinh viên (PROF), Tin tuyển dụng (POST), Thống kê & Phê duyệt (ADM), Soạn câu hỏi/Rubric AI (AI)"),
        ("Quách Thế Dương", "Backend & QA Engineer", "T-003, T-004, T-005",
         "CV (PROF), Sàng lọc đơn (APP), Phỏng vấn & Trùng lịch (INT), Offer (OFR), Thông báo SignalR (NOTI), Tác vụ nền (SYS)"),
    ]

    wbs_tbl_el = clone(T_wbs)
    wbs_trs = wbs_tbl_el.findall(qn("w:tr"))
    wbs_row_proto = clone(wbs_trs[1])
    for tr in wbs_trs[1:]:
        wbs_tbl_el.remove(tr)
    wbs_tbl = emit_table(wbs_tbl_el)
    # Update header row labels for SmartOJT
    hdr_labels = [
        "Thành viên & Task",
        "Phân hệ đảm nhiệm",
        "Giai đoạn 1: Phạm vi MVP\n(%d hàm Must & Should)" % len(mvp_fns),
        "Giai đoạn 2: Phase 2\n(%d hàm Could)" % len(p2_fns),
        "Trạng thái & Ngày duyệt",
    ]
    for cell, lbl in zip(wbs_tbl.rows[0].cells, hdr_labels):
        set_cell_single(cell, lbl, bold=True, font="Arial", size=9.5)

    for name, role, task_ref, scope_desc in member_meta:
        m_mvp = [f["id"] for f in mvp_fns if fn_details[f["id"]]["created_by"] == name]
        m_p2 = [f["id"] for f in p2_fns if fn_details[f["id"]]["created_by"] == name]
        tr = clone(wbs_row_proto)
        wbs_tbl_el.append(tr)
        row = _Row(tr, wbs_tbl)
        set_cell_lines(row.cells[0], [name, "(%s)" % role, "Tasks: %s" % task_ref], bold=True, font="Times New Roman", size=9.5)
        set_cell_single(row.cells[1], scope_desc, bold=False, font="Times New Roman", size=9.5)
        set_cell_single(row.cells[2], "• %d hàm MVP: %s" % (len(m_mvp), ", ".join(m_mvp)), bold=False, font="Times New Roman", size=9.0)
        set_cell_single(row.cells[3], ("• %d hàm Phase 2: %s" % (len(m_p2), ", ".join(m_p2))) if m_p2 else "• Không có", bold=False, font="Times New Roman", size=9.0)
        set_cell_single(row.cells[4], "Approved\n%s" % DOC_DATE, bold=False, font="Times New Roman", size=9.0)

    # Summary row
    tr_sum = clone(wbs_row_proto)
    wbs_tbl_el.append(tr_sum)
    row_sum = _Row(tr_sum, wbs_tbl)
    set_cell_lines(row_sum.cells[0], ["Toàn bộ thành viên", "(Nhóm 2 · VETERAN)", "Tasks: T-003..T-005, T-011"], bold=True, font="Times New Roman", size=9.5)
    set_cell_single(row_sum.cells[1], "Rà soát chéo & chuẩn hóa Ma trận Functional toàn hệ thống (11 module)", bold=False, font="Times New Roman", size=9.5)
    set_cell_single(row_sum.cells[2], "• Tổng cộng: %d hàm MVP trên %d module (100%% đồng bộ catalog, errors, model_data.py, Business Rules)." % (len(mvp_fns), len(C.MODULES)), bold=False, font="Times New Roman", size=9.0)
    set_cell_single(row_sum.cells[3], "• %d hàm Phase 2 (%s); kiểm tra tự động bằng verify_docs.py." % (len(p2_fns), ", ".join(f["id"] for f in p2_fns)), bold=False, font="Times New Roman", size=9.0)
    set_cell_single(row_sum.cells[4], "Approved\n%s" % DOC_DATE, bold=False, font="Times New Roman", size=9.0)

    emit(clone(proto["spacer"]))
    emit(fill_p(proto["sign_date"], ["HCM, %s" % DOC_DATE_EN]))
    emit(fill_p(proto["sign_team"], [
        "FOR THE SMARTOJT ENGINEERING TEAM (NHÓM 2 · VETERAN)\nTECH LEAD & BUSINESS ANALYST\n\n\n\nNGUYEN VAN MINH TAM"
    ]))

    # 8. Footer (exact sample style: Arial 8.5pt left, black)
    K.set_footer_text(doc.sections[0], FOOTER_TEXT, font="Arial", size=8.5)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("Generated:", OUT)
    print("Stats: MVP=%d, Phase2=%d, Total_FN=%d, Modules=%d, Tables=%d" % (
        rendered_mvp, len(p2_fns), len(C.FUNCTIONS), len(C.MODULES), len(doc.tables)
    ))


if __name__ == "__main__":
    build()
