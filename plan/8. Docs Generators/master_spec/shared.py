# -*- coding: utf-8 -*-
"""Loader dung chung: bang/cot tu plan/4 model_data.py, tham so + trang thai tu appendix_data_01.py,
ma BR tu generate_01_business_rules.py (SUBSYSTEMS; import khong chay build vi co guard __main__)."""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN_DIR = os.path.abspath(os.path.join(HERE, ".."))
PLAN_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
ROOT = os.path.abspath(os.path.join(PLAN_DIR, ".."))
MODEL_DIR = os.path.join(PLAN_DIR, "4. Data Modeling", "2. Logical ERD")
PLAN1_README = os.path.join(PLAN_DIR, "1. Bussiness Requirement", "README.md")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def model_data():
    return _load(os.path.join(MODEL_DIR, "model_data.py"), "_ojt_model_data")


def appendix():
    return _load(os.path.join(GEN_DIR, "appendix_data_01.py"), "_ojt_appendix_01")


def table_columns():
    """{ten_bang: set(ten_cot)}"""
    md = model_data()
    return {t.name: {c.name for c in t.cols} for t in md.TABLES}


def config_keys():
    """Tap khoa tham so (Phu luc A)."""
    return {r[0] for r in appendix().APPX_A}


def state_sets():
    """Tap trang thai tu Phu luc B: {thuc_the: set(trang_thai)} (tach 'A / B')."""
    out = {}
    for ent, frm, to, *_ in appendix().APPX_B:
        for cell in (frm, to):
            for s in re.split(r"\s*/\s*|\s*\(", cell):
                s = s.strip()
                if re.fullmatch(r"[A-Z_]+", s):
                    out.setdefault(ent, set()).add(s)
    return out


def plan1_business_codes():
    """Ma SV/DN/AD/SYS trong cac bang cua plan/1 README (cot dau tien)."""
    codes = []
    with open(PLAN1_README, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"\|\s*((?:SV|DN|AD|SYS)-[A-Z0-9]+)\s*\|", line)
            if m:
                codes.append(m.group(1))
    return codes


def plan1_br_codes():
    return [c for c in model_data().ALL_CODES if re.fullmatch(r"BR-\d\d", c)]


def detailed_br_ids():
    """Ma BR chi tiet (BR-ADM-CFG-001...) tu generate_01_business_rules.SUBSYSTEMS.
    Tra ve set rong neu khong import duoc (file dang duoc agent khac sua)."""
    try:
        mod = _load(os.path.join(GEN_DIR, "generate_01_business_rules.py"), "_ojt_gen01")
        return {r[0] for _title, rows in mod.SUBSYSTEMS for r in rows}
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("[shared] khong doc duoc BR chi tiet: %s\n" % exc)
        return set()


def error_rows_01():
    """{ma_loi: (http_status:int, mo_ta_vi)} tu ERROR_ROWS cua generate_01 (rong neu khong doc duoc)."""
    try:
        mod = _load(os.path.join(GEN_DIR, "generate_01_business_rules.py"), "_ojt_gen01")
        return {r[1]: (int(r[0].split()[0]), r[2]) for r in mod.ERROR_ROWS}
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("[shared] khong doc duoc ERROR_ROWS: %s\n" % exc)
        return {}
