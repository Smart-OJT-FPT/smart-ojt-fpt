#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reusable Draw.io and SVG Flowchart Generator.
Strictly adheres to Minimalist Black & White Orthogonal style.
Used by the 'flowchart' skill.
"""

import os
import html
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional, Tuple

def escape_xml(s: str) -> str:
    """Safely escapes text for Draw.io XML attributes and SVG text nodes."""
    if not s:
        return ""
    return html.escape(str(s)).replace('"', '&quot;').replace("'", "&#x27;")

class Node:
    def __init__(self, nid: str, ntype: str, text: str, x: float, y: float, w: float, h: float):
        self.id = nid
        self.type = ntype  # 'title', 'terminator', 'process', 'decision'
        self.text = text
        self.x = x
        self.y = y
        self.w = w
        self.h = h

class Edge:
    def __init__(self, eid: str, source: str, target: str, label: Optional[str] = None,
                 exit_pos: Optional[str] = None, entry_pos: Optional[str] = None):
        self.id = eid
        self.source = source
        self.target = target
        self.label = label
        self.exit_pos = exit_pos
        self.entry_pos = entry_pos

class DrawioDiagram:
    """Represents a single flowchart diagram page."""
    def __init__(self, name: str, title_text: str, width: int = 850, height: int = 1100):
        self.name = name
        self.title_text = title_text
        self.width = width
        self.height = height
        self.nodes: List[Node] = []
        self.edges: List[Edge] = []
        self.node_map: Dict[str, Node] = {}
        self.cell_id = 2

    def _next_id(self) -> str:
        cid = f"node_{self.cell_id}"
        self.cell_id += 1
        return cid

    def add_title(self, text: str, x: float = 225, y: float = 20, w: float = 400, h: float = 30) -> str:
        cid = self._next_id()
        n = Node(cid, 'title', text, x, y, w, h)
        self.nodes.append(n)
        self.node_map[cid] = n
        return cid

    def add_terminator(self, text: str, x: float = 375, y: float = 60, w: float = 100, h: float = 40) -> str:
        cid = self._next_id()
        n = Node(cid, 'terminator', text, x, y, w, h)
        self.nodes.append(n)
        self.node_map[cid] = n
        return cid

    def add_process(self, text: str, x: float = 325, y: float = 130, w: float = 200, h: float = 50) -> str:
        cid = self._next_id()
        n = Node(cid, 'process', text, x, y, w, h)
        self.nodes.append(n)
        self.node_map[cid] = n
        return cid

    def add_decision(self, text: str, x: float = 345, y: float = 210, w: float = 160, h: float = 70) -> str:
        cid = self._next_id()
        n = Node(cid, 'decision', text, x, y, w, h)
        self.nodes.append(n)
        self.node_map[cid] = n
        return cid

    def add_edge(self, source: str, target: str, label: Optional[str] = None,
                 exit_pos: Optional[str] = None, entry_pos: Optional[str] = None) -> str:
        cid = self._next_id()
        e = Edge(cid, source, target, label, exit_pos, entry_pos)
        self.edges.append(e)
        return cid

    def to_diagram_xml(self) -> str:
        """Returns the inner <diagram> XML for this page."""
        cells_xml = []
        pos_map = {
            "bottom": "exitX=0.5;exitY=1;exitDx=0;exitDy=0;",
            "top": "exitX=0.5;exitY=0;exitDx=0;exitDy=0;",
            "left": "exitX=0;exitY=0.5;exitDx=0;exitDy=0;",
            "right": "exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
        }
        entry_map = {
            "top": "entryX=0.5;entryY=0;entryDx=0;entryDy=0;",
            "bottom": "entryX=0.5;entryY=1;entryDx=0;entryDy=0;",
            "left": "entryX=0;entryY=0.5;entryDx=0;entryDy=0;",
            "right": "entryX=1;entryY=0.5;entryDx=0;entryDy=0;"
        }

        # Vertices
        for n in self.nodes:
            escaped_val = escape_xml(n.text)
            if n.type == 'title':
                style = "text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontFamily=Helvetica;"
            elif n.type == 'terminator':
                style = "ellipse;whiteSpace=wrap;html=1;fontSize=13;fontStyle=1;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;"
            elif n.type == 'process':
                style = "rounded=0;whiteSpace=wrap;html=1;fontSize=12;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;"
            elif n.type == 'decision':
                style = "rhombus;whiteSpace=wrap;html=1;fontSize=12;strokeColor=#000000;fillColor=#ffffff;fontFamily=Helvetica;"
            else:
                style = "rounded=0;whiteSpace=wrap;html=1;fontSize=12;strokeColor=#000000;fillColor=#ffffff;"

            cells_xml.append(
                f'        <mxCell id="{n.id}" value="{escaped_val}" style="{style}" vertex="1" parent="1">\n'
                f'          <mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry" />\n'
                f'        </mxCell>'
            )

        # Edges
        for e in self.edges:
            base_style = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;strokeWidth=1;fontFamily=Helvetica;"
            if e.exit_pos and e.exit_pos in pos_map:
                base_style += pos_map[e.exit_pos]
            if e.entry_pos and e.entry_pos in entry_map:
                base_style += entry_map[e.entry_pos]

            val_attr = f' value="{escape_xml(e.label)}"' if e.label else ""
            lbl_geom = '<mxGeometry relative="1" as="geometry"><mxPoint as="offset" /></mxGeometry>' if e.label else ""

            cells_xml.append(
                f'        <mxCell id="{e.id}"{val_attr} style="{base_style}" edge="1" parent="1" source="{e.source}" target="{e.target}">\n'
                f'          <mxGeometry relative="1" as="geometry">\n'
                f'            {lbl_geom}\n'
                f'          </mxGeometry>\n'
                f'        </mxCell>'
            )

        joined_cells = "\n".join(cells_xml)
        return (
            f'  <diagram id="diag_{self.name.replace(" ", "_")}" name="{escape_xml(self.name)}">\n'
            f'    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{joined_cells}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>'
        )

    def to_standalone_xml(self) -> str:
        """Returns a standalone, importable Draw.io (.drawio) XML file string."""
        diag = self.to_diagram_xml()
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<mxfile host="app.diagrams.net" modified="2026-09-19T17:15:00.000Z" agent="Antigravity" version="24.7.5">\n'
            f'{diag}\n'
            '</mxfile>'
        )

    def to_svg(self) -> str:
        """Renders the flowchart to high-fidelity standalone SVG with zero external dependencies."""
        max_x = max((n.x + n.w for n in self.nodes), default=800) + 50
        max_y = max((n.y + n.h for n in self.nodes), default=1000) + 50
        view_w = int(max(self.width, max_x))
        view_h = int(max(self.height, max_y))

        svg_parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {view_w} {view_h}" width="{view_w}" height="{view_h}" style="background-color: #ffffff;">',
            '<defs>',
            '  <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
            '    <path d="M 0 0 L 10 5 L 0 10 z" fill="#000000" />',
            '  </marker>',
            '</defs>',
        ]

        def get_point(n: Node, pos: Optional[str]) -> Tuple[float, float]:
            if pos == 'top':
                return (n.x + n.w / 2, n.y)
            elif pos == 'bottom':
                return (n.x + n.w / 2, n.y + n.h)
            elif pos == 'left':
                return (n.x, n.y + n.h / 2)
            elif pos == 'right':
                return (n.x + n.w, n.y + n.h / 2)
            return (n.x + n.w / 2, n.y + n.h / 2)

        # Edges
        for e in self.edges:
            sn = self.node_map[e.source]
            tn = self.node_map[e.target]
            p1 = get_point(sn, e.exit_pos or 'bottom')
            p2 = get_point(tn, e.entry_pos or 'top')

            label_x, label_y = 0.0, 0.0
            if abs(p1[0] - p2[0]) < 2:  # Pure vertical
                path_d = f"M {p1[0]} {p1[1]} L {p2[0]} {p2[1]}"
                label_x, label_y = p1[0] + 12, (p1[1] + p2[1]) / 2
            elif p1[1] < p2[1]:  # Downward orthogonal
                if e.exit_pos in ['left', 'right']:
                    path_d = f"M {p1[0]} {p1[1]} L {p2[0]} {p1[1]} L {p2[0]} {p2[1]}"
                    label_x, label_y = (p1[0] + p2[0]) / 2, p1[1] - 8
                else:
                    mid_y = (p1[1] + p2[1]) / 2
                    path_d = f"M {p1[0]} {p1[1]} L {p1[0]} {mid_y} L {p2[0]} {mid_y} L {p2[0]} {p2[1]}"
                    label_x, label_y = p1[0] + 12, (p1[1] + mid_y) / 2
            else:  # Loop back upwards
                if e.exit_pos == 'top':
                    mid_y = min(p1[1], p2[1]) - 30
                    path_d = f"M {p1[0]} {p1[1]} L {p1[0]} {mid_y} L {p2[0]} {mid_y} L {p2[0]} {p2[1]}"
                else:
                    side_x = min(p1[0], p2[0]) - 50 if e.exit_pos == 'left' else max(p1[0], p2[0]) + 50
                    path_d = f"M {p1[0]} {p1[1]} L {side_x} {p1[1]} L {side_x} {p2[1]} L {p2[0]} {p2[1]}"
                label_x, label_y = p1[0] + 12, p1[1] - 8

            svg_parts.append(f'<path d="{path_d}" fill="none" stroke="#000000" stroke-width="1.3" marker-end="url(#arrow)" />')
            if e.label:
                svg_parts.append(
                    f'<rect x="{label_x-16}" y="{label_y-10}" width="32" height="18" fill="#ffffff" stroke="none" />'
                    f'<text x="{label_x}" y="{label_y+4}" font-family="Helvetica, Arial, sans-serif" font-size="11" font-weight="bold" fill="#000000" text-anchor="middle">{escape_xml(e.label)}</text>'
                )

        # Nodes
        for n in self.nodes:
            if n.type == 'title':
                svg_parts.append(
                    f'<text x="{n.x + n.w/2}" y="{n.y + 20}" font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="bold" fill="#000000" text-anchor="middle">{escape_xml(n.text)}</text>'
                )
            elif n.type == 'terminator':
                rx = n.w / 2
                ry = n.h / 2
                cx = n.x + rx
                cy = n.y + ry
                svg_parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#ffffff" stroke="#000000" stroke-width="1.5" />')
                svg_parts.append(f'<text x="{cx}" y="{cy + 5}" font-family="Helvetica, Arial, sans-serif" font-size="13" font-weight="bold" fill="#000000" text-anchor="middle">{escape_xml(n.text)}</text>')
            elif n.type == 'process':
                svg_parts.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" fill="#ffffff" stroke="#000000" stroke-width="1.2" />')
                words = n.text.split('\n')
                total_lines = len(words)
                start_y = n.y + (n.h - (total_lines - 1) * 16) / 2 + 4
                for idx, line in enumerate(words):
                    svg_parts.append(f'<text x="{n.x + n.w/2}" y="{start_y + idx * 16}" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#000000" text-anchor="middle">{escape_xml(line)}</text>')
            elif n.type == 'decision':
                cx = n.x + n.w / 2
                cy = n.y + n.h / 2
                pts = f"{cx},{n.y} {n.x + n.w},{cy} {cx},{n.y + n.h} {n.x},{cy}"
                svg_parts.append(f'<polygon points="{pts}" fill="#ffffff" stroke="#000000" stroke-width="1.2" />')
                words = n.text.split('\n')
                total_lines = len(words)
                start_y = cy - ((total_lines - 1) * 14) / 2 + 4
                for idx, line in enumerate(words):
                    svg_parts.append(f'<text x="{cx}" y="{start_y + idx * 14}" font-family="Helvetica, Arial, sans-serif" font-size="11.5" fill="#000000" text-anchor="middle">{escape_xml(line)}</text>')

        svg_parts.append('</svg>')
        return "\n".join(svg_parts)

    def save(self, out_dir: str, file_prefix: str) -> Tuple[str, str]:
        """Saves both .drawio and .svg files and verifies XML syntax."""
        os.makedirs(out_dir, exist_ok=True)
        xml_content = self.to_standalone_xml()
        svg_content = self.to_svg()

        drawio_path = os.path.join(out_dir, f"{file_prefix}.drawio")
        svg_path = os.path.join(out_dir, f"{file_prefix}.svg")

        with open(drawio_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_content)

        # Validate XML
        ET.fromstring(xml_content)
        return drawio_path, svg_path

def build_master_drawio(diagrams: List[DrawioDiagram], output_path: str):
    """Combines multiple diagrams into a single multi-page master Draw.io file."""
    pages = [d.to_diagram_xml() for d in diagrams]
    master_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<mxfile host="app.diagrams.net" modified="2026-09-19T17:15:00.000Z" agent="Antigravity" version="24.7.5">\n'
        + "\n".join(pages) + "\n"
        '</mxfile>'
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(master_xml)
    ET.fromstring(master_xml)
