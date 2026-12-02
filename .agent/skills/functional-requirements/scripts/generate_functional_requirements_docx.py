"""
Module: generate_functional_requirements_docx.py
Mục đích: Tự động hóa tạo tài liệu Đặc tả Yêu cầu Chức năng Hàm Backend (Functional Requirements)
Chuẩn mực: Karl Wiegers (Process Impact), IEEE 830, ISO/IEC/IEEE 29148:2018.
Tác giả: Nguyễn Văn Minh Tâm (Tech Lead & Lead Business Analyst)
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
    - Viền ngoài (top, bottom, left, right): Nét đơn đậm 1.5 pt (sz="12", color="000000")
    - Viền trong (insideH, insideV): Nét đơn mảnh 0.75 pt (sz="6", color="000000")
    """
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:left w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:right w:val="single" w:sz="12" w:space="0" w:color="000000"/>\n'
        f'  <w:insideH w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
        f'  <w:insideV w:val="single" w:sz="6" w:space="0" w:color="000000"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def format_cell_text(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10.0, font_name="Times New Roman", red=False, strike=False):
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
        run.bold = bold or red
        run.italic = italic
        run.font.strike = strike
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(255, 0, 0) if (red or strike) else RGBColor(0, 0, 0)

def add_backend_function_table(doc, fn_data):
    """
    Sinh bảng đặc tả hàm backend 14 dòng x 4 cột chuẩn Karl Wiegers.
    Độ rộng tổng: 6.5 inch (9360 dxa) chia 4 cột bằng nhau: 1.625 inch (2340 dxa).
    """
    table = doc.add_table(rows=14, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    # Khóa thuộc tính chống ngắt trang giữa dòng
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    col_widths = [Inches(1.625), Inches(1.625), Inches(1.625), Inches(1.625)]
    
    # Dòng 0: Function ID & Name (Cột 0: 1 col, Cột 1: span 3 cols)
    table.cell(0, 1).merge(table.cell(0, 3))
    format_cell_text(table.cell(0, 0), "Function ID & Name:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(0, 1), fn_data.get("id_name", ""), bold=True)
    
    # Dòng 1: Created By & Date Created (4 cột riêng)
    format_cell_text(table.cell(1, 0), "Created By:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 1), fn_data.get("created_by", ""))
    format_cell_text(table.cell(1, 2), "Date Created:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(1, 3), fn_data.get("date_created", ""))

    # Dòng 2: Reviewed By & Approval Status (4 cột riêng)
    format_cell_text(table.cell(2, 0), "Reviewed By:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 1), fn_data.get("reviewed_by", ""))
    format_cell_text(table.cell(2, 2), "Approval Status:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(2, 3), fn_data.get("status", "Approved"))

    # Dòng 3: HTTP Method & Route & Controller (4 cột riêng)
    format_cell_text(table.cell(3, 0), "HTTP Method & Route:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(3, 1), fn_data.get("route", ""), bold=True)
    format_cell_text(table.cell(3, 2), "Module / Controller:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(3, 3), fn_data.get("controller", ""))

    # Dòng 4: Authorization Role & Related Use Case (4 cột riêng)
    format_cell_text(table.cell(4, 0), "Authorization Role:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(4, 1), fn_data.get("role", "Public"))
    format_cell_text(table.cell(4, 2), "Related Use Case:", align=WD_ALIGN_PARAGRAPH.RIGHT)
    format_cell_text(table.cell(4, 3), fn_data.get("usecase", ""))

    # Các dòng từ 5 đến 13 (Cột 0: 1 col, Cột 1: span 3 cols)
    span_fields = [
        (5, "Function Description:", fn_data.get("description", "")),
        (6, "Preconditions:", fn_data.get("preconditions", "")),
        (7, "Input Parameters (Request DTO):", fn_data.get("inputs", "")),
        (8, "Processing Logic (Internal Steps):", fn_data.get("logic", "")),
        (9, "Success Response (200/201 DTO):", fn_data.get("success_output", "")),
        (10, "Error Responses Matrix:", fn_data.get("error_matrix", "")),
        (11, "Business Rules Applied:", fn_data.get("business_rules", "")),
        (12, "Database Interaction:", fn_data.get("database", "")),
        (13, "Notes & Performance Constraint:", fn_data.get("notes", ""))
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

    # Khoảng cách sau bảng
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(12)
    return table
