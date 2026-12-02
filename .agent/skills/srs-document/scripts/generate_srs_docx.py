#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SWP391 Software Requirement Specification (SRS) Generator
Standard: FPT University FA25 Template - Karl Wiegers Standard
Author: Antigravity Assistant for SWP391 Project Team
"""

import os
import sys
import argparse
from typing import List, Dict, Any, Optional

import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# ==============================================================================
# COLOR PALETTE & CONSTANTS
# ==============================================================================
COLOR_PRIMARY_RED = RGBColor(0xC0, 0x00, 0x00)     # #C00000 - Heading 1 & Cover Title
COLOR_SECONDARY_BLUE = RGBColor(0x1F, 0x4D, 0x78)  # #1F4D78 - Heading 3
COLOR_TEXT_BLACK = RGBColor(0x00, 0x00, 0x00)      # #000000 - Body & Data Text
COLOR_BLUE_PROMPT = RGBColor(0x00, 0x00, 0xFF)     # #0000FF - Template Prompt / Guidance text

HEX_SHADING_PEACH = "FFE8E1"   # Header shading for Table 1, 2, 3, 4, 5
HEX_SHADING_GRAY = "E7E6E6"    # Header shading for Table 0 (Business Rules)
HEX_SHADING_LIGHT = "F9F9F9"   # Optional zebra striping
HEX_BORDER = "000000"          # Crisp black borders

FONT_HEADING = "Arial"
FONT_BODY = "Times New Roman"
FONT_ALT_BODY = "Calibri"

# ==============================================================================
# XML HELPER FUNCTIONS
# ==============================================================================
def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    """Set cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex: str):
    """Set solid background shading for a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    tcPr.append(shd)

def set_table_borders(table, outer_sz=12, inner_sz=6, color="000000"):
    """
    Set clean, crisp academic table borders:
    outer_sz: 12 (1.5 pt)
    inner_sz: 6 (0.75 pt)
    """
    tblPr = table._tbl.tblPr
    borders_xml = f'''
    <w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{color}"/>
        <w:left w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{color}"/>
        <w:bottom w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{color}"/>
        <w:right w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{color}"/>
        <w:insideH w:val="single" w:sz="{inner_sz}" w:space="0" w:color="{color}"/>
        <w:insideV w:val="single" w:sz="{inner_sz}" w:space="0" w:color="{color}"/>
    </w:tblBorders>
    '''
    tblPr.append(parse_xml(borders_xml))

def apply_row_protection(row, is_header=False):
    """Apply cantSplit to prevent page break split and tblHeader for header repeats."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    if is_header:
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

def format_cell_text(cell, text: str, bold=False, italic=False, font_size=10, 
                     color=COLOR_TEXT_BLACK, align=WD_ALIGN_PARAGRAPH.LEFT, font_name=FONT_BODY):
    """Format the text within a table cell cleanly."""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(text)
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    return p

# ==============================================================================
# SRS DOCUMENT BUILDER CLASS
# ==============================================================================
class SRSDocumentBuilder:
    def __init__(self, project_name: str = "<<Project name>>", 
                 semester: str = "– Hanoi, Fall 2025 –",
                 assets_dir: Optional[str] = None):
        self.project_name = project_name
        self.semester = semester
        self.assets_dir = assets_dir
        self.doc = Document()
        self._setup_page_layout()
        self._setup_styles()

    def _setup_page_layout(self):
        """Set page size to A4 and margins to 1.0 inch."""
        section = self.doc.sections[0]
        section.page_width = Inches(8.27)   # A4 Width
        section.page_height = Inches(11.69) # A4 Height
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    def _setup_styles(self):
        """Configure standard styles adhering to FA25 template."""
        # Normal
        style_normal = self.doc.styles['Normal']
        style_normal.font.name = FONT_BODY
        style_normal.font.size = Pt(11)
        style_normal.font.color.rgb = COLOR_TEXT_BLACK

        # Heading 1: 16pt, Bold, Red #C00000
        style_h1 = self.doc.styles['Heading 1']
        style_h1.font.name = FONT_HEADING
        style_h1.font.size = Pt(16)
        style_h1.font.bold = True
        style_h1.font.color.rgb = COLOR_PRIMARY_RED
        style_h1.paragraph_format.space_before = Pt(14)
        style_h1.paragraph_format.space_after = Pt(6)
        style_h1.paragraph_format.keep_with_next = True

        # Heading 2: 13pt, Bold, Black
        style_h2 = self.doc.styles['Heading 2']
        style_h2.font.name = FONT_HEADING
        style_h2.font.size = Pt(13)
        style_h2.font.bold = True
        style_h2.font.color.rgb = COLOR_TEXT_BLACK
        style_h2.paragraph_format.space_before = Pt(10)
        style_h2.paragraph_format.space_after = Pt(4)
        style_h2.paragraph_format.keep_with_next = True

        # Heading 3: 12pt, Bold, Blue #1F4D78
        style_h3 = self.doc.styles['Heading 3']
        style_h3.font.name = FONT_HEADING
        style_h3.font.size = Pt(12)
        style_h3.font.bold = True
        style_h3.font.color.rgb = COLOR_SECONDARY_BLUE
        style_h3.paragraph_format.space_before = Pt(8)
        style_h3.paragraph_format.space_after = Pt(3)
        style_h3.paragraph_format.keep_with_next = True

        # Heading 4: 11pt, Bold, Black
        style_h4 = self.doc.styles['Heading 4']
        style_h4.font.name = FONT_HEADING
        style_h4.font.size = Pt(11)
        style_h4.font.bold = True
        style_h4.font.color.rgb = COLOR_TEXT_BLACK
        style_h4.paragraph_format.space_before = Pt(6)
        style_h4.paragraph_format.space_after = Pt(2)
        style_h4.paragraph_format.keep_with_next = True

    def add_p(self, text: str = "", bold=False, italic=False, size=11, 
              color=COLOR_TEXT_BLACK, align=WD_ALIGN_PARAGRAPH.JUSTIFY, 
              space_before=0, space_after=4, line_spacing=1.15):
        """Add a body paragraph."""
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if text:
            run = p.add_run(text)
            run.font.name = FONT_BODY
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color
        return p

    def add_bullet(self, title: str, content: str = "", bold_title=True):
        """Add an indented bullet point with strong title."""
        p = self.doc.add_paragraph(style='List Paragraph')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        
        run_title = p.add_run(title)
        run_title.font.name = FONT_BODY
        run_title.font.size = Pt(11)
        run_title.font.bold = bold_title
        run_title.font.color.rgb = COLOR_TEXT_BLACK
        
        if content:
            run_content = p.add_run(" " + content)
            run_content.font.name = FONT_BODY
            run_content.font.size = Pt(11)
            run_content.font.color.rgb = COLOR_TEXT_BLACK
        return p

    def add_image_or_placeholder(self, img_name: str, caption: str, width=Inches(5.8)):
        """Add an image if available in assets_dir, else insert a structured academic placeholder."""
        img_path = os.path.join(self.assets_dir, img_name) if self.assets_dir else None
        if img_path and os.path.exists(img_path):
            try:
                p_img = self.doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(4)
                p_img.add_run().add_picture(img_path, width=width)
                
                # Caption
                p_cap = self.doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(2)
                p_cap.paragraph_format.space_after = Pt(8)
                run_cap = p_cap.add_run(f"Figure: {caption}")
                run_cap.font.name = FONT_BODY
                run_cap.font.size = Pt(9.5)
                run_cap.font.italic = True
                run_cap.font.bold = True
                return
            except Exception as e:
                pass
        
        # Fallback Academic Box Placeholder
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        cell.width = width
        set_cell_margins(cell, top=200, bottom=200, left=200, right=200)
        set_cell_shading(cell, "F2F2F2")
        set_table_borders(table, outer_sz=8, inner_sz=4, color="888888")
        apply_row_protection(table.rows[0])
        
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run(f"[DIAGRAM PLACEHOLDER: {caption.upper()}]\n")
        r1.font.name = FONT_HEADING
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = COLOR_SECONDARY_BLUE
        
        r2 = p.add_run(f"(Insert technical vector image / Draw.io export: '{img_name}')")
        r2.font.name = FONT_BODY
        r2.font.italic = True
        r2.font.size = Pt(9)
        r2.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        
        # Spacer
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --------------------------------------------------------------------------
    # COVER PAGE
    # --------------------------------------------------------------------------
    def build_cover_page(self):
        """Construct cover page matching template FA25 exactly."""
        # Top spacing
        p_top = self.doc.add_paragraph()
        p_top.paragraph_format.space_before = Pt(20)

        # University / Department Logo
        logo_path = os.path.join(self.assets_dir, "fpt_university_logo.png") if self.assets_dir else None
        if logo_path and os.path.exists(logo_path):
            p_logo = self.doc.add_paragraph()
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.paragraph_format.space_after = Pt(80)
            p_logo.add_run().add_picture(logo_path, width=Inches(2.5))
        else:
            p_logo = self.doc.add_paragraph()
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.paragraph_format.space_after = Pt(80)
            run = p_logo.add_run("[FPT UNIVERSITY - SWP391 PROJECT]")
            run.font.name = FONT_HEADING
            run.font.bold = True
            run.font.size = Pt(14)
            run.font.color.rgb = COLOR_PRIMARY_RED

        # Project Name: 28pt Bold, Red #C00000
        p_proj = self.doc.add_paragraph()
        p_proj.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_proj.paragraph_format.space_before = Pt(40)
        p_proj.paragraph_format.space_after = Pt(10)
        run_proj = p_proj.add_run(self.project_name)
        run_proj.font.name = FONT_HEADING
        run_proj.font.size = Pt(28)
        run_proj.font.bold = True
        run_proj.font.color.rgb = COLOR_PRIMARY_RED

        # Document Subtitle: 22pt Bold, Red #C00000
        p_sub = self.doc.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_before = Pt(6)
        p_sub.paragraph_format.space_after = Pt(160)
        run_sub = p_sub.add_run("Software Requirement Specification")
        run_sub.font.name = FONT_HEADING
        run_sub.font.size = Pt(22)
        run_sub.font.bold = True
        run_sub.font.color.rgb = COLOR_PRIMARY_RED

        # Location & Date: 14pt Regular, Centered
        p_date = self.doc.add_paragraph()
        p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_date.paragraph_format.space_before = Pt(4.45)
        p_date.paragraph_format.space_after = Pt(20)
        run_date = p_date.add_run(self.semester)
        run_date.font.name = FONT_BODY
        run_date.font.size = Pt(14)
        run_date.font.color.rgb = COLOR_TEXT_BLACK

        # Page break
        self.doc.add_page_break()

    # --------------------------------------------------------------------------
    # SECTION I: OVERVIEW
    # --------------------------------------------------------------------------
    def build_section_1_overview(self, intro_p1: str, intro_p2: str, sample_text: str,
                                 business_rules: List[Dict[str, str]],
                                 use_cases: List[Dict[str, str]],
                                 screens: List[Dict[str, str]],
                                 auth_matrix: Dict[str, Any],
                                 non_screen_funcs: List[Dict[str, str]]):
        """Construct Section I: Overview."""
        self.doc.add_heading("I. Overview", level=1)

        # 1. Introduction
        self.doc.add_heading("1. Introduction", level=2)
        self.add_p(intro_p1)
        self.add_p(intro_p2)
        if sample_text:
            self.add_p(f"<<Sample: {sample_text}>>", italic=True)
        self.add_image_or_placeholder("sample_context_diagram.png", "System Context Diagram (DFD Level 0)", width=Inches(5.5))

        # 2. Business Main Flows
        self.doc.add_heading("2. Business Main Flows", level=2)
        self.add_p("[This part shows all the business main-flows have to be implemented to get the Goal of your Project. You can draw the Swimlane diagram for the business main-flows]")
        
        main_flows = [
            ("2.1. Main-flow 01", "Order Meals & Checkout Swimlane Flow"),
            ("2.2. Main-flow 02", "Kitchen Preparation & Delivery Swimlane Flow"),
            ("2.3. Main-flow 03", "Daily Reconciliation & Settlement Swimlane Flow")
        ]
        for h_title, flow_name in main_flows:
            self.doc.add_heading(h_title, level=4)
            self.add_image_or_placeholder("sample_screen_flow.png", flow_name, width=Inches(5.8))

        # 3. Business Rules
        self.doc.add_heading("3. Business Rules", level=2)
        self.add_p("<<fill here with all the table of Business Rules...>>")
        self._build_table_business_rules(business_rules)

        # 4. Use cases
        self.doc.add_heading("4. Use cases", level=2)
        self.add_p("[A use case (UC) describes a sequence of interactions between a system and an external actor that results in the actor being able to achieve some outcome of value. The names of use cases are always written in the form of a verb followed by an object. Select strong, descriptive names to make it evident from the name that the use case will deliver something valuable for some user]")
        
        self.doc.add_heading("4.1. Use case Diagram(s)", level=4)
        self.add_p("[Provide the UC diagram(s) to show the actor-UCs and UC-UC relationships like the sample below. You can have multiple UC diagrams for the system]")
        self.add_image_or_placeholder("sample_usecase_diagram.png", "System Use Case Diagram Overview", width=Inches(6.0))

        self.doc.add_heading("4.2. Descriptions", level=4)
        self.add_p("This part describes the use cases, you can follow the table form as below]")
        self._build_table_use_cases(use_cases)

        # 5. System Functions
        self.doc.add_heading("5. System Functions", level=2)
        
        self.doc.add_heading("5.1. Screen Flow", level=4)
        self.add_p("[This part shows the system screens and the relationship among screens. You can draw the Screens Flow for the system in the form of diagram as below]")
        self.add_image_or_placeholder("sample_screen_flow.png", "System Screen Flow Navigation Diagram", width=Inches(6.0))

        self.doc.add_heading("5.2. Screen Details", level=4)
        self.add_p("[Provide the descriptions for the screens in the Screens Flow above]")
        self._build_table_screen_details(screens)

        self.doc.add_heading("5.3. User Authorization", level=4)
        self.add_p("[Provide the system roles authorization to the system features (down to screens, and event to the screen activities if applicable) in the table form as below – replace Role1, Role2,… with the specific system user role names]")
        self._build_table_user_authorization(auth_matrix)
        
        # Legend / Roles description
        self.add_p("In which:", bold=True)
        roles_desc = auth_matrix.get("role_descriptions", {})
        for r_code, r_text in roles_desc.items():
            self.add_bullet(f"{r_code}:", r_text)

        self.doc.add_heading("5.4. Non-Screen Functions", level=4)
        self.add_p("[Provide the descriptions for the non-screen system functions, i.e batch/cron job, service, API, etc.]")
        self._build_table_non_screen_functions(non_screen_funcs)

    # --------------------------------------------------------------------------
    # SECTION II: SYSTEM HIGH LEVEL DESIGN
    # --------------------------------------------------------------------------
    def build_section_2_high_level_design(self, db_tables: List[Dict[str, Any]]):
        """Construct Section II: System High Level Design."""
        self.doc.add_heading("II. System High Level Design", level=1)

        # 1. Conceptual ERD
        self.doc.add_heading("1. Conceptual Entity Relationship Diagram", level=2)
        self.add_p("<<Draw the Conceptual Entity Relationship Diagram here showing all entities and relationship here...>>")
        self.add_image_or_placeholder("sample_conceptual_erd.png", "Conceptual Entity Relationship Diagram (Crow's Foot M:N)", width=Inches(6.2))

        # 2. Logical ERD
        self.doc.add_heading("2. Logical Entity Relationship Diagram", level=2)
        self.add_p("<<Draw the Logical Entity Relationship Diagram here showing all entities, relationship of all entities, attributes, primary key, foreign key of each entity here...>>")
        self.add_image_or_placeholder("sample_logical_erd.png", "Logical Entity Relationship Diagram (3NF Normalized Schema)", width=Inches(6.2))

        # 3. Database Design
        self.doc.add_heading("3. Database Design", level=2)
        self.add_p("[Provide the tables relationship like example below]")
        
        self.doc.add_heading("a. Database Schema", level=4)
        self.add_image_or_placeholder("sample_database_schema.tiff", "Physical Database Schema & Relational Constraints", width=Inches(5.5))

        self.doc.add_heading("b. Table Descriptions", level=4)
        self._build_table_db_descriptions(db_tables)

    # --------------------------------------------------------------------------
    # SECTION III: FUNCTIONAL REQUIREMENTS
    # --------------------------------------------------------------------------
    def build_section_3_functional_requirements(self, features: List[Dict[str, Any]]):
        """Construct Section III: Functional Requirements."""
        self.doc.add_heading("III. Functional Requirements", level=1)

        for feat_idx, feat in enumerate(features, 1):
            feat_name = feat.get("feature_name", f"Feature {feat_idx}")
            self.doc.add_heading(f"{feat_idx}. {feat_name}", level=2)
            
            functions = feat.get("functions", [])
            alphabet = "abcdefghijklmnopqrstuvwxyz"
            for fn_idx, fn in enumerate(functions):
                fn_char = alphabet[fn_idx % 26]
                fn_name = fn.get("function_name", f"Function {fn_idx+1}")
                self.doc.add_heading(f"{fn_char}. {fn_name}", level=3)
                
                self.add_p("[A function can be a screen or a non-screen function (listed in the part 5.1 above). In this part, you need to provide the details on the related function, focus on mentioning below information")
                
                # 4 Core Fields
                self.add_bullet("Function trigger:", fn.get("trigger", "Navigation path, timing frequency, or system event."))
                self.add_bullet("Function description:", fn.get("description", "Actors/roles, purpose, interface, and data processing."))
                self.add_bullet("Screen layout:", fn.get("screen_layout_text", "Mockup prototype of the screen, sample below."))
                
                # Mockup Image
                mockup_img = fn.get("mockup_img", "sample_screen_layout_mockup.png")
                self.add_image_or_placeholder(mockup_img, f"UI Mockup - {fn_name}", width=Inches(5.5))
                
                self.add_bullet("Function Details:", fn.get("details", "Provide explanation for the data, validation, business logics, functionalities (for both normal cases and abnormal cases), etc."))
                self.add_p("]")

    # ==========================================================================
    # INTERNAL TABLE BUILDERS (MATCHING FA25 EXACT SCHEMA & COLORS)
    # ==========================================================================
    def _build_table_business_rules(self, rules: List[Dict[str, str]]):
        """Table 0: Business Rules (2 cols, Header Shading: #E7E6E6)."""
        table = self.doc.add_table(rows=len(rules) + 1, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        # Col widths: 1.5 inch, 4.8 inch
        col_widths = [Inches(1.5), Inches(4.8)]
        
        # Header
        headers = ["Business Rule ID", "Business Rule Describe"]
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_widths[c_idx]
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING)
            set_cell_shading(cell, HEX_SHADING_GRAY)
            set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
        apply_row_protection(table.rows[0], is_header=True)

        # Rows
        for r_idx, rule in enumerate(rules, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            c0 = row.cells[0]
            c0.width = col_widths[0]
            format_cell_text(c0, rule.get("id", f"BR-{r_idx:02d}"), bold=True, font_size=10)
            set_cell_margins(c0)
            
            c1 = row.cells[1]
            c1.width = col_widths[1]
            format_cell_text(c1, rule.get("describe", ""), bold=False, font_size=10)
            set_cell_margins(c1)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def _build_table_use_cases(self, use_cases: List[Dict[str, str]]):
        """Table 1: Use Cases Table (4 cols, Header Shading: #FFE8E1)."""
        table = self.doc.add_table(rows=len(use_cases) + 1, cols=4)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        col_widths = [Inches(0.6), Inches(1.8), Inches(1.6), Inches(2.3)]
        headers = ["ID", "Feature", "Use Case", "Use Case Description"]
        
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_widths[c_idx]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING, align=align)
            set_cell_shading(cell, HEX_SHADING_PEACH)
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        apply_row_protection(table.rows[0], is_header=True)

        for r_idx, uc in enumerate(use_cases, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            vals = [uc.get("id", f"{r_idx:02d}"), uc.get("feature", ""), uc.get("use_case", ""), uc.get("description", "")]
            for c_idx, val in enumerate(vals):
                cell = row.cells[c_idx]
                cell.width = col_widths[c_idx]
                align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                format_cell_text(cell, val, bold=(c_idx==0), font_size=10, align=align)
                set_cell_margins(cell)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def _build_table_screen_details(self, screens: List[Dict[str, str]]):
        """Table 2: Screen Details (4 cols, Header Shading: #FFE8E1)."""
        table = self.doc.add_table(rows=len(screens) + 1, cols=4)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        col_widths = [Inches(0.5), Inches(1.8), Inches(1.7), Inches(2.3)]
        headers = ["#", "Feature", "Screen", "Description"]
        
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_widths[c_idx]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING, align=align)
            set_cell_shading(cell, HEX_SHADING_PEACH)
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        apply_row_protection(table.rows[0], is_header=True)

        for r_idx, sc in enumerate(screens, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            vals = [str(r_idx), sc.get("feature", ""), sc.get("screen", ""), sc.get("description", "")]
            for c_idx, val in enumerate(vals):
                cell = row.cells[c_idx]
                cell.width = col_widths[c_idx]
                align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                format_cell_text(cell, val, bold=(c_idx==0), font_size=10, align=align)
                set_cell_margins(cell)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def _build_table_user_authorization(self, auth_matrix: Dict[str, Any]):
        """Table 3: User Authorization Matrix (Header Shading: #FFE8E1)."""
        roles = auth_matrix.get("roles", ["Role1", "Role2", "Role3", "Role4", "RoleX"])
        matrix_rows = auth_matrix.get("matrix", [])
        
        num_cols = len(roles) + 1
        table = self.doc.add_table(rows=len(matrix_rows) + 1, cols=num_cols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        # Col 0: 3.2 inches, Col 1..N: ~0.65 inches each
        col_0_w = Inches(3.2)
        role_col_w = Inches(3.1 / len(roles))
        
        # Header Row
        headers = ["Screen"] + roles
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_0_w if c_idx == 0 else role_col_w
            align = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING, align=align)
            set_cell_shading(cell, HEX_SHADING_PEACH)
            set_cell_margins(cell, top=140, bottom=140, left=140, right=140)
        apply_row_protection(table.rows[0], is_header=True)

        # Data Rows
        for r_idx, item in enumerate(matrix_rows, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            # Screen / Activity Name
            screen_name = item.get("screen", "")
            is_activity = item.get("is_activity", False)
            display_text = f"    {screen_name}" if is_activity else screen_name
            
            c0 = row.cells[0]
            c0.width = col_0_w
            format_cell_text(c0, display_text, bold=(not is_activity), font_size=9.5)
            set_cell_margins(c0)
            
            # Roles checkmarks
            role_access = item.get("access", {})
            for c_idx, role_name in enumerate(roles, 1):
                cell = row.cells[c_idx]
                cell.width = role_col_w
                has_access = role_access.get(role_name, False)
                mark = "X" if has_access else ""
                format_cell_text(cell, mark, bold=True, font_size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
                set_cell_margins(cell)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def _build_table_non_screen_functions(self, non_screens: List[Dict[str, str]]):
        """Table 4: Non-Screen Functions (4 cols, Header Shading: #FFE8E1)."""
        table = self.doc.add_table(rows=len(non_screens) + 1, cols=4)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        col_widths = [Inches(0.5), Inches(1.8), Inches(1.8), Inches(2.2)]
        headers = ["#", "Feature", "System Function", "Description"]
        
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_widths[c_idx]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING, align=align)
            set_cell_shading(cell, HEX_SHADING_PEACH)
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        apply_row_protection(table.rows[0], is_header=True)

        for r_idx, ns in enumerate(non_screens, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            vals = [str(r_idx), ns.get("feature", ""), ns.get("function", ""), ns.get("description", "")]
            for c_idx, val in enumerate(vals):
                cell = row.cells[c_idx]
                cell.width = col_widths[c_idx]
                align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                format_cell_text(cell, val, bold=(c_idx==0), font_size=10, align=align)
                set_cell_margins(cell)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def _build_table_db_descriptions(self, db_tables: List[Dict[str, Any]]):
        """Table 5: Table Descriptions (3 cols, Header Shading: #FFE8E1)."""
        table = self.doc.add_table(rows=len(db_tables) + 1, cols=3)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, outer_sz=12, inner_sz=6)
        
        col_widths = [Inches(0.6), Inches(1.8), Inches(3.9)]
        headers = ["No", "Table", "Description"]
        
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            cell.width = col_widths[c_idx]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            format_cell_text(cell, h_text, bold=True, font_size=10, font_name=FONT_HEADING, align=align)
            set_cell_shading(cell, HEX_SHADING_PEACH)
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
        apply_row_protection(table.rows[0], is_header=True)

        for r_idx, tbl in enumerate(db_tables, 1):
            row = table.rows[r_idx]
            apply_row_protection(row, is_header=False)
            
            # No
            c0 = row.cells[0]
            c0.width = col_widths[0]
            format_cell_text(c0, f"{r_idx:02d}", bold=True, font_size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_cell_margins(c0)
            
            # Table Name
            c1 = row.cells[1]
            c1.width = col_widths[1]
            format_cell_text(c1, tbl.get("name", f"Table_{r_idx}"), bold=True, font_size=10)
            set_cell_margins(c1)
            
            # Description (Rich text with PK, FK)
            c2 = row.cells[2]
            c2.width = col_widths[2]
            c2.text = ""
            p = c2.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            
            # Main Purpose
            r_desc = p.add_run(tbl.get("description", "Table storing business entity records.\n"))
            r_desc.font.name = FONT_BODY
            r_desc.font.size = Pt(10)
            
            # Primary Keys
            pk_list = tbl.get("primary_keys", [])
            pk_str = ", ".join(pk_list) if isinstance(pk_list, list) else str(pk_list)
            r_pk = p.add_run(f"\n- Primary keys: {pk_str}")
            r_pk.font.name = FONT_BODY
            r_pk.font.size = Pt(9.5)
            r_pk.font.bold = True
            
            # Foreign Keys
            fk_list = tbl.get("foreign_keys", [])
            fk_str = ", ".join(fk_list) if isinstance(fk_list, list) else str(fk_list)
            r_fk = p.add_run(f"\n- Foreign keys: {fk_str}")
            r_fk.font.name = FONT_BODY
            r_fk.font.size = Pt(9.5)
            r_fk.font.bold = False
            
            set_cell_margins(c2)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def save(self, output_path: str):
        """Save the generated Word document."""
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        self.doc.save(output_path)
        print(f"[SUCCESS] SRS Document generated successfully at: {output_path}")

# ==============================================================================
# SAMPLE DEFAULT DATA (100% REPLICATING FA25 TEMPLATE CONTENT)
# ==============================================================================
def get_sample_fa25_data():
    return {
        "project_name": "<<Project name>>",
        "semester": "– Hanoi, Fall 2025 –",
        "intro_p1": "[Content part 1: presents a high-level overview of the product and the environment in which it will be used, the users, and known constraints, assumptions, and dependencies]",
        "intro_p2": "[Content part 2: describes the product's context in the form of a context diagram in which you present the boundary and connections between the system you’re developing and everything else in the universe. This identifies external entities (or terminators – software, hardware, human components, and other systems) outside the system that interface to it in some way, as well as data, control, and material flows between the terminators and the system]",
        "sample_text": "The Cafeteria Ordering System is a new software system that replaces the current manual and telephone processes for ordering and picking up meals in the Process Impact cafeteria. The system is expected to evolve over several releases, ultimately connecting to the Internet ordering services for several local restaurants and to credit and debit card authorization services.",
        "business_rules": [
            {"id": "BR-01", "describe": "Describe the business rule 01 content here (e.g., Cut-off time for meal ordering is 10:00 AM)."},
            {"id": "BR-02", "describe": "Describe the business rule 02 content here (e.g., Maximum discount allowed per patron order is 20%)."},
            {"id": "BR-03", "describe": "Describe the business rule 03 content here (e.g., Only Manager role can void settled invoices)."}
        ],
        "use_cases": [
            {"id": "01", "feature": "Menu Operations", "use_case": "View Menu", "description": "Allows Patron to browse active daily menu items, nutritional info, and pricing."},
            {"id": "02", "feature": "Order Meals", "use_case": "Order a Meal", "description": "Allows Patron to select dishes, customize ingredients, and submit an order."},
            {"id": "03", "feature": "Order Meals", "use_case": "Change Order", "description": "Allows Patron to modify quantities or dish items before the 10:00 AM cut-off time."},
            {"id": "04", "feature": "Order Meals", "use_case": "Cancel Order", "description": "Allows Patron to cancel an unfulfilled order before the designated preparation window."}
        ],
        "screens": [
            {"feature": "Order Meals", "screen": "Create Order", "description": "Interactive interface for choosing dishes, viewing subtotal, and entering delivery instructions."},
            {"feature": "Order Meals", "screen": "Change Order", "description": "Allows editing items in an existing pending meal order before kitchen cut-off."},
            {"feature": "Menu Operations", "screen": "Manage Products", "description": "Administrative screen for Cafeteria Manager to update dish availability, price, and categories."}
        ],
        "auth_matrix": {
            "roles": ["Patron", "Staff", "Manager", "Admin"],
            "role_descriptions": {
                "Patron": "Regular cafeteria user ordering daily meals and managing personal preferences.",
                "Staff": "Kitchen and cafeteria employee preparing meals and verifying order tickets.",
                "Manager": "Operational supervisor updating menus, setting cut-off times, and reviewing daily revenues.",
                "Admin": "System administrator managing user accounts, permissions, and audit logs."
            },
            "matrix": [
                {"screen": "Create Order Screen", "is_activity": False, "access": {"Patron": True, "Staff": False, "Manager": False, "Admin": False}},
                {"screen": "Submit Order", "is_activity": True, "access": {"Patron": True, "Staff": False, "Manager": False, "Admin": False}},
                {"screen": "Manage Products Screen", "is_activity": False, "access": {"Patron": False, "Staff": False, "Manager": True, "Admin": True}},
                {"screen": "Query All Products", "is_activity": True, "access": {"Patron": True, "Staff": True, "Manager": True, "Admin": True}},
                {"screen": "Add New Product", "is_activity": True, "access": {"Patron": False, "Staff": False, "Manager": True, "Admin": True}},
                {"screen": "Update Product Details", "is_activity": True, "access": {"Patron": False, "Staff": False, "Manager": True, "Admin": True}},
                {"screen": "Delete / Deactivate Product", "is_activity": True, "access": {"Patron": False, "Staff": False, "Manager": False, "Admin": True}}
            ]
        },
        "non_screen_funcs": [
            {"feature": "Order Processing", "function": "Meal Order Cut-Off Cron Job", "description": "Scheduled job running at 10:00 AM daily to lock pending orders and dispatch batch orders to kitchen."},
            {"feature": "Notification", "function": "Meal Ready SMS / App Push Service", "description": "Event-driven background service alerting patrons when kitchen marks their meal ticket as prepared."},
            {"feature": "Billing", "function": "Daily Payroll Deduction Batch Service", "description": "Nightly batch process sending patron order subtotals to Process Impact corporate payroll system."}
        ],
        "db_tables": [
            {
                "name": "tbl_User",
                "description": "Stores user credentials, role identities, and profile contact details.",
                "primary_keys": ["UserID (INT)"],
                "foreign_keys": ["RoleID -> tbl_Role(RoleID)"]
            },
            {
                "name": "tbl_MenuItem",
                "description": "Stores food dishes, unit prices, calorie counts, and current availability status.",
                "primary_keys": ["MenuItemID (INT)"],
                "foreign_keys": ["CategoryID -> tbl_Category(CategoryID)", "ProviderID -> tbl_Provider(ProviderID)"]
            },
            {
                "name": "tbl_Order",
                "description": "Stores patron meal orders, delivery dates, fulfillment status, and order total.",
                "primary_keys": ["OrderID (INT)"],
                "foreign_keys": ["PatronID -> tbl_User(UserID)"]
            },
            {
                "name": "tbl_OrderDetail",
                "description": "Junction entity storing line items, selected dishes, quantities, and item notes.",
                "primary_keys": ["OrderDetailID (INT)"],
                "foreign_keys": ["OrderID -> tbl_Order(OrderID)", "MenuItemID -> tbl_MenuItem(MenuItemID)"]
            }
        ],
        "features": [
            {
                "feature_name": "Menu Operations",
                "functions": [
                    {
                        "function_name": "Manage Products",
                        "trigger": "Navigation path: Left Sidebar Menu -> Inventory -> Manage Products Screen.",
                        "description": "Actors: Cafeteria Manager, Admin. Purpose: View, search, update prices, and configure dishes. Interface: Web Dashboard Table. Data processing: Validates price > 0, updates tbl_MenuItem.",
                        "screen_layout_text": "Mockup prototype of the screen, sample below is for Manage Products screen",
                        "mockup_img": "sample_screen_layout_mockup.png",
                        "details": "Explanation for data columns (Dish Name, Category, Price, Status). Normal case: Admin selects dish, updates price to positive decimal, clicks Save; system validates against BR-02 and commits transaction. Abnormal case: Negative price entered -> system displays toast 'Price must be greater than zero' and highlights field."
                    }
                ]
            },
            {
                "feature_name": "Order Meals",
                "functions": [
                    {
                        "function_name": "Create Order",
                        "trigger": "Navigation path: Customer Portal -> Daily Menu -> Click 'Add to Order' -> Click 'Checkout'.",
                        "description": "Actors: Patron. Purpose: Assemble meal items, choose delivery location, and submit order. Interface: Mobile/Web Cart Modal. Data processing: Validates cut-off time (BR-01), inserts record into tbl_Order and tbl_OrderDetail.",
                        "screen_layout_text": "Mockup prototype for Create Order checkout screen.",
                        "mockup_img": "sample_screen_layout_mockup.png",
                        "details": "Normal case: Patron selects dishes before 10:00 AM, confirms total, order status is set to 'Pending'. Abnormal case: Current time >= 10:00 AM -> system rejects submission with error 'Orders for today closed at 10:00 AM' (BR-01 enforcement)."
                    }
                ]
            }
        ]
    }

# ==============================================================================
# MAIN CLI EXECUTION
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(description="Generate SWP391 SRS Document from FA25 Template Standard.")
    parser.add_argument("--output", "-o", default="SWP391_SRS_Document.docx", help="Output file path (.docx)")
    parser.add_argument("--project-name", "-p", default="<<Project name>>", help="Project Title")
    parser.add_argument("--semester", "-s", default="– Hanoi, Fall 2025 –", help="Semester & Location text")
    parser.add_argument("--assets-dir", "-a", default=None, help="Directory containing template assets / diagrams")
    args = parser.parse_args()

    # Determine default assets dir if not provided
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_assets = os.path.join(script_dir, "..", "template", "assets")
    assets_dir = args.assets_dir if args.assets_dir else default_assets

    print(f"[*] Initializing SRS Document Builder for project: {args.project_name}")
    print(f"[*] Assets directory: {assets_dir}")

    data = get_sample_fa25_data()
    data["project_name"] = args.project_name
    data["semester"] = args.semester

    builder = SRSDocumentBuilder(
        project_name=data["project_name"],
        semester=data["semester"],
        assets_dir=assets_dir
    )

    # 1. Cover
    builder.build_cover_page()

    # 2. Section I: Overview
    builder.build_section_1_overview(
        intro_p1=data["intro_p1"],
        intro_p2=data["intro_p2"],
        sample_text=data["sample_text"],
        business_rules=data["business_rules"],
        use_cases=data["use_cases"],
        screens=data["screens"],
        auth_matrix=data["auth_matrix"],
        non_screen_funcs=data["non_screen_funcs"]
    )

    # 3. Section II: System High Level Design
    builder.build_section_2_high_level_design(
        db_tables=data["db_tables"]
    )

    # 4. Section III: Functional Requirements
    builder.build_section_3_functional_requirements(
        features=data["features"]
    )

    # 5. Save
    builder.save(args.output)

if __name__ == "__main__":
    main()
