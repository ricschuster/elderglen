#!/usr/bin/env python3
"""hermit-tower-seed: the note 138 O4 seed of Rosmarin's crooked tower (the hermit witch).

The crooked tower of mossy stone (note 09): a round tower of old, rough stone that leans to the
right as it rises (each course offset a little more, the courses tilted with the lean, the tower
narrowing a touch, a few courses stepping out of line and two projecting rough bands), moss in
the joints and on the shaded side, a crooked slate cone (the silver ramp, as the library flags)
tipped to the right with a dark eave and a bent iron finial, two round windows (one high up), a
lean-to herb garden at its foot with drying bunches, bottles by the shut door. No door overlays
and no props (note 139: the hermit's corner keeps counter hours with no door lock).

Canvas 112 by 200, bottom anchored (row 199 is the foot line), door centre x 56 on the 4th tile
column (x 48 to 63), the Forest footprint x 19 to 25, y 86 to 92, door (22, 92).
Helpers follow outpost2-shape-pass.py and library-shape-pass.py (copied and changed, not imported).
Run from the repo root:   python3 art-source/objects/hermit-tower-seed.py
"""
import math
import os
import sys

import numpy as np

FROZEN = False

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
ST = np.array([px.STEP_OF[i] if i else -1 for i in range(len(px.TOKENS))])
W, H = 112, 200
BASE, TOP = 198, 78  # last wall row (row 199 is the foot line) and the wall's top row
TIPX, TIPY, EY0, ARC, EHW = 83, 10, 76, 5, 26  # cone tip, eave end row, eave arc depth, half width
DOOR_X, DOOR_FOOT = 56, 196
S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]


def T(r, s):
    return I[(r, int(max(0, min(max(k for (rr, k) in I if rr == r), s))))]


# ---- the leaning tower ------------------------------------------------------------------------
def hgt(y):
    return (BASE - y) / (BASE - TOP)


def cx_of(y):
    """The tower's axis: it leans right, more as it rises, with a slight crook."""
    h = max(0.0, hgt(y))
    return 56 + 16 * h**1.5 + 1.2 * math.sin(h * 6.0)


def hw_of(y):
    return 21.5 - 2.5 * max(0.0, hgt(y))


def slope_of(y):
    h = max(0.01, hgt(y))
    return (24 * h**0.5 + 7.2 * math.cos(h * 6.0)) / (BASE - TOP)


def tower(c, rng):
    """Rough courses following the lean. Returns masks: the wall, the band tops, moss."""
    # course boundaries along the axis (heights 5 to 8), two projecting bands
    bounds, u = [0.0], 0.0
    while u < BASE - TOP + 12:
        u += float(rng.choice((5, 6, 6, 7, 7, 8)))
        bounds.append(u)
    bounds = np.array(bounds)
    nk = len(bounds)
    bands = {7, 14}
    jx = rng.choice((-1, 0, 0, 0, 1), nk)  # courses stepping out of line
    jw = rng.choice((-1, 0, 0, 1), nk)
    jx[list(bands)] = 0
    tones = rng.choice((0, 0, 0, -1, -1, 1), (nk, 40))
    chips = rng.random((nk, 40)) < 0.12
    offs = rng.integers(0, 9, nk)
    widths = [np.cumsum(rng.choice((6, 7, 8, 9, 10, 12, 13), 40)) - o for o in offs]
    wall = np.zeros((H, W), bool)
    band_top = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        cx, hw, s = cx_of(y), hw_of(y), slope_of(y)
        prev_bi = None
        for x in range(0, W):
            uu = (BASE - y) + s * (x - cx)
            k = int(np.searchsorted(bounds, uu, side="right")) - 1
            k = max(0, min(nk - 2, k))
            ex = 2 if k in bands else 0
            l = cx - hw + jx[k] - ex
            r = cx + hw + jx[k] + jw[k] + ex
            if not (l - 0.5 <= x <= r + 0.5):
                prev_bi = None
                continue
            ccx, chw = (l + r) / 2, (r - l) / 2
            t = max(-1.0, min(1.0, (x - ccx) / chw))
            arc = math.asin(t) * chw
            bi = int(np.searchsorted(widths[k], arc + 40))
            # the round's light: lit left, shaded right, a rim on the left edge
            if t < -0.8:
                base = 3
            elif t < -0.25:
                base = 4
            elif t < 0.3:
                base = 3
            elif t < 0.7:
                base = 2
            else:
                base = 1
            s_ = base + tones[k, bi % 40]
            fr = uu - bounds[k]
            top_row = (bounds[k + 1] - uu) < 1.0
            mortar = fr < 1.0
            joint = prev_bi is not None and bi != prev_bi
            if k in bands:
                s_ = base + (1 if top_row else -1 if fr < 1.6 else 0)
                if top_row:
                    band_top[y, x] = True
                mortar = fr < 0.8
                joint = joint and bi % 3 == 0
            elif top_row:
                s_ += 1
            if mortar or joint:
                s_ = 1 if t < 0.55 else 0
            elif chips[k, bi % 40] and top_row and t < 0.6 and (bi + x) % 4 == 0:
                s_ = 1
            if x <= l + 0.5 and not mortar:
                s_ = 4  # the rim light
            c.put(x, y, "stone", max(0, min(4, s_)))
            wall[y, x] = True
            prev_bi = bi
    return wall, band_top


def moss(c, wall, band_top, rng, y_lo=TOP + 4):
    """Moss in the joints (more on the shaded side), clumps on the shade side, on the band
    tops and round the foot; lit tops on the clumps."""
    for y in range(y_lo, BASE + 1):
        cx, hw = cx_of(y), hw_of(y)
        for x in range(W):
            if not wall[y, x]:
                continue
            t = (x - cx) / hw
            st = ST[c.a[y, x]]
            low = (BASE - y) < 16
            if st <= 1 and RA[c.a[y, x]] == "stone":
                p = 0.10 + 0.55 * max(0.0, t) + (0.3 if low else 0)
                if rng.random() < p:
                    c.put(x, y, "needle", 3 if t > 0.4 else 4)
    centres = [(0.75, 100, 4), (0.65, 116, 5), (0.8, 140, 4), (0.55, 158, 3), (0.7, 176, 6),
               (-0.6, 186, 4), (0.2, 192, 5), (0.85, 188, 5), (0.9, 122, 3), (-0.2, 150, 2)]
    for t0, cy, rad in centres:
        ccx = cx_of(cy) + t0 * hw_of(cy)
        for y in range(cy - rad - 2, cy + rad + 3):
            for x in range(int(ccx - rad - 3), int(ccx + rad + 4)):
                if not (0 <= x < W and 0 <= y < H and wall[y, x]):
                    continue
                d = math.hypot((x - ccx) / 1.3, y - cy) + rng.random() * 1.6
                if d < rad:
                    t = (x - cx_of(y)) / hw_of(y)
                    s = 3 if t > 0.5 else 4
                    if y < cy - rad * 0.4 and t < 0.6:
                        s += 1  # the clump's lit top
                    if d > rad - 1.0:
                        s -= 1
                    c.put(x, y, "needle", s)
    ys, xs = np.nonzero(band_top)
    for y, x in zip(ys, xs):
        t = (x - cx_of(y)) / hw_of(y)
        if rng.random() < 0.35 + 0.4 * max(0.0, t):
            c.put(x, y, "needle", 5 if t < 0 else 4)
            c.put(x, y - 1, "needle", 4 if t < 0 else 3)
            if rng.random() < 0.4 and wall[y + 2, x]:
                c.put(x, y + 2, "needle", 3)  # a strand hanging over the band's face


# ---- the cone ----------------------------------------------------------------------------------
ECX = None


def cone_tu(x, y):
    """(t, u) on the tipped cone: t 0 at the tip, 1 at the eave; u -1 left to 1 right."""
    L = EY0 - TIPY
    t = (y - TIPY) / L
    for _ in range(8):
        tt = max(0.02, min(1.0, t))
        cxt = TIPX + tt * (ECX - TIPX)
        hwt = EHW * tt**1.2
        u = max(-1.0, min(1.0, (x - cxt) / hwt))
        t = (y - TIPY - ARC * tt * (1 - u * u)) / L
    if t <= 0.0 or t > 1.0:
        return None
    cxt = TIPX + t * (ECX - TIPX)
    hwt = EHW * t**1.2
    u = (x - cxt) / hwt
    if abs(u) > 1.0:
        return None
    return t, u


def cone(c, rng):
    L = EY0 - TIPY
    nc = int(L / 3.6)
    tones = rng.choice((0, 0, 1, -1, 0), (nc + 2, 60))
    m = np.zeros((H, W), bool)
    lip = np.zeros((H, W), float)
    eave = {}
    for y in range(TIPY, EY0 + ARC + 1):
        for x in range(W):
            r = cone_tu(x, y)
            if r is None:
                continue
            t, u = r
            tw = t + 0.012 * math.sin(u * 4 + t * 9)  # the courses sag unevenly
            cf = tw * nc
            k = int(cf)
            fr = cf - k
            theta = math.asin(max(-1.0, min(1.0, u))) * EHW * t**1.2
            sw = 5.0
            si = int((theta + 60 + (k * 2.7) % sw) // sw)
            if u < -0.65:
                base = 3
            elif u < -0.1:
                base = 3
            elif u < 0.45:
                base = 2
            else:
                base = 1
            s = base + tones[min(k, nc + 1), si % 60]
            if fr > 0.74:
                s = base - 1  # the overlap shadow under each course
            elif fr < 0.28 and u < 0.45:
                s += 1  # the lit lower lip of the course above
            th_prev = math.asin(max(-1.0, min(1.0, u - 1.0 / max(1.0, EHW * t**1.2)))) * EHW * t**1.2
            if int((th_prev + 60 + (k * 2.7) % sw) // sw) != si and fr <= 0.74:
                s = base - 1 if u < 0 else 0  # a joint between slates
            if u < -0.93:
                s = 4  # the lit left edge
            c.put(x, y, "silver", max(0, min(4, s)))
            m[y, x] = True
            if fr < 0.3:
                lip[y, x] = u - 2 * (t < 0.12)
            eave[x] = max(eave.get(x, 0), y)
    # moss clumps on the lower courses
    for uc, tc, rad in ((-0.45, 0.84, 3), (0.5, 0.9, 4), (0.15, 0.7, 2), (0.75, 0.62, 2)):
        tt = tc
        cxt, hwt = TIPX + tt * (ECX - TIPX), EHW * tt**1.2
        ccx = cxt + uc * hwt
        ccy = TIPY + tt * L + ARC * tt * (1 - uc * uc)
        for y in range(int(ccy) - rad - 1, int(ccy) + rad + 2):
            for x in range(int(ccx) - rad - 2, int(ccx) + rad + 3):
                if 0 <= x < W and 0 <= y < H and m[y, x]:
                    d = math.hypot((x - ccx) / 1.4, y - ccy) + rng.random() * 1.2
                    if d < rad:
                        s = 4 if uc < 0.3 else 3
                        if y < ccy - 0.5:
                            s += 1
                        c.put(x, y, "needle", s)
    return m, eave, lip


def eave_under(c, eave, wall):
    """The dark eave underside below the slate edge and the cone's cast shade on the wall."""
    xs = sorted(eave)
    for x in xs:
        y0 = eave[x]
        for d, s in ((1, 0), (2, 1 if x < ECX - 8 else 0)):
            if y0 + d < H and (wall[y0 + d, x] or d == 1):
                c.put(x, y0 + d, "silver", s)
        for d in range(3, 9):  # the shade on the wall, deeper on the right
            y = y0 + d
            if y < H and wall[y, x] and RA[c.a[y, x]] in ("stone", "needle"):
                st = ST[c.a[y, x]]
                drop = 2 if d < 6 else 1
                if x > ECX:
                    drop += 1
                c.a[y, x] = T(RA[c.a[y, x]], st - drop)


# ---- windows and door --------------------------------------------------------------------------
def round_window(c, cx, cy, r):
    """A round window: rough stone surround lit upper left, deep reveal, dark glass, a cross."""
    sill = np.zeros((H, W), bool)
    for y in range(cy - r - 4, cy + r + 5):
        for x in range(cx - r - 4, cx + r + 5):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            lit = (dx + dy) < 0
            ang = math.atan2(dy, dx)
            if d <= r + 3.4:
                if d > r + 2.5:
                    c.put(x, y, "stone", 0 if not lit else 1)
                elif d > r + 0.6:
                    seg = int((ang + 4) * 2.2) % 2
                    s = (4 if lit else 2) - seg
                    if int((ang + 4) * 2.2) != int((math.atan2(dy, dx + 0.7) + 4) * 2.2):
                        s = 1  # joints between the rough surround stones
                    c.put(x, y, "stone", max(1, s))
                    if dy > r * 0.5:
                        sill[y, x] = True
                elif d > r - 0.6:
                    c.put(x, y, "stone", 1 if lit else 3)  # the reveal
                else:
                    s = 1
                    if dx + dy > 1:
                        s = 2
                    if dx + dy > r:
                        s = 3
                    c.put(x, y, "glass", s)
    for k in range(-r + 1, r):
        c.put(cx, cy + k, "post", 1)
        c.put(cx + k, cy, "post", 1)
    c.put(cx - 2, cy - 2, "glass", 3)
    return sill


def door(c):
    """A shut round topped plank door in a rough voussoir ring, iron straps, a ring pull."""
    hw, top = 7, DOOR_FOOT - 33
    cy = top + hw
    for y in range(top - 5, DOOR_FOOT + 1):
        for x in range(DOOR_X - hw - 5, DOOR_X + hw + 6):
            d = math.hypot(x - DOOR_X, y - cy)
            ins = lambda rr: abs(x - DOOR_X) <= rr and (y >= cy or d <= rr)
            if ins(hw + 4) and not ins(hw + 0.5):
                ang = math.atan2(y - cy, x - DOOR_X)
                seg = int((ang + 4) * 3.0) if y < cy else (y - cy) // 6 + 40
                lit = x < DOOR_X
                s = (4 if lit else 2) + (seg % 2) * (-1 if lit else 0)
                c.put(x, y, "stone", s)
                if not ins(hw + 3.5) and ins(hw + 4):
                    pass
                seg2 = int((math.atan2(y - cy, x - DOOR_X + 0.8) + 4) * 3.0) if y < cy else (y - cy + 1) // 6 + 40
                if seg2 != seg:
                    c.put(x, y, "stone", 1)
            if ins(hw + 0.5) and not ins(hw - 0.3):
                c.put(x, y, "stone", 0)
            elif ins(hw - 0.3):
                k = (x - (DOOR_X - hw)) % 4
                s = 1 if k == 3 else 3 if k == 0 else 2
                if x > DOOR_X + 3:
                    s -= 1 if s > 1 else 0
                c.put(x, y, "post", s)
    for yy in (cy + 2, DOOR_FOOT - 7):  # iron straps
        for x in range(DOOR_X - hw + 1, DOOR_X + hw):
            c.put(x, yy, "stone", 1)
            c.put(x, yy + 1, "stone", 0)
    c.ring(DOOR_X + 3, cy + 13, 1.8, "stone", 4)
    c.put(DOOR_X + 3, cy + 13, "post", 1)
    for k, (w, y) in enumerate(((11, 197), (13, 198))):  # the worn step
        c.rect(DOOR_X - w, y, DOOR_X + w, y, "stone", 4 if k == 0 else 2)
        c.put(DOOR_X + w, y, "stone", 1)


# ---- the lean-to herb garden ------------------------------------------------------------------
def lean_to(c, rng, winter):
    """A shed roof of old boards against the tower's left side, a planked back with a shelf of
    pots, a raised herb bed in front, drying bunches hung from the beam."""
    x0, x1, yt0, yt1 = 3, 41, 160, 145  # outer and tower ends, roof top rows there
    roof_top = {}
    shade = np.zeros((H, W), bool)
    # the back: planks in shade, a shelf with pots
    for x in range(x0 + 2, x1):
        ytop = round(yt0 + (yt1 - yt0) * (x - x0) / (x1 - x0)) + 7
        for y in range(ytop, 186):
            if c.ramp_at(x, y) == "stone":
                continue
            k = x % 5
            s = 0 if k == 4 else 1
            if y < ytop + 3:
                s = 0  # the roof's shadow on the back
            c.put(x, y, "post", s)
            shade[y, x] = True
    c.rect(x0 + 3, 171, x1 - 3, 171, "post", 3)
    c.rect(x0 + 3, 172, x1 - 3, 172, "post", 1)
    for px_, w, h, r, s in ((9, 4, 5, "bark", 3), (15, 3, 6, "glass", 2), (20, 5, 4, "bark", 4),
                            (27, 3, 5, "sage", 2), (31, 4, 3, "bark", 3)):
        c.rect(px_, 171 - h, px_ + w - 1, 170, r, s)
        c.rect(px_, 171 - h, px_, 170, r, min(s + 1, 4))
        c.rect(px_ + w - 1, 171 - h, px_ + w - 1, 170, r, max(s - 1, 1))
        if r == "bark":
            c.rect(px_, 171 - h - 1, px_ + w - 1, 171 - h - 1, "leaf", 3)  # a sprig in each pot
    # the roof: boards down the slope, moss, a fascia beam
    for x in range(x0 - 1, x1 + 1):
        ytop = round(yt0 + (yt1 - yt0) * (x - x0) / (x1 - x0))
        roof_top[x] = ytop
        for d in range(0, 7):
            y = ytop + d
            if c.ramp_at(x, y) == "stone" and d < 5 and x > x1 - 2:
                continue
            k = (x + d // 3) % 5
            if d < 5:
                s = 4 if d == 0 else (1 if k == 4 else 3 if d < 3 else 2)
                if (x * 7 + d) % 11 == 0:
                    s = 2
                c.put(x, y, "post", s)
            else:
                c.put(x, y, "post", 2 if d == 5 else 1)  # the fascia beam
    for x in range(x0 - 1, x1 + 1):  # moss on the boards, thick where they meet the tower
        y = roof_top[x]
        p = 0.25 + (0.6 if x > x1 - 8 else 0) + (0.3 if x < x0 + 5 else 0)
        if rng.random() < p:
            c.put(x, y, "needle", 4)
            c.put(x, y + 1, "needle", 3)
            if rng.random() < 0.5:
                c.put(x, y - 1, "needle", 3)
    # the post at the outer corner
    by = roof_top[x0] + 7
    c.rect(x0, by, x0 + 2, BASE, "post", 3)
    c.rect(x0, by, x0, BASE, "post", 4)
    c.rect(x0 + 2, by, x0 + 2, BASE, "post", 1)
    # drying bunches from the beam
    for bx, r, s in ((9, "thatch", 4), (14, "root", 2), (19, "leaf", 2), (24, "thatch", 3), (29, "root", 2),
                     (34, "sage", 3)):
        y0 = roof_top[bx] + 7
        c.rect(bx, y0, bx, y0 + 1, "post", 1)  # the string
        c.rect(bx - 1, y0 + 2, bx + 1, y0 + 2, "post", 2)  # the tie
        for k in range(6):
            w = (2, 2, 2, 1, 1, 0)[k]
            for x in range(bx - w, bx + w + 1):
                ss = s + (1 if x < bx else -1 if x > bx else 0)
                if k == 5:
                    ss = s - 1
                c.put(x, y0 + 3 + k, r, max(1, ss))
        if r in ("root", "thatch"):
            c.put(bx - 2, y0 + 4, "leaf", 2)  # stalk leaves showing
    # the raised bed: an edging board, herbs above it (a snow mound in winter)
    c.rect(x0 - 1, 190, x1 + 1, 198, "post", 2)
    c.rect(x0 - 1, 190, x1 + 1, 190, "post", 4)
    c.rect(x0 - 1, 191, x1 + 1, 191, "post", 3)
    c.rect(x0 - 1, 198, x1 + 1, 198, "post", 1)
    for x in range(x0 + 4, x1 + 1, 9):
        c.rect(x, 192, x, 197, "post", 1)
    c.rect(x0 - 1, 189, x1 + 1, 189, "soil", 2)
    if winter:
        return roof_top
    herbs = ((6, "sage", 5, 6), (12, "leaf", 6, 9), (19, "root", 4, 10), (25, "leaf", 5, 7), (31, "sage", 5, 8),
             (37, "leaf", 4, 6))
    for hx, r, hw, hh in herbs:
        for y in range(189 - hh, 189):
            fy = (y - (189 - hh)) / hh
            half = hw * (0.45 + 0.55 * math.sqrt(fy))
            for x in range(int(hx - half), int(hx + half) + 1):
                if rng.random() < 0.82:
                    top = max(k for (rr, k) in I if rr == r)
                    s = (3 if x < hx else 2) - (1 if fy > 0.7 else 0)
                    if r == "root":
                        s = 3 if (x + y) % 3 == 0 else 2
                        if fy > 0.6:
                            r_, s = "leaf", 2
                            c.put(x, y, r_, s)
                            continue
                    c.put(x, y, r, min(top, s))
    for fx, fy in ((11, 182), (14, 181), (25, 184), (27, 183), (37, 185)):  # chamomile heads
        c.put(fx, fy, "bloom", 2)
    return roof_top


# ---- bottles and the foot ----------------------------------------------------------------------
BOTTLES = ((67, 11, 4, "glass", 2), (72, 8, 4, "amber", 2), (76, 13, 5, "sage", 2), (81, 7, 3, "root", 3),
           (70, 5, 3, "azure", 2))


def bottles(c):
    tops = np.zeros((H, W), bool)
    for bx, h, w, r, s in BOTTLES:
        foot = 196 if bx != 70 else 198
        body_top = foot - h + 3
        for y in range(body_top, foot + 1):
            for x in range(bx, bx + w):
                ss = s + (1 if x == bx else -1 if x == bx + w - 1 else 0)
                if y == body_top:
                    ss = s + 1 if x < bx + w - 1 else s
                c.put(x, y, r, max(0, ss))
        nx = bx + w // 2 - (1 if w > 3 else 0)
        for y in range(foot - h, body_top):
            c.put(nx, y, r, s)
            if w > 3:
                c.put(nx + 1, y, r, max(0, s - 1))
        c.put(nx, foot - h - 1, "post", 3)  # the cork
        if w > 3:
            c.put(nx + 1, foot - h - 1, "post", 2)
        c.put(bx + 1, body_top + 1, r, max(k for (rr, k) in I if rr == r))  # a glint
        tops[foot - h - 1, nx : nx + (2 if w > 3 else 1)] = True
    return tops


def foot(c, wall, rng):
    """Ferns and moss tufts at the shaded foot, a few loose stones, the dark foot line."""
    for fx, h in ((84, 6), (88, 4), (29 + 0, 0)):
        if h == 0:
            continue
        for k in range(h):
            for d in (-k // 2 - 1, k // 2 + 1):
                c.put(fx + d, BASE - h + k + 1, "needle", 3 if d < 0 else 2)
            c.put(fx, BASE - h + k + 1, "needle", 2)
    for sx, sy in ((90, 196), (44, 197)):
        c.rect(sx, sy, sx + 3, sy + 2, "stone", 3)
        c.rect(sx, sy, sx + 1, sy, "stone", 4)
        c.rect(sx + 3, sy, sx + 3, sy + 2, "stone", 1)
    for x in range(W):
        if c.a[BASE, x]:
            c.put(x, BASE + 1, RA[c.a[BASE, x]] if RA[c.a[BASE, x]] != "lawn" else "stone", 0)


def finial(c):
    """A bent iron rod with a knob, leaning further than the tip (drawn after the outline)."""
    for x, y in ((TIPX, TIPY - 1), (TIPX, TIPY - 2), (TIPX + 1, TIPY - 3), (TIPX + 1, TIPY - 4), (TIPX + 2, TIPY - 5)):
        c.put(x, y, "silver", 0)
    for x, y, s in ((TIPX + 2, TIPY - 7, 2), (TIPX + 3, TIPY - 7, 1), (TIPX + 2, TIPY - 6, 1), (TIPX + 3, TIPY - 6, 0),
                    (TIPX + 1, TIPY - 7, 0), (TIPX + 2, TIPY - 8, 0), (TIPX + 3, TIPY - 8, 0), (TIPX + 4, TIPY - 7, 0),
                    (TIPX + 4, TIPY - 6, 0), (TIPX + 1, TIPY - 6, 0), (TIPX + 2, TIPY - 5, 0), (TIPX + 3, TIPY - 5, 0)):
        c.put(x, y, "silver", s)
    c.put(TIPX + 2, TIPY - 7, "silver", 3)


# ---- build -------------------------------------------------------------------------------------
def build(winter=False):
    global ECX
    rng = np.random.default_rng(1385)
    c = mb.C(W, H, 1385)
    ECX = cx_of(TOP) + 1
    wall, band_top = tower(c, rng)
    moss(c, wall, band_top, rng)
    sills = [round_window(c, int(round(cx_of(132) - 5)), 132, 5), round_window(c, int(round(cx_of(100) + 3)), 100, 6)]
    door(c)
    cone_m, eave, lip = cone(c, rng)
    eave_under(c, eave, wall)
    roof_top = lean_to(c, rng, winter)
    btops = bottles(c)
    foot(c, wall, rng)
    c.outline()
    finial(c)
    return c, dict(wall=wall, lip=lip, band_top=band_top, sills=sills, cone=cone_m, eave=eave, roof_top=roof_top,
                   btops=btops)


def snow_cap(out, a, mask, depth=2, bump=False):
    """A drift on the topmost pixels of `mask` per column (copied from the library)."""
    for x in range(W):
        col = np.nonzero(mask[:, x])[0]
        if not len(col):
            continue
        y0 = col[0]
        d = depth + (1 if bump and (x * 7) % 5 == 0 else 0)
        for k in range(d):
            if y0 + k < H:
                out[y0 + k, x] = S7 if k < d - 1 else S5
        if bump and y0 > 0 and not a[y0 - 1, x] and d > 2:
            out[y0 - 1, x] = S7


def make_winter():
    c, m = build(winter=True)
    a = c.a
    out = a.copy()
    # the cone: snow lies on the lip of each slate course (more on the lit side and low down),
    # a line along the lit left edge, and a bank on the eave
    ys, xs = np.nonzero(m["lip"] != 0)
    for y, x in zip(ys, xs):
        u = m["lip"][y, x]
        if u < -1.5:
            continue
        t = (y - TIPY) / (EY0 - TIPY)
        if u < 0.55 and ((x * 5 + y * 3) % 7 < 5 - (2 if t < 0.4 else 0)):
            out[y, x] = S7 if u < 0.15 else S6
            if y + 1 < H and m["cone"][y + 1, x] and m["lip"][y + 1, x] == 0:
                out[y + 1, x] = S5
    for x in range(W):
        col = [y for y in range(TIPY, EY0 + ARC + 1) if m["cone"][y, x]]
        if not col:
            continue
        r = cone_tu(x, col[0]) or (0.5, 0.0)
        if r[1] < 0.0:
            out[col[0], x] = S7
            if len(col) > 1:
                out[col[1], x] = S6
    for x, y0 in m["eave"].items():  # a bank along the eave
        for k in range(1, 4 + int(1.2 * math.sin(x * 0.7) + 1)):
            if m["cone"][y0 - k, x] and k < 4:
                out[y0 - k, x] = S7 if x < ECX + 6 else S6
    # the lean-to roof, the band tops, the sills, the bottles, the bed
    for x, yt in m["roof_top"].items():
        dd = 3 + (1 if (x * 5) % 7 == 0 else 0)
        for k in range(-1, dd):
            if 0 <= x < W:
                out[yt + k, x] = S7 if k < dd - 1 else S5
    bt = m["band_top"].copy()
    bt[:, ::5] = False  # broken: the moss and the stones show through
    snow_cap(out, a, bt, depth=1)
    for s in m["sills"]:
        snow_cap(out, a, s, depth=2)
    snow_cap(out, a, m["btops"], depth=1)
    for x in range(2, 44):  # a mound over the bed, dry stalks through it
        hgt_ = 4 + int(round(1.2 * math.sin(x * 0.5) + 0.8 * math.sin(x * 0.21)))
        for y in range(189 - hgt_, 190):
            out[y, x] = S7 if y > 189 - hgt_ else S6
        out[189 - hgt_ - 1, x] = I[("lawn", 0)] if False else out[189 - hgt_ - 1, x]
    for sx, h in ((8, 5), (13, 7), (19, 6), (26, 5), (32, 7), (37, 4)):
        for k in range(h):
            out[186 - k, sx + (k // 3)] = T("thatch", 2)
        out[186 - h, sx + h // 3] = T("thatch", 3)
    # outline the new snow edges where they meet empty pixels
    add = []
    for y in range(H):
        for x in range(W):
            if out[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and RA[out[yy, xx]] == "lawn":
                    add.append((x, y))
                    break
    for x, y in add:
        out[y, x] = T("silver", 1)
    return out


if __name__ == "__main__":
    if FROZEN:
        sys.exit("hermit-tower-seed is frozen; the PNGs are the source")
    c, _ = build()
    px.write_indexed(c.a, os.path.join(HERE, "hermit-tower.png"))
    px.write_indexed(make_winter(), os.path.join(HERE, "hermit-tower-winter.png"))
    print("wrote hermit-tower and hermit-tower-winter", c.a.shape)
