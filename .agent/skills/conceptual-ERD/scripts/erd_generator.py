#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reusable Draw.io and SVG Conceptual ERD Generator.
Strictly adheres to Minimalist Black & White Pure Crow's Foot Notation.
Used by the 'conceptual-ERD' skill.
"""

import os
import html
import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional, Tuple

def escape_xml(s: str) -> str:
    """Safely escapes text for Draw.io XML attributes and SVG text nodes."""
    if not s:
        return ""
    return html.escape(str(s)).replace('"', '&quot;').replace("'", "&#x27;")

class Entity:
    def __init__(self, eid: str, name: str, x: float, y: float, w: float = 90, h: float = 38):
        self.id = eid
        self.name = name
        self.x = x
        self.y = y
        self.w = w
        self.h = h

class RelationshipEdge:
    def __init__(self, eid: str, source: str, target: str,
                 start_arrow: str = "ERmandOne", end_arrow: str = "ERzeroToMany",
                 exit_pos: Optional[str] = None, entry_pos: Optional[str] = None,
                 label: Optional[str] = None,
                 waypoints: Optional[List[Tuple[float, float]]] = None):
        self.id = eid
        self.source = source
        self.target = target
        self.start_arrow = start_arrow
        self.end_arrow = end_arrow
        self.exit_pos = exit_pos
        self.entry_pos = entry_pos
        self.label = label
        self.waypoints = waypoints or []

class ErdDiagram:
    """Represents a Conceptual ERD Diagram in Pure Crow's Foot Notation."""
    def __init__(self, name: str = "Conceptual_ERD", width: int = 1400, height: int = 700):
        self.name = name
        self.width = width
        self.height = height
        self.entities: List[Entity] = []
        self.edges: List[RelationshipEdge] = []
        self.entity_map: Dict[str, Entity] = {}
        self.cell_id = 2

    def _next_id(self, prefix: str = "ent") -> str:
        cid = f"{prefix}_{self.cell_id}"
        self.cell_id += 1
        return cid

    def add_entity(self, name: str, x: float, y: float, w: float = 90, h: float = 38, eid: Optional[str] = None) -> str:
        cid = eid or self._next_id("ent")
        e = Entity(cid, name, x, y, w, h)
        self.entities.append(e)
        self.entity_map[cid] = e
        return cid

    def add_relationship(self, source: str, target: str,
                         start_arrow: str = "ERmandOne", end_arrow: str = "ERzeroToMany",
                         exit_pos: Optional[str] = None, entry_pos: Optional[str] = None,
                         label: Optional[str] = None, eid: Optional[str] = None,
                         waypoints: Optional[List[Tuple[float, float]]] = None) -> str:
        cid = eid or self._next_id("edge")
        edge = RelationshipEdge(cid, source, target, start_arrow, end_arrow, exit_pos, entry_pos, label, waypoints)
        self.edges.append(edge)
        return cid

    def to_diagram_xml(self) -> str:
        """Returns the inner <diagram> XML for Draw.io."""
        cells_xml = []
        pos_map = {
            "bottom": "exitX=0.5;exitY=1;exitDx=0;exitDy=0;",
            "top": "exitX=0.5;exitY=0;exitDx=0;exitDy=0;",
            "left": "exitX=0;exitY=0.5;exitDx=0;exitDy=0;",
            "right": "exitX=1;exitY=0.5;exitDx=0;exitDy=0;",
            "bottom_left": "exitX=0.2;exitY=1;exitDx=0;exitDy=0;",
            "bottom_right": "exitX=0.8;exitY=1;exitDx=0;exitDy=0;",
        }
        entry_map = {
            "top": "entryX=0.5;entryY=0;entryDx=0;entryDy=0;",
            "bottom": "entryX=0.5;entryY=1;entryDx=0;entryDy=0;",
            "left": "entryX=0;entryY=0.5;entryDx=0;entryDy=0;",
            "right": "entryX=1;entryY=0.5;entryDx=0;entryDy=0;",
            "right_top": "entryX=1;entryY=0.3;entryDx=0;entryDy=0;",
            "right_bottom": "entryX=1;entryY=0.7;entryDx=0;entryDy=0;",
        }

        # Entities (Rectangles)
        style_ent = "rounded=0;whiteSpace=wrap;html=1;fontSize=12;fontStyle=1;fontFamily=Helvetica;strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;"
        for ent in self.entities:
            escaped_val = escape_xml(ent.name)
            cells_xml.append(
                f'        <mxCell id="{ent.id}" value="{escaped_val}" style="{style_ent}" vertex="1" parent="1">\n'
                f'          <mxGeometry x="{ent.x}" y="{ent.y}" width="{ent.w}" height="{ent.h}" as="geometry" />\n'
                f'        </mxCell>'
            )

        # Edges (Direct Orthogonal Crow's Foot)
        base_edge = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;strokeWidth=1.3;fontFamily=Helvetica;"
        for ed in self.edges:
            style = f"{base_edge}startArrow={ed.start_arrow};endArrow={ed.end_arrow};"
            if ed.exit_pos:
                style += pos_map.get(ed.exit_pos, ed.exit_pos)
            if ed.entry_pos:
                style += entry_map.get(ed.entry_pos, ed.entry_pos)

            val_attr = f' value="{escape_xml(ed.label)}"' if ed.label else ""
            lbl_geom = '<mxPoint as="offset" />' if ed.label else ""

            pts_xml = ""
            if ed.waypoints:
                pts_lines = "\n".join(f'              <mxPoint x="{wp[0]}" y="{wp[1]}" />' for wp in ed.waypoints)
                pts_xml = f'\n            <Array as="points">\n{pts_lines}\n            </Array>'

            inner_geom = f"{lbl_geom}{pts_xml}"
            if inner_geom:
                geom_tag = f'<mxGeometry relative="1" as="geometry">\n            {inner_geom}\n          </mxGeometry>'
            else:
                geom_tag = '<mxGeometry relative="1" as="geometry" />'

            cells_xml.append(
                f'        <mxCell id="{ed.id}"{val_attr} style="{style}" edge="1" parent="1" source="{ed.source}" target="{ed.target}">\n'
                f'          {geom_tag}\n'
                f'        </mxCell>'
            )

        joined_cells = "\n".join(cells_xml)
        return (
            f'  <diagram id="diag_{self.name.replace(" ", "_")}" name="{escape_xml(self.name)}">\n'
            f'    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">\n'
            f'      <root>\n'
            f'        <mxCell id="0" />\n'
            f'        <mxCell id="1" parent="0" />\n'
            f'{joined_cells}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>'
        )

    def to_standalone_xml(self) -> str:
        """Returns a standalone, importable Draw.io (.drawio) XML string."""
        diag = self.to_diagram_xml()
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<mxfile host="app.diagrams.net" modified="2026-09-20T23:30:00.000Z" agent="Antigravity" version="24.7.5">\n'
            f'{diag}\n'
            '</mxfile>'
        )

    def to_svg(self) -> str:
        """Renders the diagram to high-fidelity standalone SVG with accurate Crow's Foot markers."""
        max_x = max((e.x + e.w for e in self.entities), default=1200) + 80
        max_y = max((e.y + e.h for e in self.entities), default=600) + 60
        view_w = int(max(self.width, max_x))
        view_h = int(max(self.height, max_y))

        svg_parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {view_w} {view_h}" width="{view_w}" height="{view_h}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif;">',
            '<defs>',
            '''
            <!-- Mandatory One (||) -->
            <marker id="ERmandOne_end" viewBox="0 0 20 20" refX="17" refY="10" markerWidth="14" markerHeight="14" orient="auto">
                <line x1="10" y1="2" x2="10" y2="18" stroke="#000000" stroke-width="1.8" />
                <line x1="16" y1="2" x2="16" y2="18" stroke="#000000" stroke-width="1.8" />
            </marker>
            <marker id="ERmandOne_start" viewBox="0 0 20 20" refX="3" refY="10" markerWidth="14" markerHeight="14" orient="auto-start-reverse">
                <line x1="10" y1="2" x2="10" y2="18" stroke="#000000" stroke-width="1.8" />
                <line x1="4" y1="2" x2="4" y2="18" stroke="#000000" stroke-width="1.8" />
            </marker>

            <!-- Zero to Many (O<) -->
            <marker id="ERzeroToMany_end" viewBox="0 0 24 20" refX="23" refY="10" markerWidth="16" markerHeight="14" orient="auto">
                <circle cx="6" cy="10" r="4" fill="#ffffff" stroke="#000000" stroke-width="1.5" />
                <path d="M 23 2 L 13 10 L 23 18" fill="none" stroke="#000000" stroke-width="1.8" />
                <line x1="13" y1="10" x2="23" y2="10" stroke="#000000" stroke-width="1.8" />
            </marker>
            <marker id="ERzeroToMany_start" viewBox="0 0 24 20" refX="1" refY="10" markerWidth="16" markerHeight="14" orient="auto-start-reverse">
                <circle cx="18" cy="10" r="4" fill="#ffffff" stroke="#000000" stroke-width="1.5" />
                <path d="M 1 2 L 11 10 L 1 18" fill="none" stroke="#000000" stroke-width="1.8" />
                <line x1="1" y1="10" x2="11" y2="10" stroke="#000000" stroke-width="1.8" />
            </marker>

            <!-- One to Many (|<) -->
            <marker id="ERoneToMany_end" viewBox="0 0 24 20" refX="23" refY="10" markerWidth="16" markerHeight="14" orient="auto">
                <line x1="6" y1="3" x2="6" y2="17" stroke="#000000" stroke-width="1.8" />
                <path d="M 23 2 L 13 10 L 23 18" fill="none" stroke="#000000" stroke-width="1.8" />
                <line x1="13" y1="10" x2="23" y2="10" stroke="#000000" stroke-width="1.8" />
            </marker>
            <marker id="ERoneToMany_start" viewBox="0 0 24 20" refX="1" refY="10" markerWidth="16" markerHeight="14" orient="auto-start-reverse">
                <line x1="18" y1="3" x2="18" y2="17" stroke="#000000" stroke-width="1.8" />
                <path d="M 1 2 L 11 10 L 1 18" fill="none" stroke="#000000" stroke-width="1.8" />
                <line x1="1" y1="10" x2="11" y2="10" stroke="#000000" stroke-width="1.8" />
            </marker>

            <!-- Zero to One (O|) -->
            <marker id="ERzeroToOne_end" viewBox="0 0 20 20" refX="17" refY="10" markerWidth="14" markerHeight="14" orient="auto">
                <circle cx="6" cy="10" r="4" fill="#ffffff" stroke="#000000" stroke-width="1.5" />
                <line x1="16" y1="2" x2="16" y2="18" stroke="#000000" stroke-width="1.8" />
            </marker>
            <marker id="ERzeroToOne_start" viewBox="0 0 20 20" refX="3" refY="10" markerWidth="14" markerHeight="14" orient="auto-start-reverse">
                <circle cx="14" cy="10" r="4" fill="#ffffff" stroke="#000000" stroke-width="1.5" />
                <line x1="4" y1="2" x2="4" y2="18" stroke="#000000" stroke-width="1.8" />
            </marker>
            ''',
            '</defs>',
        ]

        def get_point(ent: Entity, pos: Optional[str], is_exit: bool = True) -> Tuple[float, float]:
            if not pos:
                return ent.x + ent.w / 2, ent.y + ent.h / 2
            if "bottom_left" in pos:
                return ent.x + ent.w * 0.2, ent.y + ent.h
            if "bottom_right" in pos:
                return ent.x + ent.w * 0.8, ent.y + ent.h
            if "right_top" in pos:
                return ent.x + ent.w, ent.y + ent.h * 0.3
            if "right_bottom" in pos:
                return ent.x + ent.w, ent.y + ent.h * 0.7
            if "top" in pos:
                return ent.x + ent.w / 2, ent.y
            if "bottom" in pos:
                return ent.x + ent.w / 2, ent.y + ent.h
            if "left" in pos:
                return ent.x, ent.y + ent.h / 2
            if "right" in pos:
                return ent.x + ent.w, ent.y + ent.h / 2
            # check raw numbers
            mx = re.search(r"X=([0-9.]+)", pos)
            my = re.search(r"Y=([0-9.]+)", pos)
            px = float(mx.group(1)) if mx else 0.5
            py = float(my.group(1)) if my else 0.5
            return ent.x + px * ent.w, ent.y + py * ent.h

        # Render Edges
        for ed in self.edges:
            sn = self.entity_map.get(ed.source)
            tn = self.entity_map.get(ed.target)
            if not sn or not tn:
                continue
            p1 = get_point(sn, ed.exit_pos, True)
            p2 = get_point(tn, ed.entry_pos, False)

            marker_attrs = ""
            if ed.start_arrow in ["ERmandOne", "ERzeroToMany", "ERoneToMany", "ERzeroToOne"]:
                marker_attrs += f' marker-start="url(#{ed.start_arrow}_start)"'
            if ed.end_arrow in ["ERmandOne", "ERzeroToMany", "ERoneToMany", "ERzeroToOne"]:
                marker_attrs += f' marker-end="url(#{ed.end_arrow}_end)"'

            # Route line
            if ed.waypoints:
                pts = [p1] + list(ed.waypoints) + [p2]
                path_d = f"M {pts[0][0]} {pts[0][1]} " + " ".join(f"L {pt[0]} {pt[1]}" for pt in pts[1:])
                mid_idx = len(ed.waypoints) // 2
                mid_x, mid_y = ed.waypoints[mid_idx]
            elif abs(p1[0] - p2[0]) < 2:
                path_d = f"M {p1[0]} {p1[1]} L {p2[0]} {p2[1]}"
                mid_x = (p1[0] + p2[0]) / 2
                mid_y = (p1[1] + p2[1]) / 2
            elif abs(p1[1] - p2[1]) < 2:
                path_d = f"M {p1[0]} {p1[1]} L {p2[0]} {p2[1]}"
                mid_x = (p1[0] + p2[0]) / 2
                mid_y = (p1[1] + p2[1]) / 2
            elif p1[1] > p2[1] and ed.exit_pos == "top" and ed.entry_pos == "top":
                top_y = min(p1[1], p2[1]) - 40
                path_d = f"M {p1[0]} {p1[1]} L {p1[0]} {top_y} L {p2[0]} {top_y} L {p2[0]} {p2[1]}"
                mid_x = (p1[0] + p2[0]) / 2
                mid_y = top_y
            elif ed.exit_pos in ["bottom", "bottom_left", "bottom_right"] and ed.entry_pos in ["bottom", "bottom_left", "bottom_right"]:
                bot_y = max(p1[1], p2[1]) + 40
                path_d = f"M {p1[0]} {p1[1]} L {p1[0]} {bot_y} L {p2[0]} {bot_y} L {p2[0]} {p2[1]}"
                mid_x = (p1[0] + p2[0]) / 2
                mid_y = bot_y
            else:
                path_d = f"M {p1[0]} {p1[1]} L {p1[0]} {p2[1]} L {p2[0]} {p2[1]}"
                mid_x = (p1[0] + p2[0]) / 2
                mid_y = (p1[1] + p2[1]) / 2

            svg_parts.append(f'  <path d="{path_d}" fill="none" stroke="#000000" stroke-width="1.3"{marker_attrs} />')
            if ed.label:
                svg_parts.append(f'  <text x="{mid_x}" y="{mid_y - 6}" font-size="10" font-weight="500" fill="#444444" text-anchor="middle">{escape_xml(ed.label)}</text>')

        # Render Entities
        for ent in self.entities:
            svg_parts.append(f'  <rect x="{ent.x}" y="{ent.y}" width="{ent.w}" height="{ent.h}" fill="#ffffff" stroke="#000000" stroke-width="1.3" />')
            svg_parts.append(f'  <text x="{ent.x + ent.w/2}" y="{ent.y + ent.h/2 + 4}" font-size="12" font-weight="600" fill="#000000" text-anchor="middle">{escape_xml(ent.name)}</text>')

        svg_parts.append('</svg>')
        return "\n".join(svg_parts)

    def save(self, out_dir: str, file_prefix: str) -> Tuple[str, str]:
        """Saves both .drawio and .svg files and validates XML syntax."""
        os.makedirs(out_dir, exist_ok=True)
        xml_content = self.to_standalone_xml()
        svg_content = self.to_svg()

        drawio_path = os.path.join(out_dir, f"{file_prefix}.drawio")
        svg_path = os.path.join(out_dir, f"{file_prefix}.svg")

        with open(drawio_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_content)

        ET.fromstring(xml_content)
        return drawio_path, svg_path
