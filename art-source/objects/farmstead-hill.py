#!/usr/bin/env python3
"""farmstead-hill: the forest farmstead as one long low hill with the byre dug into it (note 138,
"New shape", the owner's ruling of 2026-12-19c).

Draws farmstead.png and farmstead-winter.png from nothing (no picture is read back, so a rerun gives
the same result):
  - one turf outline (TOP_PTS) from the ground at the far left, over the home, down behind the byre
    roof and to the ground at the far right; turf and earth are painted the way the approved
    burrow-gardener paints them (gentle light, blade strokes, hanging fringe, earth as a patch);
  - two round windows with heavy stone rings on one row, a short chimney standing in the turf;
  - the byre in the approved barn's manner: block cut ridge with liggers and a scalloped skirt,
    combed thatch in three zones, lit and dark hips, a thick rolled eave, a thatched gable (here over
    the loft hatch), oak frame, limewash, rubble footing; two open timber framed bays (a cow behind a
    low rail, stacked hay) and a water trough between them;
  - winter: the same shapes, `needle` turf, snow on the crown, the thatch and the ledges.
It also settles two small pictures in place (safe to repeat): the bale in farmstead-props.png goes to
the dull hay ramp, and the doorway in farmstead-door-open.png to a dark room with one low glow.
The door overlays' geometry, the canvas, the foot row and the other props are not touched.

Run from anywhere:  python3 art-source/objects/farmstead-hill.py
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402

FROZEN = True  # the pictures have had their hand pass (farmstead-hand.py); the PNGs are the source

_spec = importlib.util.spec_from_file_location("br1b", os.path.join(HERE, "burrow-retired-shape-pass.py"))
br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(br)  # Canvas, chimney, smoke, snow_cap (the gardener's helpers)

I = px.INDEX_OF
W, H = 256, 160
FOOT = 158  # the last drawn row above the outline
CX = 72  # the red door
LIP = 103  # the turf lip over the earth patch
BANK = 154  # the grass bank at the earth's foot
# the hill's outline, x then top row: one soft loaf, highest over the home
TOP_PTS = ((2, 157), (5, 144), (10, 128), (17, 109), (26, 89), (36, 72), (48, 59), (61, 51), (74, 48), (89, 49),
           (108, 53), (132, 58), (160, 61), (188, 63), (208, 64), (224, 67), (236, 76), (245, 92), (250, 114),
           (253, 138), (254, 157))
WIN = (39, 105)  # window centres, one row
WIN_Y, WIN_R = 127, 6
CHIM = (101, 64, 83, 9)  # x, top, foot row, width
# the byre
BC = 187  # its middle: everything but the light is laid out from here
WALL = (132, 242)
EAVE = (127, 247)
RIDGE = 70  # the ridge's top row
LT = 105  # the eave roll's top row (5 rows, then the dark line)
BEAM = 111
BAYS = ((137, 172), (202, 237))
HEAD = 118  # the bays' top row
PLINTH = 151
GAB = 83  # the gable's apex row
GAB_SL = 1.45  # rows per pixel along its rakes


def noise(seed, passes):
    """Smooth 0 to 1 noise on this canvas."""
    n = np.random.default_rng(seed).random((H, W))
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def hill_top():
    """The outline's top row per column: a monotone cubic through TOP_PTS."""
    xs, ys = (np.array(v, float) for v in zip(*TOP_PTS))
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.concatenate([[d[0]], np.zeros(len(d) - 1), [d[-1]]])
    for i in range(1, len(d)):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    out = {}
    for x in range(int(xs[0]), int(xs[-1]) + 1):
        i = min(int(np.searchsorted(xs, x, "right")) - 1, len(d) - 1)
        t = (x - xs[i]) / h[i]
        y = ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
             + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
        out[x] = int(round(y + 0.6 * math.sin(x * 0.37) * (40 < x < 225)))
    return out


TOPS = hill_top()


def lip_of(x):
    sag = min(12, 5 * (abs(x - CX) / 42) ** 2.4)  # the lip bends down at both ends into the flanks
    return LIP + int(round(sag + 1.5 * math.sin(x * 0.23 + 1) + 0.8 * math.sin(x * 0.61)))


def hill_mask():
    m = np.zeros((H, W), bool)
    for x, y in TOPS.items():
        m[y : FOOT + 1, x] = True
    return m


def step(c, x, y, d, lo=1, hi=6):
    """Move a pixel d steps along its own ramp."""
    if c.a[y, x]:
        c.put(x, y, px.RAMP_OF[c.a[y, x]], min(hi, max(lo, px.STEP_OF[c.a[y, x]] + d)))


# ---- the hill ----------------------------------------------------------------------------------

def patch_mask(m, fn):
    """The earth patch round the door: turf wraps both of its sides down to the ground."""
    e = np.zeros((H, W), bool)
    for y in range(LIP - 3, BANK + 1):
        sp = min(1.0, max(0.0, (y - LIP) / (BANK - LIP)))
        xl = 35 - 15 * sp ** 1.1 + (fn[y, 30] - 0.5) * 4
        xr = 112 + 9 * sp ** 1.1 + (fn[y, 110] - 0.5) * 4
        for x in range(W):
            e[y, x] = m[y, x] and xl <= x <= xr and y >= lip_of(x)
    return e


def earth(c, e, fn, winter):
    rng = np.random.default_rng(77)
    for y, x in zip(*np.nonzero(e)):
        k = y - lip_of(x)
        lvl = 3.1 - 0.7 * (x - CX) / 46 + 0.2 * (y - LIP) / 50 + (fn[y, x] - 0.5) * 1.6
        wob = (y - 84 + int(2 * math.sin(x * 0.2))) % 6
        lvl += -0.9 if wob == 0 else 0.5 if wob == 1 else 0
        for ax, ay, ar in ((CX, 146, 23), (WIN[0], WIN_Y, 12), (WIN[1], WIN_Y, 12)):
            dd = math.hypot((x - ax) * (0.9 if ax == CX else 1), y - ay)
            if dd < ar:
                lvl -= 1.0 * (1 - dd / ar)  # darker round the openings
        s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
        c.put(x, y, "soil", 1 if k < 2 else min(s, 2) if k < 4 else s)
    for _ in range(60):
        x, y = int(rng.integers(26, 118)), int(rng.integers(LIP + 4, BANK))
        if e[y, x]:
            c.put(x, y, *(("soil", 4) if rng.random() < 0.5 else ("bark", 3)))
    # stones in four groups
    for sx, sy, rx, ry in ((54, 111, 3, 2), (60, 115, 1, 1), (49, 115, 1, 1),
                           (90, 113, 2, 2), (95, 110, 1, 1),
                           (33, 146, 3, 2), (39, 149, 2, 1), (28, 149, 1, 1),
                           (109, 147, 3, 2), (102, 150, 2, 1), (115, 150, 1, 1)):
        for y in range(sy - ry, sy + ry + 1):
            for x in range(sx - rx, sx + rx + 1):
                u, v = (x - sx) / (rx + 0.5), (y - sy) / (ry + 0.5)
                if u * u + v * v <= 1 and e[y, x]:
                    s = 1 if u * u + v * v > 0.62 and (y > sy or x > sx) else 4 if u + v < -0.6 else 2 if u + v > 0.7 else 3
                    c.put(x, y, "stone", s)
        for x in range(sx - rx + 1, sx + rx + 1):
            if c.ramp_at(x, sy + ry + 1) == "soil":
                c.put(x, sy + ry + 1, "soil", 1)
    for x0, run in ((47, "001110"), (79, "00-1-100"), (99, "00010")):  # roots under the lip
        x, y = x0, lip_of(x0) + 1
        for ch in run.replace("-1", "m"):
            y += 1
            x += {"0": 0, "1": 1, "m": -1}[ch]
            c.put(x, y, "bark", 3)
            c.put(x + 1, y, "bark", 2)


def turf(c, m, e, winter):
    n1, n2 = noise(5, 3), noise(9, 1)
    rng = np.random.default_rng(78)
    for y, x in zip(*np.nonzero(m & ~e)):
        d = y - TOPS[x]
        lvl = 3.95 - 0.6 * x / W - 0.75 * min(1, d / 55) + (n1[y, x] - 0.5) * 1.5 + (n2[y, x] - 0.5) * 0.7
        if x > 218:
            lvl -= 0.7 * min(1, (x - 218) / 26)  # the far flank turns from the light
        if y > LIP and x < 40:
            lvl += 0.35
        if d < 5:
            lvl += 0.7 if x < 190 else 0.2  # a light rim along the top
        if y > LIP and ((x + 1 < W and e[y, x + 1]) or (x and e[y, x - 1])):
            lvl -= 0.9  # the turf's edge beside the earth
        if y >= BANK + 2:
            lvl -= 0.8
        if WALL[0] - 7 <= x < WALL[0] and y > LT:
            lvl -= 1.3 * (x - WALL[0] + 8) / 8  # the byre's shade on the bank
        s = 5 if lvl > 4.6 else 4 if lvl > 3.5 else 3 if lvl > 2.5 else 2
        c.put(x, y, *(("leaf", s) if lvl > 1.5 else ("turf", 2)))
    for _ in range(330):  # blade strokes, in loose drifts where the noise is high
        x, y = int(rng.integers(4, 252)), int(rng.integers(52, 156))
        if m[y, x] and m[y + 1, x] and not e[y, x] and not e[y + 1, x] and n1[y, x] > 0.42:
            cur = px.STEP_OF[c.a[y, x]]
            c.put(x, y, "leaf", min(5, cur + 1))
            c.put(x, y + 1, "leaf", max(2, cur - 1))
    for _ in range(75):  # small tufts: a lit fan of blades over its own shade
        x, y = int(rng.integers(12, 244)), int(rng.integers(54, 150))
        if not m[y - 2, x] or y - TOPS[x] < 5 or e[y - 2 : y + 2, x - 3 : x + 4].any():
            continue
        for dx, dy, s in ((-2, -1, 4), (-1, 0, 3), (0, -2, 5), (0, -1, 4), (0, 0, 3), (1, 0, 3), (2, -1, 4),
                          (-1, 1, 2), (0, 1, 2), (1, 1, 2)):
            c.put(x + dx, y + dy, "leaf", s)
    for x in range(W):  # the fringe hanging over the earth
        y0 = lip_of(x)
        if e[y0, x] and rng.random() < 0.75:
            ln = int(rng.integers(1, 5))
            for k in range(ln):
                c.put(x, y0 + k, "leaf", 3 if k < ln - 1 else 2)
    for x in range(20, 124):  # the bank at the earth's foot
        if not m[BANK, x]:
            continue
        up = int(rng.integers(0, 3)) + (1 if x < 30 or x > 112 else 0)
        for y in range(BANK + 1 - up, BANK + 1):
            c.put(x, y, "leaf", 4 if y == BANK + 1 - up and rng.random() < 0.5 else 3)
    if winter:
        return
    for x, y0 in TOPS.items():  # tufts on the silhouette
        if rng.random() < 0.34 and 4 < x < 251:
            for k in range(int(rng.integers(1, 3))):
                c.put(x, y0 - 1 - k, "leaf", 4 if x < 150 else 3)
    cols = (("bloom", 2), ("cream", 4), ("bloom", 1), ("cream", 3))
    for k0, (fx, fy) in enumerate(((31, 86), (54, 66), (88, 84), (126, 74), (16, 128), (117, 101))):
        for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
            c.put(fx + dx, fy + dy, *cols[(k + k0) % 4])
            c.put(fx + dx, fy + dy + 1, "leaf", 2)


def window(c, cx, cy, winter):
    """The gardener's round window, one pixel bigger, with a heavier ring."""
    r = WIN_R
    for y in range(cy - r - 4, cy + r + 5):
        for x in range(cx - r - 4, cx + r + 5):
            d = math.hypot(x - cx, y - cy)
            if d > r + 2.4:
                continue
            lit = ((x - cx) + (y - cy)) / max(d, 0.5)
            s = 4 if lit < -0.45 else 2 if lit > 0.6 else 3
            if d > r + 1.6 and lit > 0.1:
                s = 1
            c.put(x, y, "stone", s)
    for k in range(8):  # joints between the ring's stones
        a = k * math.pi / 4 + 0.39
        for rr in (r + 0.7, r + 1.5):
            c.put(round(cx + rr * math.cos(a)), round(cy + rr * math.sin(a)), "stone", 2 if k in (3, 4, 5) else 1)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r - 0.6:
                c.put(x, y, "glass", 2 if y < cy else 1)
            elif d <= r + 0.3:
                c.put(x, y, "timber", 1)
    for k in range(-r + 1, r):
        c.put(cx + k, cy, "timber", 3)
        c.put(cx, cy + k, "timber", 3)
    for dx, dy in ((-3, -2), (-2, -3), (-2, -2), (2, 3), (3, 2)):
        c.put(cx + dx, cy + dy, "glass", 3 if dx < 0 else 2)
    c.rect(cx - r - 2, cy + r + 2, cx + r + 2, cy + r + 2, "stone", 4)
    c.rect(cx - r - 2, cy + r + 3, cx + r + 2, cy + r + 3, "stone", 2)
    c.rect(cx - r - 1, cy + r + 4, cx + r + 2, cy + r + 4, "soil", 1)
    if winter:
        c.rect(cx - r - 2, cy + r + 2, cx + r + 2, cy + r + 2, "lawn", 7)
        c.rect(cx - 2, cy - r - 2, cx + 2, cy - r - 2, "lawn", 7)
        for dx in (-4, -3, 3, 4):
            c.put(cx + dx, cy - r - 1, "lawn", 7 if dx < 0 else 2)


def hill_snow(c, m, e):
    """One rounded cap along the whole crown, thickest over the home, with a soft lower edge."""
    n = noise(21, 4)
    for x, y0 in TOPS.items():
        near = [TOPS.get(x + k, FOOT) for k in range(-9, 10)]
        steep = max(near) - min(near)  # the cap thins out down the flanks
        if y0 > 104:
            continue
        ln = 8.5 * max(0.25, 1 - steep / 60) + (n[70, x] - 0.5) * 7 + (3 if 45 < x < 110 else 0)
        ln = int(round(max(3, ln) + min(10, 0.22 * steep)))
        if x > 225:
            ln = min(ln, 6)
        for k in range(ln):
            y = y0 + k
            if m[y, x] and not e[y, x] and c.ramp_at(x, y) == "needle":
                c.put(x, y, "lawn", 1 if k == ln - 1 else 2 if k == ln - 2 else (1 if k else 2) if x > 226 else 7 if x < 150 or k < 3 else 6)
    rng = np.random.default_rng(31)
    for y, x in zip(*np.nonzero(e)):  # a dusting on the stones and the bank
        if c.ramp_at(x, y) == "stone" and c.ramp_at(x, y - 1) == "soil":
            c.put(x, y, "lawn", 6)
    for x in range(22, 122):
        if rng.random() < 0.6:
            for y in range(BANK - 5, FOOT):
                if c.ramp_at(x, y) == "needle" and not (50 < x < 94):
                    c.put(x, y, "lawn", 6)
                    break


# ---- the byre ----------------------------------------------------------------------------------

def roof_x(y):
    """Left edge and left hip line of the roof on a row; the right side mirrors them."""
    u = min(1, max(0, (y - RIDGE) / (LT - RIDGE)))
    xl = EAVE[0] + 17 * (1 - u) ** 1.25 + 0.5 * math.sin(y * 0.9)
    return xl, xl + 1.5 + 8 * u


def thatch(c):
    """The main roof. Returns its mask and the three plane masks."""
    jit = noise(41, 1)
    rng = np.random.default_rng(42)
    plane, lhip, rhip = (np.zeros((H, W), bool) for _ in range(3))
    for y in range(RIDGE + 2, LT):
        xl, xh = roof_x(y)
        _xr, xhr = roof_x(y + 7)
        for x in range(W):
            mx = 2 * BC - x
            if x < xl or mx < xl + 0.4 * math.sin(y * 1.3):
                continue
            plane[y, x] = True
            lhip[y, x], rhip[y, x] = x < xh, mx < xhr
            a = RIDGE + 20 - 5 * (x - 140) / 100 + round((jit[20, x] - 0.5) * 9)
            b = LT - 8 - 4 * (x - 140) / 100 + round((jit[60, x] - 0.5) * 11)
            s = 5 if y < a else 4 if y < b else 3
            if lhip[y, x]:
                s = 5 if y < LT - 10 else 4
            elif rhip[y, x]:
                s = 3
            c.put(x, y, "thatch", s)
    for _ in range(250):  # straw, one streak at a time down the fall line
        x, y = int(rng.integers(EAVE[0], EAVE[1])), int(rng.integers(RIDGE + 10, LT - 5))
        d, ln = (-0.4 if lhip[y, x] else 0.4 if rhip[y, x] else 0), int(rng.integers(3, 8))
        up = rng.random() < 0.45
        base = px.STEP_OF[c.a[y, x]] if plane[y, x] else 0
        if (lhip[y, x] or rhip[y, x]) and rng.random() < 0.6:
            continue
        for t in range(ln):
            xx, yy = round(x + d * t), y + t
            if base and plane[yy, xx] and yy < LT - 1:
                c.put(xx, yy, "thatch", min(6, base + 1) if up else max(2, base - 1))
    for y in range(RIDGE + 8, LT - 1):  # the arrises, and the rims against the turf
        xs = np.nonzero(plane[y])[0]
        l, r = np.nonzero(lhip[y])[0], np.nonzero(rhip[y])[0]
        if len(l):
            c.put(l[-1] + 1, y, "thatch", 6 if y < LT - 12 else 5)
        if len(r):
            c.put(r[0], y, "thatch", 2)
        c.put(xs[0], y, "thatch", 3)
        c.put(xs[-1], y, "thatch", 2)
    for x in np.nonzero(plane[LT - 1])[0]:
        c.put(x, LT - 1, "thatch", 2)
    # the ridge: a block cut band with two hazel liggers and a scalloped skirt
    x0, x1 = round(roof_x(RIDGE)[0]), 2 * BC - round(roof_x(RIDGE)[0])
    for y in range(RIDGE, RIDGE + 8):
        ins = {0: 3, 1: 1}.get(y - RIDGE, 0)
        for x in range(x0 + ins, x1 - ins + 1):
            s = 6 if y < RIDGE + 3 else 5
            c.put(x, y, "thatch", s - 1 if x > x1 - 7 else s)
            plane[y, x] = True
    for ly in (RIDGE + 3, RIDGE + 6):
        for x in range(x0 + 2, x1 - 1):
            c.put(x, ly, "bark", 3 if (x + ly) % 3 else 2)
    for x in range(x0 + 8, x1 - 3, 8):
        c.put(x, RIDGE + 4, "thatch", 4)
        c.put(x, RIDGE + 5, "thatch", 4)
    for x in range(x0 + 1, x1):
        k = (x - x0) % 6
        c.put(x, RIDGE + 8, "thatch", 5 if k in (1, 2, 3, 4) else 2)
        c.put(x, RIDGE + 9, "thatch", 2 if k in (1, 4) else 5 if k in (2, 3) else px.STEP_OF[c.a[RIDGE + 9, x]] or 4)
        if k in (2, 3):
            c.put(x, RIDGE + 10, "thatch", 2)
    # the eave: a thick roll, lit on top, dark below
    for k, s in enumerate((6, 5, 4, 3, 2)):
        for x in range(EAVE[0] + (k == 0), EAVE[1] + 1 - (k == 0)):
            t = s - 1 if x > EAVE[1] - 12 and k < 3 else s
            c.put(x, LT + k, "thatch", 2 if k == 3 and (x * 7) % 5 == 0 else t)
            plane[LT + k, x] = True
    return plane, lhip, rhip


def frame(c):
    """Limewash, oak, the dark bays and the rubble footing."""
    x0, x1 = WALL
    rng = np.random.default_rng(43)
    daub = noise(44, 1)
    for y in range(BEAM, FOOT + 1):
        for x in range(x0, x1 + 1):
            c.put(x, y, "limewash", 6 if daub[y, x] > 0.8 else 4 if daub[y, x] < 0.24 else 5)
    for k, s in enumerate((3, 3, 2, 1)):  # the wall plate under the eave
        for x in range(x0 - 2, x1 + 3):
            c.put(x, BEAM + k, "siding", 2 if s == 3 and rng.random() < 0.08 else s)
    for x in range(x0 - 2, x1 + 3):
        c.put(x, BEAM, "siding", 1)  # the eave's own shade
    for b0, b1 in BAYS:
        for y in range(BEAM + 4, HEAD):  # the panel over the bay is shaded by the eave
            for x in range(b0, b1 + 1):
                c.put(x, y, "siding", (5, 3, 1)[min(2, y - BEAM - 4)])
        for y in range(HEAD, FOOT + 1):
            for x in range(b0, b1 + 1):  # the back wall: dark planks, darker under the plate
                s = 0 if (x - b0) % 6 == 5 or y < HEAD + 5 else 1
                c.put(x, y, "siding", s)
        for y in range(HEAD, HEAD + 10):  # curved braces make the arch
            for x in range(b0, b1 + 1):
                d = min(x - b0, b1 - x)
                edge = 10 - math.sqrt(max(0, 100 - (10 - (y - HEAD)) ** 2))
                if d <= edge:
                    c.put(x, y, "siding", 5 if d > edge - 1.2 and x < b0 + 12 else 2 if d > edge - 1.2 else 3)
    for p0, p1 in ((x0, x0 + 4), (BAYS[0][1] + 1, BAYS[0][1] + 4), (BAYS[1][0] - 4, BAYS[1][0] - 1), (x1 - 4, x1)):
        for y in range(BEAM + 4, PLINTH):
            for x in range(p0, p1 + 1):
                s = 5 if x == p0 else 1 if x == p1 else 2 if (y * 3 + x * 5) % 23 < 2 else 3
                c.put(x, y, "siding", s)
    m0, m1 = BAYS[0][1] + 5, BAYS[1][0] - 5  # the middle panel: a rail, shade under the plate
    for x in range(m0, m1 + 1):
        c.put(x, BEAM + 4, "limewash", 2)
        c.put(x, BEAM + 5, "limewash", 3)
        c.put(x, 133, "siding", 5)
        c.put(x, 134, "siding", 3)
        c.put(x, 135, "siding", 1)
    for y in range(BEAM + 4, PLINTH):
        if c.ramp_at(m0, y) == "limewash":
            c.put(m0, y, "limewash", 3)
    for a0, a1, seed in ((x0 - 2, x0 + 5, 1), (BAYS[0][1], BAYS[1][0], 2), (x1 - 5, x1 + 2, 3)):
        r2 = np.random.default_rng(50 + seed)
        for y0, hh in ((PLINTH, 4), (PLINTH + 4, 4)):
            x = a0 - int(r2.integers(0, 3))
            while x <= a1:
                w = int(r2.integers(5, 10))
                b = int(r2.choice((2, 3, 3)))
                for yy in range(y0, y0 + hh):
                    for xx in range(max(a0, x), min(a1, x + w - 1) + 1):
                        s = 1 if yy == y0 + hh - 1 or xx == x + w - 1 else min(4, b + 1) if yy == y0 else b
                        c.put(xx, yy, "stone", s)
                x += w


COW_HEAD = """
.h........h.
.hh......hh.
..wwwwwwww..
eebbwwwwbbee
.ebbbwwbbbe.
..bkbwwbkb..
..bbbwwbbb..
...bbwwbb...
...wwwwww...
..pppppppp..
..pnppppnp..
...pppppp...
""".split()
HEADC = {"h": ("limewash", 3), "w": ("cream", 4), "e": ("soil", 4), "b": ("soil", 3), "k": ("void", 0),
         "p": ("skin", 4), "n": ("skin", 1)}


def cow(c):
    """A standing cow side on, its head turned to us over the rail; legs show between the rails."""
    bx, by = 158, 138
    for y in range(127, 151):  # the body: a deep box with a flat back, rounded rump and belly
        for x in range(146, 171):
            u, v = abs(x - bx) / 12.0, abs(y - by) / 9.0
            if u ** 4 + v ** 3.2 > 1:
                continue
            s = 4 if y < by - 3 else 3 if y < by + 5 else 2
            patch = (((x - 152) / 5.0) ** 2 + ((y - 133) / 5.5) ** 2 < 1
                     or ((x - 164) / 4.6) ** 2 + ((y - 137) / 5.6) ** 2 < 1)
            c.put(x, y, *(("soil", 4 if y < by - 4 else 3) if patch else ("cream", s)))
    for lx, s in ((149, 3), (154, 2), (163, 2), (167, 3)):
        c.rect(lx, 146, lx + 2, 155, "cream", s)
        c.rect(lx + 2, 146, lx + 2, 155, "cream", s - 1)
        c.rect(lx, 155, lx + 2, 156, "bark", 1)
    c.rect(170, 132, 170, 143, "cream", 2)  # the tail
    c.rect(169, 143, 170, 146, "soil", 3)
    hx, hy = 140, 126
    for y, row in enumerate(COW_HEAD):
        for x, ch in enumerate(row):
            if ch != ".":
                c.put(hx + x, hy + y, *HEADC[ch])
    for y in range(4, 13):  # the head's shade on the neck
        xx = hx + (10 if y < 7 else 9 if y < 9 else 10)
        if c.ramp_at(xx, hy + y) in ("cream", "soil"):
            step(c, xx, hy + y, -1)


HAY = (("bark", 3), ("post", 3), ("thatch", 4), ("post", 4), ("thatch", 6))  # dull: the door stays loudest

BALE = (("bark", 3), ("post", 3), ("post", 4), ("thatch", 5), ("thatch", 6))  # the loose prop, gold step by step


def bale(c, x0, y0, w, h, seed, dim=0):
    rng = np.random.default_rng(seed)
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, *HAY[2 - dim])
    for y in range(y0 + 1, y0 + h - 1):  # straw ends, short strokes along the bale
        x = x0 + int(rng.integers(0, 4))
        while x < x0 + w - 1:
            ln = int(rng.integers(2, 5))
            s = 3 if rng.random() < 0.8 else 1
            c.rect(x, y, min(x + ln, x0 + w) - 1, y, *HAY[max(0, s - dim)])
            x += ln + int(rng.integers(1, 4))
    c.rect(x0, y0, x0 + w - 1, y0, *HAY[4 - dim])
    c.rect(x0, y0 + h - 1, x0 + w - 1, y0 + h - 1, *HAY[0])
    c.rect(x0 + w - 1, y0 + 1, x0 + w - 1, y0 + h - 1, *HAY[0])
    for tx in (x0 + 3, x0 + w - 5):
        c.rect(tx, y0, tx, y0 + h - 1, "bark", 3)


def hay_bay(c):
    b0, b1 = BAYS[1]
    rng = np.random.default_rng(61)
    for x in range(b0 + 4, b1 - 2):  # a loose heap on top
        t = (x - b0 - 16) / 13.0
        y0 = 137 - int(round(8 * math.sqrt(max(0, 1 - t * t)) + (rng.random() - 0.5) * 2))
        for y in range(y0, 138):
            c.put(x, y, *HAY[4 if y == y0 else 3 if y < y0 + 3 and rng.random() < 0.6 else 1 if rng.random() < 0.2 else 2])
    bale(c, b0 + 1, 137, 15, 10, 1, 0)
    bale(c, b0 + 17, 138, 14, 9, 2, 1)
    bale(c, b0, 147, 12, 11, 3)
    bale(c, b0 + 12, 147, 12, 11, 4)
    bale(c, b0 + 24, 147, 12, 11, 5, 1)
    for x in range(b0, b1 + 1):  # loose straw at the sill
        if rng.random() < 0.6:
            c.put(x, FOOT - 1, *HAY[2])
        c.put(x, FOOT, *HAY[1 if rng.random() < 0.6 else 0])


def stall(c, winter):
    b0, b1 = BAYS[0]
    rng = np.random.default_rng(62)
    for x in range(b0, b1 + 1):  # straw on the floor
        for y in range(FOOT - 3, FOOT + 1):
            c.put(x, y, *HAY[0 if rng.random() < 0.35 else 1 if rng.random() < 0.7 else 2])
    cow(c)
    for y0 in (143, 151):  # the low oak rail
        c.rect(b0, y0, b1, y0, "siding", 5)
        c.rect(b0, y0 + 1, b1, y0 + 1, "siding", 3)
        c.rect(b0, y0 + 2, b1, y0 + 2, "siding", 1)
    for x in (b0 + 17,):
        c.rect(x, 141, x + 2, FOOT, "siding", 3)
        c.rect(x, 141, x, FOOT, "siding", 5)
        c.rect(x + 2, 142, x + 2, FOOT, "siding", 1)


def trough(c, winter):
    x0, x1 = 177, 197
    c.rect(x0, 145, x1, 145, "siding", 5)
    c.rect(x0 + 1, 146, x1 - 1, 147, "water", 4)
    for x in (x0 + 4, x0 + 5, x0 + 6, x0 + 13):
        c.put(x, 146, "water", 6)
    if winter:
        c.rect(x0 + 1, 146, x1 - 1, 146, "lawn", 1)
    c.rect(x0, 148, x1, 148, "siding", 5)
    c.rect(x0, 149, x1, 151, "siding", 3)
    c.rect(x0, 152, x1, 152, "siding", 1)
    c.rect(x0, 153, x1, 154, "siding", 2)
    for x in (x0, x1):
        c.rect(x, 145, x, 154, "siding", 2)
    for x in (x0 + 2, x1 - 4):
        c.rect(x, 155, x + 2, FOOT, "siding", 2)
        c.rect(x, 155, x, FOOT, "siding", 4)
    c.rect(x0 + 5, 155, x1 - 5, 156, "siding", 0)


def gable(c, winter):
    """The barn's thatched gable, small, over the loft hatch. Returns its mask."""
    gm = np.zeros((H, W), bool)
    bot = LT + 5
    for y in range(GAB - 1, bot):
        for x in range(BC - 24, BC + 25):
            dx = x - BC
            t = (y - GAB) - GAB_SL * max(0, abs(dx) - 2)  # rows inside the rake
            if t < 0:
                continue
            left = dx < 0
            gm[y, x] = True
            if t < 2:
                c.put(x, y, "thatch", 4 if left else 2)
            elif t < 5:
                c.put(x, y, "thatch", 6 if left else 4)
            elif t < 8:
                c.put(x, y, "thatch", 5 if left else 3)
            elif t < 9.5:
                c.put(x, y, "thatch", 1)
            elif t < 11.5:
                c.put(x, y, "siding", 3 if left else 2)
            else:
                c.put(x, y, "limewash", 2 if t < 13 else 5 if y > 101 or left else 4)
    for dx in range(-22, 23):  # the valley's shade on the main roof
        for k in (1, 2):
            y = GAB + int(GAB_SL * max(0, abs(dx) - 2)) - k
            if RIDGE + 10 < y < LT - 1 and c.ramp_at(BC + dx, y) == "thatch" and not gm[y, BC + dx]:
                c.put(BC + dx, y, "thatch", (3 if k == 1 else 4) if dx < 0 else (2 if k == 1 else 3))
    for y in range(RIDGE + 11, GAB + 4):  # its ridge roll, running back up the roof
        for k, s in enumerate((2, 6, 5, 5, 3, 1)):
            c.put(BC - 3 + k, y, "thatch", s)
            gm[y, BC - 3 + k] = True
    # the hatch: an oak frame, an open shutter's dark inside, hay showing
    hx0, hx1, hy = BC - 4, BC + 4, 100
    for y in range(hy, bot):
        for x in range(hx0, hx1 + 1):
            e = x in (hx0, hx1) or y == hy
            c.put(x, y, *(("siding", 5 if x == hx0 or y == hy else 2) if e else ("siding", 0)))
    for x in range(hx0 + 1, hx1):
        c.put(x, bot - 3 + (x % 3 == 0), *HAY[3 if x < BC else 2])
        c.put(x, bot - 2, *HAY[2])
        c.put(x, bot - 1, *HAY[1])
    for x in range(BC - 18, BC + 19):  # the tie beam closes the eave under it
        c.put(x, bot, "siding", 5)
        c.put(x, bot + 1, "siding", 3)
        c.put(x, bot + 2, "siding", 2)
    return gm


def roof_snow(c, plane, rhip, gm):
    """The barn's winter roof: a blanket to a scalloped lower edge, wet thatch showing at the eave."""
    n = noise(46, 3)
    top = {}
    for y, x in zip(*np.nonzero(plane & ~gm)):
        top.setdefault(x, y)
        edge = LT - 9 + int(round(1.8 * math.sin(x * 0.23 + 1) + 1.4 * math.sin(x * 0.61) + (n[40, x] - 0.5) * 6))
        if y < LT and y <= edge:
            k = edge - y
            s = 1 if k == 0 else 2 if k == 1 else 7 if y < RIDGE + 7 or k in (2, 3) else 6
            if rhip[y, x]:
                s = 0 if k == 0 else 1
            elif y == RIDGE + 8 and x % 6 in (1, 2, 3):
                s = 3
            c.put(x, y, "lawn", s)
        elif y < LT:
            step(c, x, y, -2 if y == edge + 1 else -1)
        elif y == LT:
            c.put(x, y, "lawn", 7 if x < EAVE[1] - 12 else 2)
        else:
            step(c, x, y, -1)
    for y, x in zip(*np.nonzero(gm)):
        t = (y - GAB) - GAB_SL * max(0, abs(x - BC) - 2)
        if y < GAB + 4 and abs(x - BC) < 4:
            c.put(x, y, "lawn", 7 if x < BC + 1 else 1)
        elif c.ramp_at(x, y) == "thatch" and t < 5:
            c.put(x, y, "lawn", (7 if t < 4 else 2) if x < BC else (1 if t < 4 else 0))


def byre(winter):
    c = br.Canvas(W, H, 43)
    c.winter = winter
    frame(c)
    stall(c, winter)
    hay_bay(c)
    trough(c, winter)
    plane, _lhip, rhip = thatch(c)
    gm = gable(c, winter)
    if winter:
        roof_snow(c, plane, rhip, gm)
        rng = np.random.default_rng(63)
        for a0, a1 in ((WALL[0] - 2, WALL[0] + 4), (WALL[1] - 4, WALL[1] + 2)):
            for x in range(a0, a1 + 1):
                c.put(x, PLINTH, "lawn", 7)
                if rng.random() < 0.5:
                    c.put(x, PLINTH + 1, "lawn", 2)
    c.outline()
    ys, xs = np.nonzero(c.a)
    for y, x in zip(ys, xs):  # one dark line for the whole roof in winter too, never a snow coloured one
        if winter and y < LT + 1 and px.RAMP_OF[c.a[y, x]] == "lawn" and px.STEP_OF[c.a[y, x]] == 0:
            if any(c.a[y + dy, x + dx] == 0 for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                c.put(x, y, "thatch", 0)
    return c.a


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = br.Canvas(W, H, 41)
    c.winter = winter
    m, fn = hill_mask(), noise(13, 2)
    e = patch_mask(m, fn)
    earth(c, e, fn, winter)
    turf(c, m, e, winter)
    door = px.read_indexed(os.path.join(HERE, "farmstead-door-shut.png")) != 0
    for y, x in zip(*np.nonzero(door)):  # a dark reveal under and round the door overlay
        for dy in (-2, -1, 0):
            for dx in (-2, -1, 0, 1, 2):
                if 0 <= y + dy <= FOOT:
                    c.put(x + dx, y + dy, "soil", 1)
    if winter:
        hill_snow(c, m, e)
    for cx in WIN:
        window(c, cx, WIN_Y, winter)
    smk = br.chimney(c, *CHIM, winter)
    for k, fx in enumerate(range(CHIM[0] - 3, CHIM[0] + CHIM[3] + 3)):  # turf round its foot
        for y in range(CHIM[2] - (int(k in (1, 2, 3, 10, 11, 12)) if winter else (k * 5) % 3), CHIM[2] + 2):
            c.put(fx, y, *(("lawn", 7 if y <= CHIM[2] else 2) if winter else ("leaf", 4 if (k + y) % 3 else 3)))
    c.outline()
    b = byre(winter)
    under = c.a.copy()
    for y in range(RIDGE + 4, FOOT + 1):  # the roof and wall shade the turf they stand in
        xs = np.nonzero(b[y])[0]
        if len(xs):
            for x in (xs[0] - 1, xs[0] - 2, xs[-1] + 1):
                if x < W and px.RAMP_OF[under[y, x]] in ("leaf", "needle"):
                    c.put(x, y, "leaf", 2)
    c.a[b != 0] = b[b != 0]
    # the bank's grass stands up against the byre's foot and wall on both sides
    rng = np.random.default_rng(64)
    for x in list(range(WALL[0] - 4, WALL[0] + 4)) + list(range(WALL[1] - 2, WALL[1] + 5)):
        near = abs(x - WALL[0] + 4) if x < BC else abs(x - WALL[1] - 4)
        ln = max(1, 8 - near) + int(rng.integers(0, 3))
        for k in range(ln):
            y = FOOT - k
            c.put(x, y, "leaf", 4 if k == ln - 1 else 3 if k > 1 else 2)
    for x in range(1, 255):  # one dark foot line
        if c.a[FOOT, x] and not c.a[FOOT + 1, x]:
            c.put(x, FOOT + 1, "leaf", 0)
    for k in range(10):  # one thin wisp, thinning as it clears the crown
        x, y = smk[0] + round(1.7 * math.sin(k * 0.7 + 1) + k * 0.25), smk[1] - 1 - 2 * k
        c.put(x, y, "wool", 5 if k < 5 else 4)
        if k < 7:
            c.put(x + 1, y, "wool", 4)
            c.put(x, y - 1, "wool", 4)
    return c.a.copy()


def small_pictures():
    path = os.path.join(HERE, "farmstead-props.png")
    a = px.read_indexed(path)
    for y, x in zip(*np.nonzero(a[:, 24:48])):  # the bale: gold to the dull hay steps
        if px.RAMP_OF[a[y, 24 + x]] == "gold":
            a[y, 24 + x] = I[BALE[px.STEP_OF[a[y, 24 + x]]]]
    px.write_indexed(a, path)
    path = os.path.join(HERE, "farmstead-door-open.png")
    a = px.read_indexed(path)
    for y, x in zip(*np.nonzero(a)):
        if px.RAMP_OF[a[y, x]] in ("void", "amber") and y > 133:
            d = ((x - 75) / 7.5) ** 2 + ((y - 159) / 8.0) ** 2
            a[y, x] = I[("amber", 1)] if d < 0.3 else I[("amber", 0)] if d < 1 else I[("void", 0)]
    px.write_indexed(a, path)


def main():
    if FROZEN and "--force" not in sys.argv:
        sys.exit("farmstead.png exists; it is the source now (use --force to overwrite it)")
    for name, winter in (("farmstead.png", False), ("farmstead-winter.png", True)):
        px.write_indexed(build(winter), os.path.join(HERE, name))
        print("wrote", name)
    small_pictures()


if __name__ == "__main__":
    main()
