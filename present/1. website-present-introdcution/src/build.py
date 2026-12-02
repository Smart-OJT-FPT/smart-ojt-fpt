"""Sơ đồ theo mẫu SWP391: swimlane dạng UML activity (lane dọc) + context DFD mức 0."""
import math
import sys


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


MARK = lambda mid: (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                    f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10" fill="none" stroke="currentColor" stroke-width="1.6"/></marker></defs>')

# ================= Swimlane dọc =================
LANE_W, TITLE_H, HEAD_H, ROW_H, NODE_W, NODE_H = 250, 38, 34, 76, 206, 46


def swimlane(mid, code, title, lanes, nodes, edges, aria):
    """lanes: [(name, kind)]
    nodes: id -> (kind, lane, row, text)   kind: start|end|flowfinal|action|decision
    edges: (src, dst, label, route)  route: auto | 'loop-left'"""
    rows = max(r for _, _, r, _ in nodes.values()) + 1
    W = LANE_W * len(lanes) + 2
    top = TITLE_H + HEAD_H
    H = top + rows * ROW_H + 30
    cx = lambda lane: 1 + LANE_W * lane + LANE_W / 2
    cy = lambda row: top + 26 + row * ROW_H + NODE_H / 2 - 10
    o = [f'<svg class="dg dg--uml" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria)}">', MARK(mid)]
    o.append(f'<rect class="uml-frame" x="1" y="1" width="{W - 2}" height="{H - 2}"/>')
    o.append(f'<rect class="uml-title" x="1" y="1" width="{W - 2}" height="{TITLE_H}"/>')
    o.append(f'<text class="uml-titletext" x="{W / 2}" y="{TITLE_H / 2 + 5}" text-anchor="middle"><tspan class="uml-code">[{esc(code)}]</tspan> {esc(title)}</text>')
    for i, (name, kind) in enumerate(lanes):
        x = 1 + LANE_W * i
        o.append(f'<rect class="uml-head uml-head--{kind}" x="{x}" y="{TITLE_H + 1}" width="{LANE_W}" height="{HEAD_H}"/>')
        o.append(f'<text class="uml-headtext" x="{x + LANE_W / 2}" y="{TITLE_H + HEAD_H / 2 + 5}" text-anchor="middle">{esc(name)}</text>')
        if i:
            o.append(f'<line class="uml-lane" x1="{x}" y1="{TITLE_H + 1}" x2="{x}" y2="{H - 1}"/>')
    o.append(f'<line class="uml-lane" x1="1" y1="{top + 1}" x2="{W - 1}" y2="{top + 1}"/>')

    def box(nid):
        kind, lane, row, _ = nodes[nid]
        x, y = cx(lane), cy(row)
        if kind == 'action':
            return x, y, NODE_W / 2, NODE_H / 2
        if kind == 'decision':
            return x, y, 62, 24
        return x, y, 11, 11

    # cạnh (vẽ trước để nút đè lên)
    for src, dst, label, route in edges:
        x1, y1, hw1, hh1 = box(src)
        x2, y2, hw2, hh2 = box(dst)
        if route == 'loop-left':
            d = f'M{x1 - hw1} {y1}H{x2}V{y2 + hh2 + 2}'
            o.append(f'<path class="uml-edge" d="{d}" marker-end="url(#{mid})"/>')
            if label:
                o.append(f'<text class="uml-guard" x="{x1 - hw1 - 8}" y="{y1 - 6}" text-anchor="end">{esc(label)}</text>')
            continue
        if route == 'down-first':  # xuống trước rồi ngang vào cạnh bên của đích
            ex = x2 + hw2 if x1 > x2 else x2 - hw2
            d = f'M{x1} {y1 + hh1}V{y2}H{ex + (2 if x1 > x2 else -2)}'
            o.append(f'<path class="uml-edge" d="{d}" marker-end="url(#{mid})"/>')
            if label:
                o.append(f'<text class="uml-guard" x="{x1 + 8}" y="{y1 + hh1 + 16}" text-anchor="start">{esc(label)}</text>')
            continue
        if route == 'loop-right':  # ra cạnh phải, sang lane đích rồi đi lên vào đáy đích
            d = f'M{x1 + hw1} {y1}H{x2}V{y2 + hh2 + 2}'
            o.append(f'<path class="uml-edge" d="{d}" marker-end="url(#{mid})"/>')
            if label:
                o.append(f'<text class="uml-guard" x="{x1 + hw1 + 8}" y="{y1 - 7}" text-anchor="start">{esc(label)}</text>')
            continue
        if abs(x1 - x2) < 1:  # cùng lane: đi thẳng xuống
            d = f'M{x1} {y1 + hh1}V{y2 - hh2 - 2}'
            lx, ly, anchor = x1 + 8, y1 + hh1 + 16, 'start'
        else:  # khác lane: ngang từ cạnh bên rồi xuống đỉnh đích
            sx = x1 + hw1 if x2 > x1 else x1 - hw1
            d = f'M{sx} {y1}H{x2}V{y2 - hh2 - 2}'
            lx = sx + (12 if x2 > x1 else -12)
            ly, anchor = y1 - 7, ('start' if x2 > x1 else 'end')
        o.append(f'<path class="uml-edge" d="{d}" marker-end="url(#{mid})"/>')
        if label:
            o.append(f'<text class="uml-guard" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(label)}</text>')

    for nid, (kind, lane, row, text) in nodes.items():
        x, y = cx(lane), cy(row)
        if kind == 'start':
            o.append(f'<circle class="uml-start" cx="{x}" cy="{y}" r="10"/>')
        elif kind == 'end':
            o.append(f'<circle class="uml-endring" cx="{x}" cy="{y}" r="12"/><circle class="uml-start" cx="{x}" cy="{y}" r="7"/>')
            if text:
                o.append(f'<text class="uml-note" x="{x}" y="{y + 28}" text-anchor="middle">{esc(text)}</text>')
        elif kind == 'flowfinal':
            o.append(f'<circle class="uml-endring" cx="{x}" cy="{y}" r="11"/>'
                     f'<path class="uml-x" d="M{x - 6} {y - 6}L{x + 6} {y + 6}M{x + 6} {y - 6}L{x - 6} {y + 6}"/>')
            if text:
                o.append(f'<text class="uml-note" x="{x}" y="{y + 27}" text-anchor="middle">{esc(text)}</text>')
        elif kind == 'decision':
            o.append(f'<path class="uml-diamond" d="M{x} {y - 24}L{x + 62} {y}L{x} {y + 24}L{x - 62} {y}Z"/>'
                     f'<text class="uml-t" x="{x}" y="{y + 4}" text-anchor="middle">{esc(text)}</text>')
        else:
            lines = text.split('|')
            hl = 'uml-node--sys' if lanes[lane][1] == 'sys' else ''
            o.append(f'<rect class="uml-node {hl}" x="{x - NODE_W / 2}" y="{y - NODE_H / 2}" width="{NODE_W}" height="{NODE_H}" rx="18"/>')
            t0 = y - (len(lines) - 1) * 7.5 + 4
            for k, ln in enumerate(lines):
                o.append(f'<text class="uml-t" x="{x}" y="{t0 + k * 15}" text-anchor="middle">{esc(ln)}</text>')
    o.append('</svg>')
    return '\n'.join(o)


L_SV, L_CL, L_BE, L_ORG = ('Student (Actor)', 'sv'), ('Web Client', 'client'), ('NestJS Backend + DB', 'sys'), ('Host organization (Actor)', 'org')

# ---- FLOW-01: Đăng tin & duyệt tin tuyển ----
lanes1 = [L_ORG, L_BE, ('Business Relations (Actor)', 'client'), L_SV]
nodes1 = {
    's': ('start', 0, 0, ''),
    'n1': ('action', 0, 1, '1. Create posting:|requirements, quota, deadline'),
    'n2': ('action', 1, 2, '2. Validate deadline|is in the future (BR-02)'),
    'n3': ('action', 2, 3, '3. Review job'),
    'd1': ('decision', 2, 4, 'Approved?'),
    'n4': ('action', 1, 5, '4. Publish ("Published")'),
    'n5': ('action', 3, 6, '5. See posting in|position list'),
    'n6': ('action', 1, 7, '6. Auto-close at deadline|or quota filled (BR-02, 04)'),
    'e': ('end', 1, 8, 'Posting closed to applications'),
}
edges1 = [
    ('s', 'n1', '', 'auto'), ('n1', 'n2', '', 'auto'), ('n2', 'n3', '', 'auto'), ('n3', 'd1', '', 'auto'),
    ('d1', 'n1', '[No] revise', 'loop-left'), ('d1', 'n4', '[Yes]', 'down-first'),
    ('n4', 'n5', '', 'down-first'), ('n5', 'n6', '', 'down-first'), ('n6', 'e', '', 'auto'),
]
flow1 = swimlane('ua', 'OJT-FLOW-01', 'Post & approve job openings', lanes1, nodes1, edges1,
                 'OJT-FLOW-01: đơn vị tiếp nhận tạo tin, backend kiểm tra hạn nộp, Phòng QHDN duyệt; không duyệt thì quay lại sửa; duyệt thì công bố, sinh viên thấy tin; backend tự khóa tin khi hết hạn hoặc đủ chỉ tiêu.')

# ---- FLOW-02: Nộp hồ sơ & sàng lọc AI ----
lanes2 = [L_SV, L_CL, L_BE, L_ORG]
nodes2 = {
    's': ('start', 0, 0, ''),
    'n1': ('action', 0, 1, '1. Select posting & CV|(optional AI CV Coach)'),
    'n2': ('action', 2, 2, '2. Check eligibility, dates,|duplicates (BR-01, 02, 03)'),
    'd1': ('decision', 2, 3, 'Valid?'),
    'n2a': ('action', 1, 4, '2a. Show reason blocked'),
    'ff1': ('flowfinal', 1, 5, 'Stop: cannot apply'),
    'n3': ('action', 2, 4, '3. Save "Submitted", mask PII,|AI scores CV–JD match (BR-10)'),
    'n4': ('action', 3, 5, '4. View profile, match score|& AI citations'),
    'd2': ('decision', 3, 6, 'Passes screening?'),
    'n4a': ('action', 2, 7, '4a. Application "Rejected",|notify student'),
    'ff2': ('flowfinal', 2, 8, 'Stop: rejected'),
    'n5': ('action', 3, 7, '5. Shortlist candidate'),
    'e': ('end', 3, 8, 'Continue to OJT-FLOW-03'),
}
edges2 = [
    ('s', 'n1', '', 'auto'), ('n1', 'n2', '', 'auto'), ('n2', 'd1', '', 'auto'),
    ('d1', 'n2a', '[No]', 'auto'), ('n2a', 'ff1', '', 'auto'), ('d1', 'n3', '[Yes]', 'auto'),
    ('n3', 'n4', '', 'auto'), ('n4', 'd2', '', 'auto'), ('d2', 'n4a', '[No]', 'auto'), ('n4a', 'ff2', '', 'auto'),
    ('d2', 'n5', '[Yes]', 'auto'), ('n5', 'e', '', 'auto'),
]
flow2 = swimlane('ub', 'OJT-FLOW-02', 'Apply & AI screening', lanes2, nodes2, edges2,
                 'OJT-FLOW-02: sinh viên chọn tin và CV, backend kiểm tra điều kiện, hạn, đơn trùng; không hợp lệ thì báo lý do; hợp lệ thì lưu đơn, che PII và AI chấm điểm khớp; đơn vị tiếp nhận xem hồ sơ, loại hoặc shortlist.')

# ---- FLOW-03: Lên lịch & đổi ca phỏng vấn ----
lanes3 = [L_SV, L_CL, L_BE, L_ORG]
nodes3 = {
    's': ('start', 3, 0, ''),
    'n1': ('action', 3, 1, '1. Propose interview slot'),
    'n2': ('action', 2, 2, '2. Check schedule conflict|both sides (BR-05)'),
    'd1': ('decision', 2, 3, 'Conflict?'),
    'n3': ('action', 2, 4, '3. Save "Proposed",|notify student'),
    'n4': ('action', 0, 5, '4. Confirm or request change|(BR-06, AI free-slot hints)'),
    'd2': ('decision', 0, 6, 'Change slot?'),
    'n5': ('action', 2, 7, '5. Finalize "Confirmed"|in one transaction'),
    'n6': ('action', 3, 8, '6. Interview,|record Passed / Failed'),
    'e': ('end', 3, 9, 'Continue to OJT-FLOW-04'),
}
edges3 = [
    ('s', 'n1', '', 'auto'), ('n1', 'n2', '', 'auto'), ('n2', 'd1', '', 'auto'),
    ('d1', 'n1', '[Yes] pick another slot', 'loop-right'), ('d1', 'n3', '[No]', 'auto'), ('n3', 'n4', '', 'auto'),
    ('n4', 'd2', '', 'auto'), ('d2', 'n1', '[Yes] change slot', 'loop-right'), ('d2', 'n5', '[No] confirm', 'down-first'),
    ('n5', 'n6', '', 'auto'), ('n6', 'e', '', 'auto'),
]
flow3 = swimlane('uc3', 'OJT-FLOW-03', 'Schedule & reschedule interviews', lanes3, nodes3, edges3,
                 'OJT-FLOW-03: đơn vị tiếp nhận đề xuất ca, backend kiểm tra trùng lịch hai phía; trùng thì chọn ca khác; không trùng thì lưu Proposed và báo sinh viên; sinh viên xin đổi ca thì quay lại đề xuất, xác nhận thì backend chốt Confirmed; sau đó phỏng vấn và ghi kết quả.')

# ---- FLOW-04: Gửi offer & xác nhận vị trí ----
lanes4 = [L_SV, L_CL, L_BE, L_ORG]
nodes4 = {
    's': ('start', 3, 0, ''),
    'n1': ('action', 3, 1, '1. Send offer with deadline|(only if Passed, BR-07)'),
    'n2': ('action', 2, 2, '2. Offer "Pending",|24h / 1h deadline reminders'),
    'n3': ('action', 0, 3, '3. View offer,|countdown timer'),
    'd1': ('decision', 0, 4, 'Decision?'),
    'n4': ('action', 2, 5, '4. Accept, withdraw others,|deduct quota (BR-08)'),
    'n3a': ('action', 1, 5, '3a. Declined / Expired,|return quota (BR-07)'),
    'ff': ('flowfinal', 1, 6, 'Stop: not accepted'),
    'n5': ('action', 3, 6, '5. See confirmed students|position'),
    'e': ('end', 3, 7, 'Placement secured'),
}
edges4 = [
    ('s', 'n1', '', 'auto'), ('n1', 'n2', '', 'auto'), ('n2', 'n3', '', 'auto'), ('n3', 'd1', '', 'auto'),
    ('d1', 'n4', '[Accept]', 'auto'), ('d1', 'n3a', '[Decline / expired]', 'down-first'), ('n3a', 'ff', '', 'auto'),
    ('n4', 'n5', '', 'auto'), ('n5', 'e', '', 'auto'),
]
flow4 = swimlane('ud', 'OJT-FLOW-04', 'Send offer & confirm placement', lanes4, nodes4, edges4,
                 'OJT-FLOW-04: đơn vị tiếp nhận gửi offer có hạn, backend tạo offer Pending và nhắc hạn; sinh viên nhận thì backend chốt vị trí trong transaction, rút đơn khác, trừ chỉ tiêu; từ chối hoặc quá hạn thì trả chỉ tiêu.')

# ================= Context DFD mức 0 =================
CX, CY, R = 600, 430, 112
ents = [  # (tên EN, tên VI, góc độ (0 = phải, đo theo chiều kim đồng hồ), kind, vào hệ thống, ra khỏi hệ thống)
    ('Student', 'Student', -90, 'sv', 'hồ sơ, CV, đơn, báo cáo tuần', 'tin tuyển, offer, điểm OJT'),
    ('Company HR', 'Doanh nghiệp', -45, 'org', 'tin tuyển, kết quả PV, offer', 'đơn hợp lệ & hồ sơ SV'),
    ('Company Mentor', 'Mentor doanh nghiệp', 0, 'org', 'nhận xét, phiếu đánh giá', 'báo cáo tuần của SV'),
    ('Supervisor', 'Giảng viên giám sát', 45, 'office', 'duyệt & điều chỉnh điểm', 'tiến độ, điểm đề xuất'),
    ('FAP', 'Hệ thống học vụ', 90, 'ext', 'DS SV đủ điều kiện (file)', 'OJT result file'),
    ('Email Gateway', 'Gmail SMTP', 135, 'ext', 'delivery status', 'email thông báo'),
    ('Google OAuth 2.0', 'Identity Provider', 180, 'ext', 'ID token & profile', 'auth request'),
    ('OJT Office', 'Business Relations Office', -135, 'office', 'duyệt DN/tin, cấu hình kỳ', 'statistics, placement list'),
]
EW, EH, ER = 190, 52, 330  # kích thước thực thể, bán kính đặt thực thể
ctx = [f'<svg class="dg dg--ctx" viewBox="0 0 1200 860" role="img" aria-label="Context diagram mức 0: OJT Hub ở giữa, trao đổi dữ liệu hai chiều với Sinh viên, Doanh nghiệp, Mentor, Giảng viên, Phòng QHDN và các hệ thống ngoài FAP, Email Gateway, Google OAuth.">',
       MARK('uc')]


def rect_edge(ex, ey, ux, uy):
    """điểm trên cạnh hình chữ nhật thực thể theo hướng (ux,uy) từ tâm thực thể"""
    tx = (EW / 2) / abs(ux) if abs(ux) > 1e-6 else 1e9
    ty = (EH / 2) / abs(uy) if abs(uy) > 1e-6 else 1e9
    t = min(tx, ty)
    return ex + ux * t, ey + uy * t


def label_on(x1, y1, x2, y2, text, side):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if ang > 90 or ang < -90:
        ang += 180
    # dịch nhãn ra một bên đường theo pháp tuyến
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * side, dx / L * side
    lx, ly = mx + nx * 9, my + ny * 9
    return (f'<text class="ctx-label" x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" '
            f'transform="rotate({ang:.1f} {lx:.1f} {ly:.1f})">{esc(text)}</text>')


for en, vi, deg, kind, into, out in ents:
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    ex, ey = CX + ux * ER * 1.32, CY + uy * ER  # elip ngang cho vừa khung rộng
    # hướng từ thực thể về tâm
    vx, vy = CX - ex, CY - ey
    L = math.hypot(vx, vy)
    vx, vy = vx / L, vy / L
    px, py = -vy, vx  # pháp tuyến
    off = 9
    for sgn, text, inbound in ((1, into, True), (-1, out, False)):
        sx, sy = rect_edge(ex, ey, vx, vy)
        tx, ty = CX - vx * (R + 2), CY - vy * (R + 2)
        sx += px * off * sgn; sy += py * off * sgn
        tx += px * off * sgn; ty += py * off * sgn
        if inbound:
            d = f'M{sx:.1f} {sy:.1f}L{tx:.1f} {ty:.1f}'
        else:
            d = f'M{tx:.1f} {ty:.1f}L{sx:.1f} {sy:.1f}'
        cls = 'ctx-edge ctx-edge--in' if inbound else 'ctx-edge ctx-edge--out'
        ctx.append(f'<path class="{cls}" d="{d}" marker-end="url(#uc)"/>')
        ctx.append(label_on(sx, sy, tx, ty, text, sgn))
    ctx.append(f'<rect class="ctx-ent ctx-ent--{kind}" x="{ex - EW / 2:.1f}" y="{ey - EH / 2:.1f}" width="{EW}" height="{EH}"/>')
    ctx.append(f'<text class="ctx-en" x="{ex:.1f}" y="{ey - 3:.1f}" text-anchor="middle">{esc(en)}</text>')
    ctx.append(f'<text class="ctx-vi" x="{ex:.1f}" y="{ey + 14:.1f}" text-anchor="middle">({esc(vi)})</text>')

ctx.append(f'<circle class="ctx-sys" cx="{CX}" cy="{CY}" r="{R}"/>'
           f'<text class="ctx-sysname" x="{CX}" y="{CY - 8}" text-anchor="middle">OJT Hub</text>'
           f'<text class="ctx-syssub" x="{CX}" y="{CY + 16}" text-anchor="middle">System</text>'
           f'<text class="ctx-syssub" x="{CX}" y="{CY + 36}" text-anchor="middle">(Context Level DFD)</text>')
ctx.append('</svg>')
context = '\n'.join(ctx)

# ================= State machine (giữ nguyên) =================
names = ['Đã nộp', 'Đang xét', 'Shortlist', 'Phỏng vấn', 'Có offer', 'Đã nhận']
trans = ['mở hồ sơ', 'chọn', 'chốt ca', 'đạt', 'SV nhận']
st = ['<svg class="dg dg--state" viewBox="0 0 890 190" role="img" aria-label="Vòng đời đơn ứng tuyển: Đã nộp, Đang xét, Shortlist, Phỏng vấn, Có offer, Đã nhận; từ Đang xét đến Có offer có thể chuyển sang Bị từ chối hoặc Rút / Hết hạn.">',
      '<defs><marker id="arr4" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
for i, n in enumerate(names):
    x = 10 + 150 * i
    kind = 'final' if i == len(names) - 1 else ('sv' if i == 0 else 'org')
    st.append(f'<rect class="dg-box dg-box--{kind}" x="{x}" y="30" width="110" height="44" rx="22"/>'
              f'<text class="dg-t" x="{x + 55}" y="56" text-anchor="middle">{esc(n)}</text>')
    if i < len(trans):
        st.append(f'<line class="dg-edge" x1="{x + 110}" y1="52" x2="{x + 148}" y2="52" marker-end="url(#arr4)"/>'
                  f'<text class="dg-label" x="{x + 130}" y="20" text-anchor="middle">{esc(trans[i])}</text>')
centers = [10 + 150 * i + 55 for i in range(1, 5)]
st.append(f'<path class="dg-edge dg-edge--dashed" d="M{centers[0]} 100H{centers[-1]}"/>')
for c in centers:
    st.append(f'<line class="dg-edge dg-edge--dashed" x1="{c}" y1="74" x2="{c}" y2="100"/>')
st.append('<path class="dg-edge dg-edge--dashed" d="M365 100V128" marker-end="url(#arr4)"/>'
          '<text class="dg-label dg-label--warn" x="373" y="118" text-anchor="start">bị loại / không đạt</text>'
          '<path class="dg-edge dg-edge--dashed" d="M615 100V128" marker-end="url(#arr4)"/>'
          '<text class="dg-label dg-label--warn" x="623" y="118" text-anchor="start">rút · từ chối · quá hạn</text>')
st.append('<rect class="dg-box dg-box--end" x="310" y="130" width="110" height="40" rx="20"/>'
          '<text class="dg-t dg-t--muted" x="365" y="155" text-anchor="middle">Bị từ chối</text>'
          '<rect class="dg-box dg-box--end" x="560" y="130" width="110" height="40" rx="20"/>'
          '<text class="dg-t dg-t--muted" x="615" y="155" text-anchor="middle">Rút / Hết hạn</text>')
st.append('</svg>')
state = '\n'.join(st)

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_dfd import context_ortho
from arch_usecase import arch, usecase
context = context_ortho()
archsvg = arch()
ucsvg = usecase()

tpl, out = sys.argv[1], sys.argv[2]
html = open(tpl, encoding='utf-8').read()
for k, v in {'{{FLOW1}}': flow1, '{{FLOW2}}': flow2, '{{FLOW3}}': flow3, '{{FLOW4}}': flow4, '{{CONTEXT}}': context,
             '{{STATE}}': state, '{{ARCH}}': archsvg, '{{USECASE}}': ucsvg}.items():
    if k in html:
        html = html.replace(k, v)
open(out, 'w', encoding='utf-8').write(html)
# xuất riêng từng sơ đồ thành file .svg độc lập (nộp kèm báo cáo)
if len(sys.argv) > 3:
    import os
    os.makedirs(sys.argv[3], exist_ok=True)
    for name, svg in (('OJT_FLOW_01.svg', flow1), ('OJT_FLOW_02.svg', flow2), ('OJT_FLOW_03.svg', flow3), ('OJT_FLOW_04.svg', flow4),
                      ('OJT_Context_Diagram.svg', context), ('OJT_System_Architecture.svg', archsvg), ('OJT_Use_Case.svg', ucsvg)):
        open(os.path.join(sys.argv[3], name), 'w', encoding='utf-8').write(svg)

def _standalone_css(page):
    """Lấy CSS sơ đồ trong trang, thay var(--x) bằng giá trị light để file .svg đứng riêng vẫn đúng màu."""
    import re
    tok = dict(re.findall(r'--([\w-]+):\s*([^;]+);', re.search(r':root \{(.*?)\n\}', page, re.S).group(1)))
    css = re.search(r'/\* UML activity swimlane.*?\n(.*?)\n\.sw--in', page, re.S).group(1)
    m = re.search(r'(\.a-user \{.*?)\n\.brand img\.brand__fpt', page, re.S)
    if m:
        css += m.group(1)
    for _ in range(3):
        css = re.sub(r'var\(--([\w-]+)\)', lambda m: tok[m.group(1)], css)
    return re.sub(r'\.dg--\w+ \{[^}]*\}\n', '', css)


if len(sys.argv) > 3:
    import re
    css = _standalone_css(html)
    font = "font-family: 'Be Vietnam Pro', system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif;"
    for f in os.listdir(sys.argv[3]):
        if not f.endswith('.svg'):
            continue
        p = os.path.join(sys.argv[3], f)
        svg = open(p, encoding='utf-8').read()
        if '<style>' in svg:
            continue
        svg = svg.replace('<svg class=', '<svg xmlns="http://www.w3.org/2000/svg" style="background:#ffffff;color:#1f2937;' + font + '" class=', 1)
        svg = re.sub(r'(<svg[^>]*>)', lambda m: m.group(1) + '<style>' + css + '</style>', svg, count=1)
        open(p, 'w', encoding='utf-8').write(svg)

# argv[4] (tùy chọn): file index.html đầy đủ (doctype/head) để deploy tĩnh lên Vercel
if len(sys.argv) > 4:
    i = html.index('</style>') + len('</style>')
    full = ('<!doctype html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="description" content="Phân tích đề tài SmartOJT — Nhóm 2 VETERAN, AI Modern Fall 2026">\n'
            '<link rel="icon" href="assets/logo-fpt.png">\n'
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
            + html[:i] + '\n</head>\n<body>\n' + html[i:] + '\n</body>\n</html>\n')
    open(sys.argv[4], 'w', encoding='utf-8').write(full)
print('ok')
