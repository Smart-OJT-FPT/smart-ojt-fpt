#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_data_dictionary.py - Sinh OJT_Logical_Data_Model_Specification.docx (python-docx).

Nguồn dữ liệu: model_data.py (cùng nguồn với .drawio/.svg). Chuẩn trình bày: skill datamodel-document + fomatdocument:
Arial cho tiêu đề, Times New Roman cho nội dung, viền ngoài 1.5pt / trong 0.75pt, header lặp, cantSplit, không emoji.
"""
import os
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_data as M  # noqa: E402

from docx import Document  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.oxml import OxmlElement, parse_xml  # noqa: E402
from docx.oxml.ns import nsdecls, qn  # noqa: E402

OUT = os.path.join(HERE, "OJT_Logical_Data_Model_Specification.docx")
COL_W = [Inches(1.40), Inches(0.85), Inches(0.50), Inches(0.60), Inches(1.50), Inches(1.42)]   # tổng 6.27 inch
HEADERS = ["Attribute Name", "Data Type", "Keys", "Nullability", "Default / Check", "Business Description"]


# ----------------------------------------------------------------------------- tiện ích định dạng
def set_run_font(run, name, size, bold=None, italic=None, underline=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if underline is not None:
        run.font.underline = underline


def para(doc, text="", font="Times New Roman", size=11, bold=False, italic=False, align=None, before=2, after=4, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), 1.15
    pf.keep_with_next = keep
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if text:
        set_run_font(p.add_run(text), font, size, bold, italic)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.keep_with_next = True
    if level == 1:
        pf.space_before, pf.space_after = Pt(14), Pt(6)
        set_run_font(p.add_run(text.upper()), "Arial", 13.5, True)
    else:
        pf.space_before, pf.space_after = Pt(10), Pt(4)
        set_run_font(p.add_run(text), "Arial", 11.5, True)
    ppr = p._p.get_or_add_pPr()
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), str(level - 1))
    ppr.append(ol)
    return p


def cell_margins(cell, top=50, bottom=50, left=80, right=80):
    tcpr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        n = OxmlElement("w:" + m)
        n.set(qn("w:w"), str(v))
        n.set(qn("w:type"), "dxa")
        mar.append(n)
    tcpr.append(mar)


def shade(cell, fill="F2F2F2"):
    cell._tc.get_or_add_tcPr().append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls("w"), fill)))


def borders(table):
    tblpr = table._tbl.tblPr
    tblpr.append(parse_xml(
        '<w:tblBorders %s>'
        '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '</w:tblBorders>' % nsdecls("w")))
    tblpr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls("w")))


def row_flags(row, header=False):
    trpr = row._tr.get_or_add_trPr()
    if header:
        trpr.append(OxmlElement("w:tblHeader"))
    trpr.append(OxmlElement("w:cantSplit"))


def write_cell(cell, text, font, size, bold=False, align="left", underline=False, italic=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.12
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    set_run_font(p.add_run(text), font, size, bold, italic, underline or None)


def make_table(doc, headers, widths, rows, aligns, size=9, bold_rule=None):
    """rows: list các list chuỗi. bold_rule(row) -> (col_bold_set, col_underline_set)."""
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borders(t)
    hdr = t.rows[0]
    row_flags(hdr, header=True)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = widths[i]
        shade(c)
        cell_margins(c, 60, 60, 80, 80)
        write_cell(c, h, "Arial", 9.5, True, "center")
        c.paragraphs[0].paragraph_format.keep_with_next = True
    for r in rows:
        row = t.add_row()
        row_flags(row)
        b, u = (bold_rule(r) if bold_rule else (set(), set()))
        for i, v in enumerate(r):
            c = row.cells[i]
            c.width = widths[i]
            cell_margins(c)
            write_cell(c, v, "Times New Roman", size, i in b, aligns[i], i in u)
    return t


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_font(run, "Times New Roman", 9)
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        run._r.append(el)


# ----------------------------------------------------------------------------- nội dung
def nullable_text(c):
    return "NULL" if c.null else "NOT NULL"


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)    # A4
    for a in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, a, Inches(1.0))
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11)
    add_page_number(sec)

    # ---- tiêu đề
    para(doc, "TÀI LIỆU ĐẶC TẢ MÔ HÌNH DỮ LIỆU LOGIC", "Arial", 19, True, align="center", before=24, after=4)
    para(doc, "LOGICAL DATA MODEL SPECIFICATION (DATA DICTIONARY)", "Arial", 12.5, True, align="center", before=0, after=4)
    para(doc, "SmartOJT - Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT", "Arial", 12, True, align="center", before=0, after=14)

    # ---- PHẦN 1
    heading(doc, "Phần 1. Thông tin định danh và metadata", 1)
    today = datetime.date.today().strftime("%d/%m/%Y")
    meta = [
        ["Tên hệ thống", "SmartOJT - hệ thống quản lý ứng tuyển và xác nhận vị trí OJT"],
        ["Đề tài", "Đề tài 05 - Quản lý ứng tuyển và xác nhận vị trí OJT"],
        ["Hệ quản trị CSDL mục tiêu", "Microsoft SQL Server (kiểu dữ liệu INT, BIGINT, VARCHAR, NVARCHAR, DECIMAL, BIT, DATETIME2(7))"],
        ["Mức mô hình", "Logical Data Model, chuẩn hóa đến dạng chuẩn 3NF, ký hiệu Crow's Foot"],
        ["Chuẩn tham chiếu", "IEEE 830, ISO/IEC/IEEE 29148:2018, ISO/IEC 11179 (đặt tên), Karl Wiegers (Software Requirements)"],
        ["Quy mô", "%d bảng (23 thực thể từ Conceptual và %d bảng trung gian do tách quan hệ M:N), %d thuộc tính, %d quan hệ"
         % (len(M.TABLES), len(M.JUNCTION_NAMES), sum(len(t.cols) for t in M.TABLES), len(M.LOGICAL_EDGES))],
        ["Sơ đồ đi kèm", "OJT_Logical_ERD.drawio, OJT_Logical_ERD.svg (cùng sinh từ một nguồn dữ liệu với tài liệu này)"],
        ["Phiên bản / Ngày", "1.0 / " + today],
    ]
    make_table(doc, ["Mục", "Nội dung"], [Inches(1.8), Inches(4.47)], meta, ["left", "left"], 10, lambda r: ({0}, set()))
    para(doc, "")

    # ---- PHẦN 2
    heading(doc, "Phần 2. Tổng quan hệ thống và phạm vi dữ liệu logic", 1)
    heading(doc, "2.1 Cơ sở thiết kế", 2)
    for s in [
        "Mô hình Logical được chuyển từ Conceptual ERD gồm 23 thực thể và 29 quan hệ. Tên bảng giữ đúng tên thực thể Conceptual (PascalCase). Năm quan hệ nhiều-nhiều (M:N) được tách thành năm bảng trung gian với khóa chính tổ hợp (PK, FK) và hai quan hệ 1:N mỗi bảng, nên số quan hệ ở mức Logical là %d." % len(M.LOGICAL_EDGES),
        "Mỗi sự thật chỉ lưu ở một nơi. Giai đoạn của đơn nằm ở Application.Application_Status; kết quả một vòng phỏng vấn nằm ở Interview.Interview_Result; kết quả một lời mời nằm ở Offer.Offer_Status; việc sinh viên đã chốt vị trí trong kỳ nằm ở TermEnrollment (Enrollment_Status và Placed_Application_ID).",
        "Dữ liệu dẫn xuất không lưu thành cột. Chỉ tiêu còn lại, số đơn theo trạng thái và thống kê thiếu hụt kỹ năng được tính bằng truy vấn hoặc view (xem mục 5.4).",
        "Tham số theo kỳ (số đơn nộp đồng thời, thời hạn Offer, mốc nhắc 24 giờ và 1 giờ, các mốc kỳ) lưu thành dòng ở TermSetting và TermMilestone, không lưu thành cột.",
        "Đặt tên theo ISO/IEC 11179: thuộc tính logic có tiền tố Is_, Has_ cho kiểu BIT; hậu tố _At cho thời điểm; danh từ số ít trước từ chỉ số lượng (Quota_Count, Retry_Count); không dùng từ khóa SQL; không gắn tên hãng công nghệ vào tên cột.",
    ]:
        para(doc, s)
    heading(doc, "2.2 Phân nhóm bảng theo miền nghiệp vụ", 2)
    rows = []
    domains = []
    for t in M.TABLES:
        if t.domain not in domains:
            domains.append(t.domain)
    for d in domains:
        ts = [t for t in M.TABLES if t.domain == d]
        rows.append([d, str(len(ts)), ", ".join(t.name for t in ts)])
    make_table(doc, ["Miền nghiệp vụ", "Số bảng", "Danh sách bảng"], [Inches(1.6), Inches(0.7), Inches(3.97)], rows, ["left", "center", "left"], 9.5)
    para(doc, "")

    # ---- PHẦN 3
    heading(doc, "Phần 3. Đặc tả chi tiết từng bảng dữ liệu (Data Dictionary)", 1)
    para(doc, "Mỗi bảng được đặc tả bằng một bảng 6 cột. Cột Keys chỉ nhận PK, FK, PK, FK hoặc None. Tính duy nhất được ghi ở cột Default / Check dưới dạng UNIQUE CONSTRAINT và tổng hợp ở mục 5.2. Thứ tự thuộc tính: khóa chính, toàn bộ khóa ngoại, thuộc tính thường, bộ audit.", italic=True, size=10)
    for k, t in enumerate(M.TABLES, 1):
        heading(doc, "3.%d Bảng %s" % (k, t.name), 2)
        p = para(doc, "", after=2, keep=True)
        set_run_font(p.add_run("Ý nghĩa nghiệp vụ: "), "Times New Roman", 10.5, True)
        set_run_font(p.add_run(t.desc), "Times New Roman", 10.5)
        p2 = para(doc, "", after=4, keep=True)
        set_run_font(p2.add_run("Mã nghiệp vụ phục vụ: "), "Times New Roman", 10.5, True)
        set_run_font(p2.add_run(", ".join(t.codes) + ". Miền: " + t.domain + "."), "Times New Roman", 10.5)
        rows = []
        for c in t.cols:
            rows.append([c.name, c.dtype, c.key if c.key else "None", nullable_text(c), c.dflt, c.desc])
        make_table(doc, HEADERS, COL_W, rows, ["left", "center", "center", "center", "left", "left"], 9,
                   lambda r: ({0, 2} if "PK" in r[2] else ({0} if "FK" in r[2] else set()), {0} if "PK" in r[2] else set()))
        para(doc, "", after=2)

    # ---- PHẦN 4
    heading(doc, "Phần 4. Ma trận quan hệ và toàn vẹn tham chiếu", 1)
    para(doc, "Bảng cha luôn ở đầu Một; bảng con (hoặc bảng trung gian) ở đầu Nhiều. Bản số ghi dạng đầu cha : đầu con theo ký hiệu Crow's Foot trên sơ đồ.", italic=True, size=10)
    rows = []
    for (a, b, lab, ca, cb) in M.LOGICAL_EDGES:
        fks = [c.name for c in M.BY_NAME[b].cols if c.ref and c.ref[0] == a]
        rows.append(["%s (%s)" % (a, M.BY_NAME[a].cols[0].name if a not in M.JUNCTION_NAMES else "PK"),
                     "%s (%s)" % (b, ", ".join(fks)), lab, "%s : %s" % (ca, cb), M.on_delete_for(a, b), "NO ACTION"])
    make_table(doc, ["Bảng cha (PK)", "Bảng con (FK)", "Quan hệ", "Bản số", "ON DELETE", "ON UPDATE"],
               [Inches(1.55), Inches(1.9), Inches(0.9), Inches(0.75), Inches(0.65), Inches(0.52)], rows,
               ["left", "left", "center", "center", "center", "center"], 8.5)
    para(doc, "")
    para(doc, "Ghi chú toàn vẹn tham chiếu:", bold=True, size=10.5, after=2)
    for s in [
        "Hai khóa ngoại giữa TermEnrollment và Application tạo vòng phụ thuộc: Application.Term_Enrollment_ID trỏ về TermEnrollment, và TermEnrollment.Placed_Application_ID (nullable) trỏ về Application. Khi tạo schema, tạo cả hai bảng trước rồi thêm ràng buộc khóa ngoại thứ hai bằng ALTER TABLE ... ADD CONSTRAINT.",
        "Xóa dữ liệu nghiệp vụ chính dùng xóa mềm (Deleted_At), nên các khóa ngoại để NO ACTION. Chỉ dòng con thuần túy (bảng trung gian, AiAnalysisItem, TermMilestone, TermSetting) dùng CASCADE.",
        "Các cột sau tham chiếu logic tới bảng khác nhưng KHÔNG khai báo khóa ngoại và không vẽ quan hệ, vì Conceptual không có quan hệ tương ứng: %s."
        % "; ".join("%s.%s" % (t, c) for t, c, _x in M.SOFT_REFS),
    ]:
        para(doc, "• " + s, size=10.5, after=3)

    # ---- PHẦN 5
    heading(doc, "Phần 5. Quy tắc nghiệp vụ và ràng buộc toàn vẹn đặc thù", 1)
    heading(doc, "5.1 Quy tắc phân rã quan hệ nhiều-nhiều (bảng trung gian)", 2)
    rows = []
    for (a, b), (jn, lab2) in M.JUNCTIONS.items():
        j = M.BY_NAME[jn]
        pk = [c.name for c in j.cols if "PK" in c.key]
        extra = [c.name for c in j.cols if c.key == "" and c.trace != "AUD"]
        rows.append([jn, "%s - %s" % (a, b), " + ".join(pk), ", ".join(extra) if extra else "Không có"])
    make_table(doc, ["Bảng trung gian", "Phân rã từ quan hệ", "Khóa chính tổ hợp (PK, FK)", "Thuộc tính kết hợp"],
               [Inches(1.75), Inches(1.5), Inches(1.7), Inches(1.32)], rows, ["left", "left", "left", "left"], 9)
    para(doc, "")
    heading(doc, "5.2 Danh sách UNIQUE CONSTRAINT", 2)
    rows = []
    for t in M.TABLES:
        for (n, cols, d) in t.uniques:
            rows.append([n, t.name, cols, d])
    for t in M.TABLES:
        if t.junction:
            pk = ", ".join(c.name for c in t.cols if "PK" in c.key)
            rows.append(["PK_" + t.name, t.name, pk, "Khóa chính tổ hợp: mỗi cặp liên kết chỉ xuất hiện một lần."])
    make_table(doc, ["Tên ràng buộc", "Bảng", "Cột", "Ý nghĩa"], [Inches(1.8), Inches(1.4), Inches(1.5), Inches(1.57)], rows, ["left"] * 4, 8.5)
    para(doc, "")
    heading(doc, "5.3 Danh sách CHECK", 2)
    rows = []
    for t in M.TABLES:
        for (n, expr, d) in t.checks:
            rows.append([n, t.name, expr, d])
    make_table(doc, ["Tên ràng buộc", "Bảng", "Biểu thức", "Ý nghĩa"], [Inches(1.45), Inches(1.1), Inches(2.4), Inches(1.32)], rows, ["left"] * 4, 8.5)
    para(doc, "")
    heading(doc, "5.4 Dữ liệu dẫn xuất không lưu thành cột", 2)
    for s in [
        "Chỉ tiêu còn lại của vị trí = JobPosting.Quota_Count trừ COUNT(Offer có Offer_Status IN ('OFFERED','ACCEPTED') thuộc các đơn của vị trí). Offer giữ chỗ ngay từ khi ở trạng thái OFFERED (quyết định D1); khi chuyển DECLINED, EXPIRED hoặc WITHDRAWN thì chỗ tự được trả lại mà không cần cập nhật bộ đếm. Giao dịch gửi Offer và Accept phải khóa dòng JobPosting để tránh vượt chỉ tiêu.",
        "Số đơn theo trạng thái, tỷ lệ chốt vị trí, số sinh viên chưa có chỗ (AD-04): tính từ Application.Application_Status và TermEnrollment.Enrollment_Status.",
        "Thống kê thiếu hụt kỹ năng (AD-05): so JobPosting_Skill (nhu cầu) với CV_Skill (mặt bằng sinh viên) qua cùng khóa Skill_ID. Không có Analysis_Type riêng cho thống kê này.",
        "Không có cột đếm hoặc cột tổng hợp nào được lưu trong 28 bảng.",
    ]:
        para(doc, "• " + s, size=10.5, after=3)
    heading(doc, "5.5 Xóa mềm và dấu vết kiểm toán", 2)
    soft = [t.name for t in M.TABLES if any(c.name == "Deleted_At" for c in t.cols)]
    for s in [
        "Bảng có Deleted_At (xóa mềm): %s. CV xóa mềm để Application luôn trỏ đúng bản CV đã nộp (BR-08); sửa CV nghĩa là tạo bản CV mới." % ", ".join(soft),
        "ApplicationStatusHistory là bảng bất biến, chỉ thêm dòng: mỗi lần đổi giai đoạn của đơn ghi từ, sang, người đổi (NULL nghĩa là hệ thống tự đổi), lý do và thời điểm, trong cùng giao dịch với sự kiện sinh ra thay đổi.",
        "Bộ audit Created_At, Updated_At (và Deleted_At với bảng chính) lấy giá trị mặc định SYSDATETIME(); Updated_At được ứng dụng hoặc trigger cập nhật mỗi lần sửa bản ghi.",
    ]:
        para(doc, "• " + s, size=10.5, after=3)
    heading(doc, "5.6 Quy tắc dữ liệu AI và hội thoại", 2)
    for s in [
        "AiAnalysis dùng một bảng cho mọi tính năng AI, phân biệt bằng Analysis_Type; thêm tính năng AI là thêm giá trị CHECK, không thêm bảng.",
        "Mỗi AiAnalysis có đúng một đích: đúng một trong Application_ID, Job_Posting_ID, CV_ID khác NULL (CK_AiAnalysis_OneTarget).",
        "AiAnalysisItem lưu kết quả thành từng dòng (đạt 1NF), không lưu JSON. Vị trí trích dẫn trên PDF là Source_Page_Number, Source_Start_Offset, Source_End_Offset.",
        "AI chỉ gợi ý (BR-08): Review_Status phải là APPROVED trước khi nội dung được gửi đi; đơn vị luôn thấy CV gốc.",
        "Không lưu CV đã che thông tin cá nhân trong cơ sở dữ liệu quan hệ; chỉ lưu Vector_Point_ID và kết quả AiAnalysis (quyết định D12).",
        "ChatMessage lưu từng câu hỏi và trả lời; câu trả lời của Admin cho câu hỏi rủi ro cũng là một dòng (Sender_Role = 'ADMIN'), không cần bảng ticket. Trích nguồn qua ChatMessage_KnowledgeDocument.",
        "Notification dùng một bảng cho mọi kênh; Deduplication_Key cùng Account_ID và Notification_Channel chống gửi trùng (SYS-03).",
    ]:
        para(doc, "• " + s, size=10.5, after=3)
    heading(doc, "5.7 Ma trận truy vết mã nghiệp vụ và quy tắc nghiệp vụ tới bảng", 2)
    rows = []
    for code in M.ALL_CODES:
        tabs = [t.name for t in M.TABLES if code in set(x.strip() for c in t.cols for x in c.trace.split(","))]
        note = M.DERIVED_NOTES.get(code, "")
        rows.append([code, M.CODE_TITLES.get(code, ""), ", ".join(tabs) + ((" | " + note) if note else "")])
    make_table(doc, ["Mã", "Nghiệp vụ / Quy tắc", "Bảng đáp ứng"], [Inches(0.65), Inches(1.9), Inches(3.72)], rows, ["left", "left", "left"], 8.5)
    para(doc, "")
    para(doc, "Ghi chú: mã AUD trong ma trận cột là nhóm thuộc tính audit bắt buộc theo skill logical-data-modeling, không thuộc nghiệp vụ nào cụ thể.", italic=True, size=10)

    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print("Đã ghi", build())
