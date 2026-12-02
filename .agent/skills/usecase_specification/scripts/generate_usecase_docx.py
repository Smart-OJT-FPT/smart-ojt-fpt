#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tự động sinh tài liệu Đặc tả Use Case (Use Case Specification) chuẩn Microsoft Word (.docx)
theo khuôn mẫu học thuật kinh điển của Karl Wiegers (Process Impact - Software Requirements, 3rd Edition)
trích xuất từ tài liệu gốc 'COS Use Cases.docx' (Cafeteria Ordering System, Release 1.0).

Quy chuẩn kỹ thuật:
- Page setup: Khổ Letter hoặc A4, lề 1.0 inch (1440 dxa) cả 4 cạnh.
- Typography: Arial cho Headings/Title, Times New Roman cho Body & Table cells.
- Grid 4 cột cố định cho bảng UC: [1998, 2430, 1890, 3240] dxa (Tổng 9558 dxa).
- Đường viền bảng: Viền ngoài 1.5pt (sz=12), viền trong 0.75pt (sz=6).
- Hỗ trợ 3 mẫu bảng:
  1. Full 15-field Table (UC-1 Order a Meal)
  2. Reduced 13-field Table (UC-5 Register for Payroll Deduction)
  3. Streamlined 7-field Table (UC-11 Modify a Menu)
"""

import os
import re
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

# Kích thước cột chuẩn Karl Wiegers (dxa)
UC_GRID_WIDTHS = [1998, 2430, 1890, 3240]
TOTAL_WIDTH_DXA = sum(UC_GRID_WIDTHS)  # 9558 dxa (~6.64 inches)

REV_GRID_WIDTHS = [2160, 1170, 4954, 1584]   # Table 0: Revision History
ACTOR_GRID_WIDTHS = [2448, 7110]              # Table 1: Actor to Use Cases (tổng 9558)

BORDER_XML_STANDARD = (
    f'<w:tblBorders {nsdecls("w")}>'
    f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="auto"/>'
    f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="auto"/>'
    f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="auto"/>'
    f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="auto"/>'
    f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="auto"/>'
    f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="auto"/>'
    f'</w:tblBorders>'
)

BORDER_XML_ACTOR_CATALOG = (
    f'<w:tblBorders {nsdecls("w")}>'
    f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    f'</w:tblBorders>'
)


def escape_xml(text: str) -> str:
    """Thoát ký tự XML an toàn."""
    if text is None:
        return ""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def build_run_xml(text: str, bold: bool = False, italic: bool = False, font: str = "Times New Roman", size_pt: float = 10.5, color: str = "auto") -> str:
    sz_val = int(size_pt * 2)
    b_tag = "<w:b/>" if bold else ""
    i_tag = "<w:i/>" if italic else ""
    col_tag = f'<w:color w:val="{color}"/>' if color != "auto" else '<w:color w:val="auto"/>'
    escaped_text = escape_xml(text)
    return (
        f'<w:r>'
        f'  <w:rPr>'
        f'    <w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
        f'    {b_tag}{i_tag}{col_tag}'
        f'    <w:sz w:val="{sz_val}"/><w:szCs w:val="{sz_val}"/>'
        f'  </w:rPr>'
        f'  <w:t xml:space="preserve">{escaped_text}</w:t>'
        f'</w:r>'
    )


def build_para_xml(text_or_runs, align: str = "left", before_pt: float = 1.0, after_pt: float = 1.5, line_rule: str = "240") -> str:
    jc_val = align
    if isinstance(text_or_runs, str):
        runs_xml = build_run_xml(text_or_runs)
    elif isinstance(text_or_runs, list):
        runs_xml = "".join(text_or_runs)
    else:
        runs_xml = str(text_or_runs)

    before_val = int(before_pt * 20)
    after_val = int(after_pt * 20)

    return (
        f'<w:p>'
        f'  <w:pPr>'
        f'    <w:spacing w:before="{before_val}" w:after="{after_val}" w:line="{line_rule}" w:lineRule="auto"/>'
        f'    <w:jc w:val="{jc_val}"/>'
        f'  </w:pPr>'
        f'  {runs_xml}'
        f'</w:p>'
    )


def build_cell_xml(content_paras_xml: str, width_dxa: int, span: int = 1, shade_hex: str = None) -> str:
    span_xml = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
    shd_xml = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade_hex}"/>' if shade_hex else ""
    return (
        f'<w:tc>'
        f'  <w:tcPr>'
        f'    <w:tcW w:w="{width_dxa}" w:type="dxa"/>'
        f'    {span_xml}{shd_xml}'
        f'    <w:tcMar>'
        f'      <w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
        f'      <w:left w:w="120" w:type="dxa"/><w:right w:w="120" w:type="dxa"/>'
        f'    </w:tcMar>'
        f'  </w:tcPr>'
        f'  {content_paras_xml}'
        f'</w:tc>'
    )


def build_row_xml(cells_xml: list, is_header: bool = False) -> str:
    tbl_header_xml = "<w:tblHeader/>" if is_header else ""
    return (
        f'<w:tr>'
        f'  <w:trPr>'
        f'    <w:cantSplit/>'
        f'    {tbl_header_xml}'
        f'  </w:trPr>'
        f'  {"".join(cells_xml)}'
        f'</w:tr>'
    )


def create_table_from_xml(rows_xml: list, grid_widths: list, border_xml: str = BORDER_XML_STANDARD):
    total_w = sum(grid_widths)
    grid_cols_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in grid_widths)
    xml_str = (
        f'<w:tbl {nsdecls("w")}>'
        f'  <w:tblPr>'
        f'    <w:tblW w:w="{total_w}" w:type="dxa"/>'
        f'    <w:jc w:val="center"/>'
        f'    {border_xml}'
        f'    <w:tblLayout w:type="fixed"/>'
        f'    <w:tblCellMar>'
        f'      <w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
        f'      <w:left w:w="120" w:type="dxa"/><w:right w:w="120" w:type="dxa"/>'
        f'    </w:tblCellMar>'
        f'  </w:tblPr>'
        f'  <w:tblGrid>{grid_cols_xml}</w:tblGrid>'
        f'  {"".join(rows_xml)}'
        f'</w:tbl>'
    )
    return parse_xml(xml_str)


# ---------------------------------------------------------------------------
# BẢNG REVISION HISTORY (Table 0)
# ---------------------------------------------------------------------------
def build_revision_history_table(history_records: list):
    """
    Tạo Bảng Revision History theo chuẩn COS Table 0:
    Columns: Name (2160), Date (1170), Reason For Changes (4954), Version (1584)
    """
    rows_xml = []
    headers = ["Name", "Date", "Reason For Changes", "Version"]
    header_cells = [
        build_cell_xml(
            build_para_xml(build_run_xml(h, bold=True, font="Arial", size_pt=10), align="center", before_pt=2, after_pt=2),
            w,
            shade_hex="F1F5F9"
        )
        for h, w in zip(headers, REV_GRID_WIDTHS)
    ]
    rows_xml.append(build_row_xml(header_cells, is_header=True))

    for rec in history_records:
        c0 = build_cell_xml(build_para_xml(build_run_xml(rec.get("name", ""), font="Times New Roman", size_pt=10)), REV_GRID_WIDTHS[0])
        c1 = build_cell_xml(build_para_xml(build_run_xml(rec.get("date", ""), font="Times New Roman", size_pt=10), align="center"), REV_GRID_WIDTHS[1])
        c2 = build_cell_xml(build_para_xml(build_run_xml(rec.get("reason", ""), font="Times New Roman", size_pt=10)), REV_GRID_WIDTHS[2])
        c3 = build_cell_xml(build_para_xml(build_run_xml(rec.get("version", ""), font="Times New Roman", size_pt=10), align="center"), REV_GRID_WIDTHS[3])
        rows_xml.append(build_row_xml([c0, c1, c2, c3]))

    return create_table_from_xml(rows_xml, REV_GRID_WIDTHS, BORDER_XML_STANDARD)


# ---------------------------------------------------------------------------
# BẢNG TÁC NHÂN ↔ USE CASES (Table 1)
# ---------------------------------------------------------------------------
def build_actor_to_usecases_table(actor_catalog: list):
    """
    Tạo Bảng Ánh xạ Tác nhân ↔ Danh mục Use Cases theo chuẩn COS Table 1:
    Columns: Primary Actor (2448), Use Cases (7110)
    Borders: 0.5pt (sz=4)
    """
    rows_xml = []
    headers = ["Primary Actor", "Use Cases"]
    header_cells = [
        build_cell_xml(
            build_para_xml(build_run_xml(h, bold=True, italic=True, font="Arial", size_pt=10.5), align="left", before_pt=2, after_pt=2),
            w,
            shade_hex="F8FAFC"
        )
        for h, w in zip(headers, ACTOR_GRID_WIDTHS)
    ]
    rows_xml.append(build_row_xml(header_cells, is_header=True))

    for item in actor_catalog:
        actor_name = item.get("actor", "")
        uc_list = item.get("use_cases", [])
        if isinstance(uc_list, list):
            uc_paras = "".join(build_para_xml(build_run_xml(uc, font="Times New Roman", size_pt=10.5)) for uc in uc_list)
        else:
            uc_paras = build_para_xml(build_run_xml(str(uc_list), font="Times New Roman", size_pt=10.5))

        c0 = build_cell_xml(build_para_xml(build_run_xml(actor_name, bold=True, font="Times New Roman", size_pt=10.5)), ACTOR_GRID_WIDTHS[0])
        c1 = build_cell_xml(uc_paras, ACTOR_GRID_WIDTHS[1])
        rows_xml.append(build_row_xml([c0, c1]))

    return create_table_from_xml(rows_xml, ACTOR_GRID_WIDTHS, BORDER_XML_ACTOR_CATALOG)


# ---------------------------------------------------------------------------
# BẢNG ĐẶC TẢ USE CASE 15 TRƯỜNG CHUẨN KARL WIEGERS (Table 2 / Full Spec)
# ---------------------------------------------------------------------------
def format_flow_paragraphs(flow_data):
    """
    Định dạng các đoạn văn trong Normal Flow, Alternative Flow hoặc Exceptions.
    Nhận vào text hoặc list string.
    Tự động in đậm các tiêu đề nhánh như: '1.0 Order a Single Meal', '1.1 ...', '1.0.E1 ...'.
    """
    if not flow_data:
        return build_para_xml(build_run_xml("None", italic=True, font="Times New Roman", size_pt=10))

    if isinstance(flow_data, str):
        lines = [l.strip() for l in flow_data.split("\n") if l.strip()]
    else:
        lines = [str(l).strip() for l in flow_data if str(l).strip()]

    branch_re = re.compile(r"^(\d+\.\d+(\.E\d+)?|[A-Z]+-\d+) ")
    paras_xml = []
    for line in lines:
        is_branch_heading = bool(branch_re.match(line))
        # Nếu là bước thụt lề 2a, 2b hoặc return
        is_return = "Return to step" in line or line.startswith("2a.") or line.startswith("2b.")
        p = build_para_xml(
            build_run_xml(line, bold=is_branch_heading, italic=False, font="Times New Roman", size_pt=10),
            align="left",
            before_pt=3.0 if is_branch_heading else 1.0,
            after_pt=1.5
        )
        paras_xml.append(p)

    return "".join(paras_xml)


def build_usecase_table(uc_dict: dict, mode: str = "full"):
    """
    Tạo Bảng Đặc tả Use Case chi tiết:
    - mode="full": 15 trường đầy đủ (như Table 2: UC-1)
    - mode="reduced": 13 trường (như Table 3: UC-5, bỏ freq và assume)
    - mode="streamlined": 7 trường (như Table 4: UC-11)
    """
    rows_xml = []
    W = UC_GRID_WIDTHS
    merged_width = sum(W[1:])  # 7560 dxa

    def label_cell(text, width=W[0]):
        return build_cell_xml(
            build_para_xml(build_run_xml(text, bold=True, font="Times New Roman", size_pt=10), align="right"),
            width,
            shade_hex="F8FAFC"
        )

    def full_cell(paras_xml):
        return build_cell_xml(paras_xml, merged_width, span=3)

    # Row 0: ID and Name
    uc_id_name = f"{uc_dict.get('id', '')} {uc_dict.get('name', '')}".strip()
    r0_c0 = label_cell("ID and Name:")
    r0_c1 = full_cell(build_para_xml(build_run_xml(uc_id_name, bold=True, font="Times New Roman", size_pt=10.5)))
    rows_xml.append(build_row_xml([r0_c0, r0_c1]))

    # Row 1: Created By | Date Created
    r1_c0 = label_cell("Created By:")
    r1_c1 = build_cell_xml(build_para_xml(build_run_xml(uc_dict.get("created_by", ""), font="Times New Roman", size_pt=10)), W[1])
    r1_c2 = label_cell("Date Created:", W[2])
    r1_c3 = build_cell_xml(build_para_xml(build_run_xml(uc_dict.get("date_created", ""), font="Times New Roman", size_pt=10)), W[3])
    rows_xml.append(build_row_xml([r1_c0, r1_c1, r1_c2, r1_c3]))

    if mode == "streamlined":
        # Mode 7 trường như UC-11
        # Row 2: Description
        rows_xml.append(build_row_xml([label_cell("Description:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("description", ""), font="Times New Roman", size_pt=10)))]))
        # Row 3: Exceptions
        rows_xml.append(build_row_xml([label_cell("Exceptions:"), full_cell(format_flow_paragraphs(uc_dict.get("exceptions", "")))]))
        # Row 4: Priority
        rows_xml.append(build_row_xml([label_cell("Priority:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("priority", "Medium"), font="Times New Roman", size_pt=10)))]))
        # Row 5: Business Rules
        br_val = ", ".join(uc_dict.get("business_rules", [])) if isinstance(uc_dict.get("business_rules"), list) else str(uc_dict.get("business_rules", "None"))
        rows_xml.append(build_row_xml([label_cell("Business Rules:"), full_cell(build_para_xml(build_run_xml(br_val, font="Times New Roman", size_pt=10)))]))
        # Row 6: Other Information
        rows_xml.append(build_row_xml([label_cell("Other Information:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("other_info", "None"), font="Times New Roman", size_pt=10)))]))
        return create_table_from_xml(rows_xml, W, BORDER_XML_STANDARD)

    # Row 2: Primary Actor | Secondary Actors
    r2_c0 = label_cell("Primary Actor:")
    r2_c1 = build_cell_xml(build_para_xml(build_run_xml(uc_dict.get("primary_actor", ""), font="Times New Roman", size_pt=10)), W[1])
    r2_c2 = label_cell("Secondary Actors:", W[2])
    r2_c3 = build_cell_xml(build_para_xml(build_run_xml(uc_dict.get("secondary_actors", "None"), font="Times New Roman", size_pt=10)), W[3])
    rows_xml.append(build_row_xml([r2_c0, r2_c1, r2_c2, r2_c3]))

    # Row 3: Description
    rows_xml.append(build_row_xml([label_cell("Description:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("description", ""), font="Times New Roman", size_pt=10)))]))

    # Row 4: Trigger
    rows_xml.append(build_row_xml([label_cell("Trigger:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("trigger", ""), font="Times New Roman", size_pt=10)))]))

    # Row 5: Preconditions
    pre_list = uc_dict.get("preconditions", [])
    if isinstance(pre_list, list):
        pre_paras = "".join(build_para_xml(build_run_xml(f"PRE-{i+1}. {p}" if not p.startswith("PRE-") else p, font="Times New Roman", size_pt=10)) for i, p in enumerate(pre_list))
    else:
        pre_paras = build_para_xml(build_run_xml(str(pre_list), font="Times New Roman", size_pt=10))
    rows_xml.append(build_row_xml([label_cell("Preconditions:"), full_cell(pre_paras)]))

    # Row 6: Postconditions
    post_list = uc_dict.get("postconditions", [])
    if isinstance(post_list, list):
        post_paras = "".join(build_para_xml(build_run_xml(f"POST-{i+1}. {p}" if not p.startswith("POST-") else p, font="Times New Roman", size_pt=10)) for i, p in enumerate(post_list))
    else:
        post_paras = build_para_xml(build_run_xml(str(post_list), font="Times New Roman", size_pt=10))
    rows_xml.append(build_row_xml([label_cell("Postconditions:"), full_cell(post_paras)]))

    # Row 7: Normal Flow
    rows_xml.append(build_row_xml([label_cell("Normal Flow:"), full_cell(format_flow_paragraphs(uc_dict.get("normal_flow", [])))]))

    # Row 8: Alternative Flows
    rows_xml.append(build_row_xml([label_cell("Alternative Flows:"), full_cell(format_flow_paragraphs(uc_dict.get("alternative_flows", [])))]))

    # Row 9: Exceptions
    rows_xml.append(build_row_xml([label_cell("Exceptions:"), full_cell(format_flow_paragraphs(uc_dict.get("exceptions", [])))]))

    # Row 10: Priority
    rows_xml.append(build_row_xml([label_cell("Priority:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("priority", "Medium"), font="Times New Roman", size_pt=10)))]))

    if mode == "full":
        # Row 11: Frequency of Use
        rows_xml.append(build_row_xml([label_cell("Frequency of Use:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("frequency_of_use", "N/A"), font="Times New Roman", size_pt=10)))]))

    # Business Rules Row
    br_data = uc_dict.get("business_rules", [])
    if isinstance(br_data, list):
        br_str = ", ".join(br_data)
    else:
        br_str = str(br_data)
    rows_xml.append(build_row_xml([label_cell("Business Rules:"), full_cell(build_para_xml(build_run_xml(br_str, font="Times New Roman", size_pt=10)))]))

    # Other Information Row
    rows_xml.append(build_row_xml([label_cell("Other Information:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("other_info", "None"), font="Times New Roman", size_pt=10)))]))

    if mode == "full":
        # Row 14: Assumptions
        rows_xml.append(build_row_xml([label_cell("Assumptions:"), full_cell(build_para_xml(build_run_xml(uc_dict.get("assumptions", "None"), font="Times New Roman", size_pt=10)))]))

    return create_table_from_xml(rows_xml, W, BORDER_XML_STANDARD)


# ---------------------------------------------------------------------------
# HÀM XUẤT TÀI LIỆU HOÀN CHỈNH
# ---------------------------------------------------------------------------
def generate_usecase_specification_document(output_path: str, doc_metadata: dict, revision_history: list, actor_catalog: list, use_cases: list):
    """
    Sinh tài liệu Use Case Specification hoàn chỉnh đạt chuẩn Karl Wiegers.
    """
    doc = docx.Document()

    # Section & Page Setup
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.header_distance = Inches(0.5)
    sec.footer_distance = Inches(0.5)

    # Styles setup
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)
    normal_style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    # Header & Footer
    system_name = doc_metadata.get("system_name", "System Name")
    footer = sec.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f_run = footer_p.add_run(doc_metadata.get("copyright", "Copyright © 2026 by Development Team"))
    f_run.font.name = "Times New Roman"
    f_run.font.size = Pt(9.5)
    f_run.font.italic = True

    # 1. Title Page Elements
    p_title1 = doc.add_paragraph()
    p_title1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title1.paragraph_format.space_before = Pt(40)
    p_title1.paragraph_format.space_after = Pt(2)
    r = p_title1.add_run("Use Cases")
    r.font.name = "Arial"
    r.font.size = Pt(32)
    r.font.bold = True

    p_for = doc.add_paragraph()
    p_for.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_for.paragraph_format.space_before = Pt(2)
    p_for.paragraph_format.space_after = Pt(2)
    r_for = p_for.add_run("for")
    r_for.font.name = "Arial"
    r_for.font.size = Pt(18)

    p_sys = doc.add_paragraph()
    p_sys.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sys.paragraph_format.space_before = Pt(2)
    p_sys.paragraph_format.space_after = Pt(24)
    r_sys = p_sys.add_run(f"{system_name}, Release {doc_metadata.get('release', '1.0')}")
    r_sys.font.name = "Arial"
    r_sys.font.size = Pt(26)
    r_sys.font.bold = True

    # ByLine
    bylines = [
        f"Version {doc_metadata.get('version', '1.0')} approved",
        f"Prepared by {doc_metadata.get('prepared_by', 'Karl Wiegers')}",
        doc_metadata.get("organization", "Process Impact"),
        doc_metadata.get("date", "August 22, 2026"),
    ]
    for bl in bylines:
        p_bl = doc.add_paragraph()
        p_bl.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_bl.paragraph_format.space_before = Pt(2)
        p_bl.paragraph_format.space_after = Pt(2)
        r_bl = p_bl.add_run(bl)
        r_bl.font.name = "Arial"
        r_bl.font.size = Pt(13)

    # 2. Revision History
    p_rh = doc.add_paragraph()
    p_rh.paragraph_format.space_before = Pt(36)
    p_rh.paragraph_format.space_after = Pt(6)
    p_rh.paragraph_format.keep_with_next = True
    r_rh = p_rh.add_run("Revision History")
    r_rh.font.name = "Arial"
    r_rh.font.size = Pt(18)
    r_rh.font.bold = True

    t0 = build_revision_history_table(revision_history)
    doc.element.body.insert(len(doc.element.body) - 1, t0)

    # Dòng dẫn nhập Section 2
    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.space_before = Pt(16)
    p_intro.paragraph_format.space_after = Pt(6)
    r_intro = p_intro.add_run(f"The various user classes identified the following primary actors and use cases for the {system_name}.")
    r_intro.font.name = "Times New Roman"
    r_intro.font.size = Pt(11)

    t1 = build_actor_to_usecases_table(actor_catalog)
    doc.element.body.insert(len(doc.element.body) - 1, t1)

    # Page Break trước danh sách Use Cases chi tiết
    doc.add_page_break()

    # 3. Detailed Use Cases
    for i, uc in enumerate(use_cases):
        mode = uc.get("mode", "full")
        tbl = build_usecase_table(uc, mode=mode)
        doc.element.body.insert(len(doc.element.body) - 1, tbl)

        # Khoảng cách giữa các bảng Use Case
        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(14)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    # Test mẫu với dữ liệu từ chính COS Use Cases.docx
    sample_meta = {
        "system_name": "Cafeteria Ordering System",
        "release": "1.0",
        "version": "1.0",
        "prepared_by": "Karl Wiegers",
        "organization": "Process Impact",
        "date": "August 22, 2013",
        "copyright": "Copyright © 2013 by Karl Wiegers and Seilevel"
    }

    sample_hist = [
        {"name": "Karl Wiegers", "date": "7/13/13", "reason": "initial draft", "version": "1.0 draft 1"},
        {"name": "Karl Wiegers", "date": "8/22/13", "reason": "baseline following changes after inspection", "version": "1.0 approved"}
    ]

    sample_actors = [
        {
            "actor": "Patron",
            "use_cases": [
                "Order a Meal", "Change Meal Order", "Cancel Meal Order", "View Menu",
                "Register for Payroll Deduction", "Unregister for Payroll Deduction", "Manage Meal Subscription"
            ]
        },
        {
            "actor": "Menu Manager",
            "use_cases": ["Create a Menu", "Modify a Menu", "Delete a Menu", "Archive Menus", "Define a Meal Special"]
        },
        {
            "actor": "Cafeteria Staff",
            "use_cases": ["Prepare Meal", "Generate a Payment Request", "Request Meal Delivery", "Generate System Usage Reports"]
        },
        {
            "actor": "Meal Deliverer",
            "use_cases": ["Record Meal Delivery", "Print Delivery Instructions"]
        }
    ]

    sample_ucs = [
        {
            "id": "UC-1",
            "name": "Order a Meal",
            "created_by": "Prithvi Raj",
            "date_created": "10/4/13",
            "primary_actor": "Patron",
            "secondary_actors": "Cafeteria Inventory System",
            "description": "A Patron accesses the Cafeteria Ordering System from the corporate intranet or from a home computer to order one or more meals for delivery to a specified company location.",
            "trigger": "A Patron indicates that he wants to order a meal",
            "preconditions": [
                "Patron is logged into COS.",
                "Patron is registered for meal payments by payroll deduction."
            ],
            "postconditions": [
                "Meal order is stored in COS with a status of 'Accepted'.",
                "Inventory of available food items is updated to reflect items in this order.",
                "Remaining delivery capacity for the requested time window is updated."
            ],
            "normal_flow": [
                "1.0 Order a Single Meal",
                "1. Patron asks to view menu for a specific date. (see 1.0.E1, 1.0.E2)",
                "2. COS displays menu of available food items and the daily special.",
                "3. Patron selects one or more food items from menu. (see 1.1)",
                "4. Patron indicates that meal order is complete. (see 1.2)",
                "5. COS displays ordered menu items, individual prices, and total price, including taxes and delivery charge.",
                "6. Patron either confirms meal order (continue normal flow) or requests to modify meal order (return to step 2).",
                "7. COS displays available delivery times for the delivery date.",
                "8. Patron selects a delivery time and specifies the delivery location.",
                "9. Patron specifies payment method.",
                "10. COS confirms acceptance of the order.",
                "11. COS sends Patron an email message confirming order details, price, and delivery instructions.",
                "12. COS stores order, sends food item information to Cafeteria Inventory System, and updates available delivery times."
            ],
            "alternative_flows": [
                "1.1 Order multiple identical meals",
                "1. Patron requests a specified number of identical meals. (see 1.1.E1)",
                "2. Return to step 4 of normal flow.",
                "1.2 Order multiple meals",
                "1. Patron asks to order another meal.",
                "2. Return to step 1 of normal flow."
            ],
            "exceptions": [
                "1.0.E1 Requested date is today and current time is after today's order cutoff time",
                "1. COS informs Patron that it's too late to place an order for today.",
                "2a. If Patron cancels the meal ordering process, then COS terminates use case.",
                "2b. Else if Patron requests another date, then COS restarts use case.",
                "1.0.E2 No delivery times left",
                "1. COS informs Patron that no delivery times are available for the meal date.",
                "2a. If Patron cancels the meal ordering process, then COS terminates use case.",
                "2b. Else if Patron requests to pick the order up at the cafeteria, then continue with normal flow, but skip steps 7 and 8.",
                "1.1.E1 Insufficient inventory to fulfill multiple meal order",
                "1. COS informs Patron of the maximum number of identical meals he can order, based on current available inventory.",
                "2a. If Patron modifies number of meals ordered, then Return to step 4 of normal flow.",
                "2b. Else if Patron cancels the meal ordering process, then COS terminates use case."
            ],
            "priority": "High",
            "frequency_of_use": "Approximately 300 users, average of one usage per day. Peak usage load for this use case is between 8:00 A.M. and 10:00 A.M. local time.",
            "business_rules": ["BR-1", "BR-2", "BR-3", "BR-4", "BR-11", "BR-12", "BR-33"],
            "other_info": "Patron shall be able to cancel the meal ordering process at any time prior to confirming order.",
            "assumptions": "Assume that 15 percent of Patrons will order the daily special.",
            "mode": "full"
        },
        {
            "id": "UC-5",
            "name": "Register for Payroll Deduction",
            "created_by": "Nancy Anderson",
            "date_created": "9/15/13",
            "primary_actor": "Patron",
            "secondary_actors": "Payroll System",
            "description": "Cafeteria patrons who use the COS and have meals delivered must be registered for payment through payroll deduction.",
            "trigger": "Patron requests to register for payroll deduction, or Patron says yes when COS asks if he wants to register during ordering.",
            "preconditions": ["Patron is logged into COS."],
            "postconditions": ["Patron is registered for payroll deduction."],
            "normal_flow": [
                "5.0 Register for Payroll Deduction",
                "1. COS asks Payroll System if Patron is eligible for payroll deduction.",
                "2. Payroll System confirms eligibility.",
                "3. COS asks Patron to authorize payroll deduction for meal purchases.",
                "4. Patron authorizes payroll deduction.",
                "5. COS registers Patron for payroll deduction.",
                "6. COS informs Patron of successful registration."
            ],
            "alternative_flows": ["None"],
            "exceptions": [
                "5.0.E1 Patron is not eligible for payroll deduction",
                "1. COS informs Patron that Payroll System indicated he is not eligible.",
                "2. COS suggests other payment options.",
                "3. COS terminates use case."
            ],
            "priority": "High",
            "business_rules": ["BR-86", "BR-88"],
            "other_info": "Expect high frequency of executing this use case within first 2 weeks after system rollout.",
            "mode": "reduced"
        },
        {
            "id": "UC-11",
            "name": "Modify a Menu",
            "created_by": "Mark Hassall",
            "date_created": "10/7/13",
            "description": "The cafeteria Menu Manager may retrieve the menu for a specific date in the future and modify it by adding, removing, or changing food items.",
            "exceptions": ["No menu exists for the specified date; show an error message and let the Menu Manager select another date."],
            "priority": "High",
            "business_rules": ["BR-24"],
            "other_info": "Certain food items will not be deliverable, so the menu presented to Patrons ordering food for delivery will be a subset of the full menu.",
            "mode": "streamlined"
        }
    ]

    out_file = "/Users/nguyenvanminhtam/Documents/Semester 5/SWP391/plan/9. UseCase Specification/Sample_COS_Generated.docx"
    generate_usecase_specification_document(out_file, sample_meta, sample_hist, sample_actors, sample_ucs)
    print(f"Generated successfully: {out_file}")
