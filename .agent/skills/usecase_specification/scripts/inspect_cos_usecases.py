#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script phân tích toàn diện file DOCX mẫu 'COS Use Cases.docx'
Trích xuất: Sections, Margins, Headers/Footers, Paragraphs, Styles, Tables, GridCols, Borders, và Cells.
"""

import sys
import docx

def inspect_docx(file_path):
    print(f"=== ĐANG PHÂN TÍCH FILE: {file_path} ===")
    doc = docx.Document(file_path)

    # 1. Sections
    print(f"\n[1] TỔNG SỐ SECTIONS: {len(doc.sections)}")
    for idx, sec in enumerate(doc.sections):
        print(f"  Section {idx}: Width={sec.page_width.pt:.1f}pt, Height={sec.page_height.pt:.1f}pt")
        print(f"    Margins (pt): Top={sec.top_margin.pt:.1f}, Bottom={sec.bottom_margin.pt:.1f}, Left={sec.left_margin.pt:.1f}, Right={sec.right_margin.pt:.1f}")
        h_text = [p.text.strip() for p in sec.header.paragraphs if p.text.strip()]
        f_text = [p.text.strip() for p in sec.footer.paragraphs if p.text.strip()]
        if h_text: print(f"    Header: {h_text}")
        if f_text: print(f"    Footer: {f_text}")

    # 2. Paragraphs
    print(f"\n[2] CÁC ĐOẠN VĂN BẢN (PARAGRAPHS): {len(doc.paragraphs)}")
    for idx, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if txt:
            print(f"  P{idx:2d} [{p.style.name}]: {txt[:70]}")

    # 3. Tables
    print(f"\n[3] TỔNG SỐ BẢNG (TABLES): {len(doc.tables)}")
    for t_idx, tbl in enumerate(doc.tables):
        grid_cols = [c.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w') 
                     for c in tbl._tbl.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}gridCol')]
        print(f"\n  --- BẢNG {t_idx} ({len(tbl.rows)} hàng, {len(tbl.columns)} cột, Grid dxa: {grid_cols}) ---")
        for r_idx, r in enumerate(tbl.rows):
            distinct_cells = []
            seen_tc = set()
            for c in r.cells:
                if c._tc not in seen_tc:
                    seen_tc.add(c._tc)
                    distinct_cells.append(c.text.replace('\n', ' ')[:35].strip())
            print(f"    Hàng {r_idx:2d}: {distinct_cells}")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "/Users/nguyenvanminhtam/Documents/Semester 5/SWP391/template/COS Use Cases.docx"
    inspect_docx(path)
