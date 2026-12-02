#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_01_business_rules.py
Sinh tài liệu `docs/01. Business Rules.docx` cho dự án SmartOJT theo chuẩn Karl Wiegers,
BABOK v3 & ISO/IEC/IEEE 29148:2018, kế thừa 100% cấu trúc, typography, màu sắc, lề,
kích thước bảng và đường viền từ mẫu chuẩn `01. Business Rules.docx`.
"""

import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
from appendix_data_01 import APPX_A, APPX_B, APPX_C, APPX_D
OUT_PATH = os.path.join(ROOT, "docs", "01. Business Rules.docx")

BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY_FOOTER = RGBColor(0x80, 0x80, 0x80)


def set_run_font(run, font_name, size_pt, bold=None, italic=None, color=BLACK):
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


def add_p(doc, text="", font="Times New Roman", size=11, bold=None, italic=None,
          color=BLACK, align=WD_PARAGRAPH_ALIGNMENT.LEFT, space_before=None,
          space_after=None, style=None, keep_with_next=False):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    if text:
        r = p.add_run(text)
        set_run_font(r, font, size, bold=bold, italic=italic, color=color)
    return p


def set_table_props(table, widths_dxa, outer_sz="12", inner_sz="6", tbl_ind=None, align=WD_TABLE_ALIGNMENT.CENTER):
    table.alignment = align
    table.autofit = False
    tblPr = table._tbl.tblPr
    total_w = sum(widths_dxa)

    for tag in ("w:tblW", "w:tblInd", "w:tblBorders", "w:tblLayout"):
        old = tblPr.find(qn(tag))
        if old is not None:
            tblPr.remove(old)

    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_w}" w:type="dxa"/>'))
    if tbl_ind is not None:
        tblPr.append(parse_xml(f'<w:tblInd {nsdecls("w")} w:w="{tbl_ind}" w:type="dxa"/>'))
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>'
        f'  <w:left w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>'
        f'  <w:bottom w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>'
        f'  <w:right w:val="single" w:sz="{outer_sz}" w:space="0" w:color="000000"/>'
        f'  <w:insideH w:val="single" w:sz="{inner_sz}" w:space="0" w:color="000000"/>'
        f'  <w:insideV w:val="single" w:sz="{inner_sz}" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    ))

    old_grid = table._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        table._tbl.remove(old_grid)
    tblGrid = OxmlElement("w:tblGrid")
    for w in widths_dxa:
        tblGrid.append(parse_xml(f'<w:gridCol {nsdecls("w")} w:w="{w}"/>'))
    table._tbl.insert(list(table._tbl).index(tblPr) + 1, tblGrid)


def format_cell(cell, text, font, size, bold=False, italic=False, color=BLACK,
                align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=None, fill=None,
                mar=(60, 60, 91, 89), line_spacing=1.12, sb=1.5, sa=1.5,
                keep_with_next=False, rich_segments=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("w:tcW", "w:shd", "w:tcMar", "w:vAlign"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)

    if width_dxa is not None:
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{width_dxa}" w:type="dxa"/>'))
    tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
    if fill:
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>'))

    top, bottom, left, right = mar
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    ))

    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(sb)
    pf.space_after = Pt(sa)
    pf.line_spacing = line_spacing
    pf.keep_with_next = keep_with_next

    if rich_segments:
        for seg_text, seg_bold, seg_italic in rich_segments:
            r = p.add_run(seg_text)
            set_run_font(r, font, size, bold=seg_bold, italic=seg_italic, color=color)
    else:
        r = p.add_run(text)
        set_run_font(r, font, size, bold=bold, italic=italic, color=color)


def set_row_flags(row, is_header=False, cant_split=True):
    trPr = row._tr.get_or_add_trPr()
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))
    if cant_split:
        trPr.append(OxmlElement("w:cantSplit"))


def parse_tag_segments(text):
    """Tô đậm nhẹ các nhãn [MUST]/[SHOULD]/[COULD] và in nghiêng cụm trong backticks."""
    parts = re.split(r"(\[(?:MUST|SHOULD|COULD)\]|`[^`]+`)", text)
    segs = []
    for p in parts:
        if not p:
            continue
        if p in ("[MUST]", "[SHOULD]", "[COULD]"):
            segs.append((p, True, False))
        elif p.startswith("`") and p.endswith("`"):
            segs.append((p[1:-1], False, True))
        else:
            segs.append((p, False, False))
    return segs


# =============================================================================
# DỮ LIỆU QUY TẮC NGHIỆP VỤ SMARTOJT (6 PHÂN HỆ)
# =============================================================================

SUBSYSTEMS = [
    (
        "PHÂN HỆ 1: QUẢN TRỊ VIÊN HỆ THỐNG & CẤU HÌNH ĐỘNG (ADMIN / OJT OFFICE & SYSTEMCONFIG)",
        [
            ("BR-ADM-CFG-001", "[MUST] Mọi chỉ số, ngưỡng định lượng, thời hạn và cờ bật/tắt luồng nghiệp vụ của hệ thống không được cố định trong mã nguồn mà phải lưu trữ tập trung tại hai tầng bảng cấu hình: `SystemConfig` (tham số toàn cục) và `TermSetting` (tham số theo từng kỳ OJT) để Quản trị viên điều chỉnh trực tiếp không cần biên dịch lại.", "Constraint", "Static", "Nguyên tắc Kiến trúc SmartOJT; BR-09; SystemConfig & TermSetting"),
            ("BR-ADM-CFG-002", "[MUST] Mọi thay đổi trên bảng `SystemConfig` hoặc `TermSetting` chỉ có hiệu lực cho các giao dịch mới phát sinh sau thời điểm cập nhật; các đơn ứng tuyển, ca phỏng vấn hoặc Offer đã tạo trước đó vẫn tuân theo ảnh chụp tham số tại thời điểm khởi tạo.", "Constraint", "Static", "Chính sách Quản trị Cấu hình | Role: Admin"),
            ("BR-ADM-TRM-001", "[MUST] Tại bất kỳ thời điểm nào, hệ thống chỉ được phép đánh dấu tối đa một kỳ OJT (`OjtTerm`) làm kỳ hiện tại (`Is_Current = 1`); thời điểm kết thúc kỳ bắt buộc nằm sau thời điểm bắt đầu (`Ends_At > Starts_At`).", "Constraint", "Static", "AD-03; BR-09 | OjtTerm (UQ_OjtTerm_Current)"),
            ("BR-ADM-TRM-002", "[MUST] Tất cả các mốc thời gian chính thức của kỳ OJT (Orientation, Mở/Đóng đăng ký, Giai đoạn phỏng vấn, Hạn Offer, Bắt đầu/Kết thúc OJT) phải đọc duy nhất từ `TermMilestone` thay vì nhập thủ công rời rạc tại thông báo hay AI prompt.", "Constraint", "Static", "BR-09; Khắc phục mâu thuẫn ngày tháng (P5) | Role: Admin"),
            ("BR-ADM-ORG-001", "[MUST] Doanh nghiệp / Đơn vị tiếp nhận mới đăng ký luôn khởi tạo ở trạng thái `PENDING` và chỉ được phép công bố tin tuyển dụng sau khi được Quản trị viên phê duyệt sang trạng thái `APPROVED`.", "Constraint", "Dynamic", "AD-01; BR-07 | SystemConfig: ORG_REQUIRES_ADMIN_APPROVAL (mặc định true)"),
            ("BR-ADM-ORG-002", "[MUST] Khi Quản trị viên từ chối (`REJECTED`) hoặc đình chỉ (`SUSPENDED`) một đơn vị tiếp nhận, hệ thống bắt buộc phải lưu lý do rõ ràng (`Rejection_Reason`) và tự động ẩn hoặc đóng các tin tuyển dụng đang mở của đơn vị đó.", "Action Enabler", "Static", "AD-01; AD-02 | Role: Admin"),
            ("BR-ADM-POS-001", "[MUST] Khi cờ cấu hình `POSTING_REQUIRES_ADMIN_APPROVAL` được bật, mọi tin tuyển dụng mới tạo hoặc chỉnh sửa nội dung trọng yếu từ đơn vị tiếp nhận phải đi qua trạng thái `PENDING_APPROVAL` và chỉ hiển thị cho sinh viên sau khi Quản trị viên duyệt sang `PUBLISHED`.", "Constraint", "Dynamic", "D10; Quyết định D10 (plan/4), cập nhật theo chốt 02/12/2026 | SystemConfig: POSTING_REQUIRES_ADMIN_APPROVAL (mặc định true)"),
            ("BR-ADM-USR-001", "[MUST] Hệ thống phải luôn duy trì tối thiểu `MIN_ACTIVE_ADMIN_ACCOUNTS` tài khoản có vai trò `ADMIN` ở trạng thái `ACTIVE`; mọi thao tác tự khóa hoặc hạ quyền tài khoản Admin cuối cùng đều phải bị từ chối.", "Constraint", "Dynamic", "AD-02 | SystemConfig: MIN_ACTIVE_ADMIN_ACCOUNTS (mặc định 1)"),
            ("BR-ADM-USR-002", "[MUST] Tài khoản người dùng chỉ tồn tại ở một trong ba trạng thái `PENDING`, `ACTIVE`, `LOCKED`; khi chuyển sang `LOCKED`, Quản trị viên bắt buộc nhập `Lock_Reason` và phiên đăng nhập hiện hành của tài khoản đó phải bị thu hồi ngay lập tức.", "Action Enabler", "Static", "AD-02 | Account (CK_Account_Status)"),
            ("BR-ADM-CAT-001", "[MUST] Danh mục ngành học (`Major`) và danh mục kỹ năng (`Skill`) dùng chung cho cả hồ sơ sinh viên, CV và tin tuyển dụng phải được chuẩn hóa mã/tên duy nhất để phục vụ tìm kiếm và thống kê thiếu hụt kỹ năng.", "Fact", "Static", "AD-03; AD-05 | Major & Skill"),
            ("BR-ADM-ELG-001", "[MUST] Danh sách sinh viên đủ điều kiện tham gia kỳ OJT được đồng bộ theo từng kỳ vào `TermEnrollment` (kèm dấu thời gian `Eligibility_Synced_At`); sinh viên ở trạng thái `INELIGIBLE` phải có ghi chú lý do cụ thể (`Eligibility_Note`).", "Constraint", "Static", "BR-10; SV-02 | TermEnrollment"),
            ("BR-ADM-REP-001", "[MUST] Các chỉ số thống kê tổng quan (tổng số đơn, tỷ lệ chốt vị trí, vị trí còn thiếu chỉ tiêu, sinh viên chưa có nơi thực tập) và chỉ tiêu còn lại phải được tính động từ dữ liệu giao dịch thực tế, tuyệt đối không lưu cột đếm tĩnh gây sai lệch.", "Computation", "Static", "AD-04; Quyết định D1 | Role: Admin"),
            ("BR-ADM-REP-002", "[SHOULD] Thống kê thiếu hụt kỹ năng toàn hệ thống được tính bằng cách đối chiếu tần suất kỹ năng yêu cầu trong `JobPosting_Skill` đang mở với tập kỹ năng trích xuất trong `CV_Skill` của sinh viên đủ điều kiện trong cùng kỳ OJT.", "Computation", "Dynamic", "AD-05 | SystemConfig: SKILL_GAP_MIN_SAMPLE_SIZE"),
        ],
    ),
    (
        "PHÂN HỆ 2: SINH VIÊN — HỒ SƠ, TÌM KIẾM & ỨNG TUYỂN (STUDENT)",
        [
            ("BR-STU-ELG-001", "[MUST] Chỉ những sinh viên có bản ghi `TermEnrollment` trong kỳ OJT hiện tại với trạng thái `ELIGIBLE` hoặc `ACTIVE` mới được phép nộp đơn ứng tuyển; sinh viên ở trạng thái `INELIGIBLE` hoặc `PLACED` không được tạo đơn mới.", "Constraint", "Static", "BR-01; BR-10 | TermEnrollment"),
            ("BR-STU-CV-001", "[MUST] Tệp CV tải lên bắt buộc là định dạng `application/pdf`, dung lượng lớn hơn `0` và không vượt quá giới hạn `MAX_CV_FILE_SIZE_MB` (mặc định `10 MB`) do Quản trị viên cấu hình.", "Constraint", "Dynamic", "SV-01 | SystemConfig: MAX_CV_FILE_SIZE_MB, ALLOWED_CV_MIME_TYPES"),
            ("BR-STU-CV-002", "[MUST] Tên tệp CV tải lên phải tuân thủ quy ước đặt tên chuẩn `CV_FILENAME_PATTERN` (mặc định `MSSV_HỌ VÀ TÊN`, viết hoa không ký tự đặc biệt ngoài dấu gạch dưới và khoảng trắng) nhằm tránh thất lạc khi chuyển hồ sơ cho doanh nghiệp.", "Constraint", "Dynamic", "SV-01; P8; Gmail 18/11/2026 | SystemConfig: CV_FILENAME_PATTERN"),
            ("BR-STU-CV-003", "[MUST] Bản CV đã đính kèm vào một đơn ứng tuyển không bị thay đổi hay mất liên kết khi sinh viên chỉnh sửa hoặc xóa CV cá nhân; thao tác xóa CV chỉ thực hiện xóa mềm (`Deleted_At`) và sửa CV đồng nghĩa với tạo phiên bản CV mới.", "Constraint", "Static", "BR-08; Quyết định D6 | CV (Soft Delete)"),
            ("BR-STU-SRC-001", "[MUST] Sinh viên chỉ được tìm kiếm và xem chi tiết các tin tuyển dụng thuộc kỳ OJT hiện tại đang ở trạng thái `PUBLISHED` và chưa vượt quá hạn nộp (`Deadline_At`).", "Constraint", "Static", "SV-03; SV-04; BR-03 | JobPosting"),
            ("BR-STU-SRC-002", "[MUST] Chỉ tiêu còn lại hiển thị trên chi tiết vị trí được tính theo công thức `Quota_Count - COUNT(Offer có Offer_Status IN ('OFFERED', 'ACCEPTED'))`; khi kết quả bằng `0`, hệ thống hiển thị hết chỉ tiêu và chặn nộp đơn mới.", "Computation", "Static", "SV-04; Quyết định D1 | JobPosting & Offer"),
            ("BR-STU-APP-001", "[MUST] Mỗi sinh viên chỉ được phép nộp tối đa 01 đơn ứng tuyển cho cùng một vị trí tuyển dụng trong một kỳ OJT (`UQ_Application_Enrollment_Posting`).", "Constraint", "Static", "SV-05 | Application"),
            ("BR-STU-APP-002", "[MUST] Số lượng đơn ứng tuyển đang ở trạng thái hoạt động (`SUBMITTED`, `UNDER_REVIEW`, `SHORTLISTED`, `INTERVIEW_SCHEDULED`, `INTERVIEWED_PASSED`, `OFFERED`) đồng thời của một sinh viên trong kỳ không được vượt quá tham số `MAX_CONCURRENT_APPLICATIONS` (giá trị khởi tạo `1` theo quy chế P. QHDN, Admin điều chỉnh được).", "Constraint", "Dynamic", "BR-02; FAQ 10 | TermSetting: MAX_CONCURRENT_APPLICATIONS"),
            ("BR-STU-APP-003", "[MUST] Đơn ứng tuyển chỉ được tiếp nhận khi thời điểm hiện tại của máy chủ nhỏ hơn hoặc bằng `JobPosting.Deadline_At`, tin ở trạng thái `PUBLISHED`, còn chỉ tiêu trống và `Organization.Approval_Status = 'APPROVED'`; kiểm tra bắt buộc tại tầng Backend và Database.", "Constraint", "Static", "BR-03; BR-07; SV-05 | JobPosting & Application"),
            ("BR-STU-APP-004", "[MUST] Mọi thay đổi trạng thái của đơn ứng tuyển qua tập trạng thái hợp lệ (Phụ lục B) bắt buộc phải ghi một dòng bất biến vào `ApplicationStatusHistory` (gồm trạng thái cũ, mới, người thực hiện hoặc NULL nếu do hệ thống, lý do và thời điểm) trong cùng một transaction.", "Constraint", "Static", "SV-06; Quyết định D11 | ApplicationStatusHistory"),
            ("BR-STU-APP-005", "[MUST] Sinh viên chỉ được phép chủ động rút đơn (`WITHDRAWN`) trước khi đơn chuyển sang trạng thái đã chốt (`ACCEPTED`) hoặc đã kết thúc (`REJECTED`, `INTERVIEWED_FAILED`, `DECLINED`, `EXPIRED`, `CANCELLED`, `VOIDED`).", "Constraint", "Static", "SV-06 | Application State Machine"),
            ("BR-STU-INT-001", "[MUST] Khi nhận được ca phỏng vấn ở trạng thái `PROPOSED`, sinh viên chỉ được đề nghị đổi ca (`RESCHEDULE_REQUESTED`) khi thời gian còn lại trước `Starts_At` lớn hơn hoặc bằng `RESCHEDULE_MIN_HOURS_BEFORE` và số lần đổi ca của đơn chưa vượt quá `MAX_RESCHEDULE_PER_APPLICATION`.", "Constraint", "Dynamic", "SV-08 | SystemConfig: RESCHEDULE_MIN_HOURS_BEFORE (12h), MAX_RESCHEDULE_PER_APPLICATION (2)"),
            ("BR-STU-INT-002", "[MUST] Sinh viên xác nhận tham gia ca phỏng vấn (`CONFIRMED`) sẽ khóa khung giờ `[Starts_At, Ends_At)` tương ứng trên lịch của cả sinh viên lẫn hội đồng phỏng vấn; không cho phép xác nhận nếu sinh viên đã có ca `CONFIRMED` khác giao thoa thời gian.", "Constraint", "Static", "SV-08; BR-05 | Interview"),
            ("BR-STU-OFR-001", "[MUST] Sinh viên chỉ được phép phản hồi (`Accept` hoặc `Decline`) các lời mời đang ở trạng thái `OFFERED` và thời điểm hiện tại nhỏ hơn hoặc bằng `Offer.Expires_At`; mọi yêu cầu `Accept` gửi sau khi quá hạn phải bị từ chối dù tác vụ nền chưa kịp quét.", "Constraint", "Static", "SV-09; SV-10; BR-04 | Offer"),
            ("BR-STU-OFR-002", "[MUST] Mỗi sinh viên chỉ được phép chốt duy nhất một vị trí OJT trong một kỳ (`TermEnrollment.Enrollment_Status = 'PLACED'` và `Placed_Application_ID` duy nhất). Khi sinh viên bấm `Accept` một Offer, trong một transaction ACID duy nhất: cập nhật Offer thành `ACCEPTED`, đơn thành `ACCEPTED`, `TermEnrollment` thành `PLACED`, đồng thời chuyển toàn bộ các đơn còn hiệu lực khác sang `VOIDED` và các Offer đang chờ khác sang `WITHDRAWN`.", "Action Enabler", "Static", "BR-01; SV-10 | TermEnrollment, Application, Offer"),
            ("BR-STU-OFR-003", "[SHOULD] Nếu sinh viên có tổng số đơn bị doanh nghiệp từ chối hoặc đánh rớt phỏng vấn đạt ngưỡng `AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT`, hệ thống gợi ý hoặc chuyển `TermEnrollment.Enrollment_Status` sang `AWAITING_ASSIGNMENT` để Phòng QHDN trực tiếp phân bổ.", "Inference", "Dynamic", "Quy tắc 3 doc 0 §5; FAQ 15 | TermSetting: AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT"),
        ],
    ),
    (
        "PHÂN HỆ 3: XÁC THỰC, PHÂN QUYỀN & BẢO MẬT PHIÊN (AUTH & SECURITY)",
        [
            ("BR-AUTH-001", "[MUST] Tài khoản sinh viên đăng nhập qua Google OAuth 2.0 bắt buộc phải xác thực ID Token phía Backend với Google Public Keys và kiểm tra miền email thuộc danh sách cho phép `ALLOWED_STUDENT_EMAIL_DOMAINS` (mặc định `@fpt.edu.vn`, có thể bổ sung qua cấu hình).", "Constraint", "Dynamic", "F1 (21-24); Chính sách An ninh | SystemConfig: ALLOWED_STUDENT_EMAIL_DOMAINS"),
            ("BR-AUTH-002", "[MUST] Mọi truy cập tài nguyên nghiệp vụ đều bắt buộc mang JWT hợp lệ có thời gian sống (`JWT_ACCESS_EXPIRY_MINUTES`) và được kiểm soát phân quyền theo vai trò (RBAC: `STUDENT`, `RECRUITER`, `ADMIN`); tài khoản `LOCKED` hoặc `PENDING` bị chặn truy cập các endpoint nghiệp vụ.", "Constraint", "Dynamic", "AD-02; BR-06 | SystemConfig: JWT_ACCESS_EXPIRY_MINUTES, JWT_REFRESH_EXPIRY_DAYS"),
            ("BR-AUTH-003", "[MUST] Sinh viên chỉ được phép đọc, sửa hồ sơ, xem đơn, xem lịch phỏng vấn, phản hồi Offer và lịch sử trò chuyện AI của chính tài khoản mình; mọi truy cập chéo `Student_Profile_ID` phải trả về lỗi `403 Forbidden`.", "Constraint", "Static", "BR-06; Bảo mật IDOR | API Authorization Policy"),
            ("BR-AUTH-004", "[MUST] Thành viên thuộc Đơn vị tiếp nhận (`OrganizationMember` với tài khoản liên kết) chỉ được phép truy cập tin tuyển dụng, hồ sơ ứng viên, lịch phỏng vấn, Offer và báo cáo AI thuộc đúng `Organization_ID` của mình.", "Constraint", "Static", "BR-06; DN-04 | OrganizationMember & Application"),
            ("BR-AUTH-005", "[MUST] Tệp CV PDF lưu trữ tại Object Storage (Cloudinary) phải đặt ở chế độ riêng tư (private bucket) và chỉ phát cho người có quyền hợp lệ thông qua Signed URL có thời hạn ngắn `SIGNED_URL_TTL_SECONDS`.", "Constraint", "Dynamic", "Context Diagram; Bảo mật PII | SystemConfig: SIGNED_URL_TTL_SECONDS (mặc định 300s)"),
            ("BR-AUTH-006", "[MUST] Cổng giao tiếp giữa Backend ASP.NET Core và AI-Service FastAPI chỉ chấp nhận các yêu cầu nội bộ kèm header `X-Internal-Key` hợp lệ; Frontend tuyệt đối không được gọi trực tiếp tới AI-Service.", "Constraint", "Static", "Kiến trúc 6 tầng (`plan/5`, `plan/6`) | Internal API Security"),
            ("BR-AUTH-007", "[MUST] Endpoint đăng nhập giả lập (`dev-login`) chỉ được phép kích hoạt khi biến môi trường chạy là `Development` và phải bị vô hiệu hóa hoàn toàn ở môi trường `Staging` / `Production`.", "Constraint", "Static", "T-024; Bảo mật Triển khai | ASP.NET Core Environment Guard"),
            ("BR-AUTH-008", "[MUST] Tần suất yêu cầu API và các endpoint AI nhạy cảm phải được giới hạn theo người dùng / IP dựa trên ngưỡng động `RATE_LIMIT_API_PER_MINUTE` và `RATE_LIMIT_AI_PER_DAY` lưu trong `SystemConfig` kết hợp Redis.", "Constraint", "Dynamic", "Guardrails & Resilience | SystemConfig: RATE_LIMIT_API_PER_MINUTE, RATE_LIMIT_AI_PER_DAY"),
            ("BR-AUTH-009", "[MUST] Hệ thống hỗ trợ hai phương thức đăng nhập: Google OAuth 2.0 cho mọi vai trò (`STUDENT`, `RECRUITER`, `ADMIN`) và tài khoản nội bộ FEID chỉ dành cho sinh viên; tài khoản FEID (`Account.Login_Provider = 'FEID'`) bắt buộc có `Account_Role = 'STUDENT'` và `Feid_Username` duy nhất. Không có chức năng tự đăng ký; Recruiter và Admin chỉ đăng nhập bằng Google, Admin đầu tiên do hệ thống khởi tạo sẵn (seed). Mỗi người chỉ có một `Account` (`Email` duy nhất); miền email sinh viên đăng nhập Google vẫn kiểm tra theo BR-AUTH-001.", "Constraint", "Static", "F1; Quyết định nhóm 02/12/2026 | Account (Login_Provider, Feid_Username, CK_Account_Credential)"),
            ("BR-AUTH-010", "[MUST] Quản trị viên chỉ được cấp tài khoản FEID cho sinh viên có trong danh sách `TermEnrollment` với trạng thái `ELIGIBLE` được nhập từ FAP giả lập (BR-SYS-FAP-001); tên đăng nhập `Feid_Username` bằng mã số sinh viên (`Student_Code`), mật khẩu khởi tạo ngẫu nhiên được gửi tới email trường của sinh viên qua Gmail SMTP, và `Is_Password_Change_Required` được đặt bằng `1`.", "Action Enabler", "Static", "AD-02; BR-10; Quyết định nhóm 02/12/2026 | Account & TermEnrollment (Role: Admin)"),
            ("BR-AUTH-011", "[MUST] Mật khẩu tài khoản FEID phải có độ dài tối thiểu `FEID_PASSWORD_MIN_LENGTH` ký tự (mặc định `8`), bao gồm cả chữ cái và chữ số; hệ thống chỉ lưu giá trị băm BCrypt vào `Password_Hash`, tuyệt đối không lưu hoặc ghi log mật khẩu dạng văn bản thuần.", "Constraint", "Dynamic", "Chính sách An ninh; Quyết định nhóm 02/12/2026 | SystemConfig: FEID_PASSWORD_MIN_LENGTH (mặc định 8)"),
            ("BR-AUTH-012", "[MUST] Khi `Is_Password_Change_Required = 1` (đăng nhập lần đầu hoặc sau khi Admin đặt lại mật khẩu), người dùng bắt buộc đổi mật khẩu trước khi được gọi bất kỳ API nghiệp vụ nào khác; mật khẩu mới phải thỏa BR-AUTH-011 và khác mật khẩu hiện tại, sau khi đổi thành công cờ được đặt lại về `0`.", "Constraint", "Static", "Chính sách An ninh; Quyết định nhóm 02/12/2026 | Account (Is_Password_Change_Required)"),
            ("BR-AUTH-013", "[MUST] Khi đăng nhập FEID sai liên tiếp `LOGIN_MAX_FAILED_ATTEMPTS` lần (mặc định `5`), hệ thống đặt `Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES` phút (mặc định `15`) và từ chối mọi lần đăng nhập đến hết thời điểm này; `Failed_Login_Count` được đặt lại về `0` khi đăng nhập thành công. Khóa tạm thời này không thay đổi `Account_Status`; trạng thái `LOCKED` chỉ dành cho việc Admin khóa thủ công (BR-ADM-USR-002).", "Constraint", "Dynamic", "Chính sách An ninh; Quyết định nhóm 02/12/2026 | SystemConfig: LOGIN_MAX_FAILED_ATTEMPTS (mặc định 5), LOGIN_LOCKOUT_MINUTES (mặc định 15)"),
            ("BR-AUTH-014", "[MUST] Khi Admin đặt lại mật khẩu cho tài khoản FEID, hệ thống sinh mật khẩu ngẫu nhiên mới gửi tới email trường của sinh viên, lưu dạng băm BCrypt, đặt `Is_Password_Change_Required = 1`, đặt lại `Failed_Login_Count` và `Lockout_Ends_At`, đồng thời thu hồi toàn bộ phiên đăng nhập (refresh token) hiện hành của tài khoản đó.", "Action Enabler", "Static", "AD-02; Quyết định nhóm 02/12/2026 | Account (Role: Admin)"),
        ],
    ),
    (
        "PHÂN HỆ 4: ĐƠN VỊ TIẾP NHẬN — TIN TUYỂN DỤNG, PHỎNG VẤN & OFFER (RECRUITER)",
        [
            ("BR-REC-POS-001", "[MUST] Đơn vị tiếp nhận chỉ được phép tạo hoặc công bố tin tuyển dụng khi `Organization.Approval_Status = 'APPROVED'` và tài khoản thao tác thuộc `OrganizationMember` đang hoạt động với vai trò `OWNER` hoặc `RECRUITER`.", "Constraint", "Static", "DN-01; BR-07 | Organization & OrganizationMember"),
            ("BR-REC-POS-002", "[MUST] Tin tuyển dụng khi công bố phải có chỉ tiêu tuyển dương (`Quota_Count > 0`), hạn nộp nằm trong tương lai (`Deadline_At > Now()`), không vượt quá mốc kết thúc tiếp nhận của kỳ OJT và có ít nhất 01 ngành học phù hợp (`JobPosting_Major`).", "Constraint", "Static", "DN-02; BR-03 | JobPosting"),
            ("BR-REC-POS-003", "[MUST] Nếu `JobPosting.Has_Allowance = 0`, giá trị mức trợ cấp `Allowance_Amount` bắt buộc phải là `NULL`; nếu `Has_Allowance = 1`, mức trợ cấp phải là số dương hoặc để trống nếu thỏa thuận theo năng lực.", "Constraint", "Static", "SV-03; SV-04 | JobPosting (CK_JobPosting_Allowance)"),
            ("BR-REC-POS-004", "[MUST] Đơn vị tiếp nhận có thể chủ động đóng tin (`CLOSED`) bất cứ lúc nào (ghi nhận `Closed_At`); việc đóng tin chỉ ngăn nộp đơn mới và không làm hủy ngang các đơn đã nộp trước thời điểm đóng.", "Constraint", "Static", "DN-02; DN-03; BR-03 | JobPosting"),
            ("BR-REC-SCR-001", "[MUST] Đơn vị tiếp nhận chỉ được chuyển trạng thái hồ sơ từ `SUBMITTED` sang `UNDER_REVIEW`, sau đó từ `UNDER_REVIEW` sang `SHORTLISTED` hoặc `REJECTED`; mọi bước nhảy cóc trạng thái không hợp lệ đều bị máy trạng thái từ chối.", "Constraint", "Static", "DN-05 | Application State Machine"),
            ("BR-REC-INT-001", "[MUST] Chỉ những đơn ứng tuyển đang ở trạng thái `SHORTLISTED` (hoặc đang có ca phỏng vấn cần đổi/tiếp vòng tiếp theo) mới được đề xuất lịch phỏng vấn.", "Constraint", "Static", "DN-06; FLOW-03 | Interview & Application"),
            ("BR-REC-INT-002", "[MUST] Khi đề xuất hoặc chốt ca phỏng vấn `[Starts_At, Ends_At)`, hệ thống bắt buộc kiểm tra xung đột lịch hai chiều trong cùng transaction khóa dữ liệu: (1) không giao thoa với bất kỳ ca `PROPOSED`/`CONFIRMED` nào của cùng `Student_Profile_ID`; và (2) không giao thoa với bất kỳ ca `PROPOSED`/`CONFIRMED` nào của bất kỳ thành viên `OrganizationMember` nào thuộc hội đồng phỏng vấn.", "Constraint", "Static", "BR-05; DN-06 | Interview & Interview_OrganizationMember"),
            ("BR-REC-INT-003", "[MUST] Nếu sinh viên đề nghị đổi ca (`RESCHEDULE_REQUESTED`) và đơn vị tiếp nhận đề xuất giờ mới, hệ thống tạo bản ghi `Interview` mới cho vòng đó và tự động chuyển bản ghi ca cũ sang `CANCELLED` để bảo toàn lịch sử thương lượng.", "Action Enabler", "Static", "SV-08; DN-06; Quyết định plan/4 §3.4 | Interview"),
            ("BR-REC-INT-004", "[MUST] Kết quả phỏng vấn (`PASSED` hoặc `FAILED`) chỉ được phép ghi nhận khi ca phỏng vấn đang ở trạng thái `CONFIRMED` hoặc `COMPLETED`, và khi có kết quả thì ca bắt buộc chuyển sang `COMPLETED`; đồng thời `Application.Application_Status` chuyển sang `INTERVIEWED_PASSED` hoặc `INTERVIEWED_FAILED`.", "Constraint", "Static", "DN-07 | Interview (CK_Interview_Result)"),
            ("BR-REC-OFR-001", "[MUST] Đơn vị tiếp nhận chỉ được phép gửi lời mời thực tập (`Offer`) cho những đơn đang ở trạng thái `INTERVIEWED_PASSED` và vị trí tuyển dụng vẫn còn chỉ tiêu trống (`Remaining_Quota > 0`).", "Constraint", "Static", "DN-08; Quyết định D1 | Offer & JobPosting"),
            ("BR-REC-OFR-002", "[MUST] Mỗi lời mời gửi đi phải thiết lập hạn phản hồi `Expires_At` sao cho thời gian hiệu lực (`Expires_At - Sent_At`) không nhỏ hơn `OFFER_MIN_TTL_HOURS` và mặc định gợi ý theo `OFFER_DEFAULT_TTL_HOURS` cấu hình trong `TermSetting`.", "Constraint", "Dynamic", "BR-04; DN-08 | TermSetting: OFFER_MIN_TTL_HOURS (24h), OFFER_DEFAULT_TTL_HOURS (72h)"),
            ("BR-REC-OFR-003", "[MUST] Mỗi đơn ứng tuyển tại một thời điểm chỉ được tồn tại tối đa 01 lời mời đang hiệu lực (`Offer_Status IN ('OFFERED', 'ACCEPTED')` theo `UQ_Offer_Active`); chỉ sau khi lời mời trước chuyển sang `EXPIRED`, `DECLINED` hoặc `WITHDRAWN` thì đơn vị mới được phép gửi lại lời mời mới.", "Constraint", "Static", "DN-08; DN-10 | Offer (UQ_Offer_Active)"),
            ("BR-REC-OFR-004", "[MUST] Ngay khi tạo mới bản ghi `Offer` với trạng thái `OFFERED`, lời mời đó lập tức giữ 01 suất trong chỉ tiêu của vị trí; nếu Offer bị `DECLINED`, `EXPIRED` hoặc `WITHDRAWN`, suất giữ chỗ đó tự động giải phóng về cho vị trí.", "Action Enabler", "Static", "Quyết định D1 (plan/4); DN-10 | Offer & JobPosting"),
        ],
    ),
    (
        "PHÂN HỆ 5: DỊCH VỤ NỀN, THÔNG BÁO & TÍCH HỢP FAP (SCHEDULER, NOTIFICATIONS & FAP)",
        [
            ("BR-SYS-JOB-001", "[MUST] Background Job tự động đóng tin hết hạn chạy theo chu kỳ `JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES` (mặc định `5` phút), chuyển toàn bộ `JobPosting` có `Posting_Status = 'PUBLISHED'` và `Deadline_At < Now()` sang `CLOSED`.", "Action Enabler", "Dynamic", "DN-03; SYS-04; BR-03 | SystemConfig: JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES"),
            ("BR-SYS-JOB-002", "[MUST] Background Job tự động thu hồi Offer quá hạn chạy theo chu kỳ `JOB_EXPIRE_OFFERS_INTERVAL_MINUTES` (mặc định `5` phút), chuyển toàn bộ `Offer` có `Offer_Status = 'OFFERED'` và `Expires_At < Now()` sang `EXPIRED`, cập nhật đơn về `EXPIRED`, ghi `ApplicationStatusHistory` (`Changed_By_Account_ID = NULL`) và hoàn trả chỉ tiêu.", "Action Enabler", "Dynamic", "DN-10; SYS-05; BR-04 | SystemConfig: JOB_EXPIRE_OFFERS_INTERVAL_MINUTES"),
            ("BR-SYS-NOT-001", "[SHOULD] Hệ thống tự động lên lịch gửi thông báo nhắc lịch phỏng vấn trước thời điểm `Interview.Starts_At` theo 2 mốc cấu hình động `REMINDER_FIRST_HOURS` (mặc định `24` giờ) và `REMINDER_SECOND_HOURS` (mặc định `1` giờ) cho cả sinh viên và thành viên hội đồng có tài khoản.", "Action Enabler", "Dynamic", "SYS-01; SV-11 | TermSetting: REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS"),
            ("BR-SYS-NOT-002", "[SHOULD] Hệ thống tự động lên lịch gửi thông báo nhắc hạn phản hồi Offer trước thời điểm `Offer.Expires_At` theo 2 mốc `REMINDER_FIRST_HOURS` và `REMINDER_SECOND_HOURS` cho sinh viên chưa phản hồi.", "Action Enabler", "Dynamic", "SYS-02; SV-11 | TermSetting: REMINDER_FIRST_HOURS, REMINDER_SECOND_HOURS"),
            ("BR-SYS-NOT-003", "[SHOULD] Mọi thông báo tạo bởi Background Job hoặc sự kiện nghiệp vụ phải gắn khóa chống trùng `Deduplication_Key` duy nhất trên tổ hợp `(Account_ID, Notification_Channel, Deduplication_Key)` để bảo đảm tính idempotent khi job chạy lại.", "Constraint", "Static", "SYS-03 | Notification (UQ_Notification_Dedup)"),
            ("BR-SYS-NOT-004", "[SHOULD] Thông báo qua kênh Email bị lỗi gửi tạm thời sẽ được thử lại tối đa `NOTIFICATION_MAX_RETRY_COUNT` lần trước khi chuyển trạng thái `FAILED`.", "Action Enabler", "Dynamic", "SYS-03; SV-11 | SystemConfig: NOTIFICATION_MAX_RETRY_COUNT (mặc định 3)"),
            ("BR-SYS-ESC-001", "[SHOULD] Nếu một đơn đã hoàn thành phỏng vấn nhưng quá số ngày `NO_RESPONSE_ESCALATION_DAYS` (mặc định `7` ngày theo FAQ 16) chưa có kết quả hoặc phản hồi từ doanh nghiệp, hệ thống gửi nhắc nhở tới đơn vị tiếp nhận và thông báo cho sinh viên liên hệ Phòng QHDN.", "Action Enabler", "Dynamic", "FAQ 16; `plan/0` §5 | TermSetting: NO_RESPONSE_ESCALATION_DAYS"),
            ("BR-SYS-FAP-001", "[MUST] Hệ thống tích hợp với FAP ở chế độ giả lập trao đổi tệp có cấu trúc (Excel/CSV): hỗ trợ nhập danh sách sinh viên đủ điều kiện vào `TermEnrollment` và xuất danh sách kết quả chốt vị trí OJT (`PLACED` / `AWAITING_ASSIGNMENT`) sang FAP cho Phòng QHDN.", "Fact", "Static", "Context Diagram (FAP); FLOW-01 & FLOW-04 | FAP Gateway"),
        ],
    ),
    (
        "PHÂN HỆ 6: QUY CHẾ OJT FPTU HCM & GUARDRAILS TRỢ LÝ AI (OJT POLICY & AI GOVERNANCE)",
        [
            ("BR-POL-DUR-001", "[MUST] Thời lượng tiêu chuẩn của một kỳ OJT tại FPTU HCM là `STANDARD_OJT_WEEKS` tuần (`STANDARD_OJT_HOURS` giờ, mặc định `14` tuần / `560` giờ) và tối thiểu không ngắn hơn `MIN_OJT_WEEKS` tuần (mặc định `12`) khi có phê duyệt của nhà trường.", "Fact", "Dynamic", "Tài liệu hướng dẫn OJT p.1; FAQ 1 | TermSetting: STANDARD_OJT_WEEKS, STANDARD_OJT_HOURS, MIN_OJT_WEEKS"),
            ("BR-POL-ELG-001", "[MUST] Điều kiện xét tham gia OJT: sinh viên phải tích lũy tối thiểu `MIN_CREDIT_PERCENTAGE` tổng số tín chỉ các học phần chuyên môn trước kỳ OJT (không tính Giáo dục thể chất, mặc định `90%`), hoàn thành nghĩa vụ học phí và tham dự đầy đủ Orientation.", "Constraint", "Dynamic", "Email FAP 06/10/2026; Email Đào tạo 29/10/2026; Tài liệu OJT p.1-2 | TermSetting: MIN_CREDIT_PERCENTAGE"),
            ("BR-POL-COM-001", "[MUST] Sinh viên thuộc chuyên ngành Combo Nhật (`COMBO_JS_REQUIRED_COURSE`, mặc định cần đạt thêm môn `JPD133`) và sinh viên thuộc nhóm Combo JSV mặc định ưu tiên phân bổ OJT tại đơn vị đối tác chỉ định (FPT Software HCM) trừ khi có phê duyệt khác của Phòng QHDN.", "Constraint", "Dynamic", "Email FAP 06/10/2026; Form 20/11/2026 | TermSetting: COMBO_JS_REQUIRED_COURSE, COMBO_JSV_DEFAULT_ORG_CODE"),
            ("BR-POL-TRK-001", "[MUST] Sinh viên chỉ được phép tham gia đúng 01 lộ trình OJT trong kỳ: OJT trong nước qua cổng SmartOJT, OJT nước ngoài (Phòng IC-PDP), đợt sớm đối tác chiến lược, hoặc doanh nghiệp tự đề xuất ngoài danh sách (MOU); các trường hợp đã chốt ngoài luồng đại trà không nộp đơn trên sàn chung.", "Constraint", "Static", "FAQ 11; Email 07/11 & 20/11/2026 | Quy chế OJT FPTU HCM"),
            ("BR-POL-EVL-001", "[SHOULD] Quy chuẩn công nhận Đạt kỳ OJT của nhà trường (làm tri thức chuẩn cho Chatbot RAG): điểm trung bình các tiêu chí do doanh nghiệp chấm (kỹ năng mềm, kỹ năng chuyên môn, thái độ) đạt từ `OJT_PASS_MIN_AVG_SCORE` (mặc định `5`/10) trở lên và không có tiêu chí nào dưới `OJT_PASS_MIN_CRITERION_SCORE` (mặc định `4`/10) và hoàn thành khảo sát cuối kỳ.", "Inference", "Dynamic", "Tài liệu OJT p.5; FAQ 9; Phiếu đánh giá (nhà trường không can thiệp điểm của DN) | TermSetting: OJT_PASS_MIN_AVG_SCORE, OJT_PASS_MIN_CRITERION_SCORE"),
            ("BR-AI-PII-001", "[MUST] Mọi dữ liệu CV hoặc văn bản hồ sơ sinh viên bắt buộc phải đi qua lớp che thông tin định danh cá nhân (`pii_masking.py`: họ tên, số điện thoại, email cá nhân, địa chỉ VNeID, ảnh, SĐT người thân) trước khi gửi sang LLM bên ngoài (Gemini).", "Constraint", "Static", "BR-08; Quyết định D12; Bảo mật PII | AI-Service Pipeline"),
            ("BR-AI-HUM-001", "[MUST] Trợ lý AI chỉ đóng vai trò gợi ý và phân tích tham khảo (`Human-in-the-Loop`); AI tuyệt đối không được tự động chuyển trạng thái đơn, tự loại ứng viên (`REJECTED`), hay tự gửi email khi chưa có thao tác xác nhận/duyệt (`AiAnalysis.Review_Status = 'APPROVED'`) từ người dùng.", "Constraint", "Static", "BR-08; DN-AI5; SV-AI1; DN-AI1 | AiAnalysis & BLL"),
            ("BR-AI-EVD-001", "[MUST] Mọi điểm số đánh giá khớp CV-JD của Pre-Apply CV Coach (`SV-AI1`) và Evidence-Grounded Matching (`DN-AI1`) bắt buộc phải kèm danh sách dẫn chứng trích dẫn nguyên văn từ CV (`AiAnalysisItem` có `Source_Page_Number`, `Source_Start_Offset`, `Source_End_Offset`) và chỉ rõ kỹ năng còn thiếu; không được suy diễn kỹ năng không có trong CV.", "Constraint", "Static", "BR-08; SV-AI1; DN-AI1 | AiAnalysisItem"),
            ("BR-AI-RAG-001", "[SHOULD] Chatbot RAG tư vấn quy trình OJT (`SV-AI3`) chỉ được trả lời dựa trên kho tri thức đã kiểm duyệt (`KnowledgeDocument` có `Is_Active = 1`) với ngưỡng tương đồng tối thiểu `RAG_MIN_SIMILARITY_SCORE` và bắt buộc gắn trích dẫn nguồn (`ChatMessage_KnowledgeDocument`); mọi mốc thời gian hoặc điều kiện tín chỉ phải truy vấn từ `TermMilestone` và `TermSetting`, cấm LLM tự bịa số liệu.", "Constraint", "Dynamic", "BR-09; SV-AI3; Harness 6 lớp | SystemConfig: RAG_MIN_SIMILARITY_SCORE (mặc định 0.65)"),
            ("BR-AI-RAG-002", "[SHOULD] Khi Chatbot RAG phát hiện hai nguồn tài liệu có mốc thời gian mâu thuẫn (ví dụ giữa Email thông báo và Timeline ảnh) hoặc gặp câu hỏi rủi ro ngoài phạm vi (xin đặc cách tín chỉ, hoãn OJT, đổi doanh nghiệp sau chốt, tranh chấp lương), Chatbot không được tự khẳng định mà phải nêu rõ nguồn kèm cảnh báo xác nhận và bật luồng chuyển tiếp tới Phòng QHDN (`Is_Escalated = 1`).", "Action Enabler", "Static", "SV-AI3; P5; `plan/0` §6.3 | ChatMessage"),
            ("BR-AI-NLR-001", "[MUST] Tính năng đổi lịch bằng ngôn ngữ tự nhiên (`SV-AI2`) chỉ được đề xuất tối đa `NL_RESCHEDULE_TOP_K` (mặc định `3`) khung giờ rảnh thay thế đã được Backend kiểm tra vượt qua quy tắc chống trùng lịch hai chiều (`BR-05`) trước khi hiển thị cho sinh viên.", "Constraint", "Dynamic", "SV-AI2; BR-05 | SystemConfig: NL_RESCHEDULE_TOP_K"),
            ("BR-AI-INT-001", "[SHOULD] Bộ câu hỏi phỏng vấn xoáy điểm mờ, rubric chấm điểm (`DN-AI4`, `DN-AI5`) và đánh giá JD (`DN-AI2`) phải lưu từng dòng chuẩn 1NF trong `AiAnalysisItem`; bản nháp email phản hồi chỉ được phép gửi đi sau khi đơn vị tiếp nhận chỉnh sửa và duyệt.", "Constraint", "Static", "DN-AI2; DN-AI4; DN-AI5; BR-08 | AiAnalysis & AiAnalysisItem"),
            ("BR-AI-GIT-001", "[COULD] Tác nhân kiểm chứng mã nguồn GitHub (`DN-AI3`) chỉ quét các repository công khai do sinh viên tự cung cấp đường dẫn trên hồ sơ, đối chiếu công nghệ thực tế làm thông tin tham khảo bổ sung cho đơn vị tiếp nhận và tuân thủ giới hạn gọi API `GITHUB_VERIFY_TIMEOUT_SECONDS`.", "Constraint", "Dynamic", "DN-AI3; BR-08 | SystemConfig: GITHUB_VERIFY_TIMEOUT_SECONDS"),
            ("BR-AI-FLB-001", "[MUST] Khi dịch vụ AI bên ngoài (Gemini API) quá tải, vượt hạn mức hoặc gặp sự cố kết nối vượt quá `AI_CALL_TIMEOUT_SECONDS`, hệ thống phải kích hoạt cơ chế fallback an toàn và tuyệt đối không làm gián đoạn các luồng giao dịch cốt lõi (nộp đơn, đặt lịch, gửi/nhận Offer).", "Constraint", "Dynamic", "T-013; T-036; Guardrails | SystemConfig: AI_CALL_TIMEOUT_SECONDS (mặc định 15s)"),
        ],
    ),
]

# =============================================================================
# MỤC 2: MA TRẬN TRUY VẾT NGHIỆP VỤ (TRACEABILITY MATRIX)
# =============================================================================
TRACEABILITY_ROWS = [
    (
        "UC-32 / AD-03\nQuản lý Kỳ OJT, Mốc thời gian & Cấu hình Hệ thống động",
        "BR-ADM-CFG-001, BR-ADM-CFG-002, BR-ADM-TRM-001, BR-ADM-TRM-002, BR-ADM-CAT-001, BR-POL-DUR-001",
        "Admin (Phòng QHDN)",
        "Bảng `SystemConfig` & `TermSetting`, Unique Filtered Index `UQ_OjtTerm_Current`, Admin Config API & UI",
    ),
    (
        "UC-01, UC-38, UC-40 / FLOW-01\nĐăng nhập Google OAuth & Kiểm tra điều kiện FAP",
        "BR-AUTH-001, BR-AUTH-002, BR-AUTH-007, BR-ADM-ELG-001, BR-POL-ELG-001, BR-POL-COM-001, BR-SYS-FAP-001",
        "Student, Admin, System",
        "GoogleAuthVerifier, JWT Bearer Middleware, `TermEnrollment`, FAP Excel/CSV Import Gateway",
    ),
    (
        "UC-31, UC-39, UC-40, UC-41 / AD-02\nCấp tài khoản FEID nội bộ, Chính sách mật khẩu & Khóa tạm đăng nhập",
        "BR-AUTH-009, BR-AUTH-010, BR-AUTH-011, BR-AUTH-012, BR-AUTH-013, BR-AUTH-014, BR-SYS-FAP-001",
        "Student, Admin",
        "`Account` (Login_Provider, Feid_Username, Password_Hash, Is_Password_Change_Required, Failed_Login_Count, Lockout_Ends_At), BCrypt Hasher, Gmail SMTP, Token Revocation Guard",
    ),
    (
        "UC-30, UC-31 / AD-01, AD-02\nĐăng ký Đơn vị, Duyệt Doanh nghiệp & Quản lý Tài khoản",
        "BR-ADM-ORG-001, BR-ADM-ORG-002, BR-ADM-USR-001, BR-ADM-USR-002, BR-REC-POS-001",
        "Recruiter, Admin",
        "`Organization.Approval_Status`, `Account.Account_Status`, Token Revocation Guard, Admin Approval Service",
    ),
    (
        "UC-02, UC-03 / SV-01, SV-02\nQuản lý Hồ sơ Cá nhân & Tải lên CV PDF chuẩn hóa",
        "BR-STU-CV-001, BR-STU-CV-002, BR-STU-CV-003, BR-AUTH-003, BR-AUTH-005",
        "Student",
        "File Validator (`MAX_CV_FILE_SIZE_MB`, Regex tên file), Cloudinary Private Bucket + Signed URL, Soft Delete `CV.Deleted_At`",
    ),
    (
        "UC-17, UC-30, UC-35 / DN-02, DN-03\nTạo, Duyệt & Công bố Tin tuyển dụng OJT",
        "BR-ADM-POS-001, BR-REC-POS-001, BR-REC-POS-002, BR-REC-POS-003, BR-REC-POS-004, BR-SYS-JOB-001",
        "Recruiter, Admin, Background Worker",
        "`JobPosting.Posting_Status` (`PENDING_APPROVAL` -> `PUBLISHED`), Check Constraints, Job `ExpirePostingsHostedService`",
    ),
    (
        "UC-04, UC-05 / SV-03, SV-04\nTìm kiếm, Lọc vị trí & Xem Chỉ tiêu còn lại",
        "BR-STU-SRC-001, BR-STU-SRC-002, BR-ADM-REP-001",
        "Student",
        "Posting Query Service (tính động `Quota_Count - COUNT(OFFERED/ACCEPTED)`), Redis Search Cache",
    ),
    (
        "UC-13 / SV-AI1\nPre-Apply CV Coach trước khi nộp đơn",
        "BR-AI-PII-001, BR-AI-HUM-001, BR-AI-EVD-001, BR-AI-FLB-001, BR-AUTH-006, BR-AUTH-008",
        "Student",
        "`pii_masking.py`, Qdrant Vector Search, `AiAnalysis` (`CV_COACH`) & `AiAnalysisItem`, Redis Rate Limiter",
    ),
    (
        "UC-06, UC-07, UC-12 / SV-05, SV-06\nNộp đơn, Theo dõi Timeline & Rút đơn",
        "BR-STU-ELG-001, BR-STU-APP-001, BR-STU-APP-002, BR-STU-APP-003, BR-STU-APP-004, BR-STU-APP-005, BR-POL-TRK-001",
        "Student",
        "Application State Machine, `TermSetting.MAX_CONCURRENT_APPLICATIONS`, `UQ_Application_Enrollment_Posting`, `ApplicationStatusHistory`",
    ),
    (
        "UC-18, UC-19, UC-25, UC-26 / DN-04, DN-05, DN-AI1\nSàng lọc Ứng viên & Evidence-Grounded Matching",
        "BR-AUTH-004, BR-REC-SCR-001, BR-AI-PII-001, BR-AI-HUM-001, BR-AI-EVD-001, BR-AI-GIT-001",
        "Recruiter",
        "Organization Owner Query Filter (`BR-06`), PDF Coordinate Highlighting, `AiAnalysis` (`EVIDENCE_MATCH`), Human Review Gate",
    ),
    (
        "UC-08, UC-14, UC-20, UC-27 / DN-06, SV-07, SV-08, SV-AI2\nĐề xuất Ca phỏng vấn, Chống trùng lịch & Đổi lịch NL",
        "BR-REC-INT-001, BR-REC-INT-002, BR-REC-INT-003, BR-STU-INT-001, BR-STU-INT-002, BR-AI-NLR-001",
        "Recruiter, Student",
        "Two-Sided Schedule Conflict Rule (`BR-05`) trong Serializable/RowLock Transaction, `nl_reschedule` Pipeline",
    ),
    (
        "UC-21, UC-28, UC-29 / DN-07, DN-AI4, DN-AI5\nTrợ lý Phỏng vấn, Rubric & Ghi nhận Kết quả",
        "BR-REC-INT-004, BR-AI-INT-001, BR-AI-HUM-001, BR-SYS-ESC-001",
        "Recruiter",
        "`Interview.Interview_Result` (`CK_Interview_Result`), `AiAnalysis` (`INTERVIEW_GUIDE`, `FEEDBACK_EMAIL`), Approval Draft Gate",
    ),
    (
        "UC-09, UC-15, UC-22, UC-23, UC-36 / DN-08..10, SV-09, SV-10\nGửi Offer có TTL, Thu hồi quá hạn & Chốt 1 vị trí OJT",
        "BR-REC-OFR-001, BR-REC-OFR-002, BR-REC-OFR-003, BR-REC-OFR-004, BR-STU-OFR-001, BR-STU-OFR-002, BR-SYS-JOB-002",
        "Recruiter, Student, Background Worker",
        "ACID Transaction khóa dòng `JobPosting`, `UQ_Offer_Active`, `UQ_TermEnrollment_Placed`, `ExpireOffersHostedService`",
    ),
    (
        "UC-11, UC-42 / SV-AI3\nChatbot RAG Tư vấn Quy trình OJT & Chuyển QHDN",
        "BR-AI-RAG-001, BR-AI-RAG-002, BR-POL-EVL-001, BR-ADM-TRM-002, BR-AI-FLB-001",
        "Student, Admin (QHDN)",
        "Qdrant RAG Retriever, `KnowledgeDocument` (`Effective_From/To_At`, `Confidence_Level`), `ChatMessage.Is_Escalated`",
    ),
    (
        "UC-10, UC-33, UC-34, UC-37, UC-43 / SV-11, SYS-01..03, AD-04, AD-05\nNhắc lịch 24h/1h, Dashboard Admin & Xuất FAP",
        "BR-SYS-NOT-001, BR-SYS-NOT-002, BR-SYS-NOT-003, BR-SYS-NOT-004, BR-ADM-REP-001, BR-ADM-REP-002, BR-SYS-FAP-001",
        "System, Admin, Student, Recruiter",
        "SignalR `NotificationHub`, `GmailSmtpSender`, `UQ_Notification_Dedup`, Redis Report Cache, FAP Export Service",
    ),
]

# =============================================================================
# MỤC 3: MA TRẬN XỬ LÝ LỖI & NGOẠI LỆ NGHIỆP VỤ (ERROR MATRIX)
# =============================================================================
ERROR_ROWS = [
    ("401 Unauthorized", "ERR_AUTH_INVALID_GOOGLE_TOKEN", "ID Token Google không hợp lệ hoặc email không thuộc miền cấu hình trong `ALLOWED_STUDENT_EMAIL_DOMAINS`.", "Từ chối cấp JWT; thông báo sinh viên sử dụng đúng email FPTU (`@fpt.edu.vn`)."),
    ("401 Unauthorized", "ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED", "JWT hết hạn hoặc tài khoản vừa bị Admin chuyển sang trạng thái `LOCKED`.", "Yêu cầu làm mới token hoặc đăng xuất ngay lập tức kèm hiển thị `Lock_Reason` nếu bị khóa."),
    ("401 Unauthorized", "ERR_AUTH_INVALID_CREDENTIALS", "Tên đăng nhập FEID không tồn tại hoặc mật khẩu không đúng.", "Từ chối cấp JWT; tăng `Failed_Login_Count` và trả thông báo chung, không tiết lộ tên đăng nhập có tồn tại hay không (BR-AUTH-013)."),
    ("423 Locked", "ERR_AUTH_TEMPORARILY_LOCKED", "Đăng nhập FEID sai liên tiếp từ `LOGIN_MAX_FAILED_ATTEMPTS` lần, `Lockout_Ends_At` vẫn còn hiệu lực.", "Từ chối đăng nhập đến hết `Lockout_Ends_At` (không đổi `Account_Status`); hiển thị thời điểm được thử lại (BR-AUTH-013)."),
    ("403 Forbidden", "ERR_AUTH_PASSWORD_CHANGE_REQUIRED", "Tài khoản có `Is_Password_Change_Required = 1` gọi API nghiệp vụ khác ngoài đổi mật khẩu.", "Chặn thao tác và điều hướng tới màn hình đổi mật khẩu bắt buộc (BR-AUTH-012)."),
    ("422 Unprocessable Entity", "ERR_AUTH_WEAK_PASSWORD", "Mật khẩu mới ngắn hơn `FEID_PASSWORD_MIN_LENGTH`, thiếu chữ cái hoặc chữ số, hoặc trùng mật khẩu hiện tại.", "Từ chối đổi mật khẩu; nêu rõ yêu cầu độ dài và ký tự (BR-AUTH-011, BR-AUTH-012)."),
    ("422 Unprocessable Entity", "ERR_AUTH_FEID_NOT_ELIGIBLE", "Admin cấp tài khoản FEID cho sinh viên không có trong `TermEnrollment` ở trạng thái `ELIGIBLE` của kỳ OJT hiện tại, hoặc `Student_Code` / email đã gắn với tài khoản khác.", "Từ chối cấp tài khoản; hiển thị lý do và hướng dẫn nhập lại danh sách từ FAP (BR-AUTH-009, BR-AUTH-010)."),
    ("403 Forbidden", "ERR_ORG_NOT_APPROVED", "Đơn vị tiếp nhận ở trạng thái `PENDING`, `REJECTED` hoặc `SUSPENDED` cố tình đăng/công bố tin tuyển dụng.", "Chặn thao tác (BR-07); hiển thị trạng thái duyệt hiện tại và lý do nếu bị từ chối."),
    ("403 Forbidden", "ERR_AUTH_CROSS_TENANT_ACCESS", "Sinh viên truy cập đơn/CV người khác hoặc Recruiter truy cập ứng viên không thuộc tin của tổ chức mình (IDOR).", "Chặn hoàn toàn và ghi log bảo mật (BR-06); trả thông báo không có quyền truy cập."),
    ("403 Forbidden", "ERR_STU_NOT_ELIGIBLE_OJT", "Sinh viên có `TermEnrollment.Enrollment_Status = 'INELIGIBLE'` hoặc chưa nằm trong danh sách kỳ OJT hiện tại.", "Chặn nộp đơn (BR-10); hiển thị `Eligibility_Note` và hướng dẫn liên hệ Phòng Đào tạo / QHDN."),
    ("422 Unprocessable Entity", "ERR_CV_INVALID_FILE_OR_NAME", "File CV không phải `application/pdf`, dung lượng vượt `MAX_CV_FILE_SIZE_MB` hoặc tên file sai mẫu `MSSV_HỌ TÊN`.", "Từ chối tải lên; nêu rõ lỗi định dạng/dung lượng/tên file chuẩn cần sửa (SV-01)."),
    ("409 Conflict", "ERR_APP_DUPLICATE_POSTING", "Sinh viên đã có đơn ứng tuyển cho chính vị trí `Job_Posting_ID` này trong cùng kỳ OJT.", "Chặn tạo đơn mới (`UQ_Application_Enrollment_Posting`); dẫn về trang theo dõi đơn hiện tại."),
    ("409 Conflict", "ERR_APP_MAX_CONCURRENT_REACHED", "Số đơn đang hoạt động của sinh viên đã đạt ngưỡng `TermSetting.MAX_CONCURRENT_APPLICATIONS` (mặc định 1).", "Chặn nộp thêm (BR-02); thông báo rõ số lượng đơn đang xử lý hiện tại."),
    ("409 Conflict", "ERR_APP_ALREADY_PLACED", "Sinh viên đã chốt vị trí OJT trong kỳ (`TermEnrollment.Enrollment_Status = 'PLACED'`).", "Chặn nộp đơn và chặn Accept Offer khác (BR-01); hiển thị vị trí OJT đã chốt."),
    ("422 Unprocessable Entity", "ERR_POS_EXPIRED_OR_NO_QUOTA", "Tin tuyển dụng đã đóng, không ở trạng thái `PUBLISHED`, quá `Deadline_At` hoặc `Remaining_Quota <= 0`.", "Từ chối nhận đơn / gửi Offer (BR-03, D1); cập nhật trạng thái tin trên UI."),
    ("422 Unprocessable Entity", "ERR_STATE_INVALID_TRANSITION", "Yêu cầu chuyển trạng thái đơn, lịch phỏng vấn hoặc Offer vi phạm đồ thị chuyển trạng thái hợp lệ.", "Từ chối cập nhật và trả về danh sách bước chuyển hợp lệ từ trạng thái hiện tại."),
    ("409 Conflict", "ERR_INT_SCHEDULE_CONFLICT", "Khung giờ `[Starts_At, Ends_At)` giao thoa với ca `PROPOSED`/`CONFIRMED` của sinh viên hoặc thành viên hội đồng phỏng vấn.", "Hủy giao dịch xếp/xác nhận ca (BR-05); trả về khung giờ xung đột để chọn lại hoặc dùng AI gợi ý ca."),
    ("422 Unprocessable Entity", "ERR_INT_RESCHEDULE_POLICY_VIOLATION", "Sinh viên xin đổi ca khi còn ít hơn `RESCHEDULE_MIN_HOURS_BEFORE` hoặc đã vượt quá `MAX_RESCHEDULE_PER_APPLICATION` lần.", "Không cho tạo yêu cầu đổi ca tự động; hướng dẫn liên hệ trực tiếp Recruiter hoặc QHDN."),
    ("410 Gone", "ERR_OFR_EXPIRED_OR_INACTIVE", "Sinh viên phản hồi Offer khi `Now() > Expires_At` hoặc Offer đã ở trạng thái `EXPIRED` / `WITHDRAWN` / `DECLINED`.", "Từ chối Accept/Decline (BR-04); đồng bộ trạng thái `EXPIRED` nếu job nền chưa chạy."),
    ("409 Conflict", "ERR_ADM_LAST_ACTIVE_ADMIN", "Quản trị viên thực hiện khóa hoặc đổi vai trò của tài khoản `ADMIN` đang hoạt động cuối cùng.", "Chặn thao tác để bảo đảm hệ thống không bị mất quyền quản trị tối cao."),
    ("422 Unprocessable Entity", "ERR_CFG_INVALID_VALUE_TYPE", "Quản trị viên cập nhật giá trị mới trên `SystemConfig`/`TermSetting` không ép kiểu được theo `Value_Type` hoặc ngoài biên hợp lệ.", "Từ chối lưu cấu hình; giữ nguyên giá trị cũ và báo lỗi định dạng tham số."),
    ("429 Too Many Requests", "ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED", "Người dùng vượt quá giới hạn lượt gọi tính năng AI trong ngày (`RATE_LIMIT_AI_PER_DAY`).", "Tạm chặn gọi LLM; trả thời điểm reset hạn mức hoặc gợi ý dùng kết quả phân tích đã cache."),
    ("503 Service Unavailable", "ERR_AI_SERVICE_FALLBACK_ACTIVE", "AI-Service hoặc Gemini API timeout vượt `AI_CALL_TIMEOUT_SECONDS` hoặc trả dữ liệu sai schema.", "Kích hoạt fallback an toàn: không chặn luồng nộp đơn/đặt lịch; Chatbot chuyển chế độ tra cứu FAQ cơ bản và nút gửi QHDN."),
    ("403 Forbidden", "ERR_AUTH_ACCOUNT_LOCKED_OR_PENDING", "Tài khoản đang ở trạng thái `PENDING` (chờ duyệt) hoặc đã bị Admin chuyển sang `LOCKED` khi đăng nhập.", "Từ chối cấp JWT (BR-AUTH-002, BR-ADM-USR-002); hiển thị trạng thái hiện tại và `Lock_Reason` nếu bị khóa."),
    ("422 Unprocessable Entity", "ERR_AUTH_CURRENT_PASSWORD_INCORRECT", "Người dùng nhập mật khẩu hiện tại không đúng khi đổi mật khẩu.", "Từ chối đổi mật khẩu, giữ nguyên `Password_Hash` và `Is_Password_Change_Required` (BR-AUTH-012); yêu cầu nhập lại."),
    ("409 Conflict", "ERR_ORG_ALREADY_REGISTERED", "Email hoặc đơn vị tiếp nhận đã được đăng ký trong hệ thống.", "Chặn tạo tài khoản/đơn vị trùng (BR-AUTH-009, BR-ADM-ORG-001); hướng dẫn đăng nhập hoặc liên hệ Phòng QHDN."),
    ("422 Unprocessable Entity", "ERR_POS_REGISTRATION_WINDOW_CLOSED", "Thao tác đăng ký/nộp đơn diễn ra ngoài thời gian Mở/Đóng đăng ký của kỳ OJT đọc từ `TermMilestone`.", "Từ chối nộp đơn (BR-ADM-TRM-002, BR-REC-POS-002); hiển thị mốc mở/đóng đăng ký của kỳ hiện tại."),
    ("409 Conflict", "ERR_OFR_ALREADY_EXISTS", "Đơn ứng tuyển đã có Offer còn hiệu lực (`OFFERED` hoặc `ACCEPTED`).", "Chặn gửi Offer mới (BR-REC-OFR-003, `UQ_Offer_Active`); chỉ cho gửi lại sau khi Offer trước `EXPIRED`, `DECLINED` hoặc `WITHDRAWN`."),
    ("422 Unprocessable Entity", "ERR_OFR_TTL_TOO_SHORT", "Hạn phản hồi Offer (`Expires_At - Sent_At`) nhỏ hơn `OFFER_MIN_TTL_HOURS`.", "Từ chối gửi Offer (BR-REC-OFR-002); gợi ý hạn mặc định theo `OFFER_DEFAULT_TTL_HOURS`."),
    ("409 Conflict", "ERR_ADM_CATALOG_DUPLICATE", "Quản trị viên tạo hoặc sửa mục danh mục `Major`/`Skill` trùng mã hoặc trùng tên với mục đã có.", "Từ chối lưu (BR-ADM-CAT-001); hiển thị mục danh mục đã tồn tại."),
    ("409 Conflict", "ERR_ADM_TERM_CURRENT_CONFLICT", "Thao tác đặt kỳ OJT làm kỳ hiện tại khi đã có kỳ khác ở `Is_Current = 1`.", "Từ chối lưu (BR-ADM-TRM-001, `UQ_OjtTerm_Current`); yêu cầu bỏ đánh dấu kỳ hiện tại cũ trước."),
    ("422 Unprocessable Entity", "ERR_ADM_IMPORT_FORMAT_INVALID", "Tệp danh sách sinh viên đủ điều kiện (Excel/CSV) sai định dạng, thiếu cột bắt buộc hoặc dữ liệu không hợp lệ.", "Từ chối nhập (BR-SYS-FAP-001, BR-ADM-ELG-001); trả danh sách dòng lỗi để Admin sửa tệp."),
    ("502 Bad Gateway", "ERR_FAP_UNAVAILABLE", "Không kết nối hoặc không đọc/ghi được kênh trao đổi tệp với FAP giả lập.", "Dừng thao tác nhập/xuất (BR-SYS-FAP-001); giữ nguyên dữ liệu hiện có và cho phép thử lại."),
    ("502 Bad Gateway", "ERR_FILE_STORAGE_UNAVAILABLE", "Không lưu hoặc truy cập được tệp CV trên Object Storage (Cloudinary).", "Từ chối tải lên/cấp Signed URL (BR-AUTH-005, BR-STU-CV-001); thông báo thử lại sau, không tạo bản ghi CV thiếu tệp."),
]

# =============================================================================
# MỤC 4: MA TRẬN PHÂN QUYỀN TÍNH NĂNG CHÉO GIỮA CÁC ROLES
# =============================================================================
ENTITLEMENT_ROWS = [
    ("Xem trang giới thiệu & đăng ký tài khoản Đơn vị tiếp nhận (DN-01)", "Cho phép (Đăng ký DN chờ duyệt)", "Không áp dụng (Đăng nhập Google FPT)", "Không áp dụng (Đã có tài khoản)", "Xem & Duyệt hồ sơ DN mới"),
    ("Đăng nhập Google, đăng nhập FEID, đổi mật khẩu bắt buộc & Cấp/Đặt lại tài khoản FEID (BR-AUTH-009..014)", "Chặn (chưa có tài khoản, không tự đăng ký)", "Google hoặc FEID; đổi mật khẩu FEID của mình", "Chỉ đăng nhập Google", "Đăng nhập Google; cấp & đặt lại mật khẩu FEID cho sinh viên ELIGIBLE"),
    ("Cấu hình tham số động (`SystemConfig`, `TermSetting`), Kỳ OJT & Mốc thời gian", "Chặn", "Chỉ xem thông tin kỳ hiện tại", "Chỉ xem thông tin kỳ hiện tại", "Toàn quyền CRUD & Cập nhật động"),
    ("Quản lý người dùng & Duyệt Doanh nghiệp / Tin tuyển dụng (AD-01, AD-02)", "Chặn", "Chặn", "Đăng ký / Cập nhật hồ sơ DN mình", "Duyệt/Từ chối DN & Tin; Khóa/Mở user"),
    ("Quản lý hồ sơ cá nhân & Upload CV PDF chuẩn `MSSV_HỌ TÊN` (SV-01, SV-02)", "Chặn", "Toàn quyền trên CV/Hồ sơ của mình", "Chỉ xem CV gốc đã nộp vào tin mình", "Xem thống kê / tra cứu hỗ trợ"),
    ("Tìm kiếm, lọc vị trí & xem chỉ tiêu còn lại (SV-03, SV-04)", "Chặn (Yêu cầu đăng nhập)", "Xem & Lọc tin `PUBLISHED` còn hạn", "Xem tin của DN mình mọi trạng thái", "Xem toàn bộ tin mọi trạng thái"),
    ("Đăng, chỉnh sửa, đóng tin tuyển dụng & quản lý ứng viên (DN-02..05)", "Chặn", "Chặn", "Toàn quyền trên tin & ứng viên DN mình", "Duyệt tin (`PENDING_APPROVAL`) & Giám sát"),
    ("Nộp đơn, rút đơn & theo dõi Timeline từng đơn (SV-05, SV-06)", "Chặn", "Cho phép (theo `MAX_CONCURRENT_APPLICATIONS`)", "Xem danh sách & Chuyển trạng thái duyệt", "Xem tổng hợp & Hủy nếu không đủ ĐK"),
    ("Đề xuất ca phỏng vấn, kiểm tra trùng lịch 2 chiều & đổi ca (DN-06, SV-07..08)", "Chặn", "Xem lịch, Xác nhận hoặc Đề nghị đổi ca", "Đề xuất ca (chống trùng 2 chiều) & Chấm KQ", "Giám sát lịch & xử lý sự cố"),
    ("Gửi Offer có TTL, Accept/Decline & Chốt 1 vị trí OJT (DN-08..10, SV-09..10)", "Chặn", "Xem TTL, Accept/Decline (Chốt 1 vị trí)", "Gửi Offer cho `PASSED` & Theo dõi `ACCEPTED`", "Giám sát chốt chỗ & Xuất file FAP"),
    ("Pre-Apply CV Coach & Đổi lịch Ngôn ngữ tự nhiên (SV-AI1, SV-AI2)", "Chặn", "Cho phép (theo hạn mức `SystemConfig`)", "Không áp dụng", "Giám sát chi phí & Cấu hình ngưỡng"),
    ("Evidence-Grounded Matching, Interview Assistant & Duyệt Email AI (DN-AI1..5)", "Chặn", "Không áp dụng", "Cho phép trên ứng viên tin mình (phải duyệt)", "Giám sát chất lượng & Cấu hình"),
    ("Chatbot RAG tư vấn quy trình OJT & Xử lý câu hỏi chuyển tiếp (SV-AI3)", "Chặn", "Hỏi đáp & Đánh giá câu trả lời", "Không áp dụng", "Nạp `KnowledgeDocument` & Trả lời escalated"),
    ("Thống kê Dashboard tổng quan, Thiếu hụt kỹ năng & Import/Export FAP (AD-04..05)", "Chặn", "Chặn", "Chỉ xem thống kê tuyển dụng của DN mình", "Toàn quyền Dashboard, Skill-Gap & FAP"),
]


def build_document():
    doc = Document()

    # Cấu hình trang Letter 8.5 x 11 in, lề 1.0 in cả 4 cạnh (khớp 100% file mẫu)
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)

    # Footer căn phải, Arial 8.5pt Bold Italic #808080
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
    fr = fp.add_run("SmartOJT Core Platform | Business Rules Specification Guide")
    set_run_font(fr, "Arial", 8.5, bold=True, italic=True, color=GRAY_FOOTER)

    # =========================================================================
    # TRANG BÌA (PAGE 1)
    # =========================================================================
    add_p(doc, "Business Rules Specification and Governance Guide",
          font="Arial", size=30, bold=True, space_before=36, space_after=4, style="Heading 1")
    add_p(doc, "for", font="Arial", size=20, italic=True, space_after=4)
    add_p(doc, "", space_after=4)
    add_p(doc, "AI-Powered OJT Application & Placement",
          font="Arial", size=24, bold=True, space_after=4)
    add_p(doc, "Confirmation System (SmartOJT), Release 1.1",
          font="Arial", size=24, bold=True, space_after=24)

    meta_lines = [
        "Version 1.1 — Đã đồng bộ plan/0 đến plan/5, còn 5 mục chờ P. QHDN xác nhận (Phụ lục C) (Tài liệu Hướng dẫn & Quy chuẩn Đặc tả Quy tắc Nghiệp vụ)",
        "Dự án: SmartOJT — Hệ thống Quản lý Ứng tuyển và Xác nhận Vị trí OJT tích hợp AI (Đề tài 05)",
        "Môn học: AI Modern — Fall 2026 | Nhóm: Nhóm 2 · VETERAN",
        "Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)",
        "Ban Thẩm định Kỹ thuật: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương",
        "Căn cứ tiêu chuẩn: Karl Wiegers (Process Impact), BABOK® Guide v3 & ISO/IEC/IEEE 29148:2018",
        "December 2, 2026",
    ]
    for line in meta_lines:
        add_p(doc, line, font="Times New Roman", size=11.5, italic=True, space_before=2, space_after=2)

    doc.add_page_break()

    # =========================================================================
    # REVISION HISTORY
    # =========================================================================
    add_p(doc, "Revision History", font="Arial", size=18, bold=True, space_before=12, space_after=6, keep_with_next=True)
    add_p(doc, "", space_before=6, space_after=6)

    rev_widths = [2100, 1500, 4500, 1458]
    rev_rows = [
        ("Nguyễn Văn Minh Tâm", "02/12/2026", "Khởi tạo tài liệu đặc tả quy tắc nghiệp vụ SmartOJT từ bộ khảo sát hiện trạng FPTU HCM (`plan/0`), đặc tả nghiệp vụ (`plan/1`), 4 mainflows (`plan/3`) và Logical ERD (`plan/4`).", "1.0 draft 1"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Bóc tách đầy đủ quy tắc 6 phân hệ (`MUST`/`SHOULD`/`COULD`), bổ sung cơ chế không hardcode chỉ số qua `SystemConfig` + `TermSetting`, duyệt cả DN lẫn Tin tuyển dụng, và giữ chỗ Quota từ trạng thái `OFFERED`.", "1.0 draft 2"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Rà soát đồng bộ với `plan/0`–`plan/5`: bỏ trọng số điểm 40/30/30 không có trong tài liệu gốc, đưa mọi con số về tham số cấu hình, chuẩn hóa trích dẫn nguồn, đánh dấu giá trị do nhóm đề xuất; bổ sung Phụ lục A (danh mục tham số cấu hình), B (bảng chuyển trạng thái), C (điểm lệch giữa các nguồn và câu hỏi xác nhận), D (ngoại lệ lộ trình OJT).", "1.0 draft 3"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Chốt C-07 (đơn sang INTERVIEW_SCHEDULED khi SV xác nhận ca) và C-08 (TermEnrollment ACTIVE khi có đơn đang hoạt động). Đồng bộ ngược plan/1, plan/3 (F2 duyệt tin, F4 chỉ tiêu), plan/4 (thêm SystemConfig nối Account qua Updated_By_Account_ID, 28 bảng, D10, D13). Hoàn thiện bản 1.0.", "1.0"),
        ("Nhóm 2 · VETERAN", "02/12/2026", "Bổ sung đăng nhập FEID nội bộ (tài khoản do Admin cấp, chính sách mật khẩu, khóa tạm), đồng bộ cột mới của Account trong plan/4; chuẩn hóa mã Use Case theo Use Case Diagram (UC-01…UC-43); bổ sung 11 mã lỗi ma trận mục 3", "1.1"),
    ]
    t0 = doc.add_table(rows=1 + len(rev_rows), cols=4)
    set_table_props(t0, rev_widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
    set_row_flags(t0.rows[0], is_header=True, cant_split=True)
    for ci, h in enumerate(["Name", "Date", "Reason For Changes", "Version"]):
        format_cell(t0.rows[0].cells[ci], h, "Arial", 10, bold=True, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=rev_widths[ci])
    for ri, row_data in enumerate(rev_rows, 1):
        set_row_flags(t0.rows[ri], cant_split=True)
        for ci, val in enumerate(row_data):
            format_cell(t0.rows[ri].cells[ci], val.replace("`", ""), "Times New Roman", 10,
                        align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=rev_widths[ci])

    # =========================================================================
    # MỤC 1: MASTER BUSINESS RULES MATRIX
    # =========================================================================
    total_rules = sum(len(rules) for _, rules in SUBSYSTEMS)
    add_p(doc, "1. Bảng Ma Trận Quy Tắc Nghiệp Vụ Toàn Diện (Master Business Rules Matrix)",
          font="Arial", size=14, bold=True, space_before=14, space_after=4, style="Heading 2", keep_with_next=True)
    add_p(doc, f"Bảng ma trận dưới đây đặc tả toàn bộ {total_rules} Quy tắc nghiệp vụ (Business Rules) của nền tảng SmartOJT theo chuẩn 5 cột của Karl Wiegers, phân chia theo 6 phân hệ nghiệp vụ và chính sách OJT FPTU HCM. Toàn bộ quy tắc mang tính chất Dynamic đều được ánh xạ trực tiếp sang bảng SystemConfig (toàn cục) hoặc TermSetting (theo kỳ) để Quản trị viên điều chỉnh không cần sửa mã nguồn.",
          font="Times New Roman", size=10.5, space_after=8, keep_with_next=True)

    br_widths = [1020, 3720, 1680, 1455, 1605]
    total_br_rows = 1 + sum(1 + len(rules) for _, rules in SUBSYSTEMS)
    t1 = doc.add_table(rows=total_br_rows, cols=5)
    set_table_props(t1, br_widths, outer_sz="12", inner_sz="4", tbl_ind=-76, align=WD_TABLE_ALIGNMENT.LEFT)

    set_row_flags(t1.rows[0], is_header=True, cant_split=True)
    for ci, h in enumerate(["ID", "Rule Definition", "Type of Rule", "Static or Dynamic", "Source"]):
        format_cell(t1.rows[0].cells[ci], h, "Arial", 10.5, bold=True, italic=True,
                    align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=br_widths[ci], mar=(60, 60, 91, 89))

    r_idx = 1
    for sub_title, rules in SUBSYSTEMS:
        row_grp = t1.rows[r_idx]
        set_row_flags(row_grp, cant_split=True)
        merged = row_grp.cells[0].merge(row_grp.cells[4])
        grp_label = f"{sub_title} ({len(rules):02d} QUY TẮC)"
        format_cell(merged, grp_label, "Arial", 10, bold=True, align=WD_PARAGRAPH_ALIGNMENT.LEFT,
                    width_dxa=sum(br_widths), fill="eaeaea", mar=(80, 80, 100, 100), keep_with_next=True)
        r_idx += 1

        for rule_id, rule_def, r_type, s_or_d, source in rules:
            row = t1.rows[r_idx]
            set_row_flags(row, cant_split=True)
            format_cell(row.cells[0], rule_id, "Times New Roman", 9.5, bold=True,
                        align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=br_widths[0])
            format_cell(row.cells[1], "", "Times New Roman", 9.5,
                        align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=br_widths[1],
                        rich_segments=parse_tag_segments(rule_def))
            format_cell(row.cells[2], r_type, "Times New Roman", 9.5, italic=True,
                        align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=br_widths[2])
            format_cell(row.cells[3], s_or_d, "Times New Roman", 9.5,
                        align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=br_widths[3])
            format_cell(row.cells[4], source.replace("`", ""), "Times New Roman", 9.0,
                        align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=br_widths[4])
            r_idx += 1

    doc.add_page_break()

    # =========================================================================
    # MỤC 2: TRACEABILITY MATRIX
    # =========================================================================
    add_p(doc, "2. Ma Trận Truy Vết Nghiệp Vụ (Traceability Matrix: Business Rules to Use Cases & Roles)",
          font="Arial", size=14, bold=True, space_before=14, space_after=4, style="Heading 2", keep_with_next=True)
    add_p(doc, "Ma trận truy vết thiết lập mối liên kết khép kín từ Quy tắc nghiệp vụ (Business Rules) sang Use Case / Chức năng (FR), Vai trò chịu ràng buộc và Tầng hiện thực hóa kỹ thuật trong kiến trúc ASP.NET Core 8 + SQL Server + FastAPI.",
          font="Times New Roman", size=10.5, space_after=8, keep_with_next=True)

    tr_widths = [2340, 2340, 2340, 2340]
    t2 = doc.add_table(rows=1 + len(TRACEABILITY_ROWS), cols=4)
    set_table_props(t2, tr_widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
    set_row_flags(t2.rows[0], is_header=True, cant_split=True)
    for ci, h in enumerate([
        "Mã & Tên Chức Năng (FR / Use Case)",
        "Quy Tắc Nghiệp Vụ Chi Phối (Bound BRs)",
        "Nhóm Role Chịu Ràng Buộc",
        "Tầng Hiện Thực Hóa Kỹ Thuật (Enforcement Layer)",
    ]):
        format_cell(t2.rows[0].cells[ci], h, "Arial", 9.5, bold=True, italic=True,
                    align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=tr_widths[ci], fill="eaeaea", mar=(80, 80, 91, 89))

    for ri, (fn, brs, roles, layer) in enumerate(TRACEABILITY_ROWS, 1):
        row = t2.rows[ri]
        set_row_flags(row, cant_split=True)
        format_cell(row.cells[0], fn, "Times New Roman", 9.0, bold=True, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=tr_widths[0])
        format_cell(row.cells[1], brs, "Times New Roman", 9.0, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=tr_widths[1])
        format_cell(row.cells[2], roles, "Times New Roman", 9.0, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=tr_widths[2])
        format_cell(row.cells[3], layer.replace("`", ""), "Times New Roman", 8.5, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=tr_widths[3])

    doc.add_page_break()

    # =========================================================================
    # MỤC 3: ERROR & EXCEPTION MATRIX
    # =========================================================================
    add_p(doc, "3. Ma Trận Xử Lý Lỗi & Ngoại Lệ Nghiệp Vụ (Business Rules Error & Exception Matrix)",
          font="Arial", size=14, bold=True, space_before=14, space_after=4, style="Heading 2", keep_with_next=True)
    add_p(doc, "Ma trận chuẩn hóa danh mục mã lỗi máy đọc (Machine-Readable Error Codes), mã trạng thái HTTP Status, nguyên nhân vi phạm quy tắc nghiệp vụ và thông điệp hướng dẫn xử lý thống nhất giữa Backend ASP.NET Core, AI-Service và Frontend React.",
          font="Times New Roman", size=10.5, space_after=8, keep_with_next=True)

    er_widths = [2340, 2340, 2340, 2340]
    t3 = doc.add_table(rows=1 + len(ERROR_ROWS), cols=4)
    set_table_props(t3, er_widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
    set_row_flags(t3.rows[0], is_header=True, cant_split=True)
    for ci, h in enumerate([
        "Mã HTTP Status",
        "Mã Lỗi Định Danh (Machine Error Code)",
        "Nguyên Nhân Vi Phạm Business Rule",
        "Thông Điệp Người Dùng & Hướng Xử Lý",
    ]):
        format_cell(t3.rows[0].cells[ci], h, "Arial", 9.5, bold=True, italic=True,
                    align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=er_widths[ci], fill="eaeaea", mar=(80, 80, 91, 89))

    for ri, (http_code, err_code, cause, action) in enumerate(ERROR_ROWS, 1):
        row = t3.rows[ri]
        set_row_flags(row, cant_split=True)
        format_cell(row.cells[0], http_code, "Times New Roman", 9.0, bold=True, align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=er_widths[0])
        format_cell(row.cells[1], err_code, "Times New Roman", 8.5, bold=True, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=er_widths[1])
        format_cell(row.cells[2], cause.replace("`", ""), "Times New Roman", 9.0, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=er_widths[2])
        format_cell(row.cells[3], action.replace("`", ""), "Times New Roman", 9.0, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=er_widths[3])

    doc.add_page_break()

    # =========================================================================
    # MỤC 4: CROSS-ROLE FEATURE ENTITLEMENT MATRIX
    # =========================================================================
    add_p(doc, "4. Ma Trận Phân Quyền Tính Năng Chéo Giữa Các Roles (Cross-Role Feature Entitlement Matrix)",
          font="Arial", size=14, bold=True, space_before=14, space_after=4, style="Heading 2", keep_with_next=True)
    add_p(doc, "Ma trận phân quyền chéo xác lập ranh giới quyền hạn và phạm vi thao tác dữ liệu giữa các nhóm tác nhân của SmartOJT: Guest (chưa xác thực), Student (Sinh viên), Recruiter (Đơn vị tiếp nhận) và Admin (Phòng Quan hệ Doanh nghiệp).",
          font="Times New Roman", size=10.5, space_after=8, keep_with_next=True)

    en_widths = [1872, 1872, 1872, 1872, 1872]
    t4 = doc.add_table(rows=1 + len(ENTITLEMENT_ROWS), cols=5)
    set_table_props(t4, en_widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
    set_row_flags(t4.rows[0], is_header=True, cant_split=True)
    for ci, h in enumerate([
        "Tính năng / Phân hệ",
        "Guest (Chưa đăng nhập)",
        "Student (Sinh viên)",
        "Recruiter (Đơn vị tiếp nhận)",
        "Admin (Phòng QHDN)",
    ]):
        format_cell(t4.rows[0].cells[ci], h, "Arial", 9.5, bold=True, italic=True,
                    align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=en_widths[ci], fill="eaeaea", mar=(60, 60, 91, 89))

    for ri, (feat, g, s, r, a) in enumerate(ENTITLEMENT_ROWS, 1):
        row = t4.rows[ri]
        set_row_flags(row, cant_split=True)
        format_cell(row.cells[0], feat.replace("`", ""), "Times New Roman", 9.0, bold=True, align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=en_widths[0])
        for ci, val in enumerate((g, s, r, a), 1):
            format_cell(row.cells[ci], val.replace("`", ""), "Times New Roman", 9.0, align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=en_widths[ci])


    # =========================================================================
    # PHỤ LỤC A-D
    # =========================================================================
    def appendix(title, intro, headers, rows, widths, bold_first=True, fs=8.5):
        doc.add_page_break()
        add_p(doc, title, font="Arial", size=14, bold=True, space_before=14, space_after=4,
              style="Heading 2", keep_with_next=True)
        add_p(doc, intro, font="Times New Roman", size=10.5, space_after=8, keep_with_next=True)
        tb = doc.add_table(rows=1 + len(rows), cols=len(headers))
        set_table_props(tb, widths, outer_sz="12", inner_sz="6", align=WD_TABLE_ALIGNMENT.CENTER)
        set_row_flags(tb.rows[0], is_header=True, cant_split=True)
        for ci, h in enumerate(headers):
            format_cell(tb.rows[0].cells[ci], h, "Arial", 9, bold=True, italic=True,
                        align=WD_PARAGRAPH_ALIGNMENT.CENTER, width_dxa=widths[ci], fill="eaeaea", mar=(60, 60, 91, 89))
        for ri, row_data in enumerate(rows, 1):
            set_row_flags(tb.rows[ri], cant_split=True)
            for ci, val in enumerate(row_data):
                format_cell(tb.rows[ri].cells[ci], val, "Times New Roman", fs,
                            bold=(bold_first and ci == 0), align=WD_PARAGRAPH_ALIGNMENT.LEFT, width_dxa=widths[ci])

    appendix("Phụ lục A. Danh mục tham số cấu hình động (SystemConfig và TermSetting)",
             "Mọi con số, ngưỡng và cờ bật/tắt dưới đây đều lưu ở bảng cấu hình và do Admin điều chỉnh, không đặt cố định trong mã nguồn. Giá trị mặc định là giá trị seed ban đầu. Cột Nguồn cho biết giá trị lấy từ tài liệu gốc (plan/0) hay do nhóm đề xuất và còn chờ xác nhận. Bảng SystemConfig đã có trong model_data.py (plan/4, xem C-09).",
             ["Key", "Bảng", "Kiểu", "Mặc định", "Rule liên quan", "Nguồn"],
             APPX_A, [2400, 1050, 700, 1300, 1710, 2200])
    appendix("Phụ lục B. Bảng chuyển trạng thái",
             "Tập trạng thái lấy đúng từ model_data.py (plan/4). Mọi lần đổi trạng thái đơn ghi một dòng vào ApplicationStatusHistory (BR-STU-APP-004). Hai chuyển trạng thái C-07 và C-08 đã được nhóm chốt ngày 02/12/2026.",
             ["Thực thể", "Từ", "Sang", "Tác nhân", "Rule / điều kiện"],
             APPX_B, [1300, 1900, 1900, 1400, 2860])
    appendix("Phụ lục C. Điểm lệch giữa các nguồn và câu hỏi cần xác nhận",
             "Nguyên tắc: plan/0 là nguồn chính cho ràng buộc nghiệp vụ. Khi tài liệu khác trong repo lệch với plan/0 hoặc với quyết định đã chốt, ghi lại ở đây để cập nhật đồng bộ.",
             ["Mã", "Nội dung", "Nguồn liên quan", "Xử lý và trạng thái"],
             APPX_C, [700, 3500, 2000, 3160])
    appendix("Phụ lục D. Ngoại lệ lộ trình OJT (theo plan/0)",
             "Các lộ trình dưới đây không đi qua đăng ký đại trà. Sinh viên chỉ tham gia đúng một lộ trình trong kỳ (BR-POL-TRK-001). Mốc ngày cụ thể luôn đọc từ TermMilestone, các ngày ghi ở đây chỉ để đối chiếu nguồn.",
             ["Lộ trình", "Đối tượng", "Cách xử lý trong SmartOJT", "Nguồn plan/0"],
             APPX_D, [1700, 2300, 3200, 2160])

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc.save(OUT_PATH)
    print(f"[OK] Đã xuất thành công: {OUT_PATH} ({total_rules} quy tắc nghiệp vụ)")


if __name__ == "__main__":
    build_document()
