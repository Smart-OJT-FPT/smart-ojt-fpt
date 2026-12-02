# -*- coding: utf-8 -*-
"""generate_06_logical_data_model.py - sinh docs/06. Logical Data Model Specification.docx (SmartOJT).

Mo chinh file mau VeggieLife 06 lam goc (giu sectPr, styles, footer), clone doan/bang mau roi thay chu.
Du lieu: CHI tu plan/4. Data Modeling/2. Logical ERD/model_data.py (TABLES, LOGICAL_EDGES, JUNCTIONS, SOFT_REFS)
va cac quyet dinh D1-D12 trong README cua thu muc do. Khong sua file khac.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "plan", "4. Data Modeling", "2. Logical ERD"))
import model_data as M  # noqa: E402
import docx_kit as K  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT as AL  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/06. Logical Data Model Specification.docx"
BR_DOC = os.path.join(ROOT, "docs", "01. Business Rules.docx")
OUT = os.path.join(ROOT, "docs", "06. Logical Data Model Specification.docx")

N_TABLES = len(M.TABLES)
N_COLS = sum(len(t.cols) for t in M.TABLES)
JUNC = set(M.JUNCTION_NAMES)
# bang trung gian xep vao mien cua bang cha dau tien (nhu mau: "UserAllergies (Junction)" nam trong cum cua bang cha)
EFFECTIVE_DOMAIN = {t.name: t.domain for t in M.TABLES}
for (_a, _b), (_jn, _lab) in M.JUNCTIONS.items():
    EFFECTIVE_DOMAIN[_jn] = M.BY_NAME[_a].domain
DOMAINS = []
for _t in M.TABLES:
    if EFFECTIVE_DOMAIN[_t.name] not in DOMAINS:
        DOMAINS.append(EFFECTIVE_DOMAIN[_t.name])


# ------------------------------------------------------------------ ham ho tro
def clone(el):
    return copy.deepcopy(el)


def runs_of(p_el):
    return [r for r in p_el.findall(qn("w:r")) if r.find(qn("w:t")) is not None]


def fill_p(proto, texts, keep_next=None):
    """Clone doan mau; run thu i nhan texts[i]; run thua bi xoa; neu thieu run thi nhan ban run cuoi."""
    el = clone(proto)
    rs = runs_of(el)
    while len(rs) < len(texts):
        n = clone(rs[-1])
        rs[-1].addnext(n)
        rs.append(n)
    for i, r in enumerate(rs):
        if i < len(texts):
            t = r.find(qn("w:t"))
            t.text = texts[i]
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        else:
            el.remove(r)
    if keep_next is False:
        ppr = el.find(qn("w:pPr"))
        kn = ppr.find(qn("w:keepNext")) if ppr is not None else None
        if kn is not None:
            ppr.remove(kn)
    return el


def set_cell(cell, text, align=None, bold=None, underline=None):
    ps = cell.paragraphs
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)
    p = ps[0]
    rs = p.runs
    if not rs:
        r = p.add_run(text)
    else:
        rs[0].text = text
        for x in rs[1:]:
            x._r.getparent().remove(x._r)
        r = rs[0]
    if align is not None:
        p.alignment = align
    if bold is not None:
        r.bold = bold
    if underline is not None:
        r.underline = underline


def fill_table(tbl, header, rows, protos, cell_fn=None):
    """tbl: bang da clone. protos: danh sach hang mau (index trong bang goc) giu lai; moi hang du lieu clone tu protos[k]."""
    t_el = tbl._tbl
    trs = t_el.findall(qn("w:tr"))
    proto_trs = [clone(trs[i]) for i in protos]
    for tr in trs[1:]:
        t_el.remove(tr)
    if header is not None:
        for c, h in zip(tbl.rows[0].cells, header):
            set_cell(c, h)
    return t_el, proto_trs


def add_rows(tbl, proto_trs, data, chooser, cell_setter):
    from docx.table import _Row
    t_el = tbl._tbl
    for rd in data:
        tr = clone(proto_trs[chooser(rd)])
        t_el.append(tr)
        row = _Row(tr, tbl)
        cell_setter(row, rd)


# ------------------------------------------------------------------ noi dung phu luc
DECISIONS = [
    ("D1", "JobPosting, Offer", "Quota_Count; Offer_Status", "Dữ liệu dẫn xuất",
     "Không lưu chỉ tiêu còn lại. Còn lại = Quota_Count trừ COUNT(Offer có Offer_Status IN ('OFFERED','ACCEPTED')).",
     "Offer giữ chỗ khi OFFERED hoặc ACCEPTED; giao dịch Offer/Accept khóa dòng JobPosting."),
    ("D2", "TermEnrollment", "Placed_Application_ID; Enrollment_Status", "Ràng buộc BR-01",
     "Placed_Application_ID nullable, UNIQUE CONSTRAINT lọc NOT NULL; CHECK Enrollment_Status = 'PLACED' khi và chỉ khi có đơn chốt. Không dùng badge UK.",
     "Bảo đảm mỗi sinh viên chỉ chốt một vị trí trong kỳ (BR-01). Hai bảng TermEnrollment và Application tạo vòng FK nên thêm ràng buộc thứ hai bằng ALTER TABLE."),
    ("D3", "Application, TermSetting", "Term_Enrollment_ID; MAX_CONCURRENT_APPLICATIONS", "Ràng buộc BR-02",
     "Application luôn 0..N theo TermEnrollment; số đơn tối đa là một dòng tham số ở TermSetting.",
     "Tham số theo kỳ lưu thành dòng, không lưu thành cột."),
    ("D4/D5", "OrganizationMember, Interview_OrganizationMember", "Account_ID (nullable)", "Quan hệ",
     "OrganizationMember nối Interview qua bảng trung gian Interview_OrganizationMember; Account_ID cho phép NULL.",
     "BR-05 kiểm tra trùng lịch người phỏng vấn trên bảng trung gian."),
    ("D6", "CV, Application", "Deleted_At; CV_ID", "Xóa mềm",
     "CV xóa mềm; Application.CV_ID trỏ đúng bản CV đã nộp; sửa CV là tạo bản mới.",
     "Đơn luôn giữ đúng bản CV đã nộp (BR-08)."),
    ("D7", "AiAnalysis, AiAnalysisItem", "Analysis_Type; CK_AiAnalysis_OneTarget", "Cấu trúc AI",
     "Một bảng AiAnalysis cho mọi tính năng AI, ràng buộc đúng một đích: đúng một trong Application_ID, Job_Posting_ID, CV_ID khác NULL. AiAnalysisItem lưu thành dòng, không JSON.",
     "Thêm tính năng AI là thêm giá trị CHECK, không thêm bảng; đạt 1NF."),
    ("D8", "ChatMessage", "Feedback_Rating; Is_Escalated; Handling_Status; Sender_Role", "Cấu trúc hội thoại",
     "Trả lời của Admin cũng là một dòng ChatMessage (Sender_Role = 'ADMIN'); không có bảng ticket.",
     "Câu hỏi rủi ro được chuyển cho Admin và xử lý trong cùng luồng hội thoại."),
    ("D9", "Notification", "Notification_Channel; Deduplication_Key", "Cấu trúc thông báo",
     "Một thực thể cho mọi kênh; Deduplication_Key duy nhất theo (Account_ID, Notification_Channel).",
     "Chống gửi trùng thông báo (SYS-03)."),
    ("D10", "JobPosting", "Posting_Status", "Tập trạng thái",
     "DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED. Mặc định có duyệt tin (cờ POSTING_REQUIRES_ADMIN_APPROVAL ở SystemConfig).",
     "Cho phép Admin bật/tắt bước duyệt tin bằng cấu hình."),
    ("D11", "ApplicationStatusHistory", "Changed_By_Account_ID", "Nullable",
     "Cột nullable; NULL nghĩa là hệ thống tự đổi trạng thái.",
     "Phân biệt thay đổi do người dùng và do job nền."),
    ("D12", "AiAnalysis, CV", "Vector_Point_ID", "Bảo vệ dữ liệu cá nhân",
     "Không lưu CV đã che thông tin cá nhân trong CSDL quan hệ; chỉ lưu Vector_Point_ID và kết quả AiAnalysis.",
     "Kho vector nằm ngoài SQL Server nên không phát sinh bảng mới."),
    ("Bổ sung 1", "Application", "Application_Status", "Tập trạng thái",
     "14 giá trị: SUBMITTED, UNDER_REVIEW, SHORTLISTED, REJECTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, INTERVIEWED_FAILED, OFFERED, ACCEPTED, DECLINED, EXPIRED, CANCELLED, VOIDED, WITHDRAWN.",
     "Tập trạng thái đơn theo BR-10 và BR-01."),
    ("Bổ sung 2", "TermEnrollment", "Enrollment_Status", "Vị trí lưu sự thật",
     "AWAITING_ASSIGNMENT đặt ở cấp TermEnrollment, không đặt ở Application_Status. ELIGIBLE/INELIGIBLE nằm ở Enrollment_Status nên không tạo cột Is_Eligible.",
     "Một sự thật chỉ lưu ở một nơi."),
    ("Bổ sung 3", "Interview", "Interview_Status; UNIQUE (Application_ID, Round_Number, Starts_At)", "Quy tắc đổi ca",
     "Đổi ca phỏng vấn tạo dòng Interview mới; dòng cũ chuyển CANCELLED.",
     "Cho phép nhiều lần đổi ca, giữ nguyên lịch sử."),
    ("Bổ sung 4", "Offer", "Offer_Status", "Ràng buộc duy nhất",
     "Unique có lọc Offer_Status IN ('OFFERED','ACCEPTED'): một Offer hiệu lực mỗi đơn; vẫn cho gửi lại sau EXPIRED.",
     "Tránh hai Offer cùng hiệu lực cho một đơn."),
    ("Bổ sung 5", "Tất cả bảng", "Created_At; Updated_At; Deleted_At", "Bộ audit",
     "Created_At, Updated_At cho bảng nghiệp vụ; thêm Deleted_At cho Account, StudentProfile, Organization, OrganizationMember, JobPosting, CV, KnowledgeDocument; ApplicationStatusHistory bất biến (chỉ Changed_At); bảng trung gian, ChatMessage, AiAnalysisItem chỉ Created_At.",
     "Dấu vết kiểm toán và xóa mềm theo bộ chuẩn của mô hình."),
    ("Bổ sung 6", "TermEnrollment", "Eligibility_Synced_At", "Cột bổ sung",
     "Thêm Eligibility_Synced_At để biết độ cũ của dữ liệu điều kiện đồng bộ từ FAP giả lập.",
     "Cột này không có trong README gốc."),
    ("Bổ sung 7", "TermSetting, SystemConfig", "Setting_Code; Config_Key", "Dữ liệu khởi tạo (seed)",
     "Mã tham số seed của TermSetting: MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS (24), REMINDER_SECOND_HOURS (1), MIN_CREDIT_PERCENTAGE. Tham số toàn cục seed ở SystemConfig.",
     "Danh mục tham số đầy đủ ở docs/01. Business Rules.docx, Phụ lục A."),
    ("Mở 1", "AiAnalysis", "Analysis_Type = CV_COACH; CK_AiAnalysis_OneTarget", "Câu hỏi mở",
     "CV Coach chấm khớp CV với JD trước khi nộp (chưa có Application) nên cần cả CV lẫn vị trí, trong khi ràng buộc là đúng một đích. Hiện gắn đích là CV; vị trí đối chiếu ghi trong Summary_Text/AiAnalysisItem, chưa có cột hoặc FK riêng.",
     "Cần nhóm xác nhận có nới CHECK thành đúng một đích, hoặc cặp CV + Job hay không."),
]


# ------------------------------------------------------------------ main
def build():
    snap = Document(TEMPLATE)
    body = list(snap.element.body)
    P = lambda i: body[i]
    proto = {
        "title": P(0), "for": P(1), "sys": P(2), "ver": P(3), "pb": P(10), "phan": P(11), "h21": P(14), "intro": P(17),
        "card_h": P(18), "purpose": P(23), "note": P(21), "app_h": P(132), "app_p1": P(133), "app_p2": P(134),
    }
    T_meta, T_cluster, T_dict, T_app = [clone(snap.tables[i]._tbl) for i in (0, 1, 2, 40)]
    cover = [P(i) for i in range(0, 10)]
    cover_xml = [clone(c) for c in cover]
    # Revision History (khuon file 01)
    br = Document(BR_DOC)
    brb = list(br.element.body)
    rev_head = clone([p_._p for p_ in br.paragraphs if p_.text.strip() == 'Revision History'][0])
    rev_tbl = clone(br.tables[0]._tbl)
    rev_hdr_rows = rev_tbl.findall(qn("w:tr"))
    ts = rev_tbl.find(qn("w:tblPr")).find(qn("w:tblStyle"))
    if ts is not None:
        rev_tbl.find(qn("w:tblPr")).remove(ts)
    rev_proto = clone(rev_hdr_rows[1])
    for tr in rev_hdr_rows[1:]:
        rev_tbl.remove(tr)

    doc = K.open_template(TEMPLATE)
    from docx.table import Table
    sect = doc.element.body.find(qn("w:sectPr"))

    def emit(el):
        sect.addprevious(el)
        return el

    def emit_table(t_el):
        emit(t_el)
        return Table(t_el, doc._body)

    # ---- bia
    cover_texts = [
        ["Logical Data Model Specification"],
        ["for"],
        ["SmartOJT — AI-Powered OJT Application & Placement Confirmation System, Release 1.0"],
        ["Version 1.0 (Chuẩn Bậc Ba 3NF; %d Thực thể Dữ liệu; %d Thuộc tính; Approval Status: Pending review)" % (N_TABLES, N_COLS)],
        ["Dự án: SmartOJT — Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI (Đề tài 05)"],
        ["Môn học: AI Modern — Fall 2026 | Nhóm: Nhóm 2 · VETERAN"],
        ["Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)"],
        ["Ban Thẩm định Kỹ thuật: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương"],
        ["Căn cứ tiêu chuẩn: Karl Wiegers (Process Impact), IEEE 830, ISO/IEC/IEEE 29148:2018 & 3NF Database Standards"],
        ["December 2, 2026"],
    ]
    for c, tx in zip(cover_xml, cover_texts):
        emit(fill_p(c, tx))
    emit(clone(proto["pb"]))

    # ---- Revision History
    emit(clone(rev_head))
    rt = emit_table(rev_tbl)
    rev_row = clone(rev_proto)
    rev_tbl.append(rev_row)
    from docx.table import _Row
    rr = _Row(rev_row, rt)
    for c, tx in zip(rr.cells, ["Nguyễn Văn Minh Tâm", "02/12/2026",
                                "Khởi tạo tài liệu đặc tả mô hình dữ liệu logic: %d bảng, %d thuộc tính, %d quan hệ, sinh từ model_data.py."
                                % (N_TABLES, N_COLS, len(M.LOGICAL_EDGES)), "1.0"]):
        set_cell(c, tx)
    emit(K.add_p(doc, "", size=10)._p)

    # ---- Phan 1
    emit(fill_p(proto["phan"], ["PHẦN 1: KHỐI THÔNG TIN ĐỊNH DANH & METADATA DỰ ÁN"]))
    mt = emit_table(T_meta)
    meta = [
        "SmartOJT — AI-Powered OJT Application & Placement Confirmation System",
        "AI Modern — Fall 2026 (Nhóm 2 · VETERAN)",
        "IEEE 830, ISO/IEC/IEEE 29148:2018, ISO/IEC 11179 (đặt tên), Karl Wiegers (3NF Standard)",
        "100% đồng bộ Thực thể, Quan hệ và Bản số từ Conceptual ERD (plan/4. Data Modeling/1. Conceptual ERD) và sơ đồ OJT_Logical_ERD.drawio",
        "Microsoft SQL Server (Transact-SQL); kiểu dữ liệu INT, BIGINT, VARCHAR, NVARCHAR, DECIMAL, BIT, DATETIME2(7)",
        "Phiên bản 1.0 — Pending review; %d thực thể dữ liệu logic, %d thuộc tính, %d quan hệ" % (N_TABLES, N_COLS, len(M.LOGICAL_EDGES)),
    ]
    for row, v in zip(mt.rows, meta):
        set_cell(row.cells[1], v)

    # ---- Phan 2
    emit(fill_p(proto["phan"], ["PHẦN 2: TỔNG QUAN HỆ THỐNG VÀ PHẠM VI DỮ LIỆU LOGIC"]))
    emit(fill_p(proto["h21"], ["2.1. Phân bổ %d Thực thể theo %d Phân nhóm Chức năng Cốt lõi (Functional Clusters):" % (N_TABLES, len(DOMAINS))]))
    ct = emit_table(T_cluster)
    set_cell(ct.rows[0].cells[2], "Danh Mục Thực Thể Logic Trực Thuộc (%d Thực Thể)" % N_TABLES)
    _, protos = fill_table(ct, None, None, [1])
    data = []
    for i, d in enumerate(DOMAINS, 1):
        ts_ = [t for t in M.TABLES if EFFECTIVE_DOMAIN[t.name] == d]
        data.append((str(i), "%s (%d thực thể)" % (d, len(ts_)),
                     ", ".join(t.name + (" (Junction)" if t.name in JUNC else "") for t in ts_)))

    def cl_set(row, rd):
        for c, v in zip(row.cells, rd):
            set_cell(c, v)
    add_rows(ct, protos, data, lambda rd: 0, cl_set)

    # ---- Phan 3
    emit(fill_p(proto["phan"], ["PHẦN 3: ĐẶC TẢ CHI TIẾT TỪNG THỰC THỂ DỮ LIỆU (DATA DICTIONARY — %d THỰC THỂ)" % N_TABLES]))
    emit(fill_p(proto["intro"], [
        "Phần này cung cấp Từ điển Dữ liệu chi tiết cho toàn bộ %d thực thể logic của Hệ thống SmartOJT. Mỗi bảng được chuẩn hóa thành 6 cột kỹ thuật: "
        "Tên thuộc tính (Attribute Name), Kiểu dữ liệu SQL (Data Type), Phân loại khóa (Keys), Tính chấp nhận rỗng (Nullability), "
        "Giá trị mặc định / Ràng buộc (Default / Check), và Mô tả ngữ nghĩa nghiệp vụ (Business Description). "
        "Ràng buộc UNIQUE và CHECK cấp bảng được liệt kê ngay dưới bảng thuộc tính; mã nghiệp vụ (AD-xx, SV-xx, BR-xx, SYS-xx) cho biết bảng phục vụ chức năng nào." % N_TABLES]))

    dict_header_tr = None
    for k, t in enumerate(M.TABLES, 1):
        title = "3.%d. Bảng Thực Thể: %s%s" % (k, t.name, " [Bảng Trung Gian Phân Rã M:N]" if t.junction else "")
        emit(fill_p(proto["card_h"], [title]))
        emit(fill_p(proto["purpose"], ["Ý nghĩa nghiệp vụ:", " " + t.desc]))
        emit(fill_p(proto["purpose"], ["Mã nghiệp vụ phục vụ:", " " + ", ".join(t.codes) + ". Phân nhóm: " + EFFECTIVE_DOMAIN[t.name] + "."]))
        tt = emit_table(clone(T_dict))
        _, protos = fill_table(tt, None, None, [1, 2])
        rows = [(c.name, c.dtype, c.key if c.key else "None", "NULL" if c.null else "NOT NULL", c.dflt, c.desc) for c in t.cols]

        def dset(row, rd):
            is_pk = "PK" in rd[2]
            for i, (c, v) in enumerate(zip(row.cells, rd)):
                if i == 4:
                    al = AL.CENTER if len(v) <= 20 and not v.startswith("FK") else AL.LEFT
                    set_cell(c, v, align=al)
                else:
                    set_cell(c, v)
            set_cell(row.cells[0], rd[0], bold=True if is_pk else None, underline=True if is_pk else None)
        add_rows(tt, protos, rows, lambda rd: 0 if "PK" in rd[2] else 1, dset)
        # PK row khong PK: bo dinh dang in dam/gach chan trong hang non-PK da clone tu proto[1]
        # rang buoc cap bang
        notes = []
        for (n, cols, d) in t.uniques:
            notes.append(("UNIQUE %s (%s):" % (n, cols), " " + d))
        for (n, expr, d) in t.checks:
            notes.append(("CHECK %s:" % n, " %s. %s" % (expr, d)))
        if t.junction:
            pk = ", ".join(c.name for c in t.cols if "PK" in c.key)
            notes.append(("PRIMARY KEY PK_%s (%s):" % (t.name, pk), " Khóa chính tổ hợp, mỗi cặp liên kết chỉ xuất hiện một lần."))
        soft = [(c, tgt) for (tb, c, tgt) in M.SOFT_REFS if tb == t.name]
        for c, tgt in soft:
            notes.append(("Tham chiếu logic %s.%s:" % (t.name, c), " Trỏ tới %s, không khai báo khóa ngoại và không vẽ quan hệ vì Conceptual không có quan hệ tương ứng." % tgt))
        if notes:
            emit(fill_p(proto["note"], ["Note: Ràng buộc toàn vẹn và chỉ mục duy nhất của bảng %s:" % t.name]))
            for lab, tx in notes:
                emit(fill_p(proto["purpose"], [lab, tx], keep_next=False))

    # ---- Phu luc A
    emit(K.add_p(doc, "", size=10)._p)
    emit(fill_p(proto["app_h"], ["PHỤ LỤC A: NHẬT KÝ QUYẾT ĐỊNH THIẾT KẾ VÀ CÂU HỎI MỞ (DESIGN DECISION LOG)"]))
    emit(fill_p(proto["app_p1"], [
        "Mô hình logical được chuyển từ Conceptual ERD gồm 23 thực thể; năm quan hệ nhiều-nhiều (JobPosting - Skill, JobPosting - Major, CV - Skill, "
        "Interview - OrganizationMember, ChatMessage - KnowledgeDocument) được tách thành năm bảng trung gian, tổng cộng %d bảng. "
        "Kho vector của chatbot RAG nằm ngoài SQL Server nên không có bảng mới; chỉ lưu mã điểm vector Vector_Point_ID." % N_TABLES]))
    emit(fill_p(proto["app_p2"], [
        "Bảng dưới đây ghi lại các quyết định thiết kế D1 đến D12 theo README của mô hình logical, các điểm bổ sung mà README gốc chưa chốt, và câu hỏi mở cần nhóm xác nhận. "
        "Quy ước đặt tên theo ISO/IEC 11179; kiểu dữ liệu theo SQL Server; mọi nhận định ở đây truy vết được về model_data.py."]))
    at = emit_table(clone(T_app))
    for c, h in zip(at.rows[0].cells, ["Mã", "Bảng", "Thuộc tính", "Loại", "Quyết định", "Lý do"]):
        set_cell(c, h)
    _, protos = fill_table(at, None, None, [1])
    add_rows(at, protos, DECISIONS, lambda rd: 0, lambda row, rd: [set_cell(c, v) for c, v in zip(row.cells, rd)])

    # ---- Phu luc B
    emit(K.add_p(doc, "", size=10)._p)
    emit(fill_p(proto["app_h"], ["PHỤ LỤC B: MA TRẬN QUAN HỆ VÀ TOÀN VẸN THAM CHIẾU (%d QUAN HỆ)" % len(M.LOGICAL_EDGES)]))
    emit(fill_p(proto["app_p2"], [
        "Bảng cha ở đầu Một; bảng con (hoặc bảng trung gian) ở đầu Nhiều. Bản số ghi theo dạng đầu cha : đầu con. "
        "Hai khóa ngoại giữa TermEnrollment và Application tạo vòng phụ thuộc nên khóa ngoại thứ hai được thêm bằng ALTER TABLE sau khi tạo cả hai bảng. "
        "Xóa dữ liệu nghiệp vụ chính dùng xóa mềm (Deleted_At) nên ON DELETE mặc định NO ACTION; chỉ dòng con thuần túy mới xóa theo bảng cha."]))
    bt = emit_table(clone(T_app))
    for c, h in zip(bt.rows[0].cells, ["Bảng cha (PK)", "Bảng con (FK)", "Quan hệ", "Bản số", "ON DELETE", "ON UPDATE"]):
        set_cell(c, h)
    _, protos = fill_table(bt, None, None, [1])
    edges = []
    for (a, b, lab, ca, cb) in M.LOGICAL_EDGES:
        fks = [c.name for c in M.BY_NAME[b].cols if c.ref and c.ref[0] == a]
        pk = M.BY_NAME[a].cols[0].name if a not in JUNC else "PK"
        edges.append(("%s (%s)" % (a, pk), "%s (%s)" % (b, ", ".join(fks)), lab, "%s : %s" % (ca, cb),
                      M.on_delete_for(a, b), "NO ACTION"))
    add_rows(bt, protos, edges, lambda rd: 0, lambda row, rd: [set_cell(c, v) for c, v in zip(row.cells, rd)])

    K.replace_text_in_header_footer(doc, {"VeggieLife": "SmartOJT"})
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print("Da ghi", build())
