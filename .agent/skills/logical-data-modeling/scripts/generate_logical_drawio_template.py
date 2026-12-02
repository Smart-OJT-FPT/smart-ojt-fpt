#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script: generate_logical_drawio_template.py
Mẫu script sinh sơ đồ Logical Data Model chuẩn Crow's Foot Notation & Template Admin_Logical_Data_Model.drawio:
- Bảng thực thể Swimlane Table 2 cột tối giản đen trắng
- Đường chia dọc đen 1.5px (#000000)
- Đường gạch ngang dưới PK đen 1.5px (#000000)
- PK in đậm và gạch chân <b><u>PK</u></b>
- 0% UK badges, 0 viền ngang giữa các dòng thường
- Quan hệ M:N phân rã qua bảng trung gian (Junction Table) với khóa tổ hợp (PK, FK)
- Định tuyến Orthogonal qua hành lang (Routing Corridors) & chu vi đáy (Perimeter Routing) để đạt 0% giao cắt (Zero Crossings)
- Nhãn động từ quan hệ 13pt bold, nền trắng viền đen
"""

import os
import html
import xml.etree.ElementTree as ET

HEADER_HEIGHT = 30
ROW_HEIGHT = 26
TABLE_WIDTH = 270

SWIMLANE_STYLE = (
    "fontColor=#000000;swimlane;fontStyle=1;align=center;verticalAlign=top;"
    "childLayout=stackLayout;horizontal=1;startSize=30;horizontalStack=0;"
    "resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=1;marginBottom=0;"
    "fillColor=#ffffff;strokeColor=#000000;strokeWidth=1.5;fontSize=12;fontFamily=Helvetica;"
)

ROW_STYLE = (
    "text;html=1;fontColor=#000000;strokeColor=none;fillColor=none;align=left;"
    "verticalAlign=middle;spacing=0;spacingTop=0;spacingBottom=0;spacingLeft=0;spacingRight=0;"
    "overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;whiteSpace=wrap;"
)

EDGE_BASE_STYLE = (
    "startSize=10;endSize=10;html=1;strokeColor=#000000;rounded=0;"
    "edgeStyle=orthogonalEdgeStyle;dashed=0;labelBackgroundColor=#ffffff;"
    "fontStyle=1;fontColor=#000000;fontSize=13;fontFamily=Helvetica;"
)

def sort_attributes(attributes):
    """
    Sắp xếp các thuộc tính theo đúng quy chuẩn 3 tầng:
    1. Cấp 1: PK hoặc Composite (PK, FK)
    2. Cấp 2: Toàn bộ FKs (Gom cụm lên đầu)
    3. Cấp 3: Regular Attributes & Audit fields
    """
    pk_group = []
    fk_group = []
    reg_group = []
    
    for attr_name, key_type in attributes:
        badge = (key_type or "").strip()
        if "PK" in badge:
            pk_group.append((attr_name, badge))
        elif "FK" in badge:
            fk_group.append((attr_name, badge))
        else:
            reg_group.append((attr_name, badge))
            
    return pk_group + fk_group + reg_group

def build_entity_cells(eid, name, x, y, attributes):
    """
    Tạo các cell XML cho một bảng thực thể (hoặc bảng trung gian).
    Tự động sắp xếp thuộc tính và thiết lập 2 đường phân chia dọc/ngang liền nét.
    """
    sorted_attrs = sort_attributes(attributes)
    num_attrs = len(sorted_attrs)
    h = HEADER_HEIGHT + num_attrs * ROW_HEIGHT
    cells = []
    
    # Outer Swimlane Container
    cells.append(
        f'<mxCell id="{eid}" parent="1" style="{SWIMLANE_STYLE}" value="{html.escape(name)}" vertex="1">\n'
        f'  <mxGeometry x="{x}" y="{y}" width="{TABLE_WIDTH}" height="{h}" as="geometry" />\n'
        f'</mxCell>'
    )
    
    # Tìm vị trí dòng PK cuối cùng để đặt đường kẻ ngang 1.5px
    last_pk_idx = -1
    for idx, (attr_name, key_type) in enumerate(sorted_attrs):
        if "PK" in key_type:
            last_pk_idx = idx
            
    curr_y = HEADER_HEIGHT
    for i, (attr_name, key_type) in enumerate(sorted_attrs):
        row_id = f"{eid}_row_{i+1}"
        is_pk = "PK" in key_type
        badge_text = key_type if key_type else ""
        
        # Đường kẻ ngang chỉ xuất hiện ở đáy dòng PK cuối cùng
        td_bottom_border = "border-bottom:1.5px solid #000000;" if i == last_pk_idx else "border-bottom:none;"
        
        # Tên thuộc tính PK in đậm & gạch chân
        if is_pk:
            display_attr = f"&lt;b&gt;&lt;u&gt;{html.escape(attr_name)}&lt;/u&gt;&lt;/b&gt;"
        else:
            display_attr = html.escape(attr_name)
            
        badge_html = f"&lt;b&gt;{html.escape(badge_text)}&lt;/b&gt;" if badge_text else "&amp;nbsp;"
        
        td_col2_w = TABLE_WIDTH - 44
        html_val = (
            f'&lt;table style=&quot;width:{TABLE_WIDTH}px; min-width:{TABLE_WIDTH}px; max-width:{TABLE_WIDTH}px; height:26px; '
            f'border-collapse:collapse; margin:0; padding:0; border:none; box-sizing:border-box; table-layout:fixed;&quot;&gt;'
            f'&lt;tr style=&quot;height:26px; margin:0; padding:0;&quot;&gt;'
            f'&lt;td style=&quot;width:44px; min-width:44px; max-width:44px; border-right:1.5px solid #000000; '
            f'text-align:center; vertical-align:middle; font-size:11px; color:#000000; margin:0; padding:0; '
            f'box-sizing:border-box; {td_bottom_border}&quot;&gt;{badge_html}&lt;/td&gt;'
            f'&lt;td style=&quot;width:{td_col2_w}px; min-width:{td_col2_w}px; max-width:{td_col2_w}px; '
            f'padding-left:8px; text-align:left; vertical-align:middle; font-size:12px; color:#000000; margin:0; '
            f'box-sizing:border-box; white-space:nowrap; {td_bottom_border}&quot;&gt;{display_attr}&lt;/td&gt;'
            f'&lt;/tr&gt;&lt;/table&gt;'
        )
        
        cells.append(
            f'<mxCell id="{row_id}" parent="{eid}" style="{ROW_STYLE}" value="{html_val}" vertex="1">\n'
            f'  <mxGeometry x="0" y="{curr_y}" width="{TABLE_WIDTH}" height="{ROW_HEIGHT}" as="geometry" />\n'
            f'</mxCell>'
        )
        curr_y += ROW_HEIGHT
        
    return cells

def build_relationship_edge(edge_id, source_id, target_id, verb, start_arrow="ERmandOne", end_arrow="ERzeroToMany",
                            exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0, waypoints=None):
    """
    Tạo đường nối trực giao Crow's Foot không giao cắt:
    - start_arrow: ERmandOne (||)
    - end_arrow: ERzeroToMany (o<), ERoneToMany (|<), ERzeroToOne (o|)
    - waypoints: Danh sách các điểm bẻ góc [(x1, y1), (x2, y2)] dẫn đường qua hành lang
    """
    style = (
        f"{EDGE_BASE_STYLE}"
        f"startArrow={start_arrow};endArrow={end_arrow};"
        f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;"
        f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;"
    )
    
    pts_xml = ""
    if waypoints:
        pts_xml = "  <mxGeometry relative=\"1\" as=\"geometry\">\n    <Array as=\"points\">\n"
        for wx, wy in waypoints:
            pts_xml += f'      <mxPoint x="{wx}" y="{wy}" />\n'
        pts_xml += "    </Array>\n  </mxGeometry>\n"
    else:
        pts_xml = "  <mxGeometry relative=\"1\" as=\"geometry\" />\n"
        
    return (
        f'<mxCell id="{edge_id}" edge="1" parent="1" source="{source_id}" target="{target_id}" style="{style}" value="{html.escape(verb)}">\n'
        f'{pts_xml}'
        f'</mxCell>'
    )

def generate_sample_logical_model():
    """
    Sinh mô hình dữ liệu logic mẫu chứng minh:
    1. Bảng thực thể chuẩn và Bảng trung gian phân rã từ M:N
    2. Gom cụm FK lên đầu
    3. Định tuyến Orthogonal không giao cắt (Zero Crossings)
    """
    all_cells = []
    
    # 1. Bảng cha 1: DietarySchools
    all_cells.extend(build_entity_cells(
        "ent_dietary", "DietarySchools", 1120, 580,
        [
            ("Dietary_School_ID", "PK"),
            ("School_Name", ""),
            ("Standard_Code", ""),
            ("Is_Active", ""),
            ("Created_At", ""),
            ("Updated_At", "")
        ]
    ))
    
    # 2. Bảng cha 2: ENumberDictionary
    all_cells.extend(build_entity_cells(
        "ent_enumber", "ENumberDictionary", 1640, 580,
        [
            ("Code", "PK"),
            ("Chemical_Name", ""),
            ("Functional_Category", ""),
            ("Origin_Type", ""),
            ("Created_At", "")
        ]
    ))
    
    # 3. Bảng trung gian: DietarySchool_ENumbers (Phân rã từ M:N)
    all_cells.extend(build_entity_cells(
        "ent_diet_enumber", "DietarySchool_ENumbers", 1640, 1100,
        [
            ("School_ID", "PK, FK"),
            ("Code", "PK, FK"),
            ("Restriction_Level", ""),
            ("Exemption_Condition", ""),
            ("Created_At", "")
        ]
    ))
    
    # 4. Đường nối từ DietarySchools sang Bảng Trung Gian (Dẫn qua hành lang x=1515)
    all_cells.append(build_relationship_edge(
        "edge_diet_diet_enumber", "ent_dietary", "ent_diet_enumber",
        verb="regulates",
        start_arrow="ERmandOne", end_arrow="ERzeroToMany",
        exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5,
        waypoints=[(1515, 740), (1515, 1180)]
    ))
    
    # 5. Đường nối từ ENumberDictionary sang Bảng Trung Gian (Đi thẳng đứng)
    all_cells.append(build_relationship_edge(
        "edge_enumber_diet_enumber", "ent_enumber", "ent_diet_enumber",
        verb="applied in",
        start_arrow="ERmandOne", end_arrow="ERzeroToMany",
        exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0
    ))
    
    xml_content = (
        '<mxfile host="app.diagrams.net" agent="Antigravity" version="24.7.5">\n'
        '  <diagram id="diag_Sample_Logical" name="Sample Logical Model">\n'
        '    <mxGraphModel dx="2200" dy="1400" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="2050" pageHeight="2160" math="0" shadow="0">\n'
        '      <root>\n'
        '        <mxCell id="0" />\n'
        '        <mxCell id="1" parent="0" />\n'
        + "\n".join(f"        {c}" for c in all_cells) + "\n"
        '      </root>\n'
        '    </mxGraphModel>\n'
        '  </diagram>\n'
        '</mxfile>'
    )
    
    # Kiểm tra tính toàn vẹn cú pháp XML
    ET.fromstring(xml_content)
    return xml_content

if __name__ == "__main__":
    sample_xml = generate_sample_logical_model()
    out_path = os.path.join(os.path.dirname(__file__), "sample_logical_test.drawio")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(sample_xml)
    print(f"Generated sample logical model successfully at: {out_path}")
