"""
Module: generate_nfr_docx.py
Mục đích: Tự động hóa tạo Biểu mẫu Đặc tả Yêu cầu Phi Chức năng (Nonfunctional Requirements Specification Template)
Chuẩn mực: Karl Wiegers (Process Impact - Software Requirements, 3rd Edition, Chương 9, 10, 14), 
           Tom Gilb (Planguage), ISO/IEC/IEEE 29148:2018 và IEEE 830.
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

def set_table_borders(table, outer_sz="12", inner_sz="6"):
    """
    Thiết lập đường viền bảng chuẩn Karl Wiegers (Process Impact):
    - Viền ngoài (top, bottom, left, right): Nét đơn đậm 1.5 pt (sz="12", color="000000")
    - Viền trong (insideH, insideV): Nét đơn mảnh 0.75 pt (sz="6", color="000000")
    """
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>\n'
        f'  <w:left w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>\n'
        f'  <w:bottom w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>\n'
        f'  <w:right w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>\n'
        f'  <w:insideH w:val="single" w:sz="{inner_sz}" w:space="0" w:color="000000"/>\n'
        f'  <w:insideV w:val="single" w:sz="{inner_sz}" w:space="0" w:color="000000"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def set_cell_background(cell, fill_hex="F2F2F2"):
    """Thiết lập màu nền xám nhạt kỹ thuật cho ô tiêu đề bảng"""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def format_cell_text(cell, text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, 
                     font_size=10.0, font_name="Times New Roman", red=False, strike=False,
                     space_before=1.5, space_after=1.5, line_spacing=1.12):
    """Định dạng typography và căn lề đoạn văn bản trong ô bảng"""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if i > 0:
            p = cell.add_paragraph()
            p.alignment = align
            p.paragraph_format.space_before = Pt(space_before * 0.7)
            p.paragraph_format.space_after = Pt(space_after * 0.7)
            p.paragraph_format.line_spacing = line_spacing
        run = p.add_run(line)
        run.bold = bold or red
        run.italic = italic
        run.font.strike = strike
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(255, 0, 0) if (red or strike) else RGBColor(0, 0, 0)

def add_heading_1(doc, text):
    """Tạo Heading 1 chuẩn Karl Wiegers (Arial 14pt Bold, Space before 14pt, after 4pt)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Arial"
    run.font.size = Pt(14)
    run.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_heading_2(doc, text):
    """Tạo Heading 2 chuẩn Karl Wiegers (Arial 12pt Bold, Space before 10pt, after 3pt)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Arial"
    run.font.size = Pt(12)
    run.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_heading_3(doc, text):
    """Tạo Heading 3 chuẩn Karl Wiegers (Arial 11pt Bold Italic, Space before 8pt, after 2pt)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Arial"
    run.font.size = Pt(11)
    run.bold = True
    run.italic = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_body_p(doc, text, bold_prefix="", italic=False):
    """Thêm đoạn văn bản nội dung (Times New Roman 11pt, Regular, Line Spacing 1.15)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(11)
        r_pre.bold = True
        r_pre.font.color.rgb = RGBColor(0, 0, 0)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.italic = italic
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_guidance_box(doc, text):
    """
    Thêm đoạn văn bản hướng dẫn mẫu (Template Guidance Prompt) theo phong cách Process Impact:
    In nghiêng trong ngoặc vuông, màu xám đậm kỹ thuật (#333333), phông Times New Roman 10.5pt.
    """
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(f"[{text}]")
    run.font.name = "Times New Roman"
    run.font.size = Pt(10.5)
    run.italic = True
    run.font.color.rgb = RGBColor(60, 60, 60)
    return p

def add_requirement_item(doc, req_id, statement):
    """Thêm một mục phát biểu yêu cầu chuẩn (ví dụ: CO-1, UI-1, PER-1)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.left_indent = Inches(0.25)
    
    r_id = p.add_run(f"{req_id}:\t")
    r_id.font.name = "Times New Roman"
    r_id.font.size = Pt(11)
    r_id.bold = True
    
    r_st = p.add_run(statement)
    r_st.font.name = "Times New Roman"
    r_st.font.size = Pt(11)
    return p

def apply_row_protections(row, is_header=False):
    """Áp dụng cantSplit và tblHeader cho hàng của bảng"""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    if is_header:
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

def render_table_helper(doc, headers, data, col_w):
    """Render bảng chuẩn Karl Wiegers với viền đen kỹ thuật và bảo vệ ngắt trang"""
    tbl = doc.add_table(rows=len(data)+1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    
    apply_row_protections(tbl.rows[0], is_header=True)
    for c_idx, h_text in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        cell.width = col_w[c_idx]
        set_cell_margins(cell)
        set_cell_background(cell, "EAEAEA")
        format_cell_text(cell, h_text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT)

    for r_idx, r_data in enumerate(data):
        row = tbl.rows[r_idx+1]
        apply_row_protections(row)
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_w[c_idx]
            set_cell_margins(cell)
            format_cell_text(cell, val, bold=(c_idx==0), align=WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

def add_planguage_box(doc, pl_data):
    """
    Sinh bảng đặc tả Thuộc tính Chất lượng chuẩn Planguage (Tom Gilb & Karl Wiegers).
    Bảng 2 cột: Cột 0 (Nhãn từ khóa Planguage, w=1.65", Right-aligned), Cột 1 (Nội dung, w=4.85", Left-aligned).
    """
    fields = [
        ("TAG:", pl_data.get("tag", "[Unique Tag, e.g. Quality.Performance.ResponseTime]"), True),
        ("QUALITY ATTRIBUTE:", pl_data.get("attribute", "[Attribute Name & Sub-characteristic, e.g. Performance / Latency]"), True),
        ("AMBITION:", pl_data.get("ambition", "[High-level purpose or user objective leading to this requirement]"), False),
        ("SCALE:", pl_data.get("scale", "[Units of measurement, e.g. elapsed seconds between request and display]"), False),
        ("METER:", pl_data.get("meter", "[Measurement method, test tool, and operational profile used to measure]"), False),
        ("BASELINE:", pl_data.get("baseline", "[Current performance level of the legacy or existing system]"), False),
        ("GOAL (TARGET):", pl_data.get("goal", "[Minimum acceptable achievement level required for acceptance]"), True),
        ("STRETCH & WISH:", pl_data.get("stretch_wish", "[STRETCH: More desirable target; WISH: Ideal outcome]"), False),
        ("FAIL THRESHOLD:", pl_data.get("fail", "[Failure condition that triggers requirement rejection]"), True, True),
        ("CONSTRAINTS & CONDITIONS:", pl_data.get("constraints", "[Testing environment conditions, hardware profile, network bandwidth]"), False),
        ("STAKEHOLDER & SOURCE:", pl_data.get("source", "[Originating stakeholder, business rule authority, or SLA reference]"), False)
    ]
    
    tbl = doc.add_table(rows=len(fields), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    col_widths = [Inches(1.65), Inches(4.85)]
    for r_idx, f_info in enumerate(fields):
        row = tbl.rows[r_idx]
        apply_row_protections(row)
        
        lbl, val, is_bold = f_info[0], f_info[1], f_info[2]
        is_red = f_info[3] if len(f_info) > 3 else False
        
        cell_lbl = row.cells[0]
        cell_lbl.width = col_widths[0]
        set_cell_margins(cell_lbl)
        format_cell_text(cell_lbl, lbl, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, font_size=9.5)
        
        cell_val = row.cells[1]
        cell_val.width = col_widths[1]
        set_cell_margins(cell_val)
        format_cell_text(cell_val, val, bold=is_bold, red=is_red, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=9.5)
        
        if r_idx == 0:
            set_cell_background(cell_lbl, "F0F0F0")
            set_cell_background(cell_val, "F0F0F0")

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

def build_process_impact_cover_page(doc, project_name="Cafeteria Ordering System", release="Release 1.0", 
                                   version="Version 1.0 approved", author="Karl Wiegers", 
                                   org="Process Impact", date="October 6, 2026", 
                                   copyright_text="Copyright © 2026 by Karl Wiegers and Process Impact"):
    """
    Xây dựng trang bìa chuẩn xác 100% theo mẫu của Karl Wiegers (Process Impact) từ ảnh media_1791295817888.png:
    - Header góc trái: Tên tài liệu & Page 1
    - Đường gạch ngang đen đậm (thick black line)
    - Tiêu đề chính căn phải (Arial 30pt Bold)
    - "for" căn phải (Arial 18pt Bold)
    - Tên hệ thống & Release căn phải (Arial 28pt Bold)
    - Khối Metadata căn phải (Arial 13pt Bold)
    - Footer căn giữa dưới cùng: Dòng Copyright
    """
    s0 = doc.sections[0]
    s0.top_margin = Inches(0.8)
    s0.bottom_margin = Inches(0.8)
    s0.left_margin = Inches(1.0)
    s0.right_margin = Inches(1.0)
    s0.different_first_page_header_footer = True

    # 1. Top header line 1
    p_h1 = doc.add_paragraph()
    p_h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_h1.paragraph_format.space_before = Pt(0)
    p_h1.paragraph_format.space_after = Pt(0)
    r1 = p_h1.add_run(f"Nonfunctional Requirements Specification for {project_name}")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(10)
    r1.font.italic = True
    r1.bold = True

    # 2. Top header line 2 (Page 1) kèm đường gạch ngang đen đậm bên dưới
    p_h2 = doc.add_paragraph()
    p_h2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_h2.paragraph_format.space_before = Pt(0)
    p_h2.paragraph_format.space_after = Pt(24)
    r2 = p_h2.add_run("Page 1")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(10)
    r2.font.italic = True
    r2.bold = True

    # Đường viền dưới đậm 4.5pt (sz="36") mô phỏng thanh ngang đen
    pPr = p_h2._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="36" w:space="8" w:color="000000"/></w:pBdr>')
    pPr.append(pBdr)

    # 3. Tiêu đề tài liệu căn phải
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_title.paragraph_format.space_before = Pt(45)
    p_title.paragraph_format.space_after = Pt(14)
    r_title = p_title.add_run("Nonfunctional Requirements\nSpecification")
    r_title.font.name = "Arial"
    r_title.font.size = Pt(30)
    r_title.bold = True

    # 4. "for"
    p_for = doc.add_paragraph()
    p_for.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_for.paragraph_format.space_before = Pt(10)
    p_for.paragraph_format.space_after = Pt(14)
    r_for = p_for.add_run("for")
    r_for.font.name = "Arial"
    r_for.font.size = Pt(18)
    r_for.bold = True

    # 5. Tên hệ thống & Phiên bản phát hành
    p_sys = doc.add_paragraph()
    p_sys.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sys.paragraph_format.space_before = Pt(10)
    p_sys.paragraph_format.space_after = Pt(45)
    r_sys = p_sys.add_run(f"{project_name},\n{release}")
    r_sys.font.name = "Arial"
    r_sys.font.size = Pt(28)
    r_sys.bold = True

    # 6. Khối ByLine Metadata căn phải
    p_by = doc.add_paragraph()
    p_by.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_by.paragraph_format.space_before = Pt(0)
    p_by.paragraph_format.space_after = Pt(100)
    p_by.paragraph_format.line_spacing = 1.3
    r_by = p_by.add_run(f"{version}\nPrepared by {author}\n{org}\n{date}")
    r_by.font.name = "Arial"
    r_by.font.size = Pt(13)
    r_by.bold = True

    # 7. Dòng Copyright dưới cùng căn giữa
    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_foot.paragraph_format.space_before = Pt(20)
    p_foot.paragraph_format.space_after = Pt(0)
    r_foot = p_foot.add_run(copyright_text)
    r_foot.font.name = "Times New Roman"
    r_foot.font.size = Pt(10)
    r_foot.font.italic = True

def setup_body_section(doc, project_name="Cafeteria Ordering System", copyright_text="Copyright © 2026 by Karl Wiegers and Process Impact"):
    """Tạo ngắt trang sang Section thân bài với Header/Footer chuẩn cho các trang tiếp theo"""
    doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    s1 = doc.sections[1]
    s1.top_margin = Inches(1.0)
    s1.bottom_margin = Inches(1.0)
    s1.left_margin = Inches(1.0)
    s1.right_margin = Inches(1.0)
    
    # Header các trang nội dung
    hdr = s1.header
    p_hdr = hdr.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r_hdr = p_hdr.add_run(f"Nonfunctional Requirements Specification for {project_name}\tPage ")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(9.5)
    r_hdr.font.italic = True
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    p_hdr._p.append(fld)
    
    # Footer các trang nội dung
    ftr = s1.footer
    p_ftr = ftr.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_ftr = p_ftr.add_run(copyright_text)
    r_ftr.font.name = "Times New Roman"
    r_ftr.font.size = Pt(9.5)
    r_ftr.font.italic = True

def build_template_body(doc):
    """
    Xây dựng phần thân tài liệu Biểu mẫu (Template):
    Chỉ tập trung vào HƯỚNG DẪN TRÌNH BÀY (Guidance Prompts) và KHUNG MẪU ĐIỀN (Fill-in Placeholders).
    Không nhồi nhét lý thuyết dông dài.
    """
    # Trang 2: Revision History & Table of Contents
    p_rh = doc.add_paragraph()
    r = p_rh.add_run("Revision History")
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.bold = True
    
    rh_headers = ["Name", "Date", "Reason For Changes", "Version"]
    rh_data = [
        ("Karl Wiegers", "06/10/2026", "Initial baseline draft for release 1.0", "1.0 draft"),
        ("[Author Name]", "[DD/MM/YYYY]", "[Description of changes and review feedback]", "[1.0 approved]")
    ]
    render_table_helper(doc, rh_headers, rh_data, [Inches(1.5), Inches(1.1), Inches(2.8), Inches(1.1)])
    
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.space_before = Pt(14)
    r_toc = p_toc.add_run("Table of Contents")
    r_toc.font.name = "Arial"
    r_toc.font.size = Pt(14)
    r_toc.bold = True
    
    add_guidance_box(doc, "Insert Table of Contents here using Word's References -> Table of Contents feature.")
    
    doc.add_page_break()

    # 1. Introduction
    add_heading_1(doc, "1. Introduction")
    
    add_heading_2(doc, "1.1. Purpose")
    add_guidance_box(doc, 
        "Identify the product whose nonfunctional requirements are specified in this document, "
        "including the revision or release number. State whether this specification covers the entire "
        "system or only specific subsystems or release stages.")
    add_body_p(doc, 
        "This Nonfunctional Requirements Specification describes the quality attributes, design and "
        "implementation constraints, and external interface requirements for Release 1.0 of the [System Name].")

    add_heading_2(doc, "1.2. Document Conventions")
    add_guidance_box(doc, 
        "Describe any standards, typographical conventions, or measurement notations followed in this document. "
        "Identify requirement identification tags (e.g., CO-x for constraints, UI-x for user interfaces, "
        "and NFR-xxx for quality attributes) and priority indicators.")
    add_body_p(doc,
        "Every requirement in this document is uniquely identified by an alphanumeric tag. "
        "Critical quality attributes are specified using Tom Gilb's Planguage keyword notation.")

    add_heading_2(doc, "1.3. Project Scope and System Overview")
    add_guidance_box(doc, 
        "Provide a short description of the software being specified, its purpose, and target user classes. "
        "Reference the project's Vision and Scope document if available.")

    add_heading_2(doc, "1.4. References")
    add_guidance_box(doc, 
        "List any related documents, corporate standards, or web addresses to which this specification refers. "
        "Provide titles, version numbers, dates, and sources.")

    # 2. Nonfunctional Requirements Overview & Prioritization
    add_heading_1(doc, "2. Nonfunctional Requirements Overview & Prioritization")
    add_guidance_box(doc, 
        "Identify the primary quality attributes that drive the system's architecture and user experience. "
        "List attributes in order of relative priority established through stakeholder discussions or pairwise ranking. "
        "These priorities guide technical trade-offs when conflicting goals arise.")

    add_heading_2(doc, "Table 2.1: Quality Attribute Priority Ranking")
    pr_headers = ["Quality Attribute", "Category", "Priority Rank", "Architectural Focus / Target Summary"]
    pr_data = [
        ("Security", "External (Runtime)", "1", "Zero critical vulnerabilities; Bearer JWT authentication on all endpoints."),
        ("Integrity", "External (Runtime)", "2", "ACID transactional consistency; accurate calculation and data preservation."),
        ("Availability", "External (Runtime)", "3", "99.5% planned operational uptime during business operating hours."),
        ("Performance", "External (Runtime)", "4", "P95 response latency <= 500ms under standard operational load profile."),
        ("Usability", "External (Runtime)", "5", "90% of first-time users complete core workflows without assistance."),
        ("Scalability", "Internal (Arch)", "6", "Stateless microservice design enabling horizontal elasticity (2 to 10 pods)."),
        ("Modifiability", "Internal (Arch)", "7", "Clean Architecture layering; modular separation of external adapters.")
    ]
    render_table_helper(doc, pr_headers, pr_data, [Inches(1.5), Inches(1.5), Inches(1.0), Inches(2.5)])

    # 3. System Constraints
    add_heading_1(doc, "3. Design and Implementation Constraints")
    add_guidance_box(doc, 
        "Describe any restrictions on the design or implementation choices available to developers. "
        "Constraints represent mandatory non-negotiable boundaries imposed by corporate policies, "
        "hardware limits, operating environments, or regulations. Assign a unique tag (CO-1, CO-2...) to each item.")

    add_heading_2(doc, "3.1. Design Constraints")
    add_guidance_box(doc, "Specify architectural patterns, module boundaries, or mandated software styles.")
    add_requirement_item(doc, "CO-1", "The system architecture shall conform to the Clean Architecture standard with strict separation of Domain, Application, and Infrastructure layers.")

    add_heading_2(doc, "3.2. Implementation Constraints")
    add_guidance_box(doc, "Specify mandated programming languages, frameworks, third-party libraries, or database engines.")
    add_requirement_item(doc, "CO-2", "The system shall use the corporate-approved PostgreSQL 15+ database engine.")
    add_requirement_item(doc, "CO-3", "All web client code shall conform to the HTML 5.0 and ECMAScript 2022 standards.")

    add_heading_2(doc, "3.3. Environmental Constraints")
    add_guidance_box(doc, "Specify target operating systems, container runtimes, client browser matrices, or hardware limits.")
    add_requirement_item(doc, "CO-4", "The backend services shall execute within Linux-based OCI-compliant Docker containers.")

    add_heading_2(doc, "3.4. Regulatory and Compliance Constraints")
    add_guidance_box(doc, "Specify legal regulations, privacy statutes, industry compliance standards, or corporate security policies.")
    add_requirement_item(doc, "CO-5", "The system shall comply with national data protection regulations (e.g. Decree 13/2023/ND-CP) regarding personal identifiable information storage.")

    # 4. External Interface Requirements
    add_heading_1(doc, "4. External Interface Requirements")
    add_guidance_box(doc, 
        "Specify requirements ensuring the system communicates properly with users, other software components, "
        "hardware devices, and network communication channels. (Corresponds to Section 5 of Karl Wiegers SRS template).")

    add_heading_2(doc, "4.1. User Interfaces")
    add_guidance_box(doc, 
        "Describe user interface style guides, screen layout rules, button placements, accessibility standards (WCAG), "
        "shortcut keys, and help navigation. Assign tags: UI-1, UI-2...")
    add_requirement_item(doc, "UI-1", "The screen displays shall conform to the Corporate Application User Interface Standard, Version 2.0.")
    add_requirement_item(doc, "UI-2", "The system shall provide a contextual help link on each screen explaining the active workflow.")
    add_requirement_item(doc, "UI-3", "The web application shall permit full keyboard-only navigation in compliance with WCAG 2.1 Level AA.")

    add_heading_2(doc, "4.2. Software Interfaces")
    add_guidance_box(doc, 
        "Describe connections to external software components, databases, and APIs. State message formats, "
        "exchange protocols, mapping rules, and service level agreements (SLAs). Assign tags: SI-1, SI-2...")
    add_requirement_item(doc, "SI-1", "The system shall exchange product catalog and barcode data with the Open Food Facts API via RESTful HTTPS GET requests with JSON payloads.")
    add_requirement_item(doc, "SI-2", "The system shall transmit payment authorization requests to the Payment Gateway via TLS 1.3 secured webhooks with HMAC-SHA512 signature verification.")

    add_heading_2(doc, "4.3. Hardware Interfaces")
    add_guidance_box(doc, 
        "Describe characteristics of interfaces with physical hardware devices or sensors. "
        "If no dedicated hardware is required, state: 'No dedicated hardware interfaces have been identified.'")
    add_requirement_item(doc, "HI-1", "The mobile client shall interface with the device's built-in camera using CameraX (Android) and AVFoundation (iOS) for barcode scanning.")

    add_heading_2(doc, "4.4. Communications Interfaces")
    add_guidance_box(doc, 
        "Specify network protocols, message formats, encryption standards, and synchronization mechanisms. Assign tags: CI-1, CI-2...")
    add_requirement_item(doc, "CI-1", "All network transactions between client and server shall be encrypted using HTTPS with TLS 1.3 on port 443.")
    add_requirement_item(doc, "CI-2", "The system shall send email order confirmations and password resets via SMTP over TLS on port 587.")

    # 5. Quality Attributes Specification
    add_heading_1(doc, "5. Quality Attributes Specification")
    add_guidance_box(doc, 
        "Specify nonfunctional requirements that define software quality characteristics. "
        "Requirements must be specific, quantitative, and verifiable. State standard requirements in the format: "
        "'[TAG]: The system shall...'. For complex, high-priority, or performance-critical quality requirements, "
        "present them using the Planguage specification table format illustrated below.")

    add_heading_2(doc, "5.1. Usability Requirements")
    add_guidance_box(doc, "Specify ease of learning, task completion efficiency, error recovery, and accessibility goals.")
    add_requirement_item(doc, "USE-1", "The system shall allow a user to complete a barcode search workflow in no more than 3 user interactions.")
    add_requirement_item(doc, "USE-2", "At least 90 percent of first-time users shall successfully order a meal without assistance.")

    add_heading_2(doc, "5.2. Performance Requirements")
    add_guidance_box(doc, "Specify response time latency, throughput, concurrency limits, and capacity requirements.")
    add_requirement_item(doc, "PER-1", "The system shall accommodate a peak load of 300 concurrent users with an average response time of under 1.5 seconds.")
    add_requirement_item(doc, "PER-2", "At least 95 percent of catalog search queries shall return complete results within 500 milliseconds.")
    
    add_body_p(doc, "Planguage Specification Example for Performance Latency:", bold_prefix="Sample Planguage Table: ")
    add_planguage_box(doc, {
        "tag": "Quality.Performance.SearchLatency",
        "attribute": "Performance [External] | Response time for catalog queries",
        "ambition": "Provide near-instant search results on the primary user platform.",
        "scale": "Elapsed milliseconds between clicking Search and the complete display of results.",
        "meter": "Automated load testing with k6 executing 500 requests per second across 30 representative search profiles.",
        "baseline": "Legacy system averaged 2,200 ms with P95 of 4,500 ms.",
        "goal": "P95 latency <= 500 ms for standard catalog search queries.",
        "stretch_wish": "STRETCH: P95 <= 250 ms; WISH: P95 <= 100 ms via distributed Redis caching.",
        "fail": "P95 latency exceeds 1,200 ms under standard operational load.",
        "constraints": "Test conducted over simulated 4G mobile network (15 Mbps bandwidth, 50ms latency).",
        "source": "UX Lead & Customer SLA | Karl Wiegers PER-2 Pattern"
    })

    add_heading_2(doc, "5.3. Security Requirements")
    add_guidance_box(doc, "Specify authentication, role-based access control, encryption standards, audit logging, and vulnerability thresholds.")
    add_requirement_item(doc, "SEC-1", "All users shall authenticate via Bearer JWT with access tokens expiring after 15 minutes.")
    add_requirement_item(doc, "SEC-2", "All personally identifiable and financial data shall be encrypted at rest using AES-256.")

    add_heading_2(doc, "5.4. Safety Requirements")
    add_guidance_box(doc, "Specify safeguards against physical injury, damage to equipment, data loss, or health hazards (e.g. allergen warnings).")
    add_requirement_item(doc, "SAF-1", "The system shall display a high-contrast allergen warning whenever a selected food item matches user-declared dietary restrictions.")

    add_heading_2(doc, "5.5. Availability Requirements")
    add_guidance_box(doc, "Specify planned uptime percentages, scheduled maintenance windows, and failover requirements.")
    add_requirement_item(doc, "AVL-1", "The system shall be available at least 99.5 percent of the time between 06:00 and 23:00 local time, excluding scheduled maintenance.")

    add_heading_2(doc, "5.6. Robustness and Fault Tolerance Requirements")
    add_guidance_box(doc, "Specify system behavior under unexpected operational conditions, network drops, or component failures.")
    add_requirement_item(doc, "ROB-1", "If the network connection is dropped during form entry, the client shall preserve all entered draft data and resume automatically when connectivity is restored.")

    add_heading_2(doc, "5.7. Scalability Requirements")
    add_guidance_box(doc, "Specify the ability to accommodate increasing transaction volumes or user concurrency without software modification.")
    add_requirement_item(doc, "SCA-1", "The backend service tier shall be stateless, allowing horizontal autoscaling from 2 to 10 container replicas based on CPU utilization exceeding 70 percent.")

    add_heading_2(doc, "5.8. Modifiability and Maintainability Requirements")
    add_guidance_box(doc, "Specify code quality thresholds, coupling/cohesion targets, cyclomatic complexity limits, and modular plug-in capabilities.")
    add_requirement_item(doc, "MOD-1", "All service methods shall maintain a cyclomatic complexity score of 10 or less.")

    add_heading_2(doc, "5.x. [Additional Project-Specific Quality Attributes]")
    add_guidance_box(doc, 
        "Create additional subsections for any other quality attributes critical to your project: "
        "Installability, Integrity, Interoperability, Efficiency, Portability, Reusability, or Verifiability.")

    # 6. Quality Attribute Trade-Offs
    add_heading_1(doc, "6. Quality Attribute Trade-Offs")
    add_guidance_box(doc, 
        "Document explicit decisions made when balancing competing quality attributes (such as Security versus Performance, "
        "or Usability versus Integrity). Refer to Figure 14-2 in Software Requirements, 3rd Edition for typical interactions.")

    add_heading_2(doc, "Table 6.1: Architectural Trade-Off Decisions")
    to_headers = ["Decision ID", "Conflicting Attributes", "Selected Strategy", "Architectural Rationale & Mitigations"]
    to_data = [
        ("ATD-01", "Security vs. Performance", 
         "Enforce TLS 1.3 and mandatory JWT verification on all endpoints.",
         "Data protection is a legal mandate. Mitigate latency impact via hardware TLS offloading and Redis token caching."),
        ("ATD-02", "Modifiability vs. Performance", 
         "Enforce Clean Architecture abstraction layers.",
         "Long-term maintainability outweighs microsecond overhead. Mitigate via connection pooling and compiled queries."),
        ("ATD-03", "Safety vs. Usability", 
         "Enforce explicit user confirmation for allergen warnings.",
         "Preventing severe allergic reactions takes absolute priority over minimizing tap counts.")
    ]
    render_table_helper(doc, to_headers, to_data, [Inches(1.0), Inches(1.6), Inches(2.1), Inches(1.8)])

    # 7. Verification and Acceptance Matrix
    add_heading_1(doc, "7. Verification and Acceptance Matrix")
    add_guidance_box(doc, 
        "Define how each nonfunctional requirement will be verified prior to system acceptance. "
        "Each requirement should map to one of four standard verification methods: "
        "Inspection (reviewing artifacts/code), Testing (executing software), "
        "Analysis (static calculation/tools), or Demonstration (observing behavior).")

    add_heading_2(doc, "Table 7.1: NFR Verification Matrix")
    v_headers = ["Req ID", "Target Summary", "Method", "Verification Tool / Environment", "Acceptance Criteria"]
    v_data = [
        ("PER-1", "300 Concurrent Users", "Testing", "Locust load testing on staging cluster", "Pass if error rate < 0.1% for 30 minutes."),
        ("PER-2", "P95 Latency <= 500ms", "Testing", "k6 test at 500 RPS over 10 minutes", "Pass if P95 response time <= 500ms."),
        ("SEC-1", "JWT Authentication", "Analysis", "OWASP ZAP dynamic security scanning", "Pass if zero broken authentication findings."),
        ("USE-1", "<= 3 interactions", "Demonstration", "Usability test with 10 representative users", "Pass if 9/10 users complete in <= 3 taps."),
        ("AVL-1", "99.5% Uptime", "Testing", "Uptime Kuma monitoring endpoint /health", "Pass if monthly downtime <= 216 minutes.")
    ]
    render_table_helper(doc, v_headers, v_data, [Inches(0.9), Inches(1.4), Inches(1.0), Inches(1.8), Inches(1.4)])

    # 8. Requirements Traceability Matrix
    add_heading_1(doc, "8. Requirements Traceability Matrix")
    add_guidance_box(doc, 
        "Trace each nonfunctional requirement back to the business rule or stakeholder need that originated it, "
        "and forward to the corresponding architectural component or use case.")

    add_heading_2(doc, "Table 8.1: NFR Traceability Matrix")
    tr_headers = ["NFR ID", "Quality Dimension", "Source Rule / Stakeholder", "Related Use Case / Feature", "Architecture Component"]
    tr_data = [
        ("PER-1", "Performance", "BR-BIZ-04 (Peak hours)", "UC-G-05 (View Menu), UC-M-04 (Order)", "Backend API Services / Cache"),
        ("SEC-1", "Security", "BR-AUTH-01 (Access policy)", "UC-AUTH-01 (Login), UC-ALL", "Identity & Auth Service (JWT)"),
        ("SAF-1", "Safety", "BR-FOOD-05 (Allergen rules)", "UC-M-03 (Allergen Warning)", "Nutritional Analysis Engine"),
        ("AVL-1", "Availability", "SLA Operational Contract", "All System Functions (UC-ALL)", "Kubernetes Cluster / Cloud Run")
    ]
    render_table_helper(doc, tr_headers, tr_data, [Inches(0.9), Inches(1.2), Inches(1.5), Inches(1.5), Inches(1.4)])

def generate_nfr_specification_template(output_path):
    """Hàm điều phối chính sinh file Word template NFR chuẩn Karl Wiegers"""
    doc = docx.Document()
    build_process_impact_cover_page(doc)
    setup_body_section(doc)
    build_template_body(doc)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"[SUCCESS] Đã tạo thành công biểu mẫu NFR Specification tại: {output_path}")

if __name__ == "__main__":
    target_1 = "template/Karl_Wiegers_NFR_Specification_Template.docx"
    target_2 = ".agent/skills/nfr-specification/template/Karl_Wiegers_NFR_Specification_Template.docx"
    
    generate_nfr_specification_template(target_1)
    generate_nfr_specification_template(target_2)
