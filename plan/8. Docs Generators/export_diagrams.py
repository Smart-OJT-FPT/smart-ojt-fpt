# -*- coding: utf-8 -*-
"""export_diagrams.py - Chuyen cac so do SVG trong plan/ sang PNG (2400px, cat le trang) cho docs/10 SRS.
Chay: python3 "plan/8. Docs Generators/export_diagrams.py"
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_DIR = os.path.join(HERE, "diagrams_png")

DIAGRAMS = [
    ("context", os.path.join(ROOT, "plan", "2. Scope - Context Diagram", "OJT_Context_Diagram.svg")),
    ("flow_01", os.path.join(ROOT, "plan", "3. Mainflows - Swimplane", "OJT_FLOW_01.svg")),
    ("flow_02", os.path.join(ROOT, "plan", "3. Mainflows - Swimplane", "OJT_FLOW_02.svg")),
    ("flow_03", os.path.join(ROOT, "plan", "3. Mainflows - Swimplane", "OJT_FLOW_03.svg")),
    ("flow_04", os.path.join(ROOT, "plan", "3. Mainflows - Swimplane", "OJT_FLOW_04.svg")),
    ("use_case", os.path.join(ROOT, "plan", "9. Usecase Diagram", "OJT_Use_Case_Diagram.svg")),
    ("conceptual_erd", os.path.join(ROOT, "plan", "4. Data Modeling", "1. Conceptual ERD", "OJT_Conceptual_ERD.svg")),
    ("logical_erd", os.path.join(ROOT, "plan", "4. Data Modeling", "2. Logical ERD", "OJT_Logical_ERD.svg")),
    ("system_arch", os.path.join(ROOT, "plan", "5. System Architecture", "OJT_System_Architecture.svg")),
]


def export_all(width_px=2400):
    os.makedirs(OUT_DIR, exist_ok=True)
    from PIL import Image, ImageChops

    results = {}
    for key, svg_path in DIAGRAMS:
        if not os.path.exists(svg_path):
            print("[WARN] Missing SVG:", svg_path)
            continue
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_text = f.read()
        svg_clean = re.sub(r"(<svg\b[^>]*?)\s+width=\"[^\"]*\"", r"\1", svg_text, count=1)
        svg_clean = re.sub(r"(<svg\b[^>]*?)\s+height=\"[^\"]*\"", r"\1", svg_clean, count=1)
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tmp:
            tmp.write(svg_clean)
            tmp_svg = tmp.name
        try:
            subprocess.run(
                ["qlmanage", "-t", "-s", str(width_px), "-o", OUT_DIR, tmp_svg],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
            )
        finally:
            if os.path.exists(tmp_svg):
                os.remove(tmp_svg)
        raw_png = os.path.join(OUT_DIR, os.path.basename(tmp_svg) + ".png")
        dst_png = os.path.join(OUT_DIR, f"{key}.png")
        im = Image.open(raw_png).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        box = ImageChops.difference(im, bg).getbbox()
        if box:
            pad = 16
            box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, im.size[0]), min(box[3] + pad, im.size[1]))
            im = im.crop(box)
        im.save(dst_png)
        if os.path.exists(raw_png):
            os.remove(raw_png)
        results[key] = (dst_png, im.size)
        print(f"[OK] {key}: {dst_png} ({im.size[0]}x{im.size[1]})")
    return results


if __name__ == "__main__":
    res = export_all()
    if len(res) != len(DIAGRAMS):
        sys.exit(1)
