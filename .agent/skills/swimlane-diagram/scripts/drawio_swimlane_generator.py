#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Swimlane Diagram Generator for VeggieLife (SWP391 - Group 7)
Conforms strictly to UML 2.0 / UML 2.5 Activity Diagram standards from O'Reilly Learning UML 2.0 (Chapter 3):
- Initial Node: Solid black circle (24x24)
- Activity Final Node: Bullseye endState (26x26, concentric circles) - terminates entire activity
- Flow Final Node: Circle with internal X (26x26) - terminates only that specific path/alternative flow
- Action Node: Rounded rectangle / Pill (230x48, arcSize=40)
- Call Activity Action: Action with sub-activity rake icon (pitchfork) at bottom-right
- Decision Node: Diamond (200x66) with <= 20 char lines
- Merge Node: Diamond (40x32) recombining alternative conditional flows
- Fork Node: Solid black synchronization bar (180x6) splitting into concurrent/parallel flows
- Join Node: Solid black synchronization bar (180x6) synchronizing parallel flows
- Time Event / Timer: Hourglass symbol (44x48) representing timeout, wait duration or periodic trigger
- Send Signal Node: Convex pentagon (pointed right, 220x46) for asynchronous outbound signals/messages
- Accept Event / Receive Signal Node: Concave pentagon (notched left, 220x46) for incoming signals/events
- Object Node: Sharp rectangle (180x36) representing data artifacts and states ([State])
- Anti-divider-collision routing & Monotonic top-to-bottom layout with >= 54px decision clearance
- Academic Minimalist Black & White palette
"""

import os
import re
import html
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional, Tuple

def escape_xml(s: str) -> str:
    """Safely escapes text for Draw.io XML attributes and SVG text nodes."""
    if not s:
        return ""
    return html.escape(str(s)).replace('"', '&quot;').replace("'", "&#x27;")

def escape_drawio_attr(s: str) -> str:
    """Escapes text for Draw.io XML value attributes, converting newlines to &#xa;."""
    if not s:
        return ""
    return html.escape(str(s)).replace('"', '&quot;').replace("'", "&#x27;").replace("\n", "&#xa;")

def validate_action_label(text: str, node_type: str = "action") -> Tuple[bool, str]:
    """Kiểm tra tính súc tích và phát hiện nhồi nhét chữ cho Action/Signal/Event nodes.
    
    Quy chuẩn:
    - Ngân sách từ: chuẩn hóa khoảng 8 – 10 từ (cảnh báo nếu < 6 từ hoặc > 11 từ)
    - Chiều dài: <= 68 ký tự (tối đa 2 dòng cân đối)
    - Cấm mã Business Rule: BR-XXX
    - Cấm từ đệm rườm rà (AI fluff)
    """
    if not text:
        return True, "Empty text"
    
    clean_text = text.replace("<br>", " ").replace("\n", " ").strip()
    words = clean_text.split()
    
    # 1. Kiểm tra ngân sách từ (chuẩn 8–10 từ, cảnh báo nếu < 6 từ hoặc > 11 từ)
    if len(words) < 6:
        return False, f"Nhãn quá ngắn/cụt lủn ({len(words)} từ < 6 từ, chuẩn 8–10 từ): '{clean_text}'"
    if len(words) > 11:
        return False, f"Vượt quá ngân sách từ ({len(words)} từ > 11 từ, chuẩn 8–10 từ): '{clean_text}'"
        
    # 2. Kiểm tra chiều dài ký tự (<= 68 ký tự)
    if len(clean_text) > 68:
        return False, f"Văn bản quá dài ({len(clean_text)} ký tự > 68 ký tự): '{clean_text}'"
        
    # 3. Cấm nhồi mã Business Rule vào lòng Action
    if re.search(r'\bBR-[A-Z0-9_-]+\b', text, re.IGNORECASE):
        return False, f"Phát hiện nhồi mã Business Rule (BR-XXX) vào Action: '{clean_text}'"
        
    # 4. Cấm từ ngữ đệm rườm rà
    fluff_patterns = [r'\btiến hành\b', r'\bthực hiện việc\b', r'\bhệ thống tự động\b', r'\bbắt đầu khởi chạy\b']
    for pat in fluff_patterns:
        if re.search(pat, text, re.IGNORECASE):
            return False, f"Chứa từ đệm rườm rà ('{pat}'): '{clean_text}'"
            
    return True, "Hợp lệ"

def wrap_label(text: str, max_chars: int = 26) -> str:
    """Intelligently wraps text into multiple balanced lines if it does not already contain newlines."""
    if not text or '\n' in text:
        return text
    words = text.split()
    if len(text) <= max_chars or len(words) <= 1:
        return text
    lines = []
    cur_line = []
    cur_len = 0
    for w in words:
        w_len = len(w)
        add_len = w_len + (1 if cur_line else 0)
        if cur_len + add_len <= max_chars:
            cur_line.append(w)
            cur_len += add_len
        else:
            if cur_line:
                lines.append(" ".join(cur_line))
            cur_line = [w]
            cur_len = w_len
    if cur_line:
        lines.append(" ".join(cur_line))
    return "\n".join(lines)

class SwimlaneNode:
    def __init__(self, nid: str, ntype: str, text: str, lane_idx: int, rel_x: float, rel_y: float, w: float, h: float):
        self.id = nid
        # Types: 'initial', 'action', 'process', 'call_activity', 'decision', 'merge',
        #        'fork', 'join', 'time_event', 'send_signal', 'accept_event',
        #        'object_node', 'final', 'flow_final'
        self.type = ntype
        self.text = text
        self.lane_idx = lane_idx  # 0: Actor, 1: React Frontend, 2: ASP.NET Core Backend, 3: External/AI/DB
        self.rel_x = rel_x  # Relative X inside the lane
        self.rel_y = rel_y  # Relative Y inside the lane (below lane header)
        self.w = w
        self.h = h

class SwimlaneEdge:
    def __init__(self, eid: str, source: str, target: str, label: Optional[str] = None,
                 exit_pos: Optional[str] = None, entry_pos: Optional[str] = None,
                 waypoints: Optional[List[Tuple[float, float]]] = None):
        self.id = eid
        self.source = source
        self.target = target
        self.label = label
        self.exit_pos = exit_pos  # 'top', 'bottom', 'left', 'right', 'bottom_left', 'bottom_right'
        self.entry_pos = entry_pos  # 'top', 'bottom', 'left', 'right', 'top_left', 'top_right'
        self.waypoints = waypoints

class SwimlaneDiagram:
    def __init__(self, ticket_id: str, title: str, actor_name: str, ext_name: str, height: int = 900):
        self.ticket_id = ticket_id
        self.title = title
        self.actor_name = actor_name
        self.ext_name = ext_name
        self.lane_width = 280
        self.pool_width = self.lane_width * 4  # 1120 px
        self.pool_height = height
        self.pool_header_h = 32
        self.lane_header_h = 28
        
        self.lane_names = [
            f"{actor_name} (Actor)",
            "React Frontend (Client)",
            "ASP.NET Core Backend",
            f"{ext_name}"
        ]
        
        self.nodes: List[SwimlaneNode] = []
        self.edges: List[SwimlaneEdge] = []
        self.node_map: Dict[str, SwimlaneNode] = {}
        self.cell_counter = 10

    def _next_id(self) -> str:
        cid = f"cell_{self.cell_counter}"
        self.cell_counter += 1
        return cid

    def _calc_effective_height(self) -> int:
        """Dynamically expands pool height if nodes extend past default height."""
        if not self.nodes:
            return self.pool_height
        max_y = max((n.rel_y + n.h for n in self.nodes), default=self.pool_height - 100)
        return max(self.pool_height, int(max_y + self.lane_header_h + 80))

    # --- UML 2.0 / 2.5 Standard Node Constructors (O'Reilly Learning UML 2.0 Chapter 3) ---

    def add_initial_node(self, lane_idx: int = 0, y: float = 20, size: float = 24) -> str:
        """UML Initial Node: Solid black circle."""
        cid = self._next_id()
        x = (self.lane_width - size) / 2
        node = SwimlaneNode(cid, 'initial', '', lane_idx, x, y, size, size)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_action(self, text: str, lane_idx: int, y: float, w: float = 230, h: float = 48) -> str:
        """UML Action Node: Rounded Rectangle (Pill)."""
        valid, msg = validate_action_label(text, "action")
        if not valid:
            print(f"⚠️ [Action Conciseness Warning] {msg}")
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        formatted_text = wrap_label(text.strip())
        node = SwimlaneNode(cid, 'action', formatted_text, lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_process(self, text: str, lane_idx: int, y: float, w: float = 230, h: float = 48) -> str:
        return self.add_action(text, lane_idx, y, w, h)

    def add_call_activity(self, text: str, lane_idx: int, y: float, w: float = 230, h: float = 48) -> str:
        """UML Call Activity Action: Rounded rectangle with sub-activity rake icon (pitchfork)."""
        valid, msg = validate_action_label(text, "call_activity")
        if not valid:
            print(f"⚠️ [Call Activity Warning] {msg}")
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        formatted_text = wrap_label(text.strip())
        node = SwimlaneNode(cid, 'call_activity', formatted_text, lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_decision(self, text: str = "", lane_idx: int = 0, y: float = 100, w: float = 40, h: float = 32) -> str:
        """UML Decision Node: Diamond (Rhombus), empty interior (value=""), conditions placed on outgoing branch edges."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        node = SwimlaneNode(cid, 'decision', text.strip(), lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_merge(self, text: str = "", lane_idx: int = 0, y: float = 100, w: float = 40, h: float = 32) -> str:
        """UML Merge Node: Small diamond (Rhombus), empty interior, recombining alternate flows into a single path."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        node = SwimlaneNode(cid, 'merge', text.strip(), lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_fork(self, lane_idx: int, y: float, w: float = 180, h: float = 6) -> str:
        """UML Fork Node: Solid black synchronization bar (splits into concurrent flows)."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        node = SwimlaneNode(cid, 'fork', '', lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_join(self, lane_idx: int, y: float, w: float = 180, h: float = 6) -> str:
        """UML Join Node: Solid black synchronization bar (joins concurrent flows)."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        node = SwimlaneNode(cid, 'join', '', lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_send_signal(self, text: str, lane_idx: int, y: float, w: float = 220, h: float = 46) -> str:
        """UML Send Signal Node: Convex pentagon (point on the right)."""
        valid, msg = validate_action_label(text, "send_signal")
        if not valid:
            print(f"⚠️ [Send Signal Warning] {msg}")
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        formatted_text = wrap_label(text.strip())
        node = SwimlaneNode(cid, 'send_signal', formatted_text, lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_accept_event(self, text: str, lane_idx: int, y: float, w: float = 220, h: float = 46) -> str:
        """UML Accept Event / Receive Signal Node: Concave pentagon (notch on the left)."""
        valid, msg = validate_action_label(text, "accept_event")
        if not valid:
            print(f"⚠️ [Accept Event Warning] {msg}")
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        formatted_text = wrap_label(text.strip())
        node = SwimlaneNode(cid, 'accept_event', formatted_text, lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_time_event(self, text: str, lane_idx: int, y: float, w: float = 44, h: float = 48) -> str:
        """UML Time Event / Timer Node: Hourglass shape."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        node = SwimlaneNode(cid, 'time_event', text.strip(), lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_object_node(self, text: str, lane_idx: int, y: float, w: float = 200, h: float = 44) -> str:
        """UML Object Node: Sharp Rectangle for data artifacts and states."""
        cid = self._next_id()
        x = (self.lane_width - w) / 2
        formatted_text = wrap_label(text.strip(), max_chars=22)
        node = SwimlaneNode(cid, 'object_node', formatted_text, lane_idx, x, y, w, h)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_final_node(self, lane_idx: int = 0, y: float = 100, size: float = 26, text: str = "") -> str:
        """UML Activity Final Node: Bullseye (terminates entire activity)."""
        cid = self._next_id()
        x = (self.lane_width - size) / 2
        node = SwimlaneNode(cid, 'final', text.strip(), lane_idx, x, y, size, size)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_flow_final(self, lane_idx: int = 0, y: float = 100, size: float = 26, text: str = "") -> str:
        """UML Flow Final Node: Circle with internal X (terminates only this path)."""
        cid = self._next_id()
        x = (self.lane_width - size) / 2
        node = SwimlaneNode(cid, 'flow_final', text.strip(), lane_idx, x, y, size, size)
        self.nodes.append(node)
        self.node_map[cid] = node
        return cid

    def add_terminator(self, text: str, lane_idx: int, y: float, w: float = 120, h: float = 40) -> str:
        lower = text.lower()
        if "start" in lower or "bắt đầu" in lower:
            return self.add_initial_node(lane_idx=lane_idx, y=y, size=24)
        elif "hủy" in lower or "lỗi" in lower or "flow" in lower:
            return self.add_flow_final(lane_idx=lane_idx, y=y, size=26, text=text)
        else:
            return self.add_final_node(lane_idx=lane_idx, y=y, size=26, text=text)

    def add_edge(self, source: str, target: str, label: Optional[str] = None,
                 exit_pos: Optional[str] = None, entry_pos: Optional[str] = None,
                 waypoints: Optional[List[Tuple[float, float]]] = None) -> str:
        """
        Adds directed edge with strict anti-lane-divider routing:
        - Same lane: exit bottom -> entry top (straight down along lane center)
        - Moving across lanes to a lower node: exit side -> entry top of target (vertical drop at target center, NEVER on divider!)
        - Moving across lanes at same Y level: exit side -> entry side (straight horizontal cross)
        - Custom waypoints: if provided, exact points are honored for gutter routing
        """
        sn = self.node_map[source]
        tn = self.node_map[target]

        if not exit_pos:
            if sn.lane_idx != tn.lane_idx:
                exit_pos = 'right' if tn.lane_idx > sn.lane_idx else 'left'
            else:
                exit_pos = 'bottom' if tn.rel_y >= sn.rel_y else 'left'

        if not entry_pos:
            if tn.rel_y > sn.rel_y + 15:
                entry_pos = 'top'
            else:
                entry_pos = 'left' if tn.lane_idx > sn.lane_idx else 'right'

        cid = self._next_id()
        edge = SwimlaneEdge(cid, source, target, label, exit_pos, entry_pos, waypoints)
        self.edges.append(edge)
        return cid

    def _calc_edge_waypoints(self, e: SwimlaneEdge) -> Tuple[Tuple[float, float], Tuple[float, float], List[Tuple[float, float]]]:
        sn = self.node_map[e.source]
        tn = self.node_map[e.target]
        ox = 40
        oy = 40
        lane_oy = oy + self.pool_header_h

        def get_abs_rect(n: SwimlaneNode) -> Tuple[float, float, float, float]:
            ax = ox + (n.lane_idx * self.lane_width) + n.rel_x
            ay = lane_oy + self.lane_header_h + n.rel_y
            return (ax, ay, n.w, n.h)

        def get_point(n: SwimlaneNode, pos: str) -> Tuple[float, float]:
            ax, ay, w, h = get_abs_rect(n)
            if pos == 'top':
                return (ax + w / 2, ay)
            elif pos == 'bottom':
                return (ax + w / 2, ay + h)
            elif pos == 'left':
                return (ax, ay + h / 2)
            elif pos == 'right':
                return (ax + w, ay + h / 2)
            elif pos == 'bottom_left':
                return (ax + w * 0.25, ay + h)
            elif pos == 'bottom_right':
                return (ax + w * 0.75, ay + h)
            elif pos == 'top_left':
                return (ax + w * 0.25, ay)
            elif pos == 'top_right':
                return (ax + w * 0.75, ay)
            elif pos and pos.startswith('bottom_'):
                try:
                    r = float(pos[7:])
                    return (ax + w * r, ay + h)
                except ValueError:
                    pass
            elif pos and pos.startswith('top_'):
                try:
                    r = float(pos[4:])
                    return (ax + w * r, ay)
                except ValueError:
                    pass
            elif pos and pos.startswith('left_'):
                try:
                    r = float(pos[5:])
                    return (ax, ay + h * r)
                except ValueError:
                    pass
            elif pos and pos.startswith('right_'):
                try:
                    r = float(pos[6:])
                    return (ax + w, ay + h * r)
                except ValueError:
                    pass
            return (ax + w / 2, ay + h / 2)

        exit_pos = e.exit_pos or ('right' if tn.lane_idx > sn.lane_idx else ('left' if tn.lane_idx < sn.lane_idx else 'bottom'))
        entry_pos = e.entry_pos or ('top' if tn.rel_y > sn.rel_y + 15 else ('left' if tn.lane_idx > sn.lane_idx else 'right'))
        # Clamp far-side entries to prevent slicing target node when target is lower
        if tn.rel_y > sn.rel_y + 15:
            if tn.lane_idx < sn.lane_idx and entry_pos == 'left':
                entry_pos = 'top'
            elif tn.lane_idx > sn.lane_idx and entry_pos == 'right':
                entry_pos = 'top'

        p1 = get_point(sn, exit_pos)
        p2 = get_point(tn, entry_pos)

        if e.waypoints is not None:
            return p1, p2, e.waypoints

        # 1. Straight vertical along the same vertical line
        if abs(p1[0] - p2[0]) < 3:
            return p1, p2, []

        # 2. Exiting side (left/right) and entering top/bottom
        if exit_pos in ['left', 'right'] and entry_pos in ['top', 'top_left', 'top_right', 'bottom', 'bottom_left', 'bottom_right']:
            return p1, p2, [(p2[0], p1[1])]

        # 3. Exiting bottom / top and entering top / bottom across different columns/lanes
        if exit_pos in ['bottom', 'bottom_left', 'bottom_right', 'top', 'top_left', 'top_right'] and \
           entry_pos in ['top', 'top_left', 'top_right', 'bottom', 'bottom_left', 'bottom_right']:
            mid_y = p1[1] + (p2[1] - p1[1]) * 0.5
            return p1, p2, [(p1[0], mid_y), (p2[0], mid_y)]

        # 4. Exiting bottom / top and entering side (left/right)
        if exit_pos in ['bottom', 'bottom_left', 'bottom_right', 'top', 'top_left', 'top_right'] and \
           entry_pos in ['left', 'right']:
            if p1[0] > p2[0] and entry_pos == 'left':
                entry_pos = 'right'
                p2 = get_point(tn, entry_pos)
            elif p1[0] < p2[0] and entry_pos == 'right':
                entry_pos = 'left'
                p2 = get_point(tn, entry_pos)
            return p1, p2, [(p1[0], p2[1])]

        # 5. Exiting side and entering side
        if exit_pos in ['left', 'right'] and entry_pos in ['left', 'right']:
            if abs(p1[1] - p2[1]) < 5:
                return p1, p2, []
            mid_x = (p1[0] + p2[0]) / 2
            # Anti-lane-divider collision
            for lane_i in range(1, 4):
                div_x = ox + lane_i * self.lane_width
                if abs(mid_x - div_x) < 6:
                    mid_x = div_x + 20 if exit_pos == 'right' else div_x - 20
            return p1, p2, [(mid_x, p1[1]), (mid_x, p2[1])]

        # Fallback
        mid_y = (p1[1] + p2[1]) / 2
        return p1, p2, [(p1[0], mid_y), (p2[0], mid_y)]

    def to_diagram_xml(self) -> str:
        """Produces Draw.io mxGraphModel page conforming to official container and UML 2.5 standards."""
        lines = []
        eff_height = self._calc_effective_height()
        pool_id = f"pool_{self.ticket_id.replace('-', '_')}"
        lane_ids = [f"lane_{self.ticket_id.replace('-', '_')}_{i}" for i in range(4)]

        # 1. Outer Pool (Container with stackLayout)
        pool_val = escape_xml(f"[{self.ticket_id}] {self.title}")
        lines.append(
            f'        <mxCell id="{pool_id}" value="{pool_val}" style="swimlane;html=1;childLayout=stackLayout;resizeParent=1;resizeParentMax=0;startSize={self.pool_header_h};horizontal=1;horizontalStack=1;whiteSpace=wrap;fillColor=#f8f9fa;strokeColor=#333333;fontStyle=1;fontSize=13;fontFamily=Helvetica;fontColor=#000000;" vertex="1" parent="1">\n'
            f'          <mxGeometry x="40" y="40" width="{self.pool_width}" height="{eff_height}" as="geometry" />\n'
            f'        </mxCell>'
        )

        # 2. 4 Child Swimlanes (Containers)
        for i, lname in enumerate(self.lane_names):
            lx = i * self.lane_width
            esc_lname = escape_xml(lname)
            lines.append(
                f'        <mxCell id="{lane_ids[i]}" value="{esc_lname}" style="swimlane;html=1;startSize={self.lane_header_h};strokeColor=#666666;fillColor=#ffffff;fontStyle=1;fontSize=12;fontFamily=Helvetica;fontColor=#111111;collapsible=0;" vertex="1" parent="{pool_id}">\n'
                f'          <mxGeometry x="{lx}" y="{self.pool_header_h}" width="{self.lane_width}" height="{eff_height - self.pool_header_h}" as="geometry" />\n'
                f'        </mxCell>'
            )

        # 3. Nodes placed inside their respective lanes
        for n in self.nodes:
            esc_text = escape_drawio_attr(n.text)
            lane_parent = lane_ids[n.lane_idx]
            actual_y = n.rel_y + self.lane_header_h

            if n.type == 'initial':
                style = "ellipse;fillColor=#000000;strokeColor=none;html=1;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type in ('action', 'process'):
                style = "rounded=1;arcSize=40;whiteSpace=wrap;html=1;fontSize=11.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'call_activity':
                style = "rounded=1;arcSize=40;whiteSpace=wrap;html=1;fontSize=11.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
                # Child rake icon in bottom right
                rake_style = "shape=line;strokeWidth=1.2;strokeColor=#000000;html=1;"
                lines.append(
                    f'        <mxCell id="{n.id}_rake" value="⋔" style="text;html=1;align=center;verticalAlign=middle;fontSize=12;fontColor=#000000;fontStyle=1;" vertex="1" parent="{n.id}">\n'
                    f'          <mxGeometry x="1" y="1" width="16" height="14" relative="1" as="geometry">\n'
                    f'            <mxPoint x="-20" y="-16" as="offset" />\n'
                    f'          </mxGeometry>\n'
                    f'        </mxCell>'
                )
            elif n.type == 'decision':
                style = "rhombus;whiteSpace=wrap;html=1;fontSize=11;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.4;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'merge':
                style = "rhombus;whiteSpace=wrap;html=1;fontSize=10;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type in ('fork', 'join'):
                style = "html=1;shape=rect;fillColor=#000000;strokeColor=none;rounded=0;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'send_signal':
                style = "html=1;shape=mxgraph.infographic.ribbonSimple;notch1=0;notch2=20;align=center;verticalAlign=middle;fontSize=10.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;whiteSpace=wrap;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'accept_event':
                style = "html=1;shape=mxgraph.infographic.ribbonSimple;notch1=20;notch2=0;align=center;verticalAlign=middle;fontSize=10.5;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;strokeWidth=1.3;spacingLeft=14;whiteSpace=wrap;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'time_event':
                style = "shape=hourglass;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontSize=10;fontColor=#000000;fontFamily=Helvetica;strokeWidth=1.3;verticalLabelPosition=bottom;verticalAlign=top;labelBackgroundColor=#ffffff;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'object_node':
                style = "rounded=0;whiteSpace=wrap;html=1;fontSize=11;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;fontColor=#000000;fontStyle=0;strokeWidth=1.3;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
            elif n.type == 'final':
                style = "ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;"
                val = ""
                lines.append(
                    f'        <mxCell id="{n.id}" value="{val}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
                if n.text:
                    lines.append(
                        f'        <mxCell id="{n.id}_lbl" value="{esc_text}" style="text;html=1;align=center;verticalAlign=top;whiteSpace=wrap;rounded=0;fontSize=10;fontColor=#444444;fontStyle=1;" vertex="1" parent="{lane_parent}">\n'
                        f'          <mxGeometry x="{n.rel_x - 30}" y="{actual_y + n.h + 2}" width="{n.w + 60}" height="18" as="geometry" />\n'
                        f'        </mxCell>'
                    )
            elif n.type == 'flow_final':
                style = "ellipse;whiteSpace=wrap;html=1;aspect=fixed;strokeColor=#000000;strokeWidth=1.5;fillColor=#ffffff;fontSize=15;fontStyle=1;fontFamily=Helvetica;fontColor=#000000;verticalAlign=middle;align=center;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="&#10005;" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )
                if n.text:
                    lbl_w = 160
                    lbl_x = n.rel_x - (lbl_w - n.w) / 2
                    lbl_y = actual_y + n.h + 8
                    lines.append(
                        f'        <mxCell id="{n.id}_lbl" value="{esc_text}" style="text;html=1;align=center;verticalAlign=top;whiteSpace=wrap;rounded=0;fontSize=10;fontColor=#444444;fontStyle=1;" vertex="1" parent="{lane_parent}">\n'
                        f'          <mxGeometry x="{lbl_x}" y="{lbl_y}" width="{lbl_w}" height="22" as="geometry" />\n'
                        f'        </mxCell>'
                    )
            else:
                style = "rounded=0;whiteSpace=wrap;html=1;fontSize=11;strokeColor=#000000;fillColor=#ffffff;"
                lines.append(
                    f'        <mxCell id="{n.id}" value="{esc_text}" style="{style}" vertex="1" parent="{lane_parent}">\n'
                    f'          <mxGeometry x="{n.rel_x}" y="{actual_y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                    f'        </mxCell>'
                )

        # 4. Edges connecting nodes with exact ports and explicit orthogonal waypoints
        pos_map = {
            "bottom": "exitX=0.5;exitY=1;exitDx=0;exitDy=0;",
            "top": "exitX=0.5;exitY=0;exitDx=0;exitDy=0;",
            "left": "exitX=0;exitY=0.5;exitDx=0;exitDy=0;",
            "right": "exitX=1;exitY=0.5;exitDx=0;exitDy=0;",
            "bottom_left": "exitX=0.25;exitY=1;exitDx=0;exitDy=0;",
            "bottom_right": "exitX=0.75;exitY=1;exitDx=0;exitDy=0;",
            "top_left": "exitX=0.25;exitY=0;exitDx=0;exitDy=0;",
            "top_right": "exitX=0.75;exitY=0;exitDx=0;exitDy=0;",
        }
        entry_map = {
            "top": "entryX=0.5;entryY=0;entryDx=0;entryDy=0;",
            "bottom": "entryX=0.5;entryY=1;entryDx=0;entryDy=0;",
            "left": "entryX=0;entryY=0.5;entryDx=0;entryDy=0;",
            "right": "entryX=1;entryY=0.5;entryDx=0;entryDy=0;",
            "top_left": "entryX=0.25;entryY=0;entryDx=0;entryDy=0;",
            "top_right": "entryX=0.75;entryY=0;entryDx=0;entryDy=0;",
            "bottom_left": "entryX=0.25;entryY=1;entryDx=0;entryDy=0;",
            "bottom_right": "entryX=0.75;entryY=1;entryDx=0;entryDy=0;",
        }

        for e in self.edges:
            base_style = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=open;endSize=8;strokeColor=#000000;strokeWidth=1.2;fontFamily=Helvetica;fontSize=10.5;fontColor=#000000;labelBackgroundColor=#ffffff;jumpStyle=arc;jumpSize=6;"
            if e.exit_pos:
                if e.exit_pos in pos_map:
                    base_style += pos_map[e.exit_pos]
                elif e.exit_pos.startswith('bottom_'):
                    try:
                        r = float(e.exit_pos[7:])
                        base_style += f"exitX={r};exitY=1;exitDx=0;exitDy=0;"
                    except ValueError:
                        pass
                elif e.exit_pos.startswith('top_'):
                    try:
                        r = float(e.exit_pos[4:])
                        base_style += f"exitX={r};exitY=0;exitDx=0;exitDy=0;"
                    except ValueError:
                        pass
                elif e.exit_pos.startswith('left_'):
                    try:
                        r = float(e.exit_pos[5:])
                        base_style += f"exitX=0;exitY={r};exitDx=0;exitDy=0;"
                    except ValueError:
                        pass
                elif e.exit_pos.startswith('right_'):
                    try:
                        r = float(e.exit_pos[6:])
                        base_style += f"exitX=1;exitY={r};exitDx=0;exitDy=0;"
                    except ValueError:
                        pass
            if e.entry_pos:
                if e.entry_pos in entry_map:
                    base_style += entry_map[e.entry_pos]
                elif e.entry_pos.startswith('top_'):
                    try:
                        r = float(e.entry_pos[4:])
                        base_style += f"entryX={r};entryY=0;entryDx=0;entryDy=0;"
                    except ValueError:
                        pass
                elif e.entry_pos.startswith('bottom_'):
                    try:
                        r = float(e.entry_pos[7:])
                        base_style += f"entryX={r};entryY=1;entryDx=0;entryDy=0;"
                    except ValueError:
                        pass
                elif e.entry_pos.startswith('left_'):
                    try:
                        r = float(e.entry_pos[5:])
                        base_style += f"entryX=0;entryY={r};entryDx=0;entryDy=0;"
                    except ValueError:
                        pass
                elif e.entry_pos.startswith('right_'):
                    try:
                        r = float(e.entry_pos[6:])
                        base_style += f"entryX=1;entryY={r};entryDx=0;entryDy=0;"
                    except ValueError:
                        pass

            val_attr = f' value="{escape_xml(e.label)}"' if e.label else ""
            p1, p2, waypoints = self._calc_edge_waypoints(e)

            wp_elements = []
            if waypoints:
                pts_str = "\n".join([f'                <mxPoint x="{round(wp[0], 1)}" y="{round(wp[1], 1)}" />' for wp in waypoints])
                wp_elements.append(f'              <Array as="points">\n{pts_str}\n              </Array>')

            lbl_element = '              <mxPoint as="offset" />\n' if e.label else ""
            wp_block = "\n".join(wp_elements)
            if wp_block:
                wp_block = "\n" + wp_block

            lines.append(
                f'        <mxCell id="{e.id}"{val_attr} style="{base_style}" edge="1" parent="1" source="{e.source}" target="{e.target}">\n'
                f'          <mxGeometry relative="1" as="geometry">\n'
                f'{lbl_element}{wp_block}\n'
                f'          </mxGeometry>\n'
                f'        </mxCell>'
            )

        joined_cells = "\n".join(lines)
        return (
            f'  <diagram id="diag_{self.ticket_id.replace("-", "_")}" name="{escape_xml(self.ticket_id)}">\n'
            f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.pool_width + 80}" pageHeight="{eff_height + 80}" math="0" shadow="0">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{joined_cells}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>'
        )

    def to_standalone_xml(self) -> str:
        diag = self.to_diagram_xml()
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Antigravity" version="24.7.5">\n'
            f'{diag}\n'
            '</mxfile>'
        )

    def to_svg(self) -> str:
        """Renders standalone SVG visualization with full UML 2.0 Activity symbols."""
        eff_height = self._calc_effective_height()
        total_w = self.pool_width + 80
        total_h = eff_height + 80
        ox = 40
        oy = 40

        svg_parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif;">',
            '<defs>',
            '  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">',
            '    <path d="M 1.5 1.5 L 8 5 L 1.5 8.5" fill="none" stroke="#000000" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" />',
            '  </marker>',
            '</defs>',
        ]

        # 1. Pool Header & Background
        svg_parts.append(f'<rect x="{ox}" y="{oy}" width="{self.pool_width}" height="{eff_height}" fill="#ffffff" stroke="#333333" stroke-width="1.5" />')
        svg_parts.append(f'<rect x="{ox}" y="{oy}" width="{self.pool_width}" height="{self.pool_header_h}" fill="#f1f3f4" stroke="#333333" stroke-width="1.5" />')
        svg_parts.append(
            f'<text x="{ox + self.pool_width/2}" y="{oy + 21}" font-size="14" font-weight="bold" fill="#202124" text-anchor="middle">[{escape_xml(self.ticket_id)}] {escape_xml(self.title)}</text>'
        )

        # 2. 4 Lanes
        lane_oy = oy + self.pool_header_h
        for i, lname in enumerate(self.lane_names):
            lx = ox + i * self.lane_width
            if i > 0:
                svg_parts.append(f'<line x1="{lx}" y1="{lane_oy}" x2="{lx}" y2="{oy + eff_height}" stroke="#d0d7de" stroke-width="1.2" stroke-dasharray="4,4" />')
            svg_parts.append(f'<rect x="{lx}" y="{lane_oy}" width="{self.lane_width}" height="{self.lane_header_h}" fill="#f8f9fa" stroke="#666666" stroke-width="1" />')
            svg_parts.append(
                f'<text x="{lx + self.lane_width/2}" y="{lane_oy + 18}" font-size="11.5" font-weight="bold" fill="#3c4043" text-anchor="middle">{escape_xml(lname)}</text>'
            )

        def get_abs_rect(n: SwimlaneNode) -> Tuple[float, float, float, float]:
            ax = ox + (n.lane_idx * self.lane_width) + n.rel_x
            ay = lane_oy + self.lane_header_h + n.rel_y
            return (ax, ay, n.w, n.h)

        def get_point(n: SwimlaneNode, pos: str) -> Tuple[float, float]:
            ax, ay, w, h = get_abs_rect(n)
            if pos == 'top':
                return (ax + w / 2, ay)
            elif pos == 'bottom':
                return (ax + w / 2, ay + h)
            elif pos == 'left':
                return (ax, ay + h / 2)
            elif pos == 'right':
                return (ax + w, ay + h / 2)
            elif pos == 'bottom_left':
                return (ax + w * 0.25, ay + h)
            elif pos == 'bottom_right':
                return (ax + w * 0.75, ay + h)
            elif pos == 'top_left':
                return (ax + w * 0.25, ay)
            elif pos == 'top_right':
                return (ax + w * 0.75, ay)
            return (ax + w / 2, ay + h / 2)

        # 3. Draw Edges (Anti-Divider Collision Routing matching explicit Draw.io waypoints)
        for e in self.edges:
            sn = self.node_map[e.source]
            tn = self.node_map[e.target]
            p1, p2, waypoints = self._calc_edge_waypoints(e)

            d_pts = [f"M {p1[0]} {p1[1]}"]
            for wp in waypoints:
                d_pts.append(f"L {wp[0]} {wp[1]}")
            d_pts.append(f"L {p2[0]} {p2[1]}")
            path_d = " ".join(d_pts)

            if len(waypoints) == 0:
                lbl_w = len(e.label) * 7.5 + 10 if e.label else 0
                label_x = p1[0] + lbl_w / 2 + 6
                label_y = (p1[1] + p2[1]) / 2
            elif len(waypoints) == 1:
                lbl_w = len(e.label) * 7.5 + 10 if e.label else 0
                label_x = (p1[0] + waypoints[0][0]) / 2
                label_y = p1[1] - 12
            else:
                lbl_w = len(e.label) * 7.5 + 10 if e.label else 0
                label_x = (waypoints[0][0] + waypoints[1][0]) / 2
                label_y = waypoints[0][1] - 12

            svg_parts.append(f'<path d="{path_d}" fill="none" stroke="#222222" stroke-width="1.3" marker-end="url(#arrow)" />')
            if e.label:
                lbl_w = len(e.label) * 7.5 + 10
                svg_parts.append(f'<rect x="{label_x - lbl_w/2}" y="{label_y - 8}" width="{lbl_w}" height="16" fill="#ffffff" stroke="#999999" stroke-width="0.8" rx="3" />')
                svg_parts.append(f'<text x="{label_x}" y="{label_y + 4}" font-size="10" font-weight="bold" fill="#000000" text-anchor="middle">{escape_xml(e.label)}</text>')

        # 4. Draw Nodes
        for n in self.nodes:
            ax, ay, w, h = get_abs_rect(n)
            cx = ax + w / 2
            cy = ay + h / 2

            if n.type == 'initial':
                r = w / 2
                svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#000000" />')

            elif n.type in ('action', 'process'):
                svg_parts.append(f'<rect x="{ax}" y="{ay}" width="{w}" height="{h}" fill="#ffffff" stroke="#000000" stroke-width="1.3" rx="16" ry="16" />')
                lines_txt = n.text.split('\n')
                total_lines = len(lines_txt)
                start_y = cy - ((total_lines - 1) * 14) / 2 + 4
                for idx, line in enumerate(lines_txt):
                    svg_parts.append(f'<text x="{cx}" y="{start_y + idx * 14}" font-size="10.5" fill="#111111" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type == 'call_activity':
                svg_parts.append(f'<rect x="{ax}" y="{ay}" width="{w}" height="{h}" fill="#ffffff" stroke="#000000" stroke-width="1.3" rx="16" ry="16" />')
                # Rake icon in bottom-right corner: inverted pitchfork / rake ⋔
                rx = ax + w - 20
                ry = ay + h - 14
                svg_parts.append(f'<path d="M {rx} {ry} v 8 M {rx} {ry + 4} h 10 M {rx + 5} {ry + 4} v 4 M {rx + 10} {ry + 4} v 4" stroke="#000000" stroke-width="1.2" fill="none" />')
                lines_txt = n.text.split('\n')
                total_lines = len(lines_txt)
                start_y = cy - ((total_lines - 1) * 14) / 2 + 4
                for idx, line in enumerate(lines_txt):
                    svg_parts.append(f'<text x="{cx}" y="{start_y + idx * 14}" font-size="10.5" fill="#111111" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type in ('decision', 'merge'):
                pts = f"{cx},{ay} {ax + w},{cy} {cx},{ay + h} {ax},{cy}"
                svg_parts.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
                if n.text:
                    lines_txt = n.text.split('\n')
                    total_lines = len(lines_txt)
                    start_y = cy - ((total_lines - 1) * 12) / 2 + 4
                    for idx, line in enumerate(lines_txt):
                        svg_parts.append(f'<text x="{cx}" y="{start_y + idx * 12}" font-size="9.5" fill="#111111" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type in ('fork', 'join'):
                svg_parts.append(f'<rect x="{ax}" y="{ay}" width="{w}" height="{h}" fill="#000000" rx="2" ry="2" />')

            elif n.type == 'send_signal':
                pts = f"{ax},{ay} {ax + w - 16},{ay} {ax + w},{cy} {ax + w - 16},{ay + h} {ax},{ay + h}"
                svg_parts.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
                lines_txt = n.text.split('\n')
                total_lines = len(lines_txt)
                start_y = cy - ((total_lines - 1) * 13) / 2 + 4
                for idx, line in enumerate(lines_txt):
                    svg_parts.append(f'<text x="{cx - 6}" y="{start_y + idx * 13}" font-size="10.5" fill="#111111" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type == 'accept_event':
                pts = f"{ax},{ay} {ax + w},{ay} {ax + w},{ay + h} {ax},{ay + h} {ax + 16},{cy}"
                svg_parts.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
                lines_txt = n.text.split('\n')
                total_lines = len(lines_txt)
                start_y = cy - ((total_lines - 1) * 13) / 2 + 4
                for idx, line in enumerate(lines_txt):
                    svg_parts.append(f'<text x="{cx + 6}" y="{start_y + idx * 13}" font-size="10.5" fill="#111111" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type == 'time_event':
                # Hourglass shape
                pts = f"{cx - 14},{ay + 4} {cx + 14},{ay + 4} {cx},{cy} {cx + 14},{ay + h - 4} {cx - 14},{ay + h - 4} {cx},{cy}"
                svg_parts.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
                svg_parts.append(f'<line x1="{cx - 16}" y1="{ay + 4}" x2="{cx + 16}" y2="{ay + 4}" stroke="#000000" stroke-width="1.5" />')
                svg_parts.append(f'<line x1="{cx - 16}" y1="{ay + h - 4}" x2="{cx + 16}" y2="{ay + h - 4}" stroke="#000000" stroke-width="1.5" />')
                if n.text:
                    svg_parts.append(f'<text x="{cx}" y="{ay + h + 14}" font-size="10" font-weight="bold" fill="#222222" text-anchor="middle">{escape_xml(n.text)}</text>')

            elif n.type == 'object_node':
                svg_parts.append(f'<rect x="{ax}" y="{ay}" width="{w}" height="{h}" fill="#ffffff" stroke="#000000" stroke-width="1.3" rx="0" ry="0" />')
                lines_txt = n.text.split('\n')
                total_lines = len(lines_txt)
                start_y = cy - ((total_lines - 1) * 13) / 2 + 4
                for idx, line in enumerate(lines_txt):
                    svg_parts.append(f'<text x="{cx}" y="{start_y + idx * 13}" font-size="10" font-weight="bold" fill="#222222" text-anchor="middle">{escape_xml(line)}</text>')

            elif n.type == 'final':
                outer_r = w / 2
                inner_r = max(4.0, outer_r - 5.0)
                svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{outer_r}" fill="#ffffff" stroke="#000000" stroke-width="1.6" />')
                svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{inner_r}" fill="#000000" stroke="none" />')
                if n.text:
                    svg_parts.append(f'<text x="{cx}" y="{ay + h + 14}" font-size="10" font-weight="bold" fill="#444444" text-anchor="middle">{escape_xml(n.text)}</text>')

            elif n.type == 'flow_final':
                outer_r = w / 2
                svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="{outer_r}" fill="#ffffff" stroke="#000000" stroke-width="1.5" />')
                # Draw internal X
                d_offset = outer_r * 0.55
                svg_parts.append(f'<line x1="{cx - d_offset}" y1="{cy - d_offset}" x2="{cx + d_offset}" y2="{cy + d_offset}" stroke="#000000" stroke-width="1.5" />')
                svg_parts.append(f'<line x1="{cx + d_offset}" y1="{cy - d_offset}" x2="{cx - d_offset}" y2="{cy + d_offset}" stroke="#000000" stroke-width="1.5" />')
                if n.text:
                    svg_parts.append(f'<text x="{cx}" y="{ay + h + 14}" font-size="10" font-weight="bold" fill="#444444" text-anchor="middle">{escape_xml(n.text)}</text>')

        svg_parts.append('</svg>')
        return "\n".join(svg_parts)

    def save(self, out_dir: str, file_prefix: str) -> Tuple[str, str]:
        os.makedirs(out_dir, exist_ok=True)
        img_dir = os.path.join(out_dir, "images")
        os.makedirs(img_dir, exist_ok=True)

        xml_content = self.to_standalone_xml()
        svg_content = self.to_svg()

        drawio_path = os.path.join(out_dir, f"{file_prefix}.drawio")
        svg_path = os.path.join(img_dir, f"{file_prefix}.svg")

        with open(drawio_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_content)

        # Validate XML
        ET.fromstring(xml_content)
        return drawio_path, svg_path

def build_master_swimlane_drawio(diagrams: List[SwimlaneDiagram], output_path: str):
    """Combines all 14 swimlane diagram pages into one master Draw.io file."""
    pages = [d.to_diagram_xml() for d in diagrams]
    master_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<mxfile host="app.diagrams.net" modified="2026-09-24T00:00:00.000Z" agent="Antigravity" version="24.7.5">\n'
        + "\n".join(pages) + "\n"
        '</mxfile>'
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(master_xml)
    ET.fromstring(master_xml)
