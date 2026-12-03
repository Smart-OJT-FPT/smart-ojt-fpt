#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_02_use_cases.py
Sinh tai lieu `docs/02. Use Case Specification.docx` cho du an SmartOJT
theo chuan Karl Wiegers, ke thua 100% dinh dang tu file mau
`/Users/nguyenvanminhtam/Documents/AI-Modern/docs/02. Use Case Specification.docx`.
"""
import copy
import os
import sys

from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import docx_kit
import generate_01_business_rules as gen01
from master_spec import catalog, data_uc

TEMPLATE_PATH = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/02. Use Case Specification.docx"
OUT_PATH = os.path.join(ROOT, "docs", "02. Use Case Specification.docx")

BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY_FOOTER = RGBColor(0x80, 0x80, 0x80)

# Map detailed BR codes -> clean Vietnamese definition from 01. Business Rules.docx
BR_DEF_BY_ID = {}
for _sub_title, _rules in gen01.SUBSYSTEMS:
    for _bid, _bdef, _btype, _bsd, _bsrc in _rules:
        BR_DEF_BY_ID[_bid] = _bdef.replace("`", "")

ACT_BY_ID = {a["id"]: a for a in catalog.ACTORS}

PRIORITY_MAP = {
    "Must": "High (Must)",
    "Should": "Medium (Should)",
    "Could": "Low (Could)",
}


_MEMBERS = {
    "Tam": "Nguyễn Văn Minh Tâm",
    "Thu": "Nguyễn Lê Kỳ Thư",
    "Anh": "Nguyễn Ngọc Anh",
    "Duong": "Quách Thế Dương",
}


def creator_of(uid):
    n = int(uid[3:])
    if n in (1, 38, 39, 41, 30, 31, 32, 33, 34, 40, 42, 43):
        return _MEMBERS["Tam"]
    if 2 <= n <= 8 or n in (35, 36, 37):
        return _MEMBERS["Anh"]
    if 9 <= n <= 15 or n in (17, 18, 19):
        return _MEMBERS["Thu"]
    return _MEMBERS["Duong"]


def set_cell_paragraphs(cell, lines, font="Times New Roman", size=10, bold_first=False, bold_headings=False):
    """Replace cell paragraphs while preserving tcPr (tcW, tcMar, shd, vAlign) of cloned template cells.
    `lines` is a list of strings OR tuples (text, is_bold).
    """
    tc = cell._tc
    for p_el in list(tc.findall(qn("w:p"))):
        tc.remove(p_el)

    if not lines:
        lines = [""]

    for idx, item in enumerate(lines):
        if isinstance(item, tuple):
            txt, is_b = item
        else:
            txt = item
            is_b = bold_first and idx == 0
        p = cell.add_paragraph()
        p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
        pf = p.paragraph_format
        pf.space_before = Pt(1.5)
        pf.space_after = Pt(1.5)
        pf.line_spacing = 1.12
        if txt:
            r = p.add_run(txt)
            docx_kit.set_run_font(r, font, size, bold=is_b, color=BLACK)


def format_flow_lines(sections, empty_text="Không có."):
    """Convert [(section_title, [step1, step2, ...]), ...] to [(text, is_bold), ...]."""
    if not sections:
        return [(empty_text, False)]
    out = []
    for title, steps in sections:
        out.append((title, True))
        for st in steps:
            out.append((st, False))
    return out


def ensure_table_rows(tbl, target_rows):
    """Adjust cloned table to exact `target_rows` by cloning row 1 (data row) or trimming extra rows."""
    while len(tbl.rows) > target_rows:
        tr = tbl.rows[-1]._tr
        tbl._tbl.remove(tr)
    while len(tbl.rows) < target_rows:
        new_tr = copy.deepcopy(tbl.rows[1]._tr)
        tbl._tbl.append(new_tr)


def add_heading_1(doc, text):
    p = docx_kit.add_p(doc, text, font="Arial", size=16, bold=True,
                       space_before=14, space_after=4, style="Heading 1", keep_with_next=True)
    return p


def add_heading_3(doc, text):
    p = docx_kit.add_p(doc, text, font="Arial", size=11, bold=True,
                       space_before=10, space_after=2, style="Heading 3", keep_with_next=True)
    return p


def build_uc_relations(u):
    parts = []
    if u.get("parent"):
        parts.append(f"Generalization của {u['parent']}")
    children = [x["id"] for x in catalog.USE_CASES if x.get("parent") == u["id"]]
    if children:
        parts.append(f"UC cha (Generalization) của {', '.join(children)}")
    if u.get("includes"):
        parts.append(f"<<include>> {', '.join(u['includes'])}")
    included_by = [x["id"] for x in catalog.USE_CASES if u["id"] in x.get("includes", [])]
    if included_by:
        parts.append(f"Được bao gồm bởi {', '.join(included_by)}")
    if u.get("extends"):
        parts.append(f"<<extend>> {', '.join(u['extends'])}")
    extended_by = [x["id"] for x in catalog.USE_CASES if u["id"] in x.get("extends", [])]
    if extended_by:
        parts.append(f"Được mở rộng bởi {', '.join(extended_by)}")
    return "; ".join(parts) if parts else "Độc lập"


def build_document():
    if not os.path.exists(TEMPLATE_PATH):
        raise FileNotFoundError(f"Template not found: {TEMPLATE_PATH}")

    tpl_tables = docx_kit.snapshot_tables(TEMPLATE_PATH)
    doc = docx_kit.open_template(TEMPLATE_PATH)

    T_REV = tpl_tables[0]
    T_ACT = tpl_tables[1]
    T_TRC = tpl_tables[2]
    T_UC = tpl_tables[3]
    T_P2 = tpl_tables[32]

    # Footer matching sample (Arial 8.5pt Bold Italic #808080, right-aligned)
    sec = doc.sections[0]
    fp = docx_kit.set_footer_text(
        sec,
        "SmartOJT Core Platform | Use Case Specification",
        font="Arial",
        size=8.5,
        align=WD_PARAGRAPH_ALIGNMENT.RIGHT,
        color=GRAY_FOOTER,
    )
    for r in fp.runs:
        r.bold = True
        r.italic = True

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    docx_kit.add_p(doc, "Use Case Specification", font="Arial", size=30, bold=True,
                   space_before=36, space_after=4, style="Heading 1")
    docx_kit.add_p(doc, "for", font="Arial", size=20, italic=True, space_before=0, space_after=4)
    docx_kit.add_p(doc, "", space_after=4)
    docx_kit.add_p(doc, "AI-Powered OJT Application & Placement",
                   font="Arial", size=24, bold=True, space_before=0, space_after=4)
    docx_kit.add_p(doc, "Confirmation System (SmartOJT), Release 1.0",
                   font="Arial", size=24, bold=True, space_before=0, space_after=24)

    meta_lines = [
        "Version 1.0 (Approved for implementation) (Tài liệu Đặc tả Use Case theo chuẩn Karl Wiegers)",
        "Dự án: SmartOJT — Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI (Đề tài 05)",
        "Môn học: AI Modern — Fall 2026 | Nhóm: Nhóm 2 · VETERAN",
        "Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)",
        "Ban Thẩm định Kỹ thuật: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương",
        "Căn cứ tiêu chuẩn: Karl Wiegers (Process Impact), BABOK® Guide v3 & ISO/IEC/IEEE 29148:2018",
        "December 2, 2026",
    ]
    for line in meta_lines:
        docx_kit.add_p(doc, line, font="Times New Roman", size=11.5, italic=True, space_before=2, space_after=2)

    pb = doc.add_paragraph()
    pb.paragraph_format.page_break_before = True

    # =========================================================================
    # REVISION HISTORY
    # =========================================================================
    docx_kit.add_p(doc, "Revision History", font="Arial", size=18, bold=True,
                   space_before=12, space_after=6, keep_with_next=True)
    docx_kit.add_p(doc, "", font="Times New Roman", size=11, space_after=6)

    rev_rows = [
        ("Nguyễn Văn Minh Tâm", "02/12/2026", "Khởi tạo cấu trúc đặc tả Use Case SmartOJT theo chuẩn Karl Wiegers 15 trường; đồng bộ 4 Main Flows (FLOW-01..04) và sơ đồ Use Case (plan/9).", "1.0 draft 1"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Bóc tách đầy đủ 41 Use Case MVP (Common, Student, Recruiter, Admin, System/Scheduler) và đưa UC-26 (Verify GitHub evidence with AI, Could) vào mục Phase 2 theo quyết định DOC-01.", "1.0 draft 2"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Đồng bộ đăng nhập FEID nội bộ (UC-39, UC-40, UC-41), bỏ UC-16 (không tự đăng ký), bổ sung UC-42 (Chatbot Escalation & RAG KB) và UC-43 (FAP Export) theo DOC-03/DOC-09; kiểm tra chéo 100% mã BR từ 01. Business Rules.docx.", "1.0"),
    ]
    t_rev = docx_kit.clone_table(doc, T_REV)
    ensure_table_rows(t_rev, 1 + len(rev_rows))
    for ri, row_vals in enumerate(rev_rows, 1):
        for ci, val in enumerate(row_vals):
            set_cell_paragraphs(t_rev.rows[ri].cells[ci], [val], font="Times New Roman", size=10)

    # =========================================================================
    # 1. ACTORS & USE CASE SUMMARY
    # =========================================================================
    add_heading_1(doc, "1. Tác nhân và danh mục Use Case")
    docx_kit.add_p(
        doc,
        "Tài liệu này là nguồn đặc tả chính thức cho toàn bộ Use Case của nền tảng SmartOJT. "
        "User là tác nhân trừu tượng gốc giữ các Use Case xác thực dùng chung (UC-01, UC-38, UC-39, UC-41); "
        "ba tác nhân chính Student (Sinh viên), Recruiter (Đơn vị tiếp nhận) và Admin (Phòng Quan hệ Doanh nghiệp - QHDN) "
        "kế thừa từ User theo quan hệ Generalization trên Use Case Diagram. "
        "Mã định danh Use Case giữ nguyên từ sơ đồ plan/9 (UC-01 đến UC-43; bỏ UC-16 do hệ thống không có chức năng tự đăng ký theo DOC-03/DOC-09).",
        font="Times New Roman", size=11, space_after=4,
    )
    docx_kit.add_p(
        doc,
        "Tác nhân và hệ thống phụ (Secondary Actors): Google OAuth 2.0 (xác thực Google), AI Service "
        "(FastAPI + Gemini 3.8 Flash + Qdrant, chỉ giao tiếp qua Backend với X-Internal-Api-Key), "
        "Scheduler (HostedService kích hoạt tác vụ định kỳ trong Backend), Email Service (Gmail SMTP) và FAP giả lập "
        "(trao đổi danh sách đủ điều kiện đầu kỳ và file kết quả OJT cuối đợt). "
        "Cloudinary (lưu CV PDF riêng tư qua Signed URL) và SignalR (thông báo thời gian thực trong ứng dụng) là hạ tầng nội bộ hệ thống; "
        "tài khoản FEID là xác thực nội bộ do Admin cấp (DOC-02, DOC-03).",
        font="Times New Roman", size=11, space_after=6,
    )

    actor_rows = [
        (
            "User (Tác nhân trừu tượng)",
            "UC-01 Đăng nhập (UC cha); UC-38 Đăng nhập bằng Google; UC-39 Đăng nhập bằng FEID; UC-41 Đổi mật khẩu (bắt buộc lần đầu với FEID)",
        ),
        (
            "Student (Sinh viên FPTU)",
            "Kế thừa Use Case của User cùng: UC-02 Quản lý CV; UC-03 Quản lý hồ sơ cá nhân; UC-04 Tìm kiếm & lọc vị trí; "
            "UC-05 Xem chi tiết vị trí; UC-06 Nộp đơn vào vị trí; UC-07 Theo dõi trạng thái đơn; UC-08 Xác nhận hoặc đổi ca phỏng vấn; "
            "UC-09 Phản hồi lời mời (Accept / Decline); UC-10 Xem thông báo; UC-11 Hỏi chatbot OJT (RAG); "
            "UC-12 Kiểm tra hạn nộp và chỉ tiêu; UC-13 Pre-Apply CV Coach với AI; UC-14 Đổi lịch bằng ngôn ngữ tự nhiên với AI; "
            "UC-15 Chốt một vị trí duy nhất",
        ),
        (
            "Recruiter (Đơn vị tiếp nhận)",
            "UC-38 Đăng nhập bằng Google (gồm đăng ký đơn vị lần đầu); UC-17 Quản lý tin tuyển dụng; UC-18 Xem danh sách ứng viên; "
            "UC-19 Xét duyệt đơn (Shortlisted / Rejected); UC-20 Đặt lịch phỏng vấn; UC-21 Ghi kết quả phỏng vấn; "
            "UC-22 Gửi lời mời (Offer); UC-23 Theo dõi sinh viên đã xác nhận; UC-24 Đánh giá JD với AI; "
            "UC-25 Matching có dẫn chứng với AI; UC-27 Kiểm tra trùng lịch phỏng vấn; UC-28 Sinh câu hỏi phỏng vấn với AI; "
            "UC-29 Soạn rubric & email phản hồi với AI. Thuộc Phase 2: UC-26 Đối chiếu GitHub với AI",
        ),
        (
            "Admin (Phòng QHDN)",
            "UC-38 Đăng nhập bằng Google; UC-30 Phê duyệt đơn vị và tin tuyển dụng; UC-31 Quản lý người dùng; "
            "UC-32 Quản lý danh mục, kỳ OJT và cấu hình; UC-33 Xem thống kê tổng quan; UC-34 Thống kê thiếu hụt kỹ năng; "
            "UC-40 Nhập SV đủ điều kiện từ FAP và cấp tài khoản FEID; UC-42 Trả lời câu hỏi chatbot chuyển lên và quản lý tri thức RAG; "
            "UC-43 Xuất kết quả OJT sang FAP",
        ),
        (
            "Scheduler (Bộ lập lịch nền)",
            "UC-35 Tự đóng tin hết hạn; UC-36 Thu hồi Offer quá hạn và hoàn chỉ tiêu; UC-37 Gửi nhắc lịch phỏng vấn và hạn Offer",
        ),
    ]
    t_act = docx_kit.clone_table(doc, T_ACT)
    ensure_table_rows(t_act, 1 + len(actor_rows))
    for ri, (act_name, uc_list) in enumerate(actor_rows, 1):
        set_cell_paragraphs(t_act.rows[ri].cells[0], [act_name], font="Times New Roman", size=10, bold_first=True)
        set_cell_paragraphs(t_act.rows[ri].cells[1], [uc_list], font="Times New Roman", size=10)

    # =========================================================================
    # 2. TRACEABILITY MATRIX (UC <-> DIAGRAM <-> FN)
    # =========================================================================
    add_heading_1(doc, "2. Ma trận truy vết Use Case ↔ Diagram ↔ Hàm backend")
    docx_kit.add_p(
        doc,
        "Bảng dưới đây ánh xạ khép kín toàn bộ 42 Use Case (41 Use Case MVP và 01 Use Case Phase 2) "
        "từ mã Use Case, tên tiếng Việt, nhãn hiển thị trên Use Case Diagram (plan/9) sang danh sách hàm Backend (FN-*) và giai đoạn phát hành.",
        font="Times New Roman", size=11, space_after=6,
    )

    t_trc = docx_kit.clone_table(doc, T_TRC)
    ensure_table_rows(t_trc, 1 + len(catalog.USE_CASES))
    for _r in t_trc.rows[0].cells[3].paragraphs[0].runs:
        _r.text = _r.text.replace("Hàm FR_Master (FN-)", "Hàm backend (FN-)")
    for ri, u in enumerate(catalog.USE_CASES, 1):
        uid = u["id"]
        detail = data_uc.UC_DETAILS[uid]
        fns = ", ".join(f["id"] for f in catalog.functions_of(uid))
        phase_lbl = "MVP" if u["phase"] == "MVP" else "Phase 2"
        vals = [
            uid,
            f"{u['name_vi']} ({u['priority']})",
            detail["diagram_label"],
            fns,
            phase_lbl,
        ]
        for ci, val in enumerate(vals):
            set_cell_paragraphs(t_trc.rows[ri].cells[ci], [val], font="Times New Roman", size=10, bold_first=(ci == 0))

    # =========================================================================
    # 3..7 DETAILED USE CASE SPECIFICATIONS BY GROUP
    # =========================================================================
    groups = [
        ("3. Đặc tả Use Case dùng chung (Common: UC-01, UC-38, UC-39, UC-41)", "Common", ["UC-01", "UC-38", "UC-39", "UC-41"]),
        ("4. Đặc tả Use Case Sinh viên (Student: UC-02 … UC-15)", "Student", None),
        ("5. Đặc tả Use Case Đơn vị tiếp nhận (Recruiter: UC-17 … UC-29, trừ UC-26)", "Recruiter", None),
        ("6. Đặc tả Use Case Quản trị viên (Admin: UC-30 … UC-34, UC-40, UC-42, UC-43)", "Admin", None),
        ("7. Đặc tả Use Case Tự động hóa Hệ thống (System / Scheduler: UC-35 … UC-37)", "System", None),
    ]

    mvp_count = 0
    for sec_title, grp_name, explicit_order in groups:
        add_heading_1(doc, sec_title)
        if explicit_order:
            ucs_in_group = [catalog.UC_BY_ID[uid] for uid in explicit_order]
        else:
            ucs_in_group = [u for u in catalog.USE_CASES if u["group"] == grp_name and u["phase"] == "MVP"]

        for u in ucs_in_group:
            uid = u["id"]
            d = data_uc.UC_DETAILS[uid]
            mvp_count += 1

            add_heading_3(doc, f"{uid}: {u['name_vi']}")

            t_uc = docx_kit.clone_table(doc, T_UC)
            # Row 0: ID and Name
            set_cell_paragraphs(t_uc.rows[0].cells[1], [f"{uid} {u['name_vi']} ({u['name_en']})"], font="Times New Roman", size=10, bold_first=True)
            # Row 1: Created By / Date Created
            set_cell_paragraphs(t_uc.rows[1].cells[1], [creator_of(uid)], font="Times New Roman", size=10)
            set_cell_paragraphs(t_uc.rows[1].cells[3], [d["date_created"]], font="Times New Roman", size=10)
            # Row 2: Primary Actor / Secondary Actors
            prim_vi = ACT_BY_ID[u["actor_primary"]]["name_vi"]
            sec_names = [ACT_BY_ID[s]["name_vi"] for s in u["actors_secondary"]]
            sec_vi = "; ".join(sec_names) if sec_names else "Không có"
            set_cell_paragraphs(t_uc.rows[2].cells[1], [prim_vi], font="Times New Roman", size=10)
            set_cell_paragraphs(t_uc.rows[2].cells[3], [sec_vi], font="Times New Roman", size=10)
            # Row 3: Description
            set_cell_paragraphs(t_uc.rows[3].cells[1], [d["description_vi"]], font="Times New Roman", size=10)
            # Row 4: Trigger
            set_cell_paragraphs(t_uc.rows[4].cells[1], [d["trigger_vi"]], font="Times New Roman", size=10)
            # Row 5: Preconditions
            set_cell_paragraphs(t_uc.rows[5].cells[1], d["preconditions_vi"], font="Times New Roman", size=10)
            # Row 6: Postconditions
            set_cell_paragraphs(t_uc.rows[6].cells[1], d["postconditions_vi"], font="Times New Roman", size=10)
            # Row 7: Normal Flow
            set_cell_paragraphs(t_uc.rows[7].cells[1], format_flow_lines(d["normal_flow_vi"]), font="Times New Roman", size=10)
            # Row 8: Alternative Flows
            set_cell_paragraphs(t_uc.rows[8].cells[1], format_flow_lines(d["alternative_flows_vi"]), font="Times New Roman", size=10)
            # Row 9: Exceptions
            set_cell_paragraphs(t_uc.rows[9].cells[1], format_flow_lines(d["exceptions_vi"]), font="Times New Roman", size=10)
            # Row 10: Priority
            set_cell_paragraphs(t_uc.rows[10].cells[1], [PRIORITY_MAP[u["priority"]]], font="Times New Roman", size=10)
            # Row 11: Frequency of Use
            set_cell_paragraphs(t_uc.rows[11].cells[1], [d["frequency_vi"]], font="Times New Roman", size=10)
            # Row 12: Business Rules (resolved dynamically from 01. Business Rules)
            br_lines = []
            for br_id in d["brs"]:
                br_def = BR_DEF_BY_ID.get(br_id)
                if not br_def:
                    raise KeyError(f"Unknown BR code {br_id} in {uid}")
                br_lines.append(f"{br_id}: {br_def}")
            set_cell_paragraphs(t_uc.rows[12].cells[1], br_lines, font="Times New Roman", size=10)
            # Row 13: Other Information
            fns = ", ".join(f["id"] for f in catalog.functions_of(uid))
            flows = ", ".join(u["flows"])
            other_lines = [
                f"Diagram: {d['diagram_label']}.",
                f"Quan hệ Use Case: {build_uc_relations(u)}.",
                f"Hàm backend: {fns}.",
                f"Main Flow liên quan: {flows}.",
            ]
            if d["other_vi"]:
                other_lines.append(d["other_vi"])
            set_cell_paragraphs(t_uc.rows[13].cells[1], other_lines, font="Times New Roman", size=10)
            # Row 14: Assumptions
            set_cell_paragraphs(t_uc.rows[14].cells[1], [d["assumptions_vi"]], font="Times New Roman", size=10)

            docx_kit.add_p(doc, "", font="Times New Roman", size=11, space_after=4)

    # =========================================================================
    # 8. PHASE 2 USE CASES (COULD / NGOÀI MVP)
    # =========================================================================
    add_heading_1(doc, "8. Use Case ngoài MVP (Phase 2)")
    docx_kit.add_p(
        doc,
        "Theo quyết định phạm vi DOC-01 (chỉ đặc tả chi tiết các Use Case mức Must và Should trong MVP), "
        "Use Case mức Could sau đây xuất hiện trên Use Case Diagram nhưng được xếp vào giai đoạn Phase 2. "
        "Ngoài ra, các quy trình ngoài phạm vi SmartOJT theo plan/1 mục 6 gồm: OJT nước ngoài (Phòng IC-PDP), "
        "đề xuất doanh nghiệp ngoài danh sách (MOU qua email), xét điều kiện tín chỉ và chấm điểm đánh giá cuối kỳ do nhà trường/doanh nghiệp thực hiện độc lập.",
        font="Times New Roman", size=11, space_after=6,
    )

    p2_ucs = [u for u in catalog.USE_CASES if u["phase"] != "MVP"]
    t_p2 = docx_kit.clone_table(doc, T_P2)
    ensure_table_rows(t_p2, 1 + len(p2_ucs))
    for ri, u in enumerate(p2_ucs, 1):
        uid = u["id"]
        d = data_uc.UC_DETAILS[uid]
        fns = ", ".join(f["id"] for f in catalog.functions_of(uid))
        set_cell_paragraphs(t_p2.rows[ri].cells[0], [d["diagram_label"]], font="Times New Roman", size=10)
        set_cell_paragraphs(t_p2.rows[ri].cells[1], [f"{uid} ({u['priority']})"], font="Times New Roman", size=10, bold_first=True)
        set_cell_paragraphs(t_p2.rows[ri].cells[2], [f"{u['name_vi']} — Hàm dự kiến: {fns}. {d['description_vi']}"], font="Times New Roman", size=10)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    cp = doc.core_properties
    cp.title = "Use Case Specification - SmartOJT"
    cp.author = "Nhóm 2 · VETERAN"
    cp.last_modified_by = "Nhóm 2 · VETERAN"
    cp.subject = "SmartOJT Core Platform | Use Case Specification"
    cp.keywords = "SmartOJT, Use Case, OJT"
    cp.comments = ""
    doc.save(OUT_PATH)
    print(f"[OK] Đã xuất thành công: {OUT_PATH} ({mvp_count} MVP UCs + {len(p2_ucs)} Phase 2 UC)")


if __name__ == "__main__":
    build_document()
