#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh docs/9. UI Screen Specification.docx (Markdown -> pandoc --toc --reference-doc=<mau> -> A4 ngang).

Nguon su that duy nhat:
- master_spec/catalog.py (SCREENS, FN_BY_ID, UC_BY_ID)
- master_spec/data_screens.py (SCREEN_DETAILS, OPERATION_IDS)
- master_spec/errors.py (ERRORS)
- master_spec/shared.py (APPX_A)

Chay: python3 generate_09_ui_screens.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from master_spec import catalog as C              # noqa: E402
from master_spec import shared as SH              # noqa: E402
from master_spec.errors import ERRORS             # noqa: E402
from master_spec.data_screens import (            # noqa: E402
    OPERATION_IDS,
    SCREEN_DETAILS,
)

ROOT = SH.ROOT
TEMPLATE = "/Users/nguyenvanminhtam/Documents/AI-Modern/docs/9. UI Screen Specification.docx"
OUT = os.path.join(ROOT, "docs", "9. UI Screen Specification.docx")

ERR_BY_CODE = {e["code"]: e for e in ERRORS}
APPX = {r[0]: r for r in SH.appendix().APPX_A}


def _cell_safe(val):
    s = str(val).replace("\n", " ").strip()
    return s if s else "---"


def tbl(headers, rows):
    out = [
        "| " + " | ".join(_cell_safe(h) for h in headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    for r in rows:
        out.append("| " + " | ".join(_cell_safe(c) for c in r) + " |")
    return "\n".join(out) + "\n"


def build_md():
    md = []
    A = md.append

    A("# UI Screen Specification: Đặc tả màn hình Frontend\n")
    A(
        "> **Sinh tự động** từ `master_spec/catalog_scr.py`, `master_spec/data_screens.py`, "
        "`master_spec/catalog_fn.py`, `master_spec/errors.py` và `master_spec/data_fn_*.py` --- "
        "cùng nguồn với Functional Requirements (`03`), API Specification (`07`) và OpenAPI (`08`). "
        "**Dự án:** SmartOJT (FPTU HCM OJT Platform) · **Nhóm 2 · VETERAN** · Môn học: AI Modern — Fall 2026 · "
        "Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst) · Ban Thẩm định Kỹ thuật: "
        "Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương · Ngày 02/12/2026 · Version 1.0. "
        "Tài liệu này mô tả *hành vi và dữ liệu* của từng màn hình; bố cục hình ảnh sẽ bổ sung sau khi hoàn thiện giao diện (DOC-08).\n"
    )

    # ---------------- 1. Quy uoc chung
    A("## 1. Quy ước chung cho mọi màn hình\n")
    A(tbl(["**Hạng mục**", "**Quy định**"], [
        ["Gọi API", "Chỉ qua `features/<feature>/api.ts` và `lib/` (Axios client + interceptor JWT); kiểu dữ liệu sinh từ `08. OpenAPI Specification.yaml` vào `src/types/` (plan/6 mục 3); không tự viết interface trùng."],
        ["Route", "Đúng cột `Route` của từng màn hình; khai báo trong `src/app/router.tsx` (`catalog_scr.py`); không thêm route ngoài tài liệu này."],
        ["Form", "React Hook Form + Zod; luật validate lấy đúng cột `Validate` (đồng bộ OpenAPI và Business Rules `01`); lỗi server hiển thị theo `details[]`."],
        ["Trạng thái", "Mỗi màn có đủ: đang tải (skeleton), rỗng (nếu là danh sách), lỗi (theo bảng mã lỗi của màn), thành công (toast hoặc chuyển trang như mô tả)."],
        ["Vai trò", "Công khai (`PUBLIC`), Đã xác thực (`AUTHENTICATED`), Sinh viên (`STUDENT`), Đơn vị tiếp nhận (`RECRUITER`), Quản trị viên (`ADMIN`) --- DOC-03, `catalog_scr.py`."],
        ["Guard", "`PublicOnly` (trang `/login`, `/register-organization`), `RequireAuth` (mọi tài khoản đã đăng nhập; nếu `isPasswordChangeRequired = true` bắt buộc chuyển về `/change-password` theo BR-AUTH-012), `RequireRole(['STUDENT'])`, `RequireRole(['RECRUITER'])`, `RequireRole(['ADMIN'])` (plan/6 mục 3)."],
        ["Giao diện", "React 18 + TypeScript + Vite + Tailwind CSS; bộ component dùng chung (`Button`, `Table`, `Modal`, `StatusBadge`, `CountdownTimer`, `PdfViewer`) và layout 3 vai trò (plan/5 mục 2.1, plan/6 mục 3)."],
        ["Responsive", "360 px, 768 px, 1280 px không cuộn ngang."],
        ["Thông báo lỗi", "Hiển thị `message` tiếng Việt do server trả; hành vi theo cột `Hành vi giao diện`; mã lỗi lấy từ `master_spec/errors.py`."],
    ]))

    A("### 1.1. Hành vi chuẩn theo mã lỗi (áp dụng khi màn không ghi khác)\n")
    A(tbl(["**Nhóm**", "**Hành vi giao diện**"], [
        ["400 `ERR_VALIDATION`", "Hiện lỗi dưới từng trường từ `details[]`; giữ nguyên dữ liệu đã nhập."],
        ["401 `ERR_UNAUTHORIZED` / `ERR_AUTH_TOKEN_EXPIRED_OR_REVOKED`", "`lib/` Axios interceptor gọi `POST /api/v1/auth/refresh` (`FN-AUTH-03`) đúng 1 lần; vẫn 401 thì xóa phiên và chuyển về `/login`. Tại màn `/login`, hiện lỗi trực tiếp dưới form."],
        ["403 `ERR_AUTH_PASSWORD_CHANGE_REQUIRED`", "Guard/interceptor bắt buộc chuyển hướng ngay sang `/change-password` (`SCR-02`, BR-AUTH-012)."],
        ["403 `ERR_FORBIDDEN` / `ERR_AUTH_CROSS_TENANT_ACCESS` / `ERR_ORG_NOT_APPROVED` / `ERR_STU_NOT_ELIGIBLE_OJT`", "Toast cảnh báo hoặc banner khóa thao tác với `message` của server; không đổi trang."],
        ["404 `ERR_NOT_FOUND`", "Hiện trạng thái \"Không tìm thấy\" trong trang (hoặc màn 404 nếu là màn chi tiết)."],
        ["409 / 410 / 422 / 423", "409: hộp thoại xác nhận/giải thích với `message` của server; 410 (`ERR_OFR_EXPIRED_OR_INACTIVE`): vô hiệu nút Accept/Decline và gắn nhãn hết hạn; 422 / 423: khung cảnh báo nổi bật với `message` của server; không xóa dữ liệu đã nhập."],
        ["429 `ERR_RATE_LIMITED` / `ERR_RATE_LIMIT_AI_QUOTA_EXCEEDED`", "Toast \"Bạn thao tác quá nhanh\" hoặc cảnh báo hết lượt AI trong ngày với `message` của server; khóa nút gửi tạm thời."],
        ["500 `ERR_INTERNAL` / 502 / 503", "Toast \"Lỗi hệ thống, vui lòng thử lại\" + ghi `correlationId` vào console; 502/503: banner \"Dịch vụ tạm gián đoạn\" (riêng AI cho phép tiếp tục thao tác thủ công theo BR-AI-FLB-001)."],
    ]))

    # ---------------- 2. Danh muc man hinh
    A("## 2. Danh mục màn hình\n")
    cat_rows = []
    for s in C.SCREENS:
        det = SCREEN_DETAILS[s["id"]]
        routes = s["route"]
        if det.get("extra_routes"):
            routes = routes + " · " + " · ".join(det["extra_routes"])
        phase_label = det["day"] + (" · MVP (ẩn Phase 2)" if s["id"] == "SCR-19" else " · " + s["phase"])
        fns_str = ", ".join(s["functions"])
        cat_rows.append([
            s["id"],
            "`" + s["name"] + "` (" + s["name_vi"] + ")",
            "`" + routes + "`",
            det["owner"],
            phase_label,
            fns_str,
        ])
    A(tbl(["**Mã**", "**Tên màn hình**", "**Route**", "**Người làm**", "**Kế hoạch**", "**FN gọi**"], cat_rows))

    # ---------------- 3. Dac ta tung man hinh
    A("## 3. Đặc tả từng màn hình\n")
    for s in C.SCREENS:
        sid = s["id"]
        det = SCREEN_DETAILS[sid]
        A(f"### {sid} — {s['name']} ({s['name_vi']})\n")

        route_cell = f"`{s['route']}`"
        if det.get("extra_routes"):
            route_cell += " · " + " · ".join(f"`{r}`" for r in det["extra_routes"])
        uc_cell = ", ".join(s["use_cases"])
        A(tbl(["**Route**", "**Quyền truy cập**", "**Người làm**", "**Use Case**", "**Ưu tiên**"], [[
            route_cell,
            det["guard_desc"],
            det["owner"],
            uc_cell,
            f"{s['priority']} ({s['phase']})",
        ]]))

        A(f"*[Screen mockup will be added after UI implementation — {sid}]*\n")

        A("**API gọi:**\n")
        for fn_id in s["functions"]:
            fn = C.FN_BY_ID[fn_id]
            op_id = OPERATION_IDS[fn_id]
            tag = " *(Phase 2 — ẩn ở MVP)*" if fn["phase"] == "PHASE2" else ""
            A(f"- `{fn['http_method']} {fn['route']}` (`{op_id}`) --- {fn_id} {fn['name_vi']}{tag}")
        A("")

        if det["form_fields"]:
            A("**Trường form (validate bằng Zod theo đúng ràng buộc):**\n")
            f_rows = [
                [
                    f"`{f['field']}`",
                    f["type"],
                    "Có" if f["required"] else "Không",
                    f["validate"],
                    f["note"] or "---",
                    f["used_in"],
                ]
                for f in det["form_fields"]
            ]
            A(tbl(["**Trường**", "**Kiểu**", "**Bắt buộc**", "**Validate**", "**Ghi chú**", "**Dùng ở**"], f_rows))

        if det["filters"]:
            flt_str = "; ".join(f"`{q['name']}` ({q['type']}: {q['rule']})" for q in det["filters"])
            A(f"**Bộ lọc / tham số truy vấn:** {flt_str}\n")

        disp_str = ", ".join(f"`{x}`" for x in det["display_fields"])
        A(f"**Dữ liệu hiển thị (trường trong `data`):** {disp_str}\n")
        A(f"**Trạng thái:** {det['states']}\n")
        if det.get("phase2_note"):
            A(f"**Ghi chú phạm vi Phase 2:** {det['phase2_note']}\n")

        A("**Mã lỗi và hành vi giao diện:**\n")
        e_rows = [
            [
                f"`{e['code']}`",
                str(ERR_BY_CODE[e["code"]]["http_status"]),
                e["when"],
                e["ui_behavior"],
            ]
            for e in det["errors"]
        ]
        A(tbl(["**Mã lỗi**", "**HTTP**", "**Khi nào**", "**Hành vi giao diện**"], e_rows))

    # ---------------- 4. Phase 2 (ngoai MVP)
    A("## 4. Phạm vi Phase 2 (ngoài MVP)\n")
    A(
        "Theo quyết định tài liệu **DOC-01**, các chức năng mức ưu tiên `Could` không triển khai trong bản MVP mà chuyển sang Phase 2:\n"
    )
    A(tbl(["**Use Case**", "**Hàm Backend**", "**Màn hình liên quan**", "**Quy định giao diện ở MVP**"], [[
        "UC-26 (`Verify GitHub evidence with AI`)",
        "`FN-AI-11` (`POST /api/v1/ai/github-verifications`, timeout `" + APPX["GITHUB_VERIFY_TIMEOUT_SECONDS"][3].split()[0] + "s`)",
        "`SCR-19` (`recruiter/ApplicantDetail`)",
        "Ẩn nút kích hoạt và khối kết quả kiểm chứng GitHub trên giao diện MVP; kích hoạt qua feature flag ở Phase 2 mà không sinh thêm route mới.",
    ]]))

    # ---------------- 5. Van de con mo va Noi dung can bo sung
    A("## 5. Vấn đề còn mở và Nội dung cần bổ sung\n")
    A("### 5.1. Vấn đề còn mở (Open Issues)\n")
    A(tbl(["**#**", "**Vấn đề**", "**Phương án đề xuất cho Frontend**", "**Cần chốt với**"], [
        ["1", "C-03 (`MAX_CONCURRENT_APPLICATIONS` mặc định `" + APPX["MAX_CONCURRENT_APPLICATIONS"][3] + "`) và C-12 (`ALLOWED_STUDENT_EMAIL_DOMAINS` mặc định `" + APPX["ALLOWED_STUDENT_EMAIL_DOMAINS"][3] + "`).", "Frontend đọc thông báo lỗi từ server và hiển thị gợi ý miền email cấu hình động, không hard-code số đơn tối đa.", "P. QHDN / Nhóm"],
        ["2", "Đường dẫn SignalR hub: `catalog_fn.py` ghi `/api/v1/hubs/notifications` (`FN-NOTI-03`), phần cấu hình deploy từng đề xuất `/hubs`.", "Sử dụng đúng route từ `catalog_fn.py` (`/api/v1/hubs/notifications`) trong `lib/` SignalR client.", "Tech Lead"],
    ]))

    A("### 5.2. Nội dung cần bổ sung\n")
    A(
        "Theo quyết định **DOC-08** và đầu mục **T-012** (`plan/7. Github Project CLI/tasks.csv`), tài liệu hiện chưa có ảnh chụp hoặc wireframe giao diện hoàn chỉnh. "
        "Các vị trí sau đang dùng khung giữ chỗ và cần bổ sung ảnh màn hình thực tế sau khi triển khai UI:\n"
    )
    missing_rows = [
        [s["id"], f"`{s['name']}` ({s['name_vi']})", f"`{s['route']}`", f"`[Screen mockup will be added after UI implementation — {s['id']}]`"]
        for s in C.SCREENS
    ]
    A(tbl(["**Mã màn**", "**Tên màn hình**", "**Route**", "**Placeholder hiện tại (32/32 màn hình)**"], missing_rows))
    A(
        "- Bộ wireframe/Figma (`T-012`) và design token màu sắc/typography sẽ được cập nhật khi triển khai nhóm tác vụ Frontend (`P4`).\n"
    )
    return "\n".join(md)


# ---------------------------------------------------------------- hau xu ly docx
# Do rong cot (tong = 13950 dxa = 16838 - 2*1440 twips cho A4 ngang)
COL_WIDTHS = {
    "Hạng mục": [2485, 11465],
    "Nhóm": [5377, 8573],
    "Mã": [928, 3450, 3400, 1800, 1550, 2822],
    "Route": [2900, 4950, 2100, 2400, 1600],
    "Trường": [2400, 1450, 1050, 3950, 3400, 1700],
    "Mã lỗi": [3900, 850, 4800, 4400],
    "Use Case": [2500, 3900, 2600, 4950],
    "#": [600, 4800, 6550, 2000],
    "Mã màn": [1100, 3950, 3600, 5300],
}


def _set_run_black_and_font(run, font_name=None, size_pt=None, bold=None):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    BLACK = RGBColor(0, 0, 0)
    run.font.color.rgb = BLACK
    if bold is not None:
        run.bold = bold
    # Giu Verbatim Char (Courier New 9pt), chi dat font cho run thuong neu duoc yeu cau
    is_verbatim = run.style is not None and run.style.name == "Verbatim Char"
    if font_name and not is_verbatim:
        run.font.name = font_name
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), font_name)
    if size_pt is not None and not is_verbatim:
        run.font.size = Pt(size_pt)


def postprocess_docx():
    import docx
    from docx.enum.section import WD_ORIENT
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn

    tpl = docx.Document(TEMPLATE)
    tpl_sec = tpl.sections[0]
    d = docx.Document(OUT)

    # 1. Kho giay A4 ngang + le + khong footer/header giong mau
    for s in d.sections:
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width = tpl_sec.page_width
        s.page_height = tpl_sec.page_height
        s.left_margin = tpl_sec.left_margin
        s.right_margin = tpl_sec.right_margin
        s.top_margin = tpl_sec.top_margin
        s.bottom_margin = tpl_sec.bottom_margin
        s.header_distance = tpl_sec.header_distance
        s.footer_distance = tpl_sec.footer_distance
        for part in (s.header, s.footer):
            for p in list(part.paragraphs):
                for r in list(p.runs):
                    r._element.getparent().remove(r._element)

    # 2. Chuan hoa mau chu den cho toan bo paragraph (giu nguyen Arial cho Heading, TNR cho than)
    for p in d.paragraphs:
        for r in p.runs:
            _set_run_black_and_font(r)

    # 3. Chuan hoa bang: vien 1.5pt ngoai / 0.75pt trong, layout fixed, tblW=13950, do rong cot, font TNR 10pt
    for t in d.tables:
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        first_hdr = t.rows[0].cells[0].text.strip()
        ncols = len(t.columns)
        widths = COL_WIDTHS.get(first_hdr)
        if not widths or len(widths) != ncols:
            even = 13950 // ncols
            widths = [even] * (ncols - 1) + [13950 - even * (ncols - 1)]

        tblPr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblInd", "w:tblBorders", "w:tblLayout"):
            old = tblPr.find(qn(tag))
            if old is not None:
                tblPr.remove(old)
        tblPr.append(parse_xml('<w:tblW %s w:w="%d" w:type="dxa"/>' % (nsdecls("w"), sum(widths))))
        tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls("w")))
        edge = lambda n, sz: '<w:%s w:val="single" w:sz="%s" w:space="0" w:color="000000"/>' % (n, sz)
        tblPr.append(parse_xml('<w:tblBorders %s>%s</w:tblBorders>' % (
            nsdecls("w"),
            "".join([
                edge("top", "12"), edge("left", "12"),
                edge("bottom", "12"), edge("right", "12"),
                edge("insideH", "6"), edge("insideV", "6"),
            ]),
        )))

        old_grid = t._tbl.find(qn("w:tblGrid"))
        if old_grid is not None:
            t._tbl.remove(old_grid)
        grid = OxmlElement("w:tblGrid")
        for w in widths:
            grid.append(parse_xml('<w:gridCol %s w:w="%d"/>' % (nsdecls("w"), w)))
        t._tbl.insert(list(t._tbl).index(tblPr) + 1, grid)

        for r_idx, row in enumerate(t.rows):
            trPr = row._tr.get_or_add_trPr()
            if r_idx == 0 and trPr.find(qn("w:tblHeader")) is None:
                trPr.append(OxmlElement("w:tblHeader"))
            if trPr.find(qn("w:cantSplit")) is None:
                trPr.append(OxmlElement("w:cantSplit"))

            for c_idx, cell in enumerate(row.cells):
                tcPr = cell._tc.get_or_add_tcPr()
                for tag in ("w:tcW", "w:tcMar", "w:vAlign"):
                    old = tcPr.find(qn(tag))
                    if old is not None:
                        tcPr.remove(old)
                tcPr.append(parse_xml('<w:tcW %s w:w="%d" w:type="dxa"/>' % (nsdecls("w"), widths[c_idx])))
                tcPr.append(parse_xml('<w:vAlign %s w:val="center"/>' % nsdecls("w")))
                tcPr.append(parse_xml(
                    '<w:tcMar %s><w:top w:w="60" w:type="dxa"/><w:left w:w="91" w:type="dxa"/>'
                    '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="89" w:type="dxa"/></w:tcMar>' % nsdecls("w")
                ))
                for p in cell.paragraphs:
                    for r in p.runs:
                        _set_run_black_and_font(
                            r,
                            font_name="Times New Roman",
                            size_pt=10,
                            bold=True if r_idx == 0 else None,
                        )

    d.save(OUT)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        md_text = build_md()
        md_path = os.path.join(tmp, "09.md")
        with open(md_path, "w", encoding="utf-8") as fh:
            fh.write(md_text)
        subprocess.run(
            [
                "pandoc", "-f", "markdown", "-t", "docx",
                "--toc", "--toc-depth=2",
                "--reference-doc=" + TEMPLATE,
                "-o", OUT, md_path,
            ],
            check=True,
            cwd=tmp,
        )
    postprocess_docx()
    print("OK ->", OUT)


if __name__ == "__main__":
    main()
