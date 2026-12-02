# -*- coding: utf-8 -*-
"""
layout_router.py - Bố cục lưới + định tuyến trực giao (maze router) cho Logical ERD.

Ý tưởng:
  1. Bố cục: mỗi bảng chiếm một ô (cột, hàng) của lưới có hàng cao thay đổi; hành lang giữa các cột/hàng
     đủ rộng cho nhiều đường song song. Bố cục được tìm bằng mô phỏng luyện kim (annealing) trên
     proxy "đường thẳng tâm-tâm" rồi chốt vào LAYOUT trong build_logical_erd.py.
  2. Định tuyến: lưới điểm bước G = 24px. Mỗi đường là chuỗi điểm lưới, tìm bằng Dijkstra có phạt
     góc cua và phạt sát đường khác. Điểm đã bị chiếm không được dùng lại, nên hai đường KHÔNG thể
     chồng hay cắt nhau, trừ khi router được phép "bắc cầu" qua một đường (ngoại lệ phi phẳng,
     phạt rất nặng, chỉ qua thẳng và vuông góc).
"""
import heapq
import math
import random

G = 24                     # bước lưới (px)
BOX_W = 270
HEADER_H = 30
ROW_H = 26
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]   # 0=E 1=S 2=W 3=N


def box_height(ncols):
    return HEADER_H + ROW_H * ncols


def ceil_g(v):
    return int(math.ceil(v / float(G))) * G


# ----------------------------------------------------------------------------- bố cục
class Grid(object):
    def __init__(self, names, heights, edges, col_gap, row_gap, x0=6 * G, y0=6 * G):
        self.names, self.h, self.edges = names, heights, edges
        self.col_gap, self.row_gap, self.x0, self.y0 = col_gap, row_gap, x0, y0

    def coords(self, cells):
        """cells: tên -> (cột, hàng). Trả về tên -> (x, y) góc trên-trái, khớp lưới G."""
        ncol = max(c for c, r in cells.values()) + 1
        nrow = max(r for c, r in cells.values()) + 1
        rowh = [0] * nrow
        for n, (c, r) in cells.items():
            rowh[r] = max(rowh[r], self.h[n])
        ys, y = [], self.y0
        for r in range(nrow):
            ys.append(y)
            y += ceil_g(rowh[r]) + self.row_gap
        pitch = ceil_g(BOX_W) + self.col_gap
        out = {}
        for n, (c, r) in cells.items():
            out[n] = (self.x0 + c * pitch, ys[r])
        return out


def rect(pos, h, n):
    x, y = pos[n]
    return x, y, x + BOX_W, y + h[n]


def seg_cross_proper(p, q, r, s):
    def o(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (v > 1e-9) - (v < -1e-9)
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0


def seg_hits_rect(p, q, rc, pad=0):
    x1, y1, x2, y2 = rc[0] - pad, rc[1] - pad, rc[2] + pad, rc[3] + pad
    # Liang-Barsky
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x1), (dx, x2 - p[0]), (-dy, p[1] - y1), (dy, y2 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return True


def proxy_cost(grid, cells, pairs):
    pos = grid.coords(cells)
    h = grid.h
    cen = {}
    rects = {}
    for n in grid.names:
        x, y = pos[n]
        cen[n] = (x + BOX_W / 2.0, y + h[n] / 2.0)
        rects[n] = (x, y, x + BOX_W, y + h[n])
    cross = hits = 0
    length = 0.0
    lines = []
    for a, b in pairs:
        pa, pb = cen[a], cen[b]
        length += abs(pa[0] - pb[0]) + abs(pa[1] - pb[1])
        lines.append((a, b, pa, pb))
        for n in grid.names:
            if n != a and n != b and seg_hits_rect(pa, pb, rects[n], 6):
                hits += 1
    for i in range(len(lines)):
        a1, b1, p1, q1 = lines[i]
        for j in range(i + 1, len(lines)):
            a2, b2, p2, q2 = lines[j]
            if a1 in (a2, b2) or b1 in (a2, b2):
                continue
            if seg_cross_proper(p1, q1, p2, q2):
                cross += 1
    xs = [r[2] for r in rects.values()]
    ys = [r[3] for r in rects.values()]
    area = (max(xs) / 1000.0) * (max(ys) / 1000.0)
    return 40.0 * cross + 14.0 * hits + length / 600.0 + 0.6 * area, cross, hits


def anneal(grid, cols, rows, seed, iters=40000, init=None):
    rnd = random.Random(seed)
    names = grid.names
    pairs = sorted(set((a, b) for a, b in grid.edges))
    cellset = [(c, r) for c in range(cols) for r in range(rows)]
    if init:
        cells = dict(init)
    else:
        cells = dict(zip(names, rnd.sample(cellset, len(names))))
    cur, cr, ht = proxy_cost(grid, cells, pairs)
    best = (cur, dict(cells), cr, ht)
    T0 = 30.0
    for it in range(iters):
        T = T0 * (1 - it / float(iters)) + 0.05
        new = dict(cells)
        a = rnd.choice(names)
        if rnd.random() < 0.45:
            free = [c for c in cellset if c not in new.values()]
            if not free:
                continue
            new[a] = rnd.choice(free)
        else:
            b = rnd.choice(names)
            if a == b:
                continue
            new[a], new[b] = new[b], new[a]
        c2, cr2, h2 = proxy_cost(grid, new, pairs)
        if c2 < cur or rnd.random() < math.exp((cur - c2) / T):
            cells, cur, cr, ht = new, c2, cr2, h2
            if cur < best[0]:
                best = (cur, dict(cells), cr, ht)
    return best


# ----------------------------------------------------------------------------- bộ định tuyến
class Router(object):
    BEND = 3.0
    ADJ = 1.4
    CROSS = 260.0

    def __init__(self, pos, heights, allow_cross=1, margin_cells=7):
        self.pos, self.h = pos, heights
        xs = [pos[n][0] + BOX_W for n in pos]
        ys = [pos[n][1] + heights[n] for n in pos]
        self.nx = int(max(xs) // G) + margin_cells + 2
        self.ny = int(max(ys) // G) + margin_cells + 2
        self.blocked = bytearray(self.nx * self.ny)
        for n in pos:
            x0, y0, x1, y1 = pos[n][0], pos[n][1], pos[n][0] + BOX_W, pos[n][1] + heights[n]
            for ix in range(int((x0 - G) // G), int((x1 + G) // G) + 2):
                px = ix * G
                if not (x0 - G < px < x1 + G):
                    continue
                for iy in range(int((y0 - G) // G), int((y1 + G) // G) + 2):
                    py = iy * G
                    if y0 - G < py < y1 + G and 0 <= ix < self.nx and 0 <= iy < self.ny:
                        self.blocked[iy * self.nx + ix] = 1
        self.occ = {}       # idx -> (edge_id, kind) kind: 'h','v','x' (góc/đầu mút)
        self.allow_cross = allow_cross
        self.crossings = []  # (idx, edge_new, edge_old)

    # --- cổng
    def ports(self, n):
        x0, y0 = self.pos[n]
        x1, y1 = x0 + BOX_W, y0 + self.h[n]
        out = []
        py = int(math.ceil((y0 + 14) / float(G))) * G
        while py <= y1 - 14:
            out.append((int((x0 - G) // G), int(py // G), 2, (x0, py)))        # trái, hướng ra = W
            out.append((int(ceil_g(x1 + G) // G), int(py // G), 0, (x1, py)))  # phải
            py += G
        px = int(math.ceil((x0 + 14) / float(G))) * G
        while px <= x1 - 14:
            out.append((int(px // G), int((y0 - G) // G), 3, (px, y0)))        # trên
            out.append((int(px // G), int(ceil_g(y1 + G) // G), 1, (px, y1)))  # dưới
            px += G
        res = []
        for ix, iy, d, anchor in out:
            if 0 <= ix < self.nx and 0 <= iy < self.ny and not self.blocked[iy * self.nx + ix] and (iy * self.nx + ix) not in self.occ:
                res.append((ix, iy, d, anchor))
        return res

    def route(self, eid, a, b, pref=None):
        nx, ny = self.nx, self.ny
        srcs = self.ports(a)
        dsts = self.ports(b)
        if not srcs or not dsts:
            return None
        goal = dict(((ix, iy), (d, anchor)) for ix, iy, d, anchor in dsts)
        gcx = sum(p[0] for p in goal) / float(len(goal))
        gcy = sum(p[1] for p in goal) / float(len(goal))
        occ, blocked = self.occ, self.blocked
        heap, best, parent = [], {}, {}
        cnt = 0
        for ix, iy, d, anchor in srcs:
            st = (ix, iy, d)
            best[st] = 0.0
            parent[st] = None
            heapq.heappush(heap, (abs(ix - gcx) + abs(iy - gcy), 0.0, cnt, st))
            cnt += 1
        end_state = None
        while heap:
            f, g, _, st = heapq.heappop(heap)
            if st[0] == 'END':
                end_state = st
                break
            if g > best.get(st, 1e18) + 1e-9:
                continue
            ix, iy, d = st
            if (ix, iy) in goal and len(parent) > 0:
                inward = (goal[(ix, iy)][0] + 2) % 4
                tot = g + (0 if d == inward else self.BEND)
                heapq.heappush(heap, (tot, tot, cnt, ('END', st, goal[(ix, iy)])))
                cnt += 1
            for nd in range(4):
                if nd == (d + 2) % 4:
                    continue
                dx, dy = DIRS[nd]
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < nx and 0 <= jy < ny):
                    continue
                jidx = jy * nx + jx
                if blocked[jidx]:
                    continue
                cost = 1.0 + (self.BEND if nd != d else 0.0)
                if jidx in occ:
                    if self.allow_cross <= 0 or nd != d:
                        continue
                    okind = occ[jidx][1]
                    if not ((okind == 'h' and nd in (1, 3)) or (okind == 'v' and nd in (0, 2))):
                        continue
                    kx, ky = jx + dx, jy + dy
                    if not (0 <= kx < nx and 0 <= ky < ny):
                        continue
                    kidx = ky * nx + kx
                    if blocked[kidx] or kidx in occ:
                        continue
                    cost = 2.0 + self.CROSS
                    jx, jy, jidx = kx, ky, kidx
                else:
                    for ddx, ddy in DIRS:
                        ax, ay = jx + ddx, jy + ddy
                        if 0 <= ax < nx and 0 <= ay < ny and (ay * nx + ax) in occ:
                            cost += self.ADJ
                            break
                ns = (jx, jy, nd)
                ng = g + cost
                if ng < best.get(ns, 1e18) - 1e-9:
                    best[ns] = ng
                    parent[ns] = st
                    heapq.heappush(heap, (ng + abs(jx - gcx) + abs(jy - gcy), ng, cnt, ns))
                    cnt += 1
        if end_state is None:
            return None
        last, ginfo = end_state[1], end_state[2]
        chain = []
        cur = last
        while cur is not None:
            chain.append(cur)
            cur = parent[cur]
        chain.reverse()
        full = [(chain[0][0], chain[0][1])]
        for s in chain[1:]:
            px, py = full[-1]
            qx, qy = s[0], s[1]
            steps = max(abs(qx - px), abs(qy - py))
            sx = (qx > px) - (qx < px)
            sy = (qy > py) - (qy < py)
            for k in range(1, steps + 1):
                full.append((px + sx * k, py + sy * k))
        src_anchor = None
        for ix, iy, d, anchor in srcs:
            if (ix, iy) == (chain[0][0], chain[0][1]) and d == chain[0][2]:
                src_anchor = anchor
                break
        return {"grid": full, "src_anchor": src_anchor, "dst_anchor": ginfo[1],
                "src_dir": chain[0][2], "dst_dir": ginfo[0]}

    def commit(self, eid, r):
        full = r["grid"]
        nx = self.nx
        for i, (ix, iy) in enumerate(full):
            idx = iy * nx + ix
            if idx in self.occ:
                # điểm cắt: đã được phép
                self.crossings.append((idx, eid, self.occ[idx][0]))
                self.allow_cross -= 1
                # đánh dấu điểm giao là 'x' để không ai dùng tiếp
                self.occ[idx] = (self.occ[idx][0], 'x')
                continue
            if 0 < i < len(full) - 1:
                a, b = full[i - 1], full[i + 1]
                kind = 'h' if (a[1] == iy and b[1] == iy) else ('v' if (a[0] == ix and b[0] == ix) else 'x')
            else:
                kind = 'x'
            self.occ[idx] = (eid, kind)
