# -*- coding: utf-8 -*-
"""docx_kit.py - ham dung chung cho generate_02..10 (mo file mau lam goc, xoa than, clone bang, font, footer).

Danh gia generator co san (.agent/skills/*/scripts, buoc 0d):
  TAI SU DUNG (y tuong/ham, sao chep co chinh sua):
    - generate_01_business_rules.py (plan/8): set_run_font (set du 4 thuoc tinh rFonts), set_table_props
      (vien ngoai 1.5pt / trong 0.75pt, tblGrid, layout fixed), format_cell, set_row_flags (tblHeader, cantSplit).
      Da dung that o file 01 nen tin cay hon cac mau skill.
    - srs-document/generate_srs_docx.py: apply_row_protection, set_cell_shading, set_table_borders (cung y tuong).
      Tai lieu 10 se tai su dung asset logo FPT va cau truc bia cua file nay o buoc 8.
  LOAI (khong dung truc tiep):
    - api-specification, functional-requirements, logical-data-modeling, nfr-specification, srs-document,
      use-case-generator, usecase_specification: deu dung docx.Document() dung tu dau (khong mo file mau), du lieu mau
      (Cafeteria Ordering System, Process Impact) nhung trong ma, ham bang gan lieu voi 1 bang cu the. Vi pham yeu cau
      "mo chinh file mau lam goc, giu styles/numbering/section". Phan dung duoc (cell margin, vien, header row) da
      gop vao day.
    - use-case-generator va usecase_specification trung nhau (cung 649 dong); dung XML chuoi thu cong, kho bao tri: loai.
"""
import copy
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt, RGBColor

BLACK = RGBColor(0, 0, 0)
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# ---------------------------------------------------------------- mo file mau, xoa than
def open_template(path):
    """Mo file mau lam goc. Tra ve Document da XOA than (giu sectPr cuoi: kho giay, le, header/footer)."""
    doc = Document(path)
    clear_body(doc)
    return doc


def clear_body(doc):
    body = doc.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)
    return doc


def snapshot_tables(path):
    """Doc file mau (nguyen ban) va tra ve danh sach bang deepcopy theo chi so, de clone SAU khi da xoa than.
    Goi truoc open_template neu can bang mau: tables = snapshot_tables(p); doc = open_template(p)."""
    src = Document(path)
    return [copy.deepcopy(t._tbl) for t in src.tables]


def clone_table(doc, tbl_xml, after_paragraph=None):
    """Chen ban sao (deepcopy) cua bang mau vao cuoi body (truoc sectPr) hoac sau doan cho truoc. Tra ve Table."""
    from docx.table import Table
    new = copy.deepcopy(tbl_xml)
    if after_paragraph is not None:
        after_paragraph._p.addnext(new)
    else:
        doc.element.body.insert(len(doc.element.body) - 1, new)
    return Table(new, doc._body)


# ---------------------------------------------------------------- font, doan van
def set_run_font(run, font_name, size_pt, bold=None, italic=None, color=BLACK):
    """Dat font cho run, ke ca eastAsia/cs (gioi han: khong dung style theme)."""
    run.font.name = font_name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), font_name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_p(doc, text="", font="Times New Roman", size=10, bold=None, italic=None, align=WD_PARAGRAPH_ALIGNMENT.LEFT,
          space_before=None, space_after=None, style=None, keep_with_next=False):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    if text:
        set_run_font(p.add_run(text), font, size, bold=bold, italic=italic)
    return p


# ---------------------------------------------------------------- bang
def set_table_props(table, widths_dxa, outer_sz="12", inner_sz="6", tbl_ind=None, align=WD_TABLE_ALIGNMENT.CENTER):
    """Vien ngoai 1.5pt (sz 12), vien trong 0.75pt (sz 6), layout fixed, tblGrid theo widths (dxa)."""
    table.alignment = align
    table.autofit = False
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblInd", "w:tblBorders", "w:tblLayout"):
        old = tblPr.find(qn(tag))
        if old is not None:
            tblPr.remove(old)
    tblPr.append(parse_xml('<w:tblW %s w:w="%d" w:type="dxa"/>' % (nsdecls("w"), sum(widths_dxa))))
    if tbl_ind is not None:
        tblPr.append(parse_xml('<w:tblInd %s w:w="%d" w:type="dxa"/>' % (nsdecls("w"), tbl_ind)))
    tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls("w")))
    edge = lambda n, sz: '<w:%s w:val="single" w:sz="%s" w:space="0" w:color="000000"/>' % (n, sz)
    tblPr.append(parse_xml('<w:tblBorders %s>%s</w:tblBorders>' % (nsdecls("w"), "".join(
        [edge("top", outer_sz), edge("left", outer_sz), edge("bottom", outer_sz), edge("right", outer_sz),
         edge("insideH", inner_sz), edge("insideV", inner_sz)]))))
    old_grid = table._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        table._tbl.remove(old_grid)
    grid = OxmlElement("w:tblGrid")
    for w in widths_dxa:
        grid.append(parse_xml('<w:gridCol %s w:w="%d"/>' % (nsdecls("w"), w)))
    table._tbl.insert(list(table._tbl).index(tblPr) + 1, grid)


def format_cell(cell, text, font="Times New Roman", size=10, bold=False, italic=False,
                align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=None, fill=None, mar=(60, 60, 91, 89),
                line_spacing=1.12, sb=1.5, sa=1.5):
    """Dat noi dung + le o + chieu rong + to nen cho mot o (mar = top, bottom, left, right dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("w:tcW", "w:shd", "w:tcMar", "w:vAlign"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
    if width_dxa is not None:
        tcPr.append(parse_xml('<w:tcW %s w:w="%d" w:type="dxa"/>' % (nsdecls("w"), width_dxa)))
    tcPr.append(parse_xml('<w:vAlign %s w:val="center"/>' % nsdecls("w")))
    if fill:
        tcPr.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls("w"), fill)))
    t, b, l, r = mar
    tcPr.append(parse_xml('<w:tcMar %s><w:top w:w="%d" w:type="dxa"/><w:left w:w="%d" w:type="dxa"/>'
                          '<w:bottom w:w="%d" w:type="dxa"/><w:right w:w="%d" w:type="dxa"/></w:tcMar>'
                          % (nsdecls("w"), t, l, b, r)))
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(sb), Pt(sa), line_spacing
    set_run_font(p.add_run(text), font, size, bold=bold, italic=italic)


def set_row_flags(row, is_header=False, cant_split=True):
    trPr = row._tr.get_or_add_trPr()
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))
    if cant_split:
        trPr.append(OxmlElement("w:cantSplit"))


# ---------------------------------------------------------------- footer / header
def set_footer_text(section, text, font="Times New Roman", size=9, align=WD_PARAGRAPH_ALIGNMENT.LEFT, color=None):
    """Thay noi dung doan dau cua footer, giu nguyen cac doan/truong khac (vd so trang). Neu footer lien ket
    voi section truoc thi tach rieng (is_linked_to_previous = False)."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.alignment = align
    run = p.add_run(text)
    set_run_font(run, font, size, color=color)
    return p


def replace_text_in_header_footer(doc, mapping):
    """Thay chuoi trong header/footer cua moi section (dung cho file mau co san noi dung, vd 04, 10)."""
    for s in doc.sections:
        for part in (s.header, s.footer):
            for p in part.paragraphs:
                for r in p.runs:
                    for old, new in mapping.items():
                        if old in r.text:
                            r.text = r.text.replace(old, new)
