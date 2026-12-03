# -*- coding: utf-8 -*-
"""
generate_04_nfr.py
Sinh tai lieu `docs/04. Nonfunctional Requirements Specification.docx` cho du an SmartOJT.
Mo chinh file mau VeggieLife 04 lam goc (`docx_kit.open_template`), clone cac bang mau (`snapshot_tables`),
giu kho giay A4 doc (11909 x 16834 twips), le, Heading 1/2/3, font TNR 11 / bang 9.5/8.5,
vien bang 1.5pt ngoai / 0.75pt trong, va cap nhat header/footer qua `docx_kit.replace_text_in_header_footer`.

Chay: python3 "plan/8. Docs Generators/generate_04_nfr.py"
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import docx  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import nsdecls, qn  # noqa: E402
from docx.shared import Pt, RGBColor  # noqa: E402
from docx.table import _Row  # noqa: E402

import docx_kit as K  # noqa: E402
from master_spec import data_nfr as D  # noqa: E402

TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/04. Nonfunctional Requirements Specification.docx"
OUT_PATH = os.path.join(ROOT, "docs", "04. Nonfunctional Requirements Specification.docx")
BLACK = RGBColor(0x00, 0x00, 0x00)


# ------------------------------------------------------------------ helper XML/cell
def set_cell_text_keep_style(cell, text, remove_keep_next=True):
    """Thay noi dung o bang nhung giu nguyen rPr/pPr cua o mau; dam bao full rFonts cho tieng Viet."""
    ps = cell.paragraphs
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)
    p = ps[0]
    if remove_keep_next:
        ppr = p._p.find(qn("w:pPr"))
        if ppr is not None:
            kn = ppr.find(qn("w:keepNext"))
            if kn is not None:
                ppr.remove(kn)

    # Tim run mau co rPr (trong file mau thuong runs[0] rong, runs[1] co rPr)
    proto_rpr = None
    for r in p.runs:
        rpr = r._r.find(qn("w:rPr"))
        if rpr is not None:
            proto_rpr = copy.deepcopy(rpr)
            break

    for r in list(p.runs):
        r._r.getparent().remove(r._r)

    new_r = p.add_run(str(text))
    if proto_rpr is not None:
        old_rpr = new_r._r.find(qn("w:rPr"))
        if old_rpr is not None:
            new_r._r.remove(old_rpr)
        new_r._r.insert(0, proto_rpr)
    # Dam bao du 4 thuoc tinh font & mau den
    rpr = new_r._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    fname = rfonts.get(qn("w:ascii")) or "Times New Roman"
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), fname)
    color = rpr.find(qn("w:color"))
    if color is None:
        rpr.append(parse_xml(f'<w:color {nsdecls("w")} w:val="000000"/>'))
    else:
        color.set(qn("w:val"), "000000")


def populate_cloned_table(doc, proto_tbl, rows_data, headers=None):
    """Clone bang mau, giu dong header (row 0) va nhan ban dong du lieu (row 1)."""
    tbl = K.clone_table(doc, proto_tbl)
    t_el = tbl._tbl
    trs = t_el.findall(qn("w:tr"))
    proto_data_tr = copy.deepcopy(trs[1])

    if headers is not None:
        for ci, h in enumerate(headers):
            if ci < len(tbl.rows[0].cells):
                set_cell_text_keep_style(tbl.rows[0].cells[ci], h, remove_keep_next=False)

    for tr in trs[1:]:
        t_el.remove(tr)

    for row_vals in rows_data:
        tr = copy.deepcopy(proto_data_tr)
        t_el.append(tr)
        row = _Row(tr, tbl)
        for ci, val in enumerate(row_vals):
            if ci < len(row.cells):
                set_cell_text_keep_style(row.cells[ci], val, remove_keep_next=True)
    return tbl


def populate_planguage_table(doc, proto_tbl, pl_rows):
    """Clone bang Planguage mau (11x2, TAG fill F0F0F0, label can phai bold, value can trai)."""
    tbl = K.clone_table(doc, proto_tbl)
    for ri, (label, val) in enumerate(pl_rows):
        if ri >= len(tbl.rows):
            break
        set_cell_text_keep_style(tbl.rows[ri].cells[0], label, remove_keep_next=False)
        set_cell_text_keep_style(tbl.rows[ri].cells[1], val, remove_keep_next=False)
    return tbl


def clone_cover_paragraphs(doc, src_doc):
    """Sao chep va cap nhat noi dung trang bia (P0..P6) tu file mau de giu dung bo cuc & duong ke banner."""
    # P0..P6 trong mau
    p0 = copy.deepcopy(src_doc.paragraphs[0]._p)
    set_p_single_text(p0, D.COVER["banner_title"])
    doc.element.body.insert(len(doc.element.body) - 1, p0)

    p1 = copy.deepcopy(src_doc.paragraphs[1]._p)
    set_p_single_text(p1, D.COVER["banner_page"])
    doc.element.body.insert(len(doc.element.body) - 1, p1)

    p2 = copy.deepcopy(src_doc.paragraphs[2]._p)
    set_p_multiline(p2, D.COVER["doc_type"].split("\n"))
    doc.element.body.insert(len(doc.element.body) - 1, p2)

    p3 = copy.deepcopy(src_doc.paragraphs[3]._p)
    set_p_single_text(p3, D.COVER["for_word"])
    doc.element.body.insert(len(doc.element.body) - 1, p3)

    p4 = copy.deepcopy(src_doc.paragraphs[4]._p)
    set_p_multiline(p4, D.COVER["system_name"].split("\n"))
    doc.element.body.insert(len(doc.element.body) - 1, p4)

    p5 = copy.deepcopy(src_doc.paragraphs[5]._p)
    set_p_multiline(p5, D.COVER["meta_lines"])
    doc.element.body.insert(len(doc.element.body) - 1, p5)

    p6 = copy.deepcopy(src_doc.paragraphs[6]._p)
    set_p_single_text(p6, D.COVER["copyright"])
    doc.element.body.insert(len(doc.element.body) - 1, p6)


def _get_first_rpr(p_el):
    for r in p_el.findall(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is not None:
            return copy.deepcopy(rpr)
    return None


def _clear_runs(p_el):
    for r in list(p_el.findall(qn("w:r"))):
        p_el.remove(r)


def set_p_single_text(p_el, text):
    rpr = _get_first_rpr(p_el)
    _clear_runs(p_el)
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    p_el.append(r)


def set_p_multiline(p_el, lines):
    rpr = _get_first_rpr(p_el)
    _clear_runs(p_el)
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(rpr)
    for i, line in enumerate(lines):
        if i > 0:
            r.append(OxmlElement("w:br"))
        t = OxmlElement("w:t")
        t.text = line
        r.append(t)
    p_el.append(r)


def add_heading(doc, text, level):
    style_name = f"Heading {level}"
    p = doc.add_paragraph(style=style_name)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    font_sz = {1: 14, 2: 12, 3: 11}[level]
    K.set_run_font(r, "Arial", font_sz, bold=True, color=BLACK)
    return p


def add_caption(doc, text):
    p = K.add_p(doc, text, font="Arial", size=10.5, bold=True, space_before=6, space_after=3, keep_with_next=True)
    return p


def add_body(doc, text, italic=False, space_after=4):
    return K.add_p(doc, text, font="Times New Roman", size=11, italic=italic, space_before=0, space_after=space_after)


def add_req_item(doc, req_id, stmt, prio, src):
    """Dinh dang chuan mau 04: [MA]:\\t (bold TNR 11) + noi dung (TNR 11) + [Uu tien; Nguon] (italic TNR 9.5)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15

    r_id = p.add_run(f"{req_id}:\t")
    K.set_run_font(r_id, "Times New Roman", 11, bold=True)

    r_stmt = p.add_run(stmt)
    K.set_run_font(r_stmt, "Times New Roman", 11, bold=False)

    r_meta = p.add_run(f"  [Ưu tiên: {prio}; Nguồn: {src}]")
    K.set_run_font(r_meta, "Times New Roman", 9.5, italic=True)
    return p


def add_toc_entry(doc, title, page_hint="", is_level1=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(3 if is_level1 else 0)
    pf.space_after = Pt(1.5)
    if not is_level1:
        pf.left_indent = Pt(21.6)  # 432 dxa nhu mau
    ppr = p._p.get_or_add_pPr()
    ppr.append(parse_xml(f'<w:tabs {nsdecls("w")}><w:tab w:val="right" w:leader="dot" w:pos="9029"/></w:tabs>'))
    r1 = p.add_run(title)
    K.set_run_font(r1, "Times New Roman", 10.5 if is_level1 else 10.0, bold=is_level1)
    if page_hint:
        r_tab = p.add_run("\t" + page_hint)
        K.set_run_font(r_tab, "Times New Roman", 10.5 if is_level1 else 10.0, bold=is_level1)
    return p


def style_appendix_c_table(tbl):
    """Dam bao Bang Phu luc C co vien 1.5pt/0.75pt, header #EAEAEA va font TNR 9/8.5 chuan."""
    widths = [720, 1200, 1800, 2600, 2000, 1009]
    K.set_table_props(tbl, widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
    K.set_row_flags(tbl.rows[0], is_header=True, cant_split=True)
    headers = ["STT", "Mã NFR", "Hạng mục kiểm thử", "Kịch bản kiểm thử", "Kết quả kỳ vọng", "Trạng thái"]
    for ci, h in enumerate(headers):
        K.format_cell(tbl.rows[0].cells[ci], h, font="Times New Roman", size=9.0, bold=True,
                      align=WD_PARAGRAPH_ALIGNMENT.CENTER if ci in (0, 1, 5) else WD_PARAGRAPH_ALIGNMENT.LEFT,
                      width_dxa=widths[ci], fill="EAEAEA", mar=(60, 60, 90, 90))
    for ri, row in enumerate(tbl.rows[1:], 1):
        K.set_row_flags(row, cant_split=True)
        vals = [c.text.strip() for c in row.cells]
        for ci, val in enumerate(vals):
            K.format_cell(row.cells[ci], val, font="Times New Roman", size=8.5,
                          bold=(ci in (0, 1)),
                          align=WD_PARAGRAPH_ALIGNMENT.CENTER if ci in (0, 1, 5) else WD_PARAGRAPH_ALIGNMENT.LEFT,
                          width_dxa=widths[ci], mar=(50, 50, 90, 90))


# ------------------------------------------------------------------ build
def build_document():
    src_doc = docx.Document(TEMPLATE)
    tables = K.snapshot_tables(TEMPLATE)
    doc = K.open_template(TEMPLATE)

    # Khoi phuc headerReference & footerReference tu section 0 cua file mau
    # (clear_body da xoa doan P07 giu sectPr cua section 0; copy ref vao sectPr con lai de giu PAGE field & titlePg)
    src_sp = src_doc.sections[0]._sectPr
    dst_sp = doc.sections[0]._sectPr
    for tag in ("w:footerReference", "w:headerReference"):
        for el in reversed(src_sp.findall(qn(tag))):
            dst_sp.insert(0, copy.deepcopy(el))

    K.replace_text_in_header_footer(doc, {
        "VeggieLife": "SmartOJT",
        "Group 7 - SmartOJT Project": "Nhóm 2 · VETERAN - SmartOJT Project",
        "Group 7": "Nhóm 2 · VETERAN",
    })

    # ---- TRANG BIA (PAGE 1) ----
    clone_cover_paragraphs(doc, src_doc)
    doc.add_page_break()

    # ---- REVISION HISTORY ----
    K.add_p(doc, "Revision History (Lịch sử sửa đổi)", font="Arial", size=14, bold=True, space_before=6, space_after=6, keep_with_next=True)
    populate_cloned_table(doc, tables[0], D.REVISION_HISTORY)

    # ---- TABLE OF CONTENTS ----
    K.add_p(doc, "Table of Contents (Mục lục)", font="Arial", size=14, bold=True, space_before=14, space_after=4, keep_with_next=True)
    # Chen truong Word TOC de cap nhat tu dong khi mo trong Microsoft Word / LibreOffice
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.space_before = Pt(2)
    p_toc.paragraph_format.space_after = Pt(4)
    p_toc._p.append(parse_xml(
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="begin"/></w:r>'
    ))
    p_toc._p.append(parse_xml(
        f'<w:r {nsdecls("w")}><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
    ))
    p_toc._p.append(parse_xml(
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="separate"/></w:r>'
    ))
    p_toc._p.append(parse_xml(
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:i/><w:sz w:val="19"/></w:rPr>'
        f'<w:t>[Mục lục tự động: nhấn Update Field trong Word để cập nhật số trang chính xác]</w:t></w:r>'
    ))
    p_toc._p.append(parse_xml(
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="end"/></w:r>'
    ))

    toc_items = [
        ("1. Giới thiệu (Introduction)", True),
        ("1.1. Mục đích (Purpose)", False),
        ("1.2. Quy ước tài liệu (Document Conventions)", False),
        ("1.3. Phạm vi dự án và tổng quan hệ thống (Project Scope and System Overview)", False),
        ("1.4. Tài liệu tham chiếu (References)", False),
        ("2. Tổng quan và ưu tiên yêu cầu phi chức năng (Nonfunctional Requirements Overview & Prioritization)", True),
        ("3. Ràng buộc thiết kế và triển khai (Design and Implementation Constraints)", True),
        ("3.1. Ràng buộc thiết kế (Design Constraints)", False),
        ("3.2. Ràng buộc triển khai mã (Implementation Constraints)", False),
        ("3.3. Ràng buộc môi trường (Environmental Constraints)", False),
        ("3.4. Ràng buộc pháp lý và tuân thủ (Regulatory and Compliance Constraints)", False),
        ("3.5. Ràng buộc tiến độ và nguồn lực (Schedule and Resource Constraints)", False),
        ("4. Yêu cầu giao diện ngoại vi (External Interface Requirements)", True),
        ("4.1. Giao diện người dùng (User Interfaces)", False),
        ("4.2. Giao diện phần mềm (Software Interfaces)", False),
        ("4.3. Giao diện phần cứng (Hardware Interfaces)", False),
        ("4.4. Giao diện truyền thông (Communications Interfaces)", False),
        ("5. Đặc tả thuộc tính chất lượng (Quality Attributes Specification)", True),
    ]
    for sub_title, _, _, _ in D.QUALITY_SECTIONS:
        toc_items.append((sub_title, False))
    toc_items += [
        ("6. Đánh đổi giữa các thuộc tính chất lượng (Quality Attribute Trade-Offs)", True),
        ("7. Ma trận kiểm chứng và nghiệm thu (Verification and Acceptance Matrix)", True),
        ("8. Ma trận truy xuất yêu cầu (Requirements Traceability Matrix)", True),
        ("Phụ lục A. Vấn đề còn mở và giả định (Open Issues)", True),
        ("Phụ lục B. Thuật ngữ và viết tắt (Glossary)", True),
        ("Phụ lục C. Danh sách kiểm bảo mật và nghiệm thu dự kiến (Security Verification Checklist)", True),
    ]
    for title, lvl1 in toc_items:
        add_toc_entry(doc, title, is_level1=lvl1)

    doc.add_page_break()

    # ---- MUC 1: GIOI THIEU ----
    add_heading(doc, "1. Giới thiệu (Introduction)", 1)

    add_heading(doc, "1.1. Mục đích (Purpose)", 2)
    for para in D.SEC1_PURPOSE:
        add_body(doc, para)

    add_heading(doc, "1.2. Quy ước tài liệu (Document Conventions)", 2)
    add_body(doc, D.SEC1_CONV_INTRO)
    add_caption(doc, "Bảng 1.1: Tiền tố mã yêu cầu")
    populate_cloned_table(doc, tables[1], D.TABLE_1_1)
    add_caption(doc, "Bảng 1.2: Ký hiệu ưu tiên, nguồn và phương pháp kiểm chứng")
    populate_cloned_table(doc, tables[2], D.TABLE_1_2)

    add_heading(doc, "1.3. Phạm vi dự án và tổng quan hệ thống (Project Scope and System Overview)", 2)
    add_body(doc, D.SEC1_SCOPE_INTRO)
    add_caption(doc, "Bảng 1.3: Nhóm người dùng và quyền hạn chính")
    populate_cloned_table(doc, tables[3], D.TABLE_1_3)
    for para in D.SEC1_SCOPE_DETAIL:
        add_body(doc, para)

    add_heading(doc, "1.4. Tài liệu tham chiếu (References)", 2)
    add_caption(doc, "Bảng 1.4: Danh mục tài liệu tham chiếu")
    populate_cloned_table(doc, tables[4], D.TABLE_1_4)

    # ---- MUC 2: UU TIEN NFR ----
    add_heading(doc, "2. Tổng quan và ưu tiên yêu cầu phi chức năng (Nonfunctional Requirements Overview & Prioritization)", 1)
    add_body(doc, D.SEC2_INTRO)

    add_caption(doc, "Bảng 2.1: Xếp hạng ưu tiên thuộc tính chất lượng (Quality Attribute Priority Ranking)")
    populate_cloned_table(doc, tables[5], D.TABLE_2_1)

    add_caption(doc, "Bảng 2.2: Rà soát 16 thuộc tính chất lượng theo Bảng 14-1 (Karl Wiegers) và lý do lựa chọn")
    populate_cloned_table(doc, tables[6], D.TABLE_2_2)

    add_caption(doc, "Bảng 2.3: Ma trận so sánh theo cặp (hàng so với cột; 1 = hàng được ưu tiên hơn, 0 = cột được ưu tiên hơn)")
    t23_headers = ["Thuộc tính", "Secur.", "Safety", "Integ.", "Avail.", "Perfo.", "Usabi.", "Inter.", "Modif.", "Điểm"]
    populate_cloned_table(doc, tables[7], D.TABLE_2_3, headers=t23_headers)
    add_body(doc, D.SEC2_NOTE)

    # ---- MUC 3: RANG BUOC ----
    add_heading(doc, "3. Ràng buộc thiết kế và triển khai (Design and Implementation Constraints)", 1)
    add_body(doc, "Ràng buộc là các giới hạn bắt buộc đối với lựa chọn kiến trúc, công nghệ, môi trường, tuân thủ pháp lý và tiến độ của SmartOJT. Mỗi mục có mã định danh duy nhất CO-x.")
    for sub_title, sub_desc, items in D.CONSTRAINTS:
        add_heading(doc, sub_title, 2)
        add_body(doc, sub_desc, italic=True)
        for req_id, stmt, prio, src in items:
            add_req_item(doc, req_id, stmt, prio, src)

    # ---- MUC 4: GIAO DIEN NGOAI VI ----
    add_heading(doc, "4. Yêu cầu giao diện ngoại vi (External Interface Requirements)", 1)
    add_body(doc, "Mục này đặc tả giao diện tương tác giữa hệ thống SmartOJT với người dùng, phần mềm ngoài, phần cứng hạ tầng và giao thức truyền thông mạng.")
    for sub_title, sub_desc, items in D.INTERFACES:
        add_heading(doc, sub_title, 2)
        add_body(doc, sub_desc, italic=True)
        for req_id, stmt, prio, src in items:
            add_req_item(doc, req_id, stmt, prio, src)

    # ---- MUC 5: 15 THUOC TINH CHAT LUONG + PLANGUAGE ----
    add_heading(doc, "5. Đặc tả thuộc tính chất lượng (Quality Attributes Specification)", 1)
    add_body(doc, "Các thuộc tính chất lượng dưới đây được đặc tả cụ thể, đo lường được và gắn tham số cấu hình động từ Phụ lục A (SystemConfig / TermSetting). Tám thuộc tính then chốt được đặc tả chi tiết theo khung Planguage chuẩn 11 trường của Tom Gilb.")
    pl_idx = 0
    for sub_title, sub_desc, items, pl_tables in D.QUALITY_SECTIONS:
        add_heading(doc, sub_title, 2)
        add_body(doc, sub_desc, italic=True)
        for req_id, stmt, prio, src in items:
            add_req_item(doc, req_id, stmt, prio, src)
        for pl_rows in pl_tables:
            tag_val = pl_rows[0][1]
            add_heading(doc, f"Bảng đặc tả Planguage: {tag_val}", 3)
            # Clone lan luot tu tables[8..15]
            proto_pl = tables[8 + (pl_idx % 8)]
            populate_planguage_table(doc, proto_pl, pl_rows)
            pl_idx += 1

    # ---- MUC 6: DANH DOI ----
    add_heading(doc, "6. Đánh đổi giữa các thuộc tính chất lượng (Quality Attribute Trade-Offs)", 1)
    add_body(doc, "Khi các thuộc tính chất lượng xung đột nhau, nhóm phát triển ghi nhận chiến lược lựa chọn và biện pháp giảm thiểu rủi ro trong Bảng 6.1 (tham chiếu Hình 14-2, Software Requirements, 3rd Edition).")
    add_caption(doc, "Bảng 6.1: Quyết định đánh đổi kiến trúc (Architectural Trade-Off Decisions)")
    populate_cloned_table(doc, tables[16], D.TRADE_OFFS)

    # ---- MUC 7: MA TRAN KIEM CHUNG ----
    add_heading(doc, "7. Ma trận kiểm chứng và nghiệm thu (Verification and Acceptance Matrix)", 1)
    add_body(doc, "Mỗi yêu cầu phi chức năng được gắn thang đo (Scale), phương pháp/công cụ đo (Meter) và ngưỡng tối thiểu để nghiệm thu (Must) theo Planguage rút gọn. Mọi tham số động đều kiểm chứng đối chiếu với bảng SystemConfig/TermSetting.")
    add_caption(doc, "Bảng 7.1: NFR Verification Matrix (Planguage: Scale / Meter / Must)")
    populate_cloned_table(doc, tables[17], D.build_verification_rows())

    # ---- MUC 8: MA TRAN TRUY XUAT ----
    add_heading(doc, "8. Ma trận truy xuất yêu cầu (Requirements Traceability Matrix)", 1)
    add_body(doc, "Bảng 8.1 thiết lập liên kết hai chiều từ từng mã NFR sang nhóm chất lượng, Business Rule / tham số nguồn (01), Use Case / Chức năng liên quan (02/03) và thành phần kiến trúc chịu trách nhiệm thực thi (05/06).")
    add_caption(doc, "Bảng 8.1: NFR Traceability Matrix (NFR <-> BR <-> UC/FN <-> Component)")
    populate_cloned_table(doc, tables[18], D.build_traceability_rows())

    # ---- PHU LUC A, B, C ----
    add_heading(doc, "Phụ lục A. Vấn đề còn mở và giả định (Open Issues)", 1)
    add_body(doc, "Các vấn đề còn mở liên quan đến tham số đề xuất chờ Phòng QHDN / giảng viên chốt và số liệu baseline chờ đo thực tế sau khi hoàn tất triển khai Docker Compose.")
    populate_cloned_table(doc, tables[19], D.OPEN_ISSUES)

    add_heading(doc, "Phụ lục B. Thuật ngữ và viết tắt (Glossary)", 1)
    populate_cloned_table(doc, tables[20], D.GLOSSARY)

    add_heading(doc, "Phụ lục C. Danh sách kiểm bảo mật và nghiệm thu dự kiến (Security Verification Checklist)", 1)
    add_body(doc, "Danh mục kịch bản kiểm thử trọng tâm cho bảo mật, che PII, chống Prompt Injection và tính nguyên tử giao dịch trước khi phát hành Release 1.0 (chưa thực thi, dùng cho bước kiểm chứng tích hợp).")
    t_sec = populate_cloned_table(doc, tables[21], D.SECURITY_CHECKLIST)
    style_appendix_c_table(t_sec)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc.save(OUT_PATH)
    print(f"[OK] Đã xuất thành công: {OUT_PATH}")
    print(f"     Tổng NFR: {len(D.build_all_nfr_items())} | Bảng Planguage: {pl_idx} | Bảng trong file: {len(doc.tables)}")


if __name__ == "__main__":
    build_document()
