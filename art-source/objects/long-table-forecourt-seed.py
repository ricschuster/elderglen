#!/usr/bin/env python3
"""long-table-forecourt-seed: the Long Table's paved forecourt with steps (note 126, LT2).

Writes objects/long-table-forecourt-{ruined,restored}.png and their winter siblings,
256 by 48 (16 by 3 tiles): worn flagstones in running bond, three shallow steps up to the
hall door (centre column 128), a kerb along the south edge. Ground level art, drawn under the
hall: row 0 is the hall's foot row, so the top tread meets the door. Anchor (128, 47), the
bottom centre. Ruined: cracked flags, grass and weeds in the joints, a few flags and kerb
lengths missing (transparent, so the ground shows), the step corners chipped. Restored: clean
and swept. Winter: drifted snow, the hall's way (white top row, soft blue-shadow edge); the
restored court keeps a swept strip to the door.
Run from art-source/:
    python3 objects/long-table-forecourt-seed.py
Not frozen until LT2b: it overwrites the PNGs.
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

FROZEN = False
I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
W, H = 256, 48
CX = 128
KERB = 44  # first kerb row
# steps: (half width, tread rows, riser rows) from the door outwards
STEPS = ((33, 5, 4), (37, 5, 4), (41, 5, 4))
GROUND = 27  # first paving row below the steps


def flags(c, ruined):
    rng = c.rng
    y, row = 0, 0
    while y < KERB:
        rh = 8 + (row % 2)
        x = -int(rng.integers(0, 12)) - (11 if row % 2 else 0)
        while x < W:
            bw = int(rng.choice([22, 26, 30, 34]))
            base = int(rng.choice([2, 3, 3, 3]))
            lit = rng.random() < 0.5
            for yy in range(y, min(y + rh, KERB)):
                for xx in range(max(x, 0), min(x + bw, W)):
                    s = base
                    if xx == x or yy == y + rh - 1:
                        s = 1
                    elif yy == y and lit:
                        s = 4 if not ruined else 3
                    elif ruined and rng.random() < 0.05:
                        s = base - 1
                    c.put(xx, yy, "stone", s)
            for _ in range(2):  # wear: chips and stains
                cx, cy = int(rng.integers(x + 2, x + bw - 2)), int(rng.integers(y + 2, y + rh - 2))
                if 0 <= cx < W and cy < KERB:
                    c.put(cx, cy, "stone", int(np.clip(base + rng.choice([-1, 1]), 1, 4)))
            x += bw
        y += rh
        row += 1


def steps(c, ruined):
    rng = c.rng
    y = 0
    for k, (hw, tread, riser) in enumerate(STEPS):
        xl, xr = CX - hw, CX + hw
        c.rect(xl, y, xr, y + tread - 1, "stone", 3)  # tread, lit at the front lip
        c.rect(xl, y + tread - 1, xr, y + tread - 1, "stone", 4)
        c.rect(xl, y, xl, y + tread + riser - 1, "stone", 1)  # sides
        c.rect(xr, y, xr, y + tread + riser - 1, "stone", 1)
        c.rect(xr - 1, y, xr - 1, y + tread - 1, "stone", 2)
        c.rect(xl + 1, y, xl + 1, y + tread - 1, "stone", 4)
        if k:
            c.rect(xl + 1, y, xr - 1, y, "stone", 1)  # the cast shadow of the step above
        c.rect(xl + 1, y + tread, xr - 1, y + tread + riser - 2, "stone", 2)  # riser face
        c.rect(xl + 1, y + tread + riser - 1, xr - 1, y + tread + riser - 1, "stone", 1)
        for xx in range(xl + 1, xr, 17):  # a joint or two in tread and riser
            c.rect(xx, y + 1, xx, y + tread - 2, "stone", 2)
            c.rect(xx + 5, y + tread, xx + 5, y + tread + riser - 2, "stone", 1)
        y += tread + riser
    c.rect(CX - 41, y, CX + 41, y, "stone", 1)
    if ruined:
        for (xx, yy, ww, hh) in ((CX - 41, 18, 7, 5), (CX + 36, 14, 6, 4), (CX + 10, 9, 6, 3)):
            c.rect(xx, yy, xx + ww, yy + hh, "stone", 1)  # chipped corners fall to shadow
            for q in range(ww):
                c.put(xx + q, yy + hh + (q * 3) % 2, "stone", 2)
        c.line(CX - 12, 0, CX - 8, 4, "stone", 1)
        c.line(CX - 8, 4, CX - 10, 8, "stone", 1)
        c.line(CX + 18, 10, CX + 21, 14, "stone", 1)


def kerb(c, ruined):
    c.rect(0, KERB, W - 1, KERB, "stone", 4)
    c.rect(0, KERB + 1, W - 1, KERB + 2, "stone", 3)
    c.rect(0, KERB + 3, W - 1, KERB + 3, "stone", 1)
    for xx in range(0, W, 19):  # kerb joints
        c.rect(xx, KERB + 1, xx, KERB + 2, "stone", 1)


def ruin(c):
    rng = c.rng
    # missing flags: the ground shows through (transparent) with a dark broken rim
    holes = ((18, 12, 26, 9), (60, 30, 23, 8), (150, 19, 28, 9), (205, 5, 24, 9), (226, 30, 18, 9),
             (100, 33, 20, 8))
    for (hx, hy, hw, hh) in holes:
        for yy in range(hy, hy + hh):
            for xx in range(hx, hx + hw):
                ragged = (xx * 3 + yy * 5) % 7 == 0 and (yy in (hy, hy + hh - 1) or xx in (hx, hx + hw - 1))
                if ragged or (xx in (hx, hx + hw - 1) and (yy + xx) % 3 == 0):
                    continue
                c.a[yy, xx] = 0
        for xx in range(hx - 1, hx + hw + 1):  # dark rim at the near edge
            if c.ramp_at(xx, hy - 1) == "stone":
                c.put(xx, hy - 1, "stone", 1)
        # a little earth and weed inside
        for xx in range(hx + 2, hx + hw - 2, 3):
            c.put(xx, hy + hh - 2, "dirt", 1)
    # cracks
    for (x0, y0, dx, dy) in ((40, 6, 14, 20), (118, 36, 20, -10), (186, 4, -8, 30), (236, 14, 12, 24),
                             (82, 4, 6, 16), (170, 40, 14, -8)):
        n = max(abs(dx), abs(dy))
        px_, py_ = x0, y0
        for k in range(n + 1):
            px_ = x0 + dx * k / n + rng.integers(-1, 2) * (k % 3 == 0)
            py_ = y0 + dy * k / n
            if c.ramp_at(int(px_), int(py_)) == "stone":
                c.put(int(px_), int(py_), "stone", 0)
    # missing kerb lengths
    for (kx, kw) in ((34, 22), (140, 30), (212, 14)):
        for xx in range(kx, kx + kw):
            for yy in range(KERB + (xx * 5 % 3 == 0), H):
                c.a[yy, xx] = 0
    # grass and weeds in the joints, tufts on the missing edges and under the kerb gaps
    grass = lambda x, y, hgt: [c.put(x, y - k, "grass", min(5, 3 + (k > 0) + (k > 1))) for k in range(hgt)]
    for _ in range(190):
        x, y = int(rng.integers(1, W - 1)), int(rng.integers(0, KERB - 1))
        if c.ramp_at(x, y) == "stone" and c.a[y, x] == I[("stone", 1)] and rng.random() < 0.8:
            grass(x, y, int(rng.integers(1, 4)))
    for (kx, kw) in ((34, 22), (140, 30), (212, 14)):
        for xx in range(kx, kx + kw, 2):
            grass(xx, KERB + 2, int(rng.integers(1, 4)))
    for (tx, ty) in ((12, 22), (75, 14), (129, 38), (196, 26), (238, 42), (55, 40)):
        for k in range(5):
            grass(tx + k * 2 - 4, ty + (k % 2), 2 + k % 3)
        c.rect(tx - 1, ty - 4, tx + 1, ty - 3, "meadow", 4)  # a weed flower
    # moss on the steps' lower edge
    for xx in range(CX - 40, CX + 40, 4):
        c.put(xx, 26, "leaf", 3)


def court(ruined, winter):
    c = mb.C(W, H, 95 if ruined else 96)
    flags(c, ruined)
    steps(c, ruined)
    kerb(c, ruined)
    if ruined:
        ruin(c)
    a = c.a
    return snow(a, ruined) if winter else a


def snow(a, ruined):
    """Solid drifts: a wavy cover mask, white top row, soft blue-shadow bottom edge."""
    out = a.copy()
    h, w = a.shape
    L = lambda n: I[("lawn", n)]
    cover = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if not a[y, x]:
                continue
            f = math.sin(x * 0.11 + y * 0.31) + 0.7 * math.sin(x * 0.047 - y * 0.2 + 2) + 0.5 * math.sin(x * 0.23)
            if ruined:
                # most of the court under snow; flags and the step lips show through
                cover[y, x] = f + 1.0 < 1.7 and not (y < GROUND and abs(x - CX) < 28 and y % 9 > 4)
            else:
                swept = abs(x - CX) < 54 + 3 * math.sin(y * 0.4 + 1) or y < 3
                cover[y, x] = not swept
            if y >= KERB and y < KERB + 1:
                cover[y, x] = cover[y, x] or ((x * 7) % 5 < 3 and not (not ruined and abs(x - CX) < 54))
    for y in range(h):
        for x in range(w):
            if not cover[y, x] or not a[y, x]:
                continue
            above = y > 0 and cover[y - 1, x]
            below = y + 1 < h and cover[y + 1, x] and a[y + 1, x] != 0
            below2 = y + 2 < h and cover[y + 2, x] and a[y + 2, x] != 0
            if not above:
                s = 7
            elif not below:
                s = 1
            elif not below2:
                s = 3
            else:
                s = 6 if (x * 7 + y * 3) % 23 else 4
            out[y, x] = L(s)
    # weed stems poking out in the ruin, snow caps on the step lips
    return out


if __name__ == "__main__":
    for ruined, name in ((True, "long-table-forecourt-ruined"), (False, "long-table-forecourt-restored")):
        px.write_indexed(court(ruined, False), os.path.join(HERE, name + ".png"))
        px.write_indexed(court(ruined, True), os.path.join(HERE, name + "-winter.png"))
    print("wrote the forecourt pictures")
