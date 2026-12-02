"""
Module: generate_api_specification_docx.py
Mục đích: Tự động hóa tạo tài liệu Quy chuẩn Thiết kế và Đặc tả Hợp đồng API (API Specification)
Chuẩn mực: Karl Wiegers (Process Impact), OpenAPI 3.0.3, RESTful Engineering Standard.
Tác giả: Nguyễn Văn Minh Tâm (Technical Lead & Lead Business Analyst)
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Thiết lập padding bên trong ô bảng (dxa)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table):
    """
    Thiết lập đường viền bảng chuẩn Karl Wiegers:
    - Viền ngoài (top, bottom, left, right): Nét đơn đậm 1.5 pt (sz="12", color="auto")
    - Viền trong (insideH, insideV): Nét đơn mảnh 0.75 pt (sz="6", color="auto")
    """
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def format_cell_text(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10.0, font_name="Times New Roman"):
    """Định dạng typography và căn lề đoạn văn bản trong ô bảng"""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.12
    
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if i > 0:
            p = cell.add_paragraph()
            p.alignment = align
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.12
        run = p.add_run(line)
        run.bold = bold
        run.italic = italic
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0, 0, 0)

def add_team_wbs_table(doc, members):
    """
    Sinh Bảng Phân Công & Trách Nhiệm API Thành Viên (Table 0).
    Độ rộng: 6.5 inch chia 3 cột đều: 2.167 inch mỗi cột.
    """
    table = doc.add_table(rows=len(members) + 1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    # Dòng Header
    headers = ["Họ và Tên", "Mã Sinh Viên / Vai Trò", "Phân Hệ & Trách Nhiệm API"]
    for idx, h in enumerate(headers):
        format_cell_text(table.cell(0, idx), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    # Dòng Dữ liệu
    for r_idx, m in enumerate(members, start=1):
        format_cell_text(table.cell(r_idx, 0), m["name"], align=WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(table.cell(r_idx, 1), m["role"], align=WD_ALIGN_PARAGRAPH.LEFT)
        format_cell_text(table.cell(r_idx, 2), m["responsibility"], align=WD_ALIGN_PARAGRAPH.LEFT)

    for row in table.rows:
        for cell in row.cells:
            cell.width = Inches(2.167)
            set_cell_margins(cell)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(12)
    return table

def add_api_endpoint_table(doc, api_data):
    """
    Sinh Bảng Đặc Tả Hợp Đồng API 12 dòng x 4 cột chuẩn Karl Wiegers.
    Độ rộng tổng: 6.5 inch (9360 dxa) chia 4 cột bằng nhau: 1.625 inch (2340 dxa).
    """
    table = doc.add_table(rows=12, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    # Khóa thuộc tính chống gãy dòng qua trang
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    col_widths = [Inches(1.625), Inches(1.625), Inches(1.625), Inches(1.625)]
    
    # Dòng 0: Function ID & Name (Cột 0: 1 col, Cột 1: span 3 cols)
    table.cell(0, 1).merge(table.cell(0, 3))
    format_cell_text(table.cell(0, 0), "Function ID & Name:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(0, 1), api_data.get("id_name", ""), bold=True)
    
    # Dòng 1: HTTP Method & Route & Module / Controller (4 cột riêng)
    format_cell_text(table.cell(1, 0), "HTTP Method & Route:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 1), api_data.get("route", ""), bold=True)
    format_cell_text(table.cell(1, 2), "Module / Controller:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 3), api_data.get("controller", ""))

    # Dòng 2: Authorization Role & Related Use Case (4 cột riêng)
    format_cell_text(table.cell(2, 0), "Authorization Role:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 1), api_data.get("role", "Public"))
    format_cell_text(table.cell(2, 2), "Related Use Case:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 3), api_data.get("usecase", ""))

    # Các dòng từ 3 đến 11 (Cột 0: 1 col, Cột 1: span 3 cols)
    span_fields = [
        (3, "Function Description:", api_data.get("description", "")),
        (4, "Preconditions:", api_data.get("preconditions", "")),
        (5, "Input Parameters (DTO):", api_data.get("inputs", "")),
        (6, "Processing Logic:", api_data.get("logic", "")),
        (7, "Success Response:", api_data.get("success_output", "")),
        (8, "Error Responses Matrix:", api_data.get("error_matrix", "")),
        (9, "Business Rules Applied:", api_data.get("business_rules", "")),
        (10, "Database Interaction:", api_data.get("database", "")),
        (11, "Performance & SLA:", api_data.get("sla", ""))
    ]

    for row_idx, label, content in span_fields:
        table.cell(row_idx, 1).merge(table.cell(row_idx, 3))
        format_cell_text(table.cell(row_idx, 0), label, align=WD_ALIGN_PARAGRAPH.RIGHT)
        format_cell_text(table.cell(row_idx, 1), content, align=WD_ALIGN_PARAGRAPH.LEFT)

    # Cài đặt độ rộng cột chuẩn
    for row in table.rows:
        for idx, width in enumerate(col_widths):
            if idx < len(row.cells):
                row.cells[idx].width = width
                set_cell_margins(row.cells[idx])

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(12)
    return table
