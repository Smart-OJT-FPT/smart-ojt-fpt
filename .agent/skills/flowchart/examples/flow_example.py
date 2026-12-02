#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example usage of DrawioDiagram to generate a flowchart matching
the Minimalist Black & White Draw.io design standard.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from drawio_generator import DrawioDiagram

def run_example():
    d = DrawioDiagram("Sample_Flow", "Flow: Tìm kiếm & Đặt bàn quán chay")
    
    t0 = d.add_title("Flow: Tìm kiếm & Đặt bàn quán chay", x=225, y=20, w=400, h=30)
    s1 = d.add_terminator("Start", x=375, y=60, w=100, h=40)
    p1 = d.add_process("1. Người dùng nhập tên quán\nhoặc chọn khu vực", x=325, y=130, w=200, h=50)
    dec1 = d.add_decision("2. Hệ thống tìm thấy\nquán phù hợp?", x=345, y=210, w=160, h=70)
    
    # Branch No
    p_no = d.add_process("2.1. Hiển thị gợi ý\nkhu vực lân cận", x=100, y=220, w=180, h=50)
    
    # Branch Yes
    p2 = d.add_process("3. Hiển thị danh sách\nquán chay trên bản đồ", x=325, y=310, w=200, h=50)
    p3 = d.add_process("4. Chọn quán và gửi\nyêu cầu đặt bàn", x=325, y=390, w=200, h=50)
    e1 = d.add_terminator("End", x=375, y=470, w=100, h=40)
    
    # Edges
    d.add_edge(s1, p1)
    d.add_edge(p1, dec1)
    d.add_edge(dec1, p_no, label="No", exit_pos="left", entry_pos="right")
    d.add_edge(p_no, p1, exit_pos="top", entry_pos="left")  # retry loop
    d.add_edge(dec1, p2, label="Yes", exit_pos="bottom", entry_pos="top")
    d.add_edge(p2, p3)
    d.add_edge(p3, e1)
    
    out_dir = os.path.join(os.path.dirname(__file__), 'output')
    drawio_file, svg_file = d.save(out_dir, "Sample_Flow")
    print(f"Successfully generated:\n- {drawio_file}\n- {svg_file}")

if __name__ == "__main__":
    run_example()
