#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: generate_conceptual_erd.py
Bộ công cụ sinh sơ đồ Conceptual ERD chuẩn Pure Crow's Foot Notation:
- Hộp thực thể chữ nhật 1 nét (rounded=0, strokeWidth=1.3, fillColor=#ffffff)
- Đường nối trực giao nét liền màu đen (dashed=0, strokeColor=#000000)
- Giữ nguyên quan hệ Nhiều - Nhiều (M:N) trực tiếp (tuyệt đối không tách bảng trung gian)
- Nhãn động từ tiếng Anh chuẩn mực
- Xuất đồng thời tệp .drawio XML và vector .svg
"""

import os
import html
import xml.etree.ElementTree as ET

def generate_drawio_xml(entities, relationships, width=1600, height=1000):
    ENTITY_STYLE = (
        "rounded=0;whiteSpace=wrap;html=1;fontSize=12;fontStyle=1;fontFamily=Helvetica;"
        "strokeColor=#000000;strokeWidth=1.3;fillColor=#ffffff;fontColor=#000000;"
        "align=center;verticalAlign=middle;"
    )
    EDGE_STYLE = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
        "strokeColor=#000000;strokeWidth=1.3;dashed=0;labelBackgroundColor=#ffffff;"
        "fontStyle=0;fontColor=#000000;fontSize=11;startSize=10;endSize=10;"
    )
    
    cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />']
    for ent in entities:
        c = (
            f'<mxCell id="{ent["id"]}" value="{html.escape(ent["name"])}" parent="1" '
            f'style="{ENTITY_STYLE}" vertex="1">\n'
            f'  <mxGeometry x="{ent["x"]}" y="{ent["y"]}" width="{ent["w"]}" height="{ent["h"]}" as="geometry" />\n'
            f'</mxCell>'
        )
        cells.append(c)
        
    for rel in relationships:
        rid, src, tgt, val, s_arr, e_arr, ex_str, en_str, pts = rel
        style = f"{EDGE_STYLE}startArrow={s_arr};endArrow={e_arr};{ex_str}{en_str}"
        val_attr = f'value="{html.escape(val)}"' if val else 'value=""'
        geom = '<mxGeometry relative="1" as="geometry">'
        if pts:
            pts_str = "\n".join([f'            <mxPoint x="{px}" y="{py}" />' for px, py in pts])
            geom += f'\n          <Array as="points">\n{pts_str}\n          </Array>\n        '
        geom += '</mxGeometry>'
        c = f'<mxCell id="{rid}" edge="1" parent="1" source="{src}" target="{tgt}" style="{style}" {val_attr}>\n  {geom}\n</mxCell>'
        cells.append(c)
        
    joined = "\n        ".join(cells)
    return f'''<mxfile host="app.diagrams.net" modified="2026-09-26T10:00:00.000Z" agent="Antigravity" version="24.7.5">
  <diagram id="diag_conceptual_erd" name="Conceptual ERD">
    <mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" math="0" shadow="0">
      <root>
        {joined}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

if __name__ == "__main__":
    print("Conceptual ERD generator utility module ready.")
