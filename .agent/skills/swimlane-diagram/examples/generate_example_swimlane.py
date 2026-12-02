#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example Script: Comprehensive 4-Lane Swimlane Activity Diagram (UML 2.0 / UML 2.5 Standard)
Demonstrates all symbols and geometric rules from O'Reilly Learning UML 2.0 (Chapter 3):
- Initial Node (●)
- Action Node (Pill)
- Call Activity Action (Pill with rake icon ⋔)
- Decision Node (Empty diamond ◇ with external [guard] condition labels)
- Merge Node (Empty diamond ◇ converging alternative branches)
- Fork & Join Nodes (Solid black synchronization bar ▬ with symmetric 2-sided parallel branching)
- Send Signal (>--) & Accept Event (--<)
- Time Event (Hourglass ⧖)
- Object Node ([State])
- Flow Final (⊗) vs Activity Final (◎)
- UML 2.0 Open stick arrowheads (──>)
- Strict Anti-Divider & Anti-Line-Slicing orthogonal routing
"""

import os
import sys

# Add scripts directory to path
script_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.append(script_dir)

from drawio_swimlane_generator import SwimlaneDiagram

def build_showcase_swimlane():
    d = SwimlaneDiagram(
        ticket_id="SWP391-DEMO",
        title="Tiến Trình Mẫu Chuẩn UML 2.0 / 2.5 Activity Diagram Với Swimlane 4 Làn",
        actor_name="Authorized User",
        ext_name="Cloud AI & CSDL Ngoại Vi",
        height=1360
    )

    # 1. Initial Node (Lane 0)
    s = d.add_initial_node(lane_idx=0, y=20)
    p1 = d.add_action("1. Nhập tiêu chí tạo thực đơn dinh dưỡng", lane_idx=0, y=70)
    p2 = d.add_action("2. Gửi yêu cầu phân tích calo", lane_idx=1, y=140)
    
    # 2. Call Activity (Sub-process with rake icon ⋔)
    p3 = d.add_call_activity("3. Đọc hồ sơ sức khỏe & dị ứng (UC-NUT-01)", lane_idx=2, y=210)
    
    # 3. Decision Node (Empty diamond ◇, w=40, h=32)
    dec1 = d.add_decision(lane_idx=2, y=280, w=40, h=32)
    
    # Alternative branch [Phát hiện dị ứng nghiêm trọng] -> Flow Final (⊗)
    p_err = d.add_action("4a. Cảnh báo: Phát hiện dị ứng đậu phộng", lane_idx=1, y=400)
    e_flow = d.add_flow_final(lane_idx=1, y=470, text="Flow Final (Dừng luồng dị ứng)")
    
    # Main branch [Hồ sơ an toàn] -> Fork Node (▬) with 2-sided parallel branching
    fork1 = d.add_fork(lane_idx=2, y=540, w=200, h=6)
    p4 = d.add_action("5. Tính toán phân bổ Macro (Đạm/Carb/Béo)", lane_idx=2, y=590)
    p5 = d.add_action("6. Lọc kho công thức loại trừ dị ứng", lane_idx=3, y=590)
    join1 = d.add_join(lane_idx=2, y=670, w=200, h=6)
    
    # 4. Asynchronous Signal & Events
    sig1 = d.add_send_signal("7. Gửi prompt tối ưu tới Gemini AI", lane_idx=2, y=730)
    ev1 = d.add_accept_event("8. Nhận phản hồi thực đơn gợi ý", lane_idx=3, y=800)
    p6 = d.add_action("9. Hiển thị thực đơn đề xuất trên UI", lane_idx=1, y=870)
    
    # 5. Second Decision Node (Empty diamond ◇)
    dec2 = d.add_decision(lane_idx=0, y=940, w=40, h=32)
    
    # Branch A: Swap dish (Điều chỉnh)
    p_adj = d.add_action("10a. Chọn đổi món ăn khác trong tuần", lane_idx=0, y=1050)
    
    # Branch B: Accept meal plan (Chấp thuận)
    p_acc = d.add_action("10b. Xác nhận lưu thực đơn tuần", lane_idx=1, y=1050)
    
    # 6. Merge Node (◇) converging both branches
    m1 = d.add_merge(lane_idx=1, y=1130, w=40, h=32)
    
    # 7. Object Node ([State]) & Final Node (◎)
    obj1 = d.add_object_node("Thực đơn tuần [Đã lưu]", lane_idx=2, y=1190)
    p7 = d.add_action("11. Cập nhật lịch ăn trên giao diện", lane_idx=1, y=1250)
    e_ok = d.add_final_node(lane_idx=1, y=1310, text="End (Hoàn tất)")

    # Connect Edges with UML 2.0 Open Arrowheads and Guard Labels
    d.add_edge(s, p1)
    d.add_edge(p1, p2)
    d.add_edge(p2, p3)
    d.add_edge(p3, dec1)
    
    # Outgoing edges from dec1: guards outside in brackets
    d.add_edge(dec1, p_err, label="[Phát hiện dị ứng nghiêm trọng]", exit_pos="left", entry_pos="top")
    d.add_edge(p_err, e_flow)
    d.add_edge(dec1, fork1, label="[Hồ sơ an toàn / Hợp lệ]", exit_pos="bottom", entry_pos="top")
    
    # 2-sided parallel branching from fork1
    d.add_edge(fork1, p4, exit_pos="bottom", entry_pos="top")
    d.add_edge(fork1, p5, exit_pos="bottom_right", entry_pos="top")
    d.add_edge(p4, join1, exit_pos="bottom", entry_pos="top")
    d.add_edge(p5, join1, exit_pos="bottom", entry_pos="top_right")
    
    d.add_edge(join1, sig1)
    d.add_edge(sig1, ev1, exit_pos="right", entry_pos="top")
    d.add_edge(ev1, p6, exit_pos="left", entry_pos="top")
    d.add_edge(p6, dec2)
    
    # Outgoing edges from dec2: guards outside in brackets
    d.add_edge(dec2, p_adj, label="[Đổi món / Điều chỉnh]", exit_pos="bottom", entry_pos="top")
    d.add_edge(dec2, p_acc, label="[Hài lòng / Chấp thuận]", exit_pos="right", entry_pos="top")
    
    # Merge converging flows
    d.add_edge(p_adj, m1, exit_pos="right", entry_pos="left")
    d.add_edge(p_acc, m1, exit_pos="bottom", entry_pos="top")
    d.add_edge(m1, obj1, exit_pos="right", entry_pos="top")
    d.add_edge(obj1, p7, exit_pos="left", entry_pos="top")
    d.add_edge(p7, e_ok)

    return d

def main():
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "output"))
    os.makedirs(output_dir, exist_ok=True)
    
    diag = build_showcase_swimlane()
    d_path, s_path = diag.save(output_dir, "example_swimlane_uml2")
    
    print(f"[SUCCESS] Đã tạo thành công sơ đồ Swimlane mẫu chuẩn UML 2.0 / 2.5:")
    print(f" -> Draw.io XML: {d_path}")
    print(f" -> Vector SVG : {s_path}")

if __name__ == "__main__":
    main()
