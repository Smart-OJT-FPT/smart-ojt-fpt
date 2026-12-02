# -*- coding: utf-8 -*-
"""Catalog tong hop SmartOJT (nguon su that cho docs/02-10). Chi du lieu thuan Python, khong tac dung phu."""
from .catalog_uc import ACTORS, USE_CASES
from .catalog_fn import MODULES, FUNCTIONS
from .catalog_scr import SCREENS

FLOWS = [
    dict(id="FLOW-01", name_en="Set up terms, log in and submit CV, register organization", name_vi="Thiết lập kỳ, đăng nhập, nộp CV, đăng ký đơn vị"),
    dict(id="FLOW-02", name_en="Post jobs, search positions and apply", name_vi="Đăng tin, tìm vị trí, hỏi chatbot, soát CV và nộp đơn"),
    dict(id="FLOW-03", name_en="Screen applicants and schedule interviews", name_vi="Sàng lọc hồ sơ và phỏng vấn"),
    dict(id="FLOW-04", name_en="Send offers, confirm placement and monitor", name_vi="Offer, chốt vị trí, giám sát, xuất FAP"),
]

UC_BY_ID = {u["id"]: u for u in USE_CASES}
FN_BY_ID = {f["id"]: f for f in FUNCTIONS}
SCR_BY_ID = {s["id"]: s for s in SCREENS}


def functions_of(uc_id):
    return [f for f in FUNCTIONS if uc_id in f["use_cases"]]


def screens_of_function(fn_id):
    return [s for s in SCREENS if fn_id in s["functions"]]


__all__ = ["ACTORS", "USE_CASES", "MODULES", "FUNCTIONS", "SCREENS", "FLOWS",
           "UC_BY_ID", "FN_BY_ID", "SCR_BY_ID", "functions_of", "screens_of_function"]
