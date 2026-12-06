#!/usr/bin/env python3
"""healer-seed: the elf healer (note 126, HL1).

Writes objects/healer.png and objects/healer-winter.png (176 by 200 canvas cut to 160 wide, the
owner's MB2 elf healer: a domed, overlapping leaf roof with flowers over pale curved silver
timber, vines on lattice, leaf shaped windows with woven screens, a curved arched door, a low
curved herb garden wall with beds, two drying racks). The drawing is scripts/art/mock_buildings.py
healer(), copied here and compacted to the 10 tile lot (160 px, door at x 88, so 71 columns each
side): the dome's half width is 64 plus the 7 px eave flare (was 78 plus 7), the back leaf roof
sits at x 134 and is 22 wide (was 140, 24), the herb wall's arc runs 71 to the side (was 82), the
right herb bed ends at 140 (was 146), and the two drying racks keep four bundles each (were five)
at x 1 and x 139 (were 2 and 148); nothing is scaled. Winter sibling: a thick snow crown on the
dome, thin on the steep flanks with leaves showing, the roof flowers under it; snow on the herb
wall top, the racks' bars, the sills, the finials; no scattered speckle.
Anchor: the door's foot step (88, 179); door tile (50, 89), lot x 45, y 82, 10 by 8 tiles.

The seed of the shape pass (HL1b). Run from art-source/:
    python3 objects/healer-seed.py
Once HL1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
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

FROZEN = True  # HL1b done: the PNGs are the source (shape pass by hand)
NAMES = ("healer",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"silver", "limewash"}


def healer():
    smooth, ivy = mb.smooth, mb.ivy
    C = mb.C
    W, H = 176, 200
    c = C(W, H, 51)
    rng = c.rng
    cx = 88
    # a slim second roof behind, to the right: two leaves overlapping
    def leaf_roof(rcx, top, eave, hw_e, lit, dome=0.5):
        for y in range(top, eave + 1):
            t = (y - top) / (eave - top)
            hw = max(2, hw_e * (t ** dome) * (0.88 + 0.12 * smooth(t)) + 7 * max(0, (t - 0.88) / 0.12))
            for x in range(int(rcx - hw), int(rcx + hw) + 1):
                row = (y - top) // 5
                u = (x + (row % 2) * 4) % 8
                v = (y - top) % 5
                rim = 4 - int(((u - 3.5) ** 2) / 5)
                d = 0.5 * (x - rcx) / hw + 0.4 * t
                base = 5 if d < -0.2 else 4 if d < 0.1 else 3 if d < 0.4 else 2
                base = max(2, min(5, base + lit))
                s = base
                if v >= rim:
                    s = max(1, base - 2)
                elif v == 0:
                    s = min(6, base + 1)
                c.put(x, y, "leaf", s)
                r = rng.random()
                if r < 0.012:
                    col = [("bloom", 1), ("bloom", 2), ("cloth", 4), ("gold", 3)][int(rng.integers(0, 4))]
                    c.rect(x, y, x + 1, y + 1, *col)
        c.rect(int(rcx) - 1, top - 5, int(rcx), top, "silver", 3)
        c.put(int(rcx), top - 6, "silver", 4)
    leaf_roof(134, 30, 108, 22, 0, 0.6)
    # the walls: pale silver timber, curved boards, belly bulge
    for y in range(110, 177):
        hw = 54 + 4 * math.sin((y - 110) / 66 * math.pi)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            k = (x + int(2.5 * math.sin(y * 0.09 + x * 0.04))) % 7
            s = 3 if k not in (0, 1, 6) else 5 if k == 1 else 2
            if x < cx - hw + 3:
                s = min(5, s + 1)
            if x > cx + hw - 4:
                s = max(1, s - 1)
            if y < 114:
                s = max(1, s - 2)
            c.put(x, y, "silver", s)
    c.rect(int(cx - 58), 176, int(cx + 58), 177, "silver", 1)
    # main leaf roof over the walls
    leaf_roof(cx, 28, 118, 64, 0, 0.42)
    # leaf shaped windows with woven screens
    for wx in (50, 126):
        for y in range(128, 166):
            t = (y - 128) / 37
            hw = 8 * math.sin(math.pi * t) ** 0.8
            for x in range(int(wx - hw - 2), int(wx + hw + 3)):
                dx = abs(x - wx)
                if dx <= hw + 2:
                    c.put(x, y, "silver", 1 if dx > hw + 1 else 5 if x < wx else 4)
                if dx <= hw:
                    wv = ((x + y) // 2 + (x - y) // 2) % 2
                    c.put(x, y, "thatch", 3 if wv else 4)
        c.put(wx, 126, "silver", 5)
        c.rect(wx - 1, 166, wx + 1, 167, "silver", 4)
    # the arched door: tall, slim, curved, with a carved vine
    dcx, dbase, R, Ht, cyd = 88, 176, 11, 20, 152
    for y in range(cyd - Ht - 3, dbase + 1):
        t = max(0.0, (cyd - y) / Ht)
        hw = R * (1 - t ** 1.5) if y < cyd else R
        for x in range(int(dcx - hw - 3), int(dcx + hw + 4)):
            dx = abs(x - dcx)
            if dx <= hw + 3:
                c.put(x, y, "silver", 1 if dx > hw + 2 else 4 if x < dcx else 5)
            if dx <= hw and t < 1:
                k = (x - dcx + R) % 5
                c.put(x, y, "timber", 1 if k == 4 else 3 if k == 0 else 2)
    for k in range(26):  # a carved vine climbing the door
        yy = dbase - 4 - k
        xx = dcx - 4 + int(4 * math.sin(k * 0.45))
        c.put(xx, yy, "leaf", 4)
        if k % 5 == 2:
            c.put(xx + 2, yy, "leaf", 5)
            c.put(xx - 2, yy, "leaf", 3)
    c.rect(dcx + 5, 164, dcx + 6, 165, "gold", 3)
    c.rect(dcx - 14, dbase + 1, dcx + 14, dbase + 2, "silver", 3)
    c.rect(dcx - 17, dbase + 3, dcx + 17, dbase + 3, "silver", 1)
    # trained plants on the walls: vines on a lattice, flowers
    for sx, seed in ((36, 7), (140, 9), (70, 11)):
        for k in range(0, 44, 5):
            c.line(sx - 8 + k // 2, 172, sx + 8 - k // 2, 130 + k // 3, "silver", 2)
        ivy(c, sx, 124, 176, seed, width=2, sway=7)
        for _ in range(7):
            fx, fy = sx + int(rng.integers(-9, 10)), int(rng.integers(128, 172))
            col = [("bloom", 1), ("bloom", 2), ("cloth", 4)][int(rng.integers(0, 3))]
            c.rect(fx, fy, fx + 1, fy + 1, *col)
    # herb garden: low curved wall, beds with herbs, a stepping path
    for bx0, bx1 in ((30, 76), (100, 140)):
        for k in range(3):
            y = 181 + k * 4
            c.rect(bx0, y, bx1, y + 2, "soil", 3)
            c.rect(bx0, y + 2, bx1, y + 2, "soil", 1)
            for x in range(bx0 + 2, bx1, 4):
                col = [("leaf", 4), ("sage", 3), ("crop", 4), ("bloom", 2)][((x // 4) + k) % 4]
                c.rect(x, y - 1, x + 1, y + 1, *col)
    for k in range(4):
        c.rect(84 + (k % 2) * 3, 179 + k * 4, 91 + (k % 2) * 3, 181 + k * 4, "stone", 3)
    for i in range(0, 181):
        a = math.pi * i / 180
        x = cx + 71 * math.cos(a)
        y = 170 + 24 * math.sin(a)
        if abs(x - cx) < 10:
            continue
        for dy in range(-2, 3):
            c.put(int(x), int(y) + dy, "limewash", 5 if dy < 0 else 3 if dy == 0 else 2)
        c.put(int(x), int(y) + 3, "limewash", 1)
    # drying racks outside the wall
    for rx in (1, 139):
        c.rect(rx, 148, rx + 1, 182, "silver", 2)
        c.rect(rx + 18, 148, rx + 19, 182, "silver", 2)
        c.rect(rx - 1, 150, rx + 20, 151, "silver", 4)
        c.rect(rx - 1, 152, rx + 20, 152, "silver", 1)
        for k, col in enumerate((("sage", 3), ("crop", 4), ("cloth", 4), ("leaf", 4))):
            bxx = rx + 3 + k * 4
            c.rect(bxx, 153, bxx + 1, 155, "post", 2)
            c.rect(bxx - 1, 156, bxx + 2, 163, *col)
            c.put(bxx, 164, *col)
    # a chime and a lantern fruit hung from the eave
    c.line(cx - 40, 118, cx - 40, 123, "silver", 3)
    c.disc(cx - 40, 126, 3, "gold", 3)
    c.outline()
    return c.a[:, :160].copy()


# ---- the dwarf library (10 by 8: canvas 176 by 176) -------------------------------------------

def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    top = {}
    for x in range(w):
        for y in range(h):
            if a[y, x]:
                top[x] = y
                break
    # leaf dome: a cap from each column's top edge, thick on the flat crown, thin on steep flanks
    for x in range(w):
        if x not in top or top[x] > 120:
            continue
        y0 = top[x]
        xl, xr = max(0, x - 3), min(w - 1, x + 3)
        if xl not in top or xr not in top:
            continue
        steep = abs(top[xr] - top[xl]) / max(1, xr - xl)
        if y0 > 108:
            continue
        depth = int(round(2 + 6 * max(0.0, 1 - (y0 - 28) / 45))) + (1 if steep < 0.6 else 0)
        depth += (x * 5) % 3 - 1
        if steep >= 2.8 and y0 > 60 and (x % 3 == 0):
            depth = 0  # leaves show through on the steep sides
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) in (None, "silver", "limewash"):
                break
            out[y, x] = I[("lawn", 7 if d < depth else 5)]
        if depth:
            out[y0, x] = I[("lawn", 7)]
    # ledges with open air above: finials, rack bars, the herb wall, door step
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                if x1 - x >= 1 or ramp(x, y) == "limewash":
                    for xx in range(x, x1 + 1):
                        out[y - 1, xx] = I[("lawn", 7)]
                        out[y, xx] = I[("lawn", 5)]
                x = x1
            x += 1
    # the curved herb wall: its top edge column by column, where the run is slanted
    for x in range(w):
        for y in range(1, h):
            if ramp(x, y) == "limewash" and ramp(x, y - 1) is None:
                out[y - 1, x] = I[("lawn", 7)]
                out[y, x] = I[("lawn", 7)]
                break
    for wx in (50, 126):  # the window sills
        for x in range(wx - 2, wx + 3):
            out[165, x] = I[("lawn", 7)]
            out[166, x] = I[("lawn", 5)]
    return out


a = healer()
px.write_indexed(a, os.path.join(HERE, "healer.png"))
px.write_indexed(snow(a), os.path.join(HERE, "healer-winter.png"))
print("wrote healer and healer-winter", a.shape)
