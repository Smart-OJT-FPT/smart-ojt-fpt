#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_docs.py - cong chat luong bo tai lieu docs/ (README plan/8 muc 7).

Che do hien tai: "catalog mode" (kiem tra master_spec). Cac cong doc docx (F1, F2, F6...) la stub co TODO,
se noi vao khi cac generator 02-10 ra file. Chay: python3 verify_docs.py  (exit 1 neu co FAIL)."""
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from master_spec import catalog as C            # noqa: E402
from master_spec.errors import ERRORS           # noqa: E402
from master_spec import shared                  # noqa: E402

RESULTS = []   # (gate, ten, PASS|FAIL|SKIP, chi tiet)


def gate(gid, name, problems, skip=None):
    if skip:
        RESULTS.append((gid, name, "SKIP", skip))
    elif problems:
        RESULTS.append((gid, name, "FAIL", "; ".join(problems[:6]) + (" ... (+%d)" % (len(problems) - 6) if len(problems) > 6 else "")))
    else:
        RESULTS.append((gid, name, "PASS", ""))


def dups(items):
    return [k for k, v in collections.Counter(items).items() if v > 1]


PLAN6_CONTROLLERS = {"AuthController", "StudentsController", "PostingsController", "ApplicationsController", "InterviewsController",
                     "OffersController", "OrganizationsController", "AdminController", "AiController", "NotificationsController",
                     "NotificationHub", "BackgroundJobs"}
ROLES = {"PUBLIC", "STUDENT", "RECRUITER", "ADMIN", "SYSTEM"}


def run_catalog():
    ucs, fns, scrs = C.USE_CASES, C.FUNCTIONS, C.SCREENS
    uc_ids = {u["id"] for u in ucs}
    fn_ids = {f["id"] for f in fns}
    cols = shared.table_columns()
    plan1 = set(shared.plan1_business_codes())
    br_ids = set(shared.plan1_br_codes())
    cfg = shared.config_keys()

    # G1 ID duy nhat
    p = ["trùng " + x for x in dups([u["id"] for u in ucs]) + dups([f["id"] for f in fns])
         + dups([s["id"] for s in scrs]) + dups([e["code"] for e in ERRORS])]
    p += ["ID sai định dạng " + f["id"] for f in fns if not re.fullmatch(r"FN-[A-Z]+-\d\d", f["id"])]
    p += ["UC-16 không được tồn tại"] if "UC-16" in uc_ids else []
    gate("C1", "ID duy nhất (UC, FN, SCR, ERR)", p)

    # G2 bảng tồn tại
    p = ["%s: bảng %s" % (f["id"], t) for f in fns for t in f["tables"] if t not in cols]
    gate("C2", "Bảng của mọi FN có trong model_data.py", p)

    # G2b tham số cấu hình
    p = ["%s: tham số %s" % (f["id"], k) for f in fns for k in f["config_keys"] if k not in cfg]
    gate("C3", "Tham số của FN có trong Phụ lục A", p)

    # G3 UC MVP có FN
    mvp_fn_ucs = {u for f in fns if f["phase"] == "MVP" for u in f["use_cases"]}
    p = ["%s chưa có FN MVP" % u["id"] for u in ucs if u["phase"] == "MVP" and u["id"] not in mvp_fn_ucs]
    p += ["%s (PHASE2) chưa có FN" % u["id"] for u in ucs if u["phase"] == "PHASE2"
          and not any(u["id"] in f["use_cases"] for f in fns)]
    gate("C4", "Mọi UC MVP có >= 1 FN (UC Phase 2 có FN phase PHASE2)", p)

    # G4 FN có UC
    p = ["%s không có UC" % f["id"] for f in fns if not f["use_cases"]]
    p += ["%s: UC %s không tồn tại" % (f["id"], u) for f in fns for u in f["use_cases"] if u not in uc_ids]
    gate("C5", "Mọi FN có >= 1 UC hợp lệ", p)

    # G5 SCR
    p = ["%s: FN %s không tồn tại" % (s["id"], x) for s in scrs for x in s["functions"] if x not in fn_ids]
    p += ["%s: UC %s không tồn tại" % (s["id"], x) for s in scrs for x in s["use_cases"] if x not in uc_ids]
    p += ["%s không có FN" % s["id"] for s in scrs if not s["functions"]]
    gate("C6", "Mọi SCR trỏ FN/UC có thật", p)

    # G6 FN MVP có SCR
    on_screen = {x for s in scrs for x in s["functions"]}
    p = ["%s chưa có màn hình" % f["id"] for f in fns
         if f["phase"] == "MVP" and f["http_method"] != "JOB" and not f["shell"] and f["id"] not in on_screen]
    gate("C7", "Mọi FN MVP có >= 1 SCR (trừ job nền, FN của app shell)", p)

    # G7 phủ mã plan/1
    covered = {c for f in fns for c in f["biz_codes"]}
    p = ["chưa phủ " + c for c in sorted(plan1) if c not in covered]
    p += ["mã lạ trong catalog: " + c for c in sorted(covered) if c not in plan1 and c not in set(shared.model_data().ALL_CODES)]
    gate("C8", "Mọi mã SV/DN/AD/SYS của plan/1 được FN phủ (%d mã)" % len(plan1), p)

    # G8 lỗi
    p = ["%s: used_by %s không tồn tại" % (e["code"], x) for e in ERRORS for x in e["used_by"] if x != "*" and x not in fn_ids]
    p += ["%s: BR %s không hợp lệ" % (e["code"], e["br"]) for e in ERRORS if e["br"] and e["br"] not in br_ids]
    p += ["%s: mã lỗi sai định dạng" % e["code"] for e in ERRORS if not re.fullmatch(r"ERR_[A-Z0-9_]+", e["code"])]
    p += ["%s: thiếu message" % e["code"] for e in ERRORS if not e["message_vi"] or not e["message_en"]]
    codes = {e["code"] for e in ERRORS}
    for need in ("ERR_VALIDATION", "ERR_UNAUTHORIZED", "ERR_FORBIDDEN", "ERR_NOT_FOUND", "ERR_CONFLICT", "ERR_RATE_LIMITED",
                 "ERR_INTERNAL", "ERR_AI_UNAVAILABLE", "ERR_POS_EXPIRED_OR_NO_QUOTA", "ERR_APP_ALREADY_PLACED",
                 "ERR_STU_NOT_ELIGIBLE_OJT", "ERR_INT_SCHEDULE_CONFLICT", "ERR_OFR_EXPIRED_OR_INACTIVE",
                 "ERR_STATE_INVALID_TRANSITION", "ERR_ORG_NOT_APPROVED", "ERR_AUTH_INVALID_CREDENTIALS",
                 "ERR_AUTH_TEMPORARILY_LOCKED", "ERR_AUTH_PASSWORD_CHANGE_REQUIRED", "ERR_CV_INVALID_FILE_OR_NAME",
                 "ERR_APP_MAX_CONCURRENT_REACHED"):
        if need not in codes:
            p.append("thiếu " + need)
    p += ["%s: phải đúng một trong generic / pending_01 / mã của 01" % e["code"] for e in ERRORS if e["generic"] and e["pending_01"]]
    gate("C9", "Mã lỗi hợp lệ, used_by/BR tồn tại, đủ mã bắt buộc", p)

    # G9 route duy nhất
    key = [(f["http_method"], f["route"]) for f in fns]
    p = ["trùng %s %s" % k for k in dups(key)]
    p += ["%s: route phải bắt đầu /api/v1" % f["id"] for f in fns if f["http_method"] not in ("JOB",) and not f["route"].startswith("/api/v1/") and f["http_method"] != "WS"]
    p += ["%s: route sai quy ước {xxxId}" % f["id"] for f in fns
          if re.search(r"\{(?!\w+Id\}|catalogType\}|configCode\})", f["route"])]
    p += ["route SCR trùng " + r for r in dups([s["route"] for s in scrs])]
    gate("C10", "Route FN duy nhất theo method, SCR route duy nhất", p)

    # G10 nhất quán trường
    p = []
    ucs_by = {u["id"]: u for u in ucs}
    for f in fns:
        if not set(f["roles"]) <= ROLES:
            p.append("%s: role lạ" % f["id"])
        if f["controller"] not in PLAN6_CONTROLLERS:
            p.append("%s: controller %s ngoài plan/6" % (f["id"], f["controller"]))
        if not set(f["brs"]) <= br_ids:
            p.append("%s: BR %s" % (f["id"], set(f["brs"]) - br_ids))
        if f["http_method"] == "JOB" and f["roles"] != ["SYSTEM"]:
            p.append("%s: job phải SYSTEM" % f["id"])
        if f["module"] == "AI" and f["id"] != "FN-AI-04" and f["id"] != "FN-AI-06" and f["id"] != "FN-AI-07" and not f["ai_service_endpoint"]:
            p.append("%s: thiếu ai_service_endpoint" % f["id"])
        if f["phase"] == "PHASE2" and not f["id"] == "FN-AI-11":
            p.append("%s: chỉ FN-AI-11 được PHASE2" % f["id"])
    for u in ucs:
        for r in u["includes"] + u["extends"] + ([u["parent"]] if u["parent"] else []):
            if r not in ucs_by:
                p.append("%s: quan hệ tới %s" % (u["id"], r))
        if u["priority"] == "Could" and u["phase"] != "PHASE2":
            p.append("%s: Could phải PHASE2 (F7)" % u["id"])
        bad = [c for c in u["biz_codes"] if c not in plan1 and c not in br_ids]
        if bad:
            p.append("%s: mã nghiệp vụ lạ %s" % (u["id"], bad))
    gate("C11", "Nhất quán: role, controller, BR, include/extend, AI endpoint, Could = Phase 2", p)

    # C12 ma loi <-> 01
    rows01 = shared.error_rows_01()
    p = []
    if not rows01:
        p.append("không đọc được ERROR_ROWS của 01")
    mine = {e["code"]: e for e in ERRORS}
    p += ["01 có %s nhưng errors.py thiếu" % c for c in rows01 if c not in mine]
    for c, e in mine.items():
        if not e["generic"] and not e["pending_01"]:
            if c not in rows01:
                p.append("%s không có trong 01 (cần generic hoặc pending_01)" % c)
            elif e["http_status"] != rows01[c][0]:
                p.append("%s: HTTP %s khác 01 (%s)" % (c, e["http_status"], rows01[c][0]))
        if (e["generic"] or e["pending_01"]) and c in rows01:
            p.append("%s đã có trong 01, bỏ cờ generic/pending_01" % c)
    gate("C12", "Mã lỗi khớp ma trận lỗi của 01 (tên + HTTP)", p)

    # C13 BR chi tiet
    det = shared.detailed_br_ids()
    p = []
    if len(det) < 78:
        p.append("shared.detailed_br_ids() trả %d (< 78)" % len(det))
    p += ["%s: thiếu brs_detailed" % f["id"] for f in fns if not f.get("brs_detailed")]
    p += ["%s: %s không có trong 01" % (f["id"], b) for f in fns for b in f.get("brs_detailed", []) if b not in det]
    p += ["%s: %s không có trong 01" % (e["code"], b) for e in ERRORS for b in e["brs_detailed"] if b not in det]
    p += ["%s: thiếu brs_detailed" % e["code"] for e in ERRORS if not e["generic"] and not e["brs_detailed"]]
    gate("C13", "brs_detailed của FN và lỗi tồn tại trong 01 (78 mã)", p)

    # C14 tham so
    keys = {r[0] for r in shared.appendix().APPX_A}
    p = ["%s: %s không có trong Phụ lục A" % (f["id"], k) for f in fns for k in f["config_keys"] if k not in keys]
    gate("C14", "config_keys của FN có trong Phụ lục A (APPX_A)", p)


# ---------------------------------------------------------------- Cong docx (STUB)
FORBIDDEN = ["VeggieLife", "Veggie", "MoMo", "payOS", "Goong", "Whisper", "Group 7", "SWP391"]


def gate_f1_format():
    # TODO(buoc 1-8): so sanh kho giay, huong, le, header/footer, font, co chu, vien bang cua tung docs/NN voi file mau tuong ung.
    gate("F1", "Định dạng so với file mẫu", [], skip="TODO: nối khi có generator 02-10")


def gate_f2_clean(docx_paths=()):
    # TODO: doc moi docx (paragraph, bang, header/footer) va quet FORBIDDEN + emoji. Ham scan_text da dung duoc.
    if not docx_paths:
        gate("F2", "Sạch chuỗi mẫu cũ và emoji", [], skip="TODO: chưa có docx để quét")
        return
    p = []
    for path in docx_paths:
        from docx import Document
        d = Document(path)
        texts = [x.text for x in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
        for s in d.sections:
            texts += [x.text for x in s.header.paragraphs] + [x.text for x in s.footer.paragraphs]
        for t in texts:
            p += ["%s: %s" % (os.path.basename(path), h) for h in scan_text(t)]
    gate("F2", "Sạch chuỗi mẫu cũ và emoji", p)


EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⭕️]")


def scan_text(t):
    hits = [w for w in FORBIDDEN if w.lower() in t.lower()]
    if EMOJI.search(t):
        hits.append("emoji")
    return hits


def gate_f6_openapi(path="docs/08. OpenAPI Specification.yaml"):
    # TODO(buoc 4): openapi_spec_validator.validate(yaml.safe_load(...)) + so tap route voi catalog (tru JOB/WS).
    full = os.path.join(shared.ROOT, path)
    if not os.path.exists(full):
        gate("F6", "OpenAPI hợp lệ, route 07 == 08", [], skip="TODO: docs/08 chưa sinh")
        return
    try:
        import yaml
        from openapi_spec_validator import validate
        spec = yaml.safe_load(open(full, encoding="utf-8"))
        validate(spec)
        have = {(m.upper(), "/api/v1" + p) for p, ops in spec.get("paths", {}).items() for m in ops if m in
                ("get", "post", "put", "patch", "delete")}
        want = {(f["http_method"], f["route"]) for f in C.FUNCTIONS if f["http_method"] not in ("JOB", "WS") and f["phase"] == "MVP"}
        miss = sorted(want - have)
        gate("F6", "OpenAPI hợp lệ, route 07 == 08", ["thiếu %s %s" % m for m in miss])
    except Exception as exc:  # noqa: BLE001
        gate("F6", "OpenAPI hợp lệ, route 07 == 08", ["%s" % exc])


def main():
    run_catalog()
    gate_f1_format()
    gate_f2_clean()
    gate_f6_openapi()
    w = max(len(r[1]) for r in RESULTS)
    print("%-4s %-*s %-5s %s" % ("Gate", w, "Kiểm tra", "Kết", "Chi tiết"))
    print("-" * (w + 20))
    for g, n, s, d in RESULTS:
        print("%-4s %-*s %-5s %s" % (g, w, n, s, d))
    fails = sum(1 for r in RESULTS if r[2] == "FAIL")
    print("-" * (w + 20))
    print("PASS=%d FAIL=%d SKIP=%d" % (sum(r[2] == "PASS" for r in RESULTS), fails, sum(r[2] == "SKIP" for r in RESULTS)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
