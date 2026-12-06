#!/usr/bin/env python3
"""long-table-shape-pass: the LT1b shape pass on the Long Table (note 126), one shot.

Reseeds from scripts/art/mock_buildings.long_table2 with its helpers swapped for shaped ones
(buttresses with form, panes with mullions, big quoins and keystones, spread ivy, a rubble
heap of cut blocks), recolours the dark openings to a dark interior, and builds the winter
siblings with drifted snow and bare ivy. Written once; the four PNGs are the source now and
long-table-seed.py is frozen. Run from art-source/ only to redo the whole pass:
    python3 objects/long-table-shape-pass.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
ST = np.array([px.STEP_OF[i] if i else -1 for i in range(len(px.TOKENS))])
W, H = 288, 212
EAVE = 110

LEDGES = []  # (x0, x1, y, rows) snow lies on these in winter
MODE = {"ivy": "leafy"}
_orig = {"masonry": mb.C.masonry, "disc": mb.C.disc}


# ---- shaped helpers ---------------------------------------------------------------------------
def masonry(self, x0, y0, x1, y1, ch=5, r="stone"):
    """Rough big blocks: wider and uneven, rows of 6 to 8, mortar not one flat colour."""
    if ch < 6:
        return _orig["masonry"](self, x0, y0, x1, y1, ch, r)
    rng = self.rng
    y, row = y0, 0
    while y <= y1:
        rh = ch + int(rng.choice([-1, 0, 0, 1]))
        x = x0 - int(rng.integers(0, 9)) - (4 if row % 2 else 0)
        while x <= x1:
            bw = int(rng.choice([8, 9, 10, 12, 14, 16]))
            base = int(rng.choice([2, 3, 3, 2, 3]))
            mortar = int(rng.choice([1, 1, 1, 1, 0, 2]))
            lit = rng.random() < 0.7
            for yy in range(y, min(y + rh, y1 + 1)):
                for xx in range(max(x, x0), min(x + bw, x1 + 1)):
                    s = base
                    if xx == x or yy == y + rh - 1:
                        s = mortar if (xx + yy) % 7 else 1
                    elif yy == y and lit:
                        s = min(base + 1, 4)
                    self.put(xx, yy, r, s)
            for _ in range(2):  # chips and stains
                cx, cy = int(rng.integers(x + 2, x + bw - 1)), int(rng.integers(y + 1, y + rh - 1))
                if x0 <= cx <= x1 and cy <= y1:
                    self.put(cx, cy, r, int(np.clip(base + rng.choice([-1, 1]), 1, 4)))
            x += bw
        y += rh
        row += 1


def disc_skip(self, cx, cy, rad, r, s):
    if r != "stone":
        _orig["disc"](self, cx, cy, rad, r, s)


def buttress(c, x, top, base, w=12):
    """Lit left face, shaded right face, stepped caps with a shadow under, a plinth."""
    cx = x + w // 2
    span = base - 8 - top
    cuts = [top, top + int(span * 0.34), top + int(span * 0.67), base - 7]
    widths = [w - 4, w - 2, w, w + 2]
    for k in range(4):
        y0, y1 = cuts[k], (cuts[k + 1] - 1 if k < 3 else base)
        ww = widths[k]
        xl, xr = cx - ww // 2, cx + ww // 2
        for y in range(y0, y1 + 1):
            for xx in range(xl, xr + 1):
                rel = xx - xl
                if rel == 0:
                    s = 1
                elif rel <= max(2, ww // 4):
                    s = 4 if (y + rel) % 9 else 3
                elif xr - xx <= 1:
                    s = 1 if xx == xr else 2
                elif xr - xx <= max(3, ww // 4):
                    s = 2
                else:
                    s = 3
                c.put(xx, y, "stone", s)
        # cap overhangs by one pixel each side, lit top, shadow row under
        c.rect(xl - 1, y0, xr + 1, y0, "stone", 4)
        c.put(xl - 1, y0, "stone", 3)
        c.rect(xl - 1, y0 + 1, xr + 1, y0 + 1, "stone", 3)
        c.put(xr + 1, y0 + 1, "stone", 1)
        c.rect(xl, y0 + 2, xr, y0 + 2, "stone", 1)
        LEDGES.append((xl, xr, y0, 2))
    # sloped cap on top of the pier
    hw = (w - 4) // 2
    for k, (hh, s) in enumerate(((hw - 3, 4), (hw - 2, 4), (hw - 1, 3))):
        yy = top - 2 + k
        c.rect(cx - hh, yy, cx + hh, yy, "stone", s)
        c.put(cx + hh, yy, "stone", 2)
    LEDGES.append((cx - hw + 3, cx + hw - 3, top - 2, 2))


def keystone(c, cx, y):
    c.rect(cx - 3, y, cx + 3, y + 5, "stone", 1)
    c.rect(cx - 2, y + 1, cx + 2, y + 5, "stone", 3)
    c.rect(cx - 2, y + 1, cx + 2, y + 2, "stone", 4)
    c.rect(cx + 2, y + 1, cx + 2, y + 5, "stone", 2)


def jamb_quoins(c, x_edge, side, y0, y1):
    """Alternating long and short dressed blocks up a jamb, outward from x_edge."""
    y, k = y1, 0
    while y > y0:
        bw = (9, 6)[k % 2] if side > 0 else (6, 9)[k % 2]
        bh = 7
        xa = x_edge + 1 if side > 0 else x_edge - bw
        xb = xa + bw - 1
        c.rect(xa, y - bh + 1, xb, y, "stone", 1)
        c.rect(xa + 1, y - bh + 2, xb - 1, y - 1, "stone", 3)
        c.rect(xa + 1, y - bh + 2, xb - 1, y - bh + 2, "stone", 4)
        c.rect(xb - 1, y - bh + 3, xb - 1, y - 1, "stone", 2)
        y -= bh
        k += 1


def arched_window(c, cx, sill, hw, h, state="lit"):
    cy = sill - h + hw
    inside = lambda x, y, rr: abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr)
    for y in range(cy - hw - 3, sill + 3):
        for x in range(cx - hw - 3, cx + hw + 4):
            if inside(x, y, hw + 3):
                ang = math.atan2(y - cy, x - cx)
                c.put(x, y, "stone", 4 if int(ang * 6) % 2 == 0 else 3)
            if inside(x, y, hw + 3) and not inside(x, y, hw + 2):
                c.put(x, y, "stone", 1)
            if not inside(x, y, hw):
                continue
            if state != "lit":
                c.put(x, y, "wall", 0)
                continue
            frame = not inside(x, y, hw - 1) or y >= sill - 1
            mull = x in (cx, cx + 1)
            trans = cy + 4 <= y <= cy + 5
            if frame or (mull and not trans):
                c.put(x, y, "stone", 1 if (frame or x == cx + 1) else 3)
            elif trans:
                c.put(x, y, "stone", 3 if y == cy + 4 else 1)
            elif y < cy + 4:  # upper panes: bright
                c.put(x, y, "glass", 2)
            else:  # lower panes: darker
                c.put(x, y, "glass", 1)
    if state == "lit":
        # highlight corners and glints, a darker lower edge on each pane
        for (xa, xb) in ((cx - hw + 1, cx - 1), (cx + 2, cx + hw - 1)):
            for k in range(4):
                c.put(xa + k, cy - hw + 5 + 4 - k + (2 if xa > cx else 0), "glass", 3) if k < 3 else None
            c.rect(xa, cy + 6, xa + 2, cy + 6, "glass", 2)
            c.put(xa, cy + 7, "glass", 2)
            c.rect(xa, sill - 3, xb, sill - 2, "glass", 0)
            c.put(xb, cy + 3, "glass", 1)
            c.put(xb - 1, cy + 3, "glass", 1)
            c.rect(xa + 1, cy + 8, xa + 1, cy + 10, "glass", 2)
    if state == "boarded":
        for off in (-8, 4, 14):
            y0 = cy + off
            c.rect(cx - hw - 3, y0, cx + hw + 3, y0 + 5, "post", 3)
            c.rect(cx - hw - 3, y0, cx + hw + 3, y0, "post", 4)
            c.rect(cx - hw - 3, y0 + 5, cx + hw + 3, y0 + 5, "post", 1)
            c.put(cx - hw - 2, y0 + 2, "stone", 3)
            c.put(cx + hw + 2, y0 + 2, "stone", 3)
    keystone(c, cx, cy - hw - 5)
    c.rect(cx - hw - 5, sill + 1, cx + hw + 5, sill + 3, "stone", 3)
    c.rect(cx - hw - 5, sill + 1, cx + hw + 5, sill + 1, "stone", 4)
    c.rect(cx - hw - 5, sill + 3, cx + hw + 5, sill + 3, "stone", 1)
    LEDGES.append((cx - hw - 5, cx + hw + 5, sill + 1, 2))


_kingdom_arch = mb.kingdom_arch


def kingdom_arch(c, cx, base, hw, h, **kw):
    cy = base - h + hw
    jamb_quoins(c, cx - hw - 5, -1, cy - 2, base)
    jamb_quoins(c, cx + hw + 5, +1, cy - 2, base)
    _kingdom_arch(c, cx, base, hw, h, **kw)
    keystone(c, cx, cy - hw - 8)


def lantern(c, x, y, glow=True):
    _lantern(c, x, y, glow=False)


_lantern = mb.lantern


def ivy(c, x, y0, y1, seed, width=3, sway=6):
    """Spread clumps: a heavy crown that hangs and tapers, side tendrils, loose strings."""
    if seed in (7, 9):
        return
    r = np.random.default_rng(seed)
    n = y1 - y0
    y1 = y0 + int(n * (0.7 + 0.3 * r.random()))
    mask = np.zeros((H, W), bool)

    def mk(yy, xx):
        if 0 <= yy < H and 0 <= xx < W:
            mask[yy, xx] = True

    pts, px_ = [], float(x)
    for y in range(y0, y1 + 1):
        px_ += r.normal(0, 0.8) + math.sin(y * 0.17 + seed) * 0.3
        px_ = min(max(px_, x - sway), x + sway)
        pts.append((px_, y))
    tend = []
    for k in range(3):
        i = int(r.integers(6, max(6, len(pts) - 8)))
        d = 1 if (k + seed) % 2 else -1
        ln = int(r.integers(7, 13))
        tend.append((pts[i][0], pts[i][1], d, ln))
    if MODE["ivy"] == "bare":
        for i, (xx, yy) in enumerate(pts):
            c.put(int(xx), yy, "leaf", 2)
            if i > len(pts) * 0.5:
                c.put(int(xx) + 1, yy, "leaf", 1)
        for (tx, ty, d, ln) in tend:
            for j in range(ln):
                c.put(int(tx + d * j * 0.9), int(ty + j * 0.55 + math.sin(j * 0.6) * 1.2), "leaf", 2)
            c.put(int(tx + d * ln * 0.9), int(ty + ln * 0.55), "leaf", 1)
        for _ in range(6):  # a few dead leaves hanging on
            xx, yy = pts[int(r.integers(0, len(pts)))]
            c.put(int(xx) + int(r.integers(-3, 4)), yy + int(r.integers(0, 4)), "leaf", 1)
        return
    wmax = 9 + (seed % 3)
    for i, (xx, yy) in enumerate(pts):
        t = i / max(1, len(pts) - 1)
        hw = wmax * (1.0 - 0.6 * t) / 2 + 1.6 * math.sin(i * 0.31 + seed) + r.normal(0, 0.5)
        if i % 9 < 2 and 0.15 < t:  # gaps so the mass breaks into clumps
            hw *= 0.45
        for xi in range(int(round(xx - hw)), int(round(xx + hw)) + 1):
            mk(yy, xi)
    for (tx, ty, d, ln) in tend:
        for j in range(ln):
            qx, qy = int(tx + d * j * 0.9), int(ty + j * 0.55 + math.sin(j * 0.6) * 1.2)
            mk(qy, qx)
            if j % 3 == 2 or j == ln - 1:
                for yy in range(qy - 3, qy + 3):
                    for xx in range(qx - 3, qx + 4):
                        if (xx - qx) ** 2 + (yy - qy) ** 2 <= 7 + int(r.integers(0, 4)):
                            mk(yy, xx)
    for _ in range(2):  # loose strings hanging off the end
        xx, yy = pts[-1]
        xs = int(xx) + int(r.integers(-3, 4))
        for j in range(int(r.integers(3, 9))):
            mk(min(H - 1, yy + j), xs)
        mk(min(H - 1, yy + 3), xs + 1)
    for yy, xx in zip(*np.nonzero(mask)):
        s = 3
        if yy < 1 or xx < 1 or xx > W - 2 or yy > H - 2:
            continue
        if not mask[yy - 1, xx - 1] or not mask[yy - 1, xx]:
            s = 5
        elif not mask[yy, min(W - 1, xx + 1)] or not mask[min(H - 1, yy + 1), xx]:
            s = 1 if r.random() < 0.6 else 2
        elif r.random() < 0.16:
            s = int(r.choice([2, 4]))
        c.put(int(xx), int(yy), "leaf", s)


# ---- rubble -----------------------------------------------------------------------------------
def block(c, x, yb, w, h, crack=False):
    y0 = yb - h + 1
    c.rect(x, y0, x + w - 1, yb, "stone", 0)
    c.rect(x + 1, y0 + 1, x + w - 2, yb - 1, "stone", 3)
    c.rect(x + 1, y0 + 1, x + w - 2, y0 + 2, "stone", 4)
    c.rect(x + w - 3, y0 + 3, x + w - 2, yb - 1, "stone", 2)
    c.rect(x + 1, y0 + 3, x + 1, yb - 1, "stone", 4)
    c.put(x, y0, "stone", 0)
    if crack:
        c.line(x + w - 4, y0 + 1, x + w - 7, y0 + 5, "stone", 1)
    LEDGES.append((x + 2, x + w - 3, y0 + 1, 2))


def rubble(c):
    for (xa, xb, ya) in ((74, 110, 197), (150, 204, 190)):  # the heaps' cast shadow on the wall
        for y in range(ya, 212):
            t = (y - ya) / (211 - ya)
            m = int((xb - xa) / 2 * (0.35 + 0.65 * t) + 1)
            for x in range((xa + xb) // 2 - m, (xa + xb) // 2 + m + 1):
                if t > 0.3 and c.ramp_at(x, y) == "stone":
                    c.put(x, y, "stone", 1)
    for (x, yb, w, h, cr) in ((78, 210, 15, 7, 0), (93, 210, 13, 6, 1), (84, 203, 11, 6, 0), (99, 204, 8, 5, 0),
                              (154, 210, 15, 7, 1), (169, 210, 17, 8, 0), (187, 210, 12, 6, 0),
                              (160, 203, 12, 6, 0), (176, 202, 10, 6, 1), (167, 197, 8, 5, 0)):
        block(c, x, yb, w, h, bool(cr))
    # a fallen beam lying across the right heap, end cut square
    x0, y0, x1, y1 = 156, 205, 186, 195
    n = x1 - x0
    for k in range(n + 1):
        xx = x0 + k
        yy = round(y0 + (y1 - y0) * k / n)
        c.put(xx, yy - 2, "post", 0)
        c.put(xx, yy - 1, "post", 4)
        c.put(xx, yy, "post", 3)
        c.put(xx, yy + 1, "post", 2)
        c.put(xx, yy + 2, "post", 1)
        c.put(xx, yy + 3, "post", 0)
    c.rect(x1 + 1, y1 - 2, x1 + 2, y1 + 2, "post", 0)
    c.put(x1 - 1, y1 + 1, "post", 4)


# ---- dark openings ----------------------------------------------------------------------------
def darken(a):
    out = a.copy()
    h, w = a.shape
    isw = RA[a] == "wall"
    K = lambda s: I[("stone", s)]
    # roof zone: per column, light at the top edge, deep below
    for x in range(w):
        col = np.nonzero(isw[: EAVE + 1, x])[0]
        if len(col):
            top = col[0]
            for y in col:
                out[y, x] = K(1) if y - top < 2 else K(0)
    # wall zone: components (windows, door, wall holes)
    seen = np.zeros_like(isw)
    for sy in range(EAVE + 1, h):
        for sx in range(w):
            if isw[sy, sx] and not seen[sy, sx]:
                comp, st = [], [(sx, sy)]
                seen[sy, sx] = True
                while st:
                    px_, py_ = st.pop()
                    comp.append((px_, py_))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            qx, qy = px_ + dx, py_ + dy
                            if 0 <= qx < w and 0 <= qy < h and isw[qy, qx] and not seen[qy, qx]:
                                seen[qy, qx] = True
                                st.append((qx, qy))
                xs = [p[0] for p in comp]
                ys = [p[1] for p in comp]
                x0, x1, y0 = min(xs), max(xs), min(ys)
                small = len(comp) < 120
                tops = {}
                for (px_, py_) in comp:
                    tops[px_] = min(tops.get(px_, 999), py_)
                for (px_, py_) in comp:
                    d = py_ - tops[px_]
                    s = 1 if d < (1 if small else 3) else 0
                    # a hint of the back wall: faint courses and joints
                    if not small and d > 5 and x0 + 3 < px_ < x1 - 2:
                        if (py_ - y0) % 11 == 0 and (px_ // 7 + py_ // 11) % 3 == 0:
                            s = 1
                    out[py_, px_] = K(s)
                if small:  # ragged corners on the wall holes
                    for (cx_, cy_) in ((x0, y0), (x1, y0), (x0, max(ys)), (x1, max(ys))):
                        out[cy_, cx_] = I[("stone", 2)]
                    for xx in range(x0, x1 + 1):
                        if (xx * 5) % 4:
                            out[max(ys) + 1, xx] = I[("stone", 1)]
    return out


# ---- snow -------------------------------------------------------------------------------------
def snow(a, ruined):
    out = a.copy()
    h, w = a.shape
    L = lambda n: I[("lawn", n)]
    yy_, xx_ = np.mgrid[0:h, 0:w]
    roof = ((RA[a] == "roof") | ((RA[a] == "leaf") & (yy_ <= EAVE))) & (yy_ <= EAVE)
    du = np.full((h, w), 99)
    dd = np.full((h, w), 99)
    ds = np.full((h, w), 99)
    for x in range(w):
        run = 99
        for y in range(h):
            run = run + 1 if roof[y, x] else 0
            du[y, x] = run if roof[y, x] else 0
        run = 99
        for y in range(h - 1, -1, -1):
            run = run + 1 if roof[y, x] else 0
            dd[y, x] = run if roof[y, x] else 0
    for y in range(h):
        run = 99
        for x in range(w):
            run = run + 1 if roof[y, x] else 0
            ds[y, x] = run if roof[y, x] else 0
        run = 99
        for x in range(w - 1, -1, -1):
            run = run + 1 if roof[y, x] else 0
            ds[y, x] = min(ds[y, x], run if roof[y, x] else 0)
    tt = lambda x: 4 + int(round(1.2 * math.sin(x * 0.21) + 0.8 * math.sin(x * 0.53 + 1)))
    tb = lambda x: 13 + int(round(3 * math.sin(x * 0.12 + 0.7) + 2 * math.sin(x * 0.31) + math.sin(x * 0.77)))
    cover = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            edge = ST[a[y, x]] == 0 and any(
                0 <= y + dy < h and 0 <= x + dx < w and a[y + dy, x + dx] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if roof[y, x] and not edge:
                # du counts the outline row as 1, so du-2 is the depth below it
                if du[y, x] - 2 < tt(x) or dd[y, x] - 1 <= tb(x) or ds[y, x] <= 4:
                    cover[y, x] = True
    for y in range(h):
        for x in range(w):
            if not cover[y, x]:
                continue
            lit = x < 198 + (y - 24) * 0.4
            above = y > 0 and cover[y - 1, x]
            below = y + 1 < h and cover[y + 1, x]
            below2 = y + 2 < h and cover[y + 2, x]
            if not above:
                s = 7 if lit else 5
            elif not below:
                s = 1
            elif not below2:
                s = 3
            else:
                s = 6 if lit else 4
            out[y, x] = L(s)
    # drift into the ruin: the hole's lower lip, snow on rafters and beams
    if ruined:
        dark = (RA[a] == "stone") & (ST[a] <= 1) & (yy_ <= EAVE)
        for y in range(h - 2):
            for x in range(w):
                if dark[y, x] and roof[y + 1, x]:
                    out[y, x] = L(5)
                    if dark[y - 1, x]:
                        out[y - 1, x] = L(2)
                elif dark[y, x] and roof[y + 2, x]:
                    out[y, x] = L(3)
        tim = (RA[a] == "post") & (yy_ <= EAVE)
        for y in range(1, h):
            for x in range(w):
                if tim[y, x] and not tim[y - 1, x] and ST[a[y, x]] >= 1:
                    out[y, x] = L(7)
                    if (x * 7 + y) % 3 and tim[y + 1, x] and ST[a[y + 1, x]] >= 1:
                        out[y + 1, x] = L(4)
    # ledges: sills, caps, rubble tops, coping, chimney cap
    ledges = list(LEDGES) + [(10, 277, 111, 2), (226, 242, 4, 2)]
    for (x0, x1, y, rows) in ledges:
        if rows == 0:
            continue
        for k in range(rows):
            for x in range(x0 + (k > 0), x1 + 1 - (k > 0)):
                if 0 <= y + k < h and RA[out[y + k, x]] in ("stone", "post") and ST[out[y + k, x]] >= 0:
                    out[y + k, x] = L((7, 2)[k] if rows == 2 else (7, 5, 1)[k])
    return out


# ---- build ------------------------------------------------------------------------------------
def build(ruined, winter):
    del LEDGES[:]
    MODE["ivy"] = "bare" if winter else "leafy"
    mb.C.masonry, mb.C.disc = masonry, disc_skip
    mb.buttress, mb.arched_window, mb.kingdom_arch, mb.ivy, mb.lantern = buttress, arched_window, kingdom_arch, ivy, lantern
    try:
        c = mb.long_table2(ruined)
    finally:
        mb.C.masonry, mb.C.disc = _orig["masonry"], _orig["disc"]
    if ruined:
        rubble(c)
    a = darken(c.a)
    return snow(a, ruined) if winter else a


if __name__ == "__main__":
    for ruined, name in ((True, "long-table-ruined"), (False, "long-table-restored")):
        px.write_indexed(build(ruined, False), os.path.join(HERE, name + ".png"))
        px.write_indexed(build(ruined, True), os.path.join(HERE, name + "-winter.png"))
    print("shape pass written")
