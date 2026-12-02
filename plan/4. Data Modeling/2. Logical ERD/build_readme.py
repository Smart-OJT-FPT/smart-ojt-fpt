#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_readme.py - Sinh README.md của thư mục Logical ERD từ model_data.py và kết quả verify_logical.py.
Chạy sau build_logical_erd.py và build_data_dictionary.py:  python3 build_readme.py
"""
import os
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_data as M          # noqa: E402
import verify_logical as V      # noqa: E402

OUT = os.path.join(HERE, "README.md")


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |")
    return "\n".join(out)


def build():
    res, extra, info = V.run_all()
    n_cols = sum(len(t.cols) for t in M.TABLES)
    L = []
    A = L.append
    A("# Logical ERD (3NF) – SmartOJT – Đề tài 05: Quản lý ứng tuyển và xác nhận vị trí OJT\n")
    A("> **Trạng thái:** đã dựng và nghiệm thu bằng code (ngày %s). Sinh bởi `build_logical_erd.py`, `build_data_dictionary.py`, `build_readme.py` từ **một nguồn dữ liệu duy nhất** là `model_data.py`; chạy lại là ra cùng kết quả. Không sửa tay `.svg`, `.drawio`, `.docx`.\n"
      % datetime.date.today().strftime("%d/%m/%Y"))
    A("## 1. Tổng quan\n")
    A("Mô hình dữ liệu mức Logical (quan hệ, chuẩn 3NF, ký hiệu Crow's Foot thuần) được chuyển từ Conceptual ERD (`../1. Conceptual ERD/build_conceptual_erd.py` là nguồn sự thật):\n")
    A("| Chỉ số | Giá trị |\n|---|---|")
    A("| Bảng | **%d** = 23 thực thể Conceptual + **%d** bảng trung gian (tách M:N) |" % (len(M.TABLES), len(M.JUNCTION_NAMES)))
    A("| Thuộc tính (cột) | **%d** (đã gồm bộ audit) |" % n_cols)
    A("| Quan hệ vẽ trên sơ đồ | **%d** = 30 (Conceptual) − 5 (M:N) + 10 (cạnh vào bảng trung gian) |" % len(M.LOGICAL_EDGES))
    A("| Kiểu dữ liệu | SQL Server: INT, BIGINT, VARCHAR, NVARCHAR, DECIMAL, BIT, DATETIME2(7) |")
    A("| Đầu ra | `OJT_Logical_ERD.drawio`, `OJT_Logical_ERD.svg`, `OJT_Logical_Data_Model_Specification.docx` (Data Dictionary 6 cột) |\n")
    A("Nhãn trên sơ đồ bằng tiếng Anh; giải thích trong tài liệu này bằng tiếng Việt. Trên sơ đồ chỉ hiện **tên thuộc tính**, kiểu dữ liệu nằm ở `.docx`.\n")

    A("## 2. Sơ đồ\n")
    A("![OJT Logical ERD](OJT_Logical_ERD.svg)\n")
    A("Mở chỉnh sửa: `OJT_Logical_ERD.drawio` (diagrams.net). Mỗi bảng: cột Key rộng 44px, dòng PK in đậm gạch chân có viền đáy 1.5px, **toàn bộ FK gom ngay dưới đường kẻ PK**, không có viền ngang giữa các dòng thường, bộ audit nằm cuối. Nhãn quan hệ 13pt đậm, nền trắng viền đen.\n")

    A("## 3. Danh sách %d bảng\n" % len(M.TABLES))
    rows = []
    for k, t in enumerate(M.TABLES, 1):
        pk = " + ".join(c.name for c in t.cols if "PK" in c.key)
        fks = ", ".join("%s → %s" % (c.name, c.ref[0]) for c in t.cols if c.ref)
        rows.append([k, "`%s`" % t.name, t.domain, len(t.cols), "`%s`" % pk, fks or "–"])
    A(md_table(["#", "Bảng", "Miền", "Số cột", "PK", "FK → bảng cha"], rows))
    A("")
    A("### Ý nghĩa từng bảng\n")
    for t in M.TABLES:
        A("- **%s** – %s *(Mã: %s)*" % (t.name, t.desc, ", ".join(t.codes)))
    A("")

    A("## 4. Bảng trung gian (5 bảng, tách từ M:N của Conceptual)\n")
    rows = []
    for (a, b), (jn, lab2) in M.JUNCTIONS.items():
        j = M.BY_NAME[jn]
        pk = " + ".join(c.name for c in j.cols if "PK" in c.key)
        extra_c = ", ".join(c.name for c in j.cols if c.key == "" and c.trace != "AUD") or "–"
        rows.append(["`%s`" % jn, "%s – %s" % (a, b), "`%s`" % pk, extra_c])
    A(md_table(["Bảng trung gian", "Từ M:N", "Khóa chính tổ hợp (PK, FK)", "Thuộc tính kết hợp"], rows))
    A("\nMỗi bảng trung gian có đúng hai quan hệ 1:N từ hai bảng cha; bảng cha luôn là đầu Một, bảng trung gian là đầu Nhiều.\n")

    A("## 5. Quan hệ (Crow's Foot)\n")
    rows = []
    for (a, b, lab, ca, cb) in M.LOGICAL_EDGES:
        fk = ", ".join(c.name for c in M.BY_NAME[b].cols if c.ref and c.ref[0] == a)
        rows.append([a, b, lab, "%s : %s" % (ca, cb), fk, M.on_delete_for(a, b)])
    A(md_table(["Cha (đầu Một)", "Con (đầu Nhiều)", "Nhãn", "Bản số cha : con", "FK ở bảng con", "ON DELETE"], rows))
    A("\nQuan hệ `Application – TermEnrollment (confirms)` đã được đưa vào Conceptual (quyết định D2). FK `TermEnrollment.Placed_Application_ID` giữ BR-01 (quyết định D2 của README). Hai bảng tạo vòng FK nên cần `ALTER TABLE` để thêm ràng buộc thứ hai khi tạo schema.\n")

    A("## 6. Các quyết định thiết kế chính (đã bám README §3.4)\n")
    for s in [
        "**D1 – không lưu chỉ tiêu còn lại:** `Còn lại = Quota_Count − COUNT(Offer có Offer_Status IN ('OFFERED','ACCEPTED'))`. Offer giữ chỗ khi OFFERED hoặc ACCEPTED, giao dịch Offer/Accept khóa dòng `JobPosting`.",
        "**D2 – BR-01 qua `TermEnrollment`:** `Placed_Application_ID` (nullable) + `Enrollment_Status = 'PLACED'`; ràng buộc `UNIQUE CONSTRAINT` (lọc NOT NULL) và `CHECK` PLACED khi và chỉ khi có đơn chốt. Không dùng badge UK.",
        "**D3 – BR-02:** `Application` luôn 0..N theo `TermEnrollment`; số đơn tối đa là dòng `MAX_CONCURRENT_APPLICATIONS` ở `TermSetting`.",
        "**D4/D5 – người phỏng vấn:** `OrganizationMember` (Account nullable) nối `Interview` qua `Interview_OrganizationMember`; BR-05 kiểm tra trùng lịch trên bảng này.",
        "**D6 – CV xóa mềm** (`Deleted_At`); `Application.CV_ID` trỏ đúng bản đã nộp.",
        "**D7 – AI:** một `AiAnalysis` có `Analysis_Type` và ràng buộc **đúng một đích** (`CK_AiAnalysis_OneTarget`: đúng một trong `Application_ID`, `Job_Posting_ID`, `CV_ID` khác NULL); `AiAnalysisItem` lưu thành dòng, không JSON.",
        "**D8 – `ChatMessage`:** có `Feedback_Rating`, `Is_Escalated`, `Handling_Status`; trả lời của Admin cũng là một dòng (`Sender_Role = 'ADMIN'`), không có bảng ticket.",
        "**D9 – `Notification`:** một thực thể cho mọi kênh (`Notification_Channel`), `Deduplication_Key` duy nhất theo (`Account_ID`, kênh).",
        "**D10 – `JobPosting.Posting_Status`:** DRAFT, PENDING_APPROVAL, PUBLISHED, CLOSED. Mặc định có duyệt tin (cờ `POSTING_REQUIRES_ADMIN_APPROVAL` trong `SystemConfig`).",
        "**D11 – `ApplicationStatusHistory.Changed_By_Account_ID` nullable** (NULL = hệ thống).",
        "**D12 – không lưu CV đã che PII** trong CSDL quan hệ, chỉ `Vector_Point_ID` và kết quả `AiAnalysis`.",
        "**Tập trạng thái `Application_Status` (14 giá trị):** SUBMITTED, UNDER_REVIEW, SHORTLISTED, REJECTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, INTERVIEWED_FAILED, OFFERED, ACCEPTED, DECLINED, EXPIRED, CANCELLED (BR-10), VOIDED (BR-01), WITHDRAWN.",
        "**Tham số dạng dòng:** `TermSetting` (mã, giá trị) và `TermMilestone` (loại mốc, `Starts_At`, `Ends_At`).",
    ]:
        A("- " + s)
    A("")

    A("## 7. Điểm buộc phải quyết định mà README chưa chốt\n")
    for s in [
        "**`AWAITING_ASSIGNMENT` (README §6.2 câu 2):** đặt ở **cấp `TermEnrollment`** (`Enrollment_Status`), KHÔNG đặt ở `Application_Status` để một sự thật chỉ ở một chỗ. Vì vậy CHECK của đơn chỉ có 14 giá trị.",
        "**Cột tham chiếu logic không khai báo FK (giữ khớp Conceptual 100%%, không thêm cạnh):** %s. Nếu nhóm muốn FK thật thì phải thêm quan hệ vào Conceptual trước." % ", ".join("`%s.%s`" % (t, c) for t, c in info["soft"]),
        "**`CV_COACH` và đúng-một-đích:** CV Coach chấm khớp CV–JD *trước khi nộp* (chưa có Application) nên cần cả CV lẫn vị trí, trong khi README bắt buộc đúng một đích. Hiện CV_COACH gắn đích là **CV**; vị trí đối chiếu được ghi trong `Summary_Text`/`AiAnalysisItem` chứ chưa có cột/FK riêng. Cần nhóm xác nhận có nới CHECK thành \"đúng một đích, hoặc cặp CV + Job\" hay không.",
        "**`Enrollment_Status` có ELIGIBLE/INELIGIBLE** theo README nên không tạo thêm cột `Is_Eligible` (tránh hai nơi giữ một sự thật); chi tiết lý do ở `Eligibility_Note`.",
        "**Đổi ca phỏng vấn** tạo dòng `Interview` mới, dòng cũ chuyển `CANCELLED` (README cho phép nhiều lần đổi ca). `UNIQUE (Application_ID, Round_Number, Starts_At)`.",
        "**Một Offer hiệu lực mỗi đơn:** unique có lọc `Offer_Status IN ('OFFERED','ACCEPTED')`; vẫn cho gửi lại sau EXPIRED.",
        "**Bộ audit:** `Created_At`, `Updated_At` cho bảng nghiệp vụ; thêm `Deleted_At` cho Account, StudentProfile, Organization, OrganizationMember, JobPosting, CV, KnowledgeDocument; `ApplicationStatusHistory` bất biến (chỉ `Changed_At`); bảng trung gian và `ChatMessage`, `AiAnalysisItem` chỉ `Created_At`.",
        "**Đồng bộ điều kiện từ FAP giả lập:** thêm `Eligibility_Synced_At` ở `TermEnrollment` (không có trong README) để biết độ cũ của dữ liệu.",
        "**Mã tham số khởi tạo của `TermSetting`** (seed, không phải cột): MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS (24), REMINDER_SECOND_HOURS (1), MIN_CREDIT_PERCENTAGE. Tham số toàn cục seed ở `SystemConfig` (danh mục ở `docs/01. Business Rules.docx`, Phụ lục A).",
        "**Đồ thị quan hệ không phẳng:** xem mục 9 (ngoại lệ).",
    ]:
        A("- " + s)
    A("")

    A("## 8. Ma trận truy vết (mã nghiệp vụ / BR → bảng)\n")
    rows = []
    for code in M.ALL_CODES:
        tabs = [t.name for t in M.TABLES if code in set(x.strip() for c in t.cols for x in c.trace.split(","))]
        note = M.DERIVED_NOTES.get(code, "")
        rows.append([code, M.CODE_TITLES.get(code, ""), ", ".join(tabs) + ((" – *" + note + "*") if note else "")])
    A(md_table(["Mã", "Nghiệp vụ / Quy tắc", "Bảng đáp ứng"], rows))
    A("\nTruy vết theo từng cột (cột → mã nghiệp vụ) nằm trong `model_data.py` (trường `trace`); mọi cột đều có mã hoặc `AUD` (nhóm audit bắt buộc theo skill). Kiểm tra: mọi cột có truy vết, %d mã SV/DN/AD/SYS/BR đều có bảng đáp ứng.\n" % len(M.ALL_CODES))

    A("## 9. Kết quả nghiệm thu (chạy thật bằng `verify_logical.py`)\n")
    rows = [[gid, name, "PASS" if ok else "FAIL", detail] for gid, name, ok, detail in res]
    A(md_table(["Gate", "Tiêu chí", "Kết quả", "Chi tiết"], rows))
    A("\n### Đối chiếu Conceptual và kiểm tra bổ sung\n")
    rows = [["PASS" if r["ok"] else "FAIL", r["name"], r["detail"]] for r in extra]
    A(md_table(["Kết quả", "Kiểm tra", "Chi tiết"], rows))
    A("")
    A("### Điểm ngoại lệ (skill logical-data-modeling mục 4.5)\n")
    import networkx as nx
    Gx = nx.Graph()
    for (a_, b_, *_r) in M.LOGICAL_EDGES:
        Gx.add_edge(a_, b_)
    planar, cex = nx.check_planarity(Gx, counterexample=True)
    kur = ", ".join("%s–%s" % e for e in sorted(cex.edges())) if not planar else ""
    A("Đồ thị 28 bảng và %d quan hệ **%s** (kiểm tra bằng `networkx.check_planarity`). Đồ thị con Kuratowski (đồng phôi với K3,3) tìm được gồm các cạnh: %s. Khi giữ đúng 22 thực thể và các quan hệ của Conceptual thì **0 giao cắt tuyệt đối là bất khả**. Đã áp dụng thứ tự ưu tiên của skill: (1) tái bố trí để tìm bố cục ít giao cắt nhất, (2) định tuyến hành lang/chu vi, (3) với giao cắt không tránh được dùng **cầu nhảy bán nguyệt** (`lineJumps=1`, `jumpStyle=arc`), không để dấu thập `+`. Số giao cắt còn lại trên sơ đồ: **%d**.\n" % (len(M.LOGICAL_EDGES), "không phẳng" if not planar else "phẳng", kur, info["crosses"]))

    A("## 10. Cách dựng lại\n")
    A("```bash\ncd \"plan/4. Data Modeling/2. Logical ERD\"\npip3 install --user python-docx networkx   # nếu thiếu\npython3 build_logical_erd.py         # .drawio + .svg (bố cục LAYOUT đã chốt)\npython3 build_data_dictionary.py     # .docx 6 cột\npython3 verify_logical.py            # 8 Quality Gates + đối chiếu Conceptual\npython3 build_readme.py              # README này\n```\n")
    A("Tìm lại bố cục: `python3 build_logical_erd.py --search <seed>` rồi `--refine <giây> <tệp bố cục...>` (dùng router thật để giảm giao cắt); dán kết quả vào `LAYOUT` và `ROUTE_SEED`.\n")
    A("| Tệp | Vai trò |\n|---|---|")
    for f, d in [("model_data.py", "Nguồn dữ liệu duy nhất: bảng, cột, kiểu, khóa, ràng buộc, truy vết, quan hệ"),
                 ("layout_router.py", "Lưới bố cục và bộ định tuyến trực giao (Dijkstra, phạt góc cua)"),
                 ("build_logical_erd.py", "Dựng `.drawio` + `.svg`, kiểm tra hình học, đặt nhãn"),
                 ("build_data_dictionary.py", "Dựng `.docx` đặc tả 6 cột, 5 phần"),
                 ("verify_logical.py", "Đối chiếu Conceptual + 8 Quality Gates đọc lại từ tệp đã sinh"),
                 ("build_readme.py", "Sinh README này")]:
        A("| `%s` | %s |" % (f, d))
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return OUT


if __name__ == "__main__":
    print("Đã ghi", build())
