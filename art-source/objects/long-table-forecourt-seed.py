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

FROZEN = True
I = px.INDEX_OF
RA = np.array([px.RAMP_OF[i] if i else "" for i in range(len(px.TOKENS))], dtype=object)
ST = np.array([px.STEP_OF[i] if i else -1 for i in range(len(px.TOKENS))])
W, H = 256, 48
CX = 128
KERB = 44  # first kerb row
# steps: (half width, tread rows, riser rows) from the door outwards
STEPS = ((33, 5, 4), (37, 5, 4), (41, 5, 4))
GROUND = 27  # first paving row below the steps


def flags(c, ruined):
    """Running bond of irregular flags: varied heights and widths, a few big slabs, three tones,
    a worn lighter centre under the way to the door."""
    rng = c.rng
    y, row = 0, 0
    while y < KERB:
        rh = int(rng.choice([7, 8, 9, 11]))
        if KERB - (y + rh) < 6:
            rh = KERB - y
        x = -int(rng.integers(0, 18)) - (9 if row % 2 else 0)
        while x < W:
            bw = int(rng.choice([14, 18, 22, 26, 30])) if rng.random() < 0.72 else int(rng.choice([42, 50, 58]))
            base = int(rng.choice([2, 2, 3, 3, 3, 4]))
            mid = x + bw // 2
            worn = abs(mid - CX) < 24
            if worn:
                base = max(base, 3)
            lit = rng.random() < 0.6
            for yy in range(y, min(y + rh, KERB)):
                for xx in range(max(x, 0), min(x + bw, W)):
                    s = base
                    if xx == x or yy == y + rh - 1:
                        s = 1
                    elif yy == y and lit:
                        s = min(4, base + 1)
                    elif xx == x + 1 and lit:
                        s = min(4, base + 1)
                    elif worn and (xx * 5 + yy * 3) % 13 == 0:
                        s = 4
                    elif not worn and rng.random() < (0.07 if ruined else 0.04):
                        s = base - 1
                    c.put(xx, yy, "stone", s)
            for _ in range(1 + bw // 20):  # wear: chips and stains
                cx, cy = int(rng.integers(x + 2, x + bw - 2)), int(rng.integers(y + 2, y + rh - 2))
                if 0 <= cx < W and cy < KERB and not worn:
                    c.rect(cx, cy, cx + int(rng.integers(0, 3)), cy, "stone", int(np.clip(base + rng.choice([-1, 1]), 1, 4)))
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


HOLLOWS = []  # (x0, y0, x1, y1) boxes of missing flags and kerb, for the winter dips


def hollow(c, x0, y0, x1, y1, to_edge=False):
    """A missing flag: broken ragged rim, a dark hollow under the north edge, bare earth."""
    HOLLOWS.append((x0, y0, x1, y1))
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            ragged = (xx * 3 + yy * 5) % 7 == 0 and (yy in (y0, y1) or xx in (x0, x1))
            if ragged or (xx in (x0, x1) and (yy + xx) % 3 == 0):
                continue
            t = yy - y0
            if t < 2:
                st = 0
            elif t == y1 - y0 and not to_edge:
                st = 2
            else:
                st = 1 if (xx * 7 + yy * 11) % 9 else 2
            c.put(xx, yy, "dirt", st)
    for xx in range(x0 - 1, x1 + 2):  # broken rim of the flags round it
        for yy in range(y0 - 1, y1 + 2):
            if c.ramp_at(xx, yy) == "stone" and any(
                c.ramp_at(xx + dx, yy + dy) == "dirt" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ):
                c.put(xx, yy, "stone", 1)
    for xx in range(x0 + 2, x1 - 1, 5):  # a pebble or two
        c.put(xx, (y0 + y1) // 2 + (xx % 2), "stone", 3)


def ruin(c):
    rng = c.rng
    del HOLLOWS[:]
    holes = ((18, 12, 26, 9), (60, 30, 23, 8), (150, 19, 28, 9), (205, 5, 24, 9), (226, 30, 18, 9),
             (100, 33, 20, 8))
    for (hx, hy, hw, hh) in holes:
        hollow(c, hx, hy, hx + hw - 1, hy + hh - 1)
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
    # missing kerb lengths: earth with a ragged top, not a hole
    for (kx, kw) in ((34, 22), (140, 30), (212, 14)):
        hollow(c, kx, KERB + 1, kx + kw - 1, H - 1, to_edge=True)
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


def _noise(h, w, sx, sy, seed):
    """Smooth value noise in 0..1, cells sx by sy pixels."""
    g = np.random.default_rng(seed).random((h // sy + 3, w // sx + 3))
    ys, xs = np.arange(h) / sy, np.arange(w) / sx
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
    return a * (1 - fy)[:, None] + b * fy[:, None]


def snow(a, ruined):
    """Even drifted snow from a smooth depth field: solid cover with a white top row and a soft
    blue-shadow lower edge, thin near the hall wall and at the ends so the flags show faintly,
    a trodden path to the door with banks (restored), snow on the kerb and the step treads,
    dips where flags are missing (ruin) with weeds poking through."""
    out = a.copy()
    h, w = a.shape
    L = lambda n: I[("lawn", n)]
    yy, xx = np.mgrid[0:h, 0:w]
    seed = 11 if ruined else 12
    D = 0.45 * _noise(h, w, 26, 8, seed) + 0.15 * _noise(h, w, 10, 5, seed + 1) + 0.4 * _noise(h, w, 48, 14, seed + 2)
    D += 0.06 if not ruined else 0.0
    D -= 0.3 * np.clip(1 - yy / 8.0, 0, 1)  # thin against the hall wall
    edge = np.minimum(xx, w - 1 - xx)
    D -= 0.55 * np.clip((16 - edge) / 16.0, 0, 1) * (0.6 + 0.4 * _noise(h, w, 5, 5, seed + 3))
    path = np.zeros((h, w), bool)
    if not ruined:
        pw = 10 + 1.2 * np.sin(yy * 0.35 + 1)
        dx = np.abs(xx - CX)
        path = (dx < pw) & (yy < KERB)
        D += 0.3 * ((dx >= pw) & (dx < pw + 8))  # the banks
        D += 0.08
    thr = 0.44 if not ruined else 0.46
    if ruined:
        for (x0, y0, x1, y1) in HOLLOWS:  # snow drifts into the dips
            if y1 < H - 1:
                ey = (yy[y0:y1 + 1, x0:x1 + 1] - (y0 + y1) / 2) / ((y1 - y0) / 2 + 3)
                ex = (xx[y0:y1 + 1, x0:x1 + 1] - (x0 + x1) / 2) / ((x1 - x0) / 2 + 3)
                D[y0:y1 + 1, x0:x1 + 1] += 0.4 * np.clip(1 - (ex * ex + ey * ey), 0, 1)
    # the steps: snow only on the treads, risers stay bare
    stepfoot = np.zeros((h, w), bool)
    tread = np.zeros((h, w), bool)
    y = 0
    for (hw, td, rs) in STEPS:
        stepfoot[y:y + td + rs, CX - hw:CX + hw + 1] = True
        tread[y + 1:y + td - 1, CX - hw + 1:CX + hw] = True
        y += td + rs
    solid = (D > thr) & ~path & (a != 0)
    solid &= ~(stepfoot & ~tread)
    solid &= yy < KERB + 1
    solid[KERB, :] &= (D[KERB, :] > thr + 0.08)
    solid[KERB + 1:, :] = False
    thin = (D > thr - 0.07) & ~solid & ~path & (a != 0) & (yy < KERB) & ~stepfoot
    for y in range(h):
        for x in range(w):
            if solid[y, x]:
                above = y == 0 or solid[y - 1, x]
                below = y + 1 < h and solid[y + 1, x]
                below2 = y + 2 < h and solid[y + 2, x]
                if not above:
                    s_ = 7
                elif not below:
                    s_ = 1 if y > 0 else 6
                elif not below2:
                    s_ = 3
                else:
                    s_ = 7 if D[y, x] > thr + 0.3 else (6 if D[y, x] > thr + 0.13 else 5)
                    if not _RIP[y % 5][x % 7]:
                        s_ = max(4, s_ - 1)
                if x + 1 < w and not solid[y, x + 1] and above and below:
                    s_ = 3  # the shaded side of a bank or drift
                elif x and not solid[y, x - 1] and above and below:
                    s_ = 7
                out[y, x] = L(s_)
            elif thin[y, x]:
                joint = ST[a[y, x]] <= 1 and RA[a[y, x]] == "stone"
                lvl = D[y, x] - (thr - 0.07)
                if lvl > 0.04:
                    out[y, x] = L(4 if joint else 6) if (x + y) % 2 == 0 else a[y, x]
                elif (x * 3 + y) % 4 == 0:
                    out[y, x] = L(5 if joint else 6)
    if not ruined:  # the trodden path: a little snow in the joints
        for y in range(KERB):
            for x in range(w):
                if path[y, x] and ST[a[y, x]] == 1 and RA[a[y, x]] == "stone" and (x * 5 + y * 7) % 6 == 0:
                    out[y, x] = L(5)
    if ruined:
        rng = np.random.default_rng(31)
        for (x0, y0, x1, y1) in HOLLOWS:  # the dip: a shadowed top, weeds standing out of the snow
            if y1 >= H - 1:
                continue
            for x in range(x0 + 1, x1):
                for k in range(2):
                    if solid[y0 + k, x] and out[y0 + k, x] in (L(6), L(7), L(5)):
                        out[y0 + k, x] = L(3 if k == 0 else 4)
        for _ in range(26):
            x, y = int(rng.integers(3, w - 3)), int(rng.integers(3, KERB - 2))
            if solid[y, x] and solid[y + 1, x]:
                hgt = int(rng.integers(2, 5))
                for k in range(hgt):
                    out[y - k, x] = I[("dirt", 3 if k < hgt - 1 else 4)]
                if hgt > 2:
                    out[y - 1, x + 1] = I[("dirt", 2)]
                    out[y - hgt + 1, x - 1] = I[("dirt", 3)]
    return out


_RIP = ((0, 1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 1, 1, 1), (1, 1, 0, 1, 1, 1, 1), (1, 1, 1, 1, 1, 0, 1), (1, 1, 1, 1, 1, 1, 1))


if __name__ == "__main__":
    for ruined, name in ((True, "long-table-forecourt-ruined"), (False, "long-table-forecourt-restored")):
        px.write_indexed(court(ruined, False), os.path.join(HERE, name + ".png"))
        px.write_indexed(court(ruined, True), os.path.join(HERE, name + "-winter.png"))
    print("wrote the forecourt pictures")
