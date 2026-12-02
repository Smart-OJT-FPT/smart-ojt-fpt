#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: generate_logical_docx_template.py
Mẫu script sinh tài liệu Word (.docx) Đặc tả Mô hình Dữ liệu Logic (Logical Data Model Specification)
chuẩn học thuật Karl Wiegers (Process Impact), IEEE 830 và kỹ năng fomatdocument:
- Bảng 6 cột chuẩn: Attribute Name, Data Type, Keys, Nullability, Default / Check, Business Description
- Viền ngoài 1.5pt (sz=12), viền trong 0.75pt (sz=6)
- Tiêu đề hàng lặp lại (tblHeader), chống gãy hàng (cantSplit)
- Phông Arial cho Heading/Header, Times New Roman cho nội dung
- Hỗ trợ đầy đủ bảng thực thể thông thường và Bảng trung gian (Junction Table)
- 0% emoji AI slop
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    """Thiết lập padding cho ô trong bảng (đơn vị dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex="F2F2F2"):
    """Tô màu nền cho ô."""
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)

def set_table_borders(table):
    """
    Thiết lập đường viền bảng chuẩn fomatdocument:
    - Viền ngoài đơn nét đậm 1.5pt (sz=12)
    - Viền trong nét đơn mảnh 0.75pt (sz=6)
    """
    tblPr = table._tbl.tblPr
    borders_xml = f'''
    <w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>
        <w:left w:val="single" w:sz="12" w:space="0" w:color="000000"/>
        <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>
        <w:right w:val="single" w:sz="12" w:space="0" w:color="000000"/>
        <w:insideH w:val="single" w:sz="6" w:space="0" w:color="000000"/>
        <w:insideV w:val="single" w:sz="6" w:space="0" w:color="000000"/>
    </w:tblBorders>
    '''
    tblPr.append(parse_xml(borders_xml))

def make_row_header(row):
    """Đánh dấu hàng tiêu đề lặp lại khi qua trang và chống ngắt đôi hàng."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))
    trPr.append(OxmlElement('w:cantSplit'))

def make_row_cant_split(row):
    """Chống gãy đôi hàng dữ liệu khi rơi vào cuối trang."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))

def create_entity_specification_table(doc, entity_name, description, columns_data):
    """
    Tạo bảng đặc tả từ điển dữ liệu 6 cột chuẩn Karl Wiegers cho 1 thực thể.
    columns_data: Danh sách tuple:
      (attr_name, data_type, key_badge, nullability, default_check, business_desc)
    """
    doc.add_heading(f"Bảng Đặc Tả: {entity_name}", level=2)
    p_desc = doc.add_paragraph()
    p_desc.add_run(f"Mô tả nghiệp vụ: {description}").italic = True
    
    table = doc.add_table(rows=1, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    headers = [
        "Attribute Name", "Data Type", "Keys", 
        "Nullability", "Default / Check", "Business Description"
    ]
    col_widths = [Inches(1.5), Inches(1.1), Inches(0.8), Inches(0.9), Inches(1.3), Inches(2.4)]
    
    # 1. Header row
    hdr_cells = table.rows[0].cells
    make_row_header(table.rows[0])
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_shading(hdr_cells[i], "F2F2F2")
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=90, right=90)
        hdr_cells[i].width = col_widths[i]
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(9.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 0, 0)
            
    # 2. Data rows
    for row_data in columns_data:
        attr_name, data_type, key_badge, nullability, default_check, bus_desc = row_data
        row_cells = table.add_row().cells
        make_row_cant_split(table.rows[-1])
        
        row_cells[0].text = attr_name
        row_cells[1].text = data_type
        row_cells[2].text = key_badge if key_badge else "None"
        row_cells[3].text = nullability
        row_cells[4].text = default_check
        row_cells[5].text = bus_desc
        
        is_pk = "PK" in key_badge
        
        for i in range(6):
            set_cell_margins(row_cells[i], top=60, bottom=60, left=90, right=90)
            row_cells[i].width = col_widths[i]
            p = row_cells[i].paragraphs[0]
            # Alignment: Col 1, 2, 3 center; Col 0, 4, 5 left
            if i in [1, 2, 3]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(0, 0, 0)
                if i == 0 and is_pk:
                    run.font.bold = True
                if i == 2 and is_pk:
                    run.font.bold = True
                    
    doc.add_paragraph() # Spacing

if __name__ == "__main__":
    print("Logical docx specification template utility ready.")
