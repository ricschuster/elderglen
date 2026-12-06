#!/usr/bin/env python3
"""store-shape-pass: the ST1b shape pass on the Brimmer general store (note 126), one shot.

Redraws the ST1 seed (160 by 168, door at x 88, anchor (88, 167); size, anchor and door position
do not change) and keeps the owner's MB3 design: a turf burrow mound with two round windows and
two chimneys, a shingle roof, a tiled and timber shopfront with a sign board and a flat cap sign,
a bay of goods, an azure door, a hat peg, the Help Wanted board, crates, sacks and a barrel.
Changes:
  - the mound is a loaf (a superellipse, flaring to the eave) in deep muted leaf greens, patchy
    in soft clumps rather than speckle, lit on the left and shaded on the right, with grass tufts
    along the whole silhouette and the crown, a few wildflower clusters and a fringe of turf
    hanging over the earth face and over the roof edge;
  - the earth face is rammed earth in muted warm browns: layered bands, a lit left, embedded
    stones with a shadow, a few roots, a shade under the turf lip and above the eave;
  - winter: the mound loses its tufts under a clean rounded snow cap (thick on the crown, thin
    on the flanks, smoothed), the earth face keeps its colour with only a dusting, the chimney
    caps and the roof edge get rounded snow;
  - chimneys: stone courses with a lit left and a shaded right, a cap slab with a shadow, a flue
    pot and a thin smoke wisp;
  - the roof is staggered courses of shingles, lit on the left, a few varied tiles, an eave
    shadow line; the hung tile front is calmer (one joint rhythm), the planks have fewer lines;
  - the sign board is a painted dark panel with small goods emblems (jar, loaf, bolt of cloth) and
    a carved flat cap on a plaque at the centre;
  - props: shelved jars, folded cloth and loaves in the bay; pinned paper notes with shadows on
    the Help Wanted board; crates with plank lines; a hooped barrel; two sacks with tied tops,
    inside the picture; a hat peg with a small hat;
  - the door has a stone step with a lit edge and glass with a mullion cross.
Written once; the two PNGs are the source now and store-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/store-shape-pass.py            (writes store.png and store-winter.png)
    python3 objects/store-shape-pass.py --review   (also build/review/st1b-store-3x.png)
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
W, H = 160, 168
CX, TOP, BASE = 88, 3, 99
HALF = 48
FACE = 76  # the turf lip over the earth face
LEDGE = {"post", "wool", "cream", "gold", "stone", "paint", "siding", "roof", "timber", "needle"}


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp, which
    survives the winter palette (the leaf ramp turns brown there)."""

    winter = False

    def put(self, x, y, r, s):
        if self.winter and r in ("leaf", "turf"):
            r, s = "needle", max(1, min(6, s))
        super().put(x, y, r, s)


def smooth_noise(seed, passes=3, shape=(H, W)):
    r = np.random.default_rng(seed)
    n = r.random(shape)
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + shape[0], 1 + dx : 1 + dx + shape[1]] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    n = (n - n.min()) / (n.max() - n.min())
    return n


def half_width(y):
    """The mound's loaf profile: rounded crown, flaring to the full width at the eave."""
    t = (y - TOP) / (BASE - TOP)
    t = min(max(t, 0.0), 1.0)
    n = 2.35
    hw = HALF * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.3 * math.sin(y * 0.21) * min(1, t * 3)


def mound_mask():
    m = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        hw = half_width(y)
        for x in range(int(math.ceil(CX - hw)), int(CX + hw) + 1):
            m[y, x] = True
    return m


# ---- the mound ---------------------------------------------------------------------------------

def lip_of(x, rng):
    return FACE + int(round(2.0 * math.sin(x * 0.31 + 1.0) + 0.8 * math.sin(x * 0.83)))


def mound(c, winter):
    rng = np.random.default_rng(77)
    n1 = smooth_noise(5, 2)
    n2 = smooth_noise(9, 1)
    m = mound_mask()
    lip = {x: lip_of(x, rng) for x in range(W)}
    # the earth face first
    face_noise = smooth_noise(13, 2)
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1:
                continue
            u = (x - CX) / HALF
            k = y - lip[x]
            v = (y - FACE) / (BASE - FACE)
            lvl = 3.0 - 0.9 * u - 0.5 * v + (face_noise[y, x] - 0.5) * 1.6
            if (y - 80) % 7 == 0 or (y - 80 + int(2 * math.sin(x * 0.2))) % 7 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 81) % 7 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k == 2 and s > 2:
                s -= 1
            if y >= BASE - 2:
                s = 1 if y == BASE else min(s, 2)  # above the eave
            c.put(x, y, "soil", s)
    # earth speckle: pebbles and flecks
    for _ in range(90):
        x, y = int(rng.integers(40, 137)), int(rng.integers(FACE + 3, BASE - 2))
        if m[y, x]:
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    # stones in the earth: (cx, cy, rx, ry)
    for (sx, sy, rx, ry) in ((43, 91, 3, 2), (73, 84, 3, 2), (82, 93, 4, 3), (99, 85, 3, 2), (106, 94, 3, 2), (136, 90, 2, 2), (92, 80, 2, 1)):
        for y in range(sy - ry - 1, sy + ry + 2):
            for x in range(sx - rx - 1, sx + rx + 2):
                d = ((x - sx) / (rx + 0.5)) ** 2 + ((y - sy) / (ry + 0.5)) ** 2
                if d <= 1.0 and m[y, x]:
                    s = 3
                    if (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) < -0.7:
                        s = 4
                    elif (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5) > 0.7:
                        s = 2
                    if d > 0.62 and (y > sy or x > sx):
                        s = 1
                    c.put(x, y, "stone", s)
        for x in range(sx - rx + 1, sx + rx + 2):
            if m[sy + ry + 1, x] and c.ramp_at(x, sy + ry + 1) == "soil":
                c.put(x, sy + ry + 1, "soil", 1)  # the stone's shadow on the earth
    # roots hanging from the turf lip
    for (rx0, steps) in ((61, ((0, 3), (1, 3), (0, 3), (-1, 2))), (93, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (126, ((0, 3), (1, 2), (0, 3), (-1, 3)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
        c.put(rx0 + 2, lip[rx0] + 3, "bark", 3)
        c.put(rx0 + 3, lip[rx0] + 4, "bark", 2)
    # the turf
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y >= lip[x]:
                continue
            u = (x - CX) / HALF
            v = (y - TOP) / (FACE - TOP)
            d = 0.75 * u + 0.45 * v
            lvl = 3.4 - 2.2 * d + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            if lvl > 4.6:
                r, s = "leaf", 5
            elif lvl > 3.5:
                r, s = "leaf", 4
            elif lvl > 2.5:
                r, s = "leaf", 3
            elif lvl > 1.5:
                r, s = "leaf", 2
            else:
                r, s = "turf", 2
            c.put(x, y, r, s)
    # blade strokes: a lighter pixel with a darker foot
    for _ in range(190):
        x, y = int(rng.integers(38, 139)), int(rng.integers(TOP + 3, FACE - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            s = I[(c.ramp_at(x, y), 0)] if False else None
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    # the shaded rim on the right and the bottom of the crown, a lit rim on the left
    for y in range(TOP, BASE + 1):
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y >= lip[xs[0]]:
            continue
        lx, rx = xs[0], xs[-1]
        c.put(rx, y, "leaf", 1)
        if y < lip[rx - 1]:
            c.put(rx - 1, y, "leaf", 2)
        if y < FACE - 6 and y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    # the fringe of turf over the earth face (hanging blades) and the dark band under it
    for x in range(W):
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.55:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    # tufts on the silhouette and the crown: blades 1 to 3 pixels, lit on the left half
    if not winter:
        top_edge = {}
        for x in range(W):
            ys = [y for y in range(H) if m[y, x]]
            if ys and ys[0] < lip[x]:
                top_edge[x] = ys[0]
        for x, y0 in top_edge.items():
            if rng.random() < 0.42:
                ln = int(rng.integers(1, 4))
                for k in range(ln):
                    yy = y0 - 1 - k
                    if yy >= 0:
                        c.put(x, yy, "leaf", (5 if x < CX else 4) if k == ln - 1 else 3)
        for y in range(TOP + 4, BASE - 2):
            xs = [x for x in range(W) if m[y, x]]
            if not xs:
                continue
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.32:
                    ln = int(rng.integers(1, 3))
                    for k in range(ln):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
    # wildflower clusters (spring)
    if not winter:
        for (fx, fy, cols) in ((49, 56, (("bloom", 2), ("cream", 4), ("bloom", 1))), (68, 38, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                               (112, 30, (("bloom", 1), ("cream", 4), ("bloom", 2))), (122, 58, (("cream", 4), ("fruit", 4), ("bloom", 2))),
                               (84, 63, (("bloom", 2), ("bloom", 1), ("cream", 4))), (100, 14, (("cream", 4), ("bloom", 2), ("cream", 3)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    # the join with the roof: a turf fringe over the first shingle rows, the dark shade above
    # the eave, and tufts spilling at the mound's two ends
    for x in range(int(CX - half_width(BASE)) - 1, int(CX + half_width(BASE)) + 2):
        c.put(x, BASE, "soil", 1)
    for x in range(40, 137):
        if rng.random() < 0.5:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                c.put(x, BASE + 1 + k, "leaf", 3 if k < ln - 1 else 2)
    for side, x0 in ((-1, int(CX - half_width(BASE))), (1, int(CX + half_width(BASE)))):
        for k in range(0 if winter else 7):
            yy = BASE - 7 + k
            if rng.random() < 0.6:
                ex = int(round(half_width(yy)))
                xx = CX + side * (ex + 1)
                c.put(xx, yy, "leaf", 3)
                if rng.random() < 0.5:
                    c.put(xx + side, yy, "leaf", 2)
    return m


def window(c, cx, cy):
    mb.window_round(c, cx, cy)
    # a sill ledge of turf above and a few blades overhanging
    for dx in (-5, -2, 1, 4):
        c.put(cx + dx, cy - 7, "leaf", 2)


# ---- chimneys ----------------------------------------------------------------------------------

def chimney(c, x, top, bot, w, winter):
    rng = np.random.default_rng(x * 3 + top)
    y = top + 3
    row = 0
    while y <= bot:
        ch = 4
        xs = [x + (2 if row % 2 else 4)]
        while xs[-1] + 5 < x + w:
            xs.append(xs[-1] + 5)
        for yy in range(y, min(y + ch, bot + 1)):
            for xx in range(x, x + w):
                s = 3 if rng.random() > 0.2 else 4
                if xx == x:
                    s = 4  # the lit left edge
                elif xx >= x + w - 2:
                    s = 2 if xx == x + w - 2 else 1  # shaded right
                if yy == y + ch - 1:
                    s = 2 if xx < x + w - 2 else 1  # the course line
                elif yy == y and xx < x + w - 2:
                    s = min(4, s + (1 if xx < x + 4 else 0))
                if xx in xs and yy < y + ch - 1:
                    s = 2
                c.put(xx, yy, "stone", s)
        y += ch
        row += 1
    # the shadow under the cap
    for xx in range(x, x + w):
        c.put(xx, top + 3, "stone", 1)
    # the cap slab
    c.rect(x - 1, top, x + w, top, "stone", 4)
    c.rect(x - 1, top + 1, x + w, top + 1, "stone", 3)
    c.rect(x - 1, top + 2, x + w, top + 2, "stone", 2)
    c.put(x + w, top + 1, "stone", 2)
    c.put(x + w, top, "stone", 3)
    c.put(x - 1, top, "stone", 4)
    if winter:
        snow_cap(c, x - 1, x + w, top)
        base_y = top - 2
    else:
        c.rect(x + 2, top - 2, x + w - 3, top - 1, "stone", 3)  # the flue pot
        c.rect(x + 3, top - 2, x + w - 4, top - 2, "stone", 0)
        c.put(x + 2, top - 1, "stone", 4)
        base_y = top - 3
    return (x + w // 2, (top - 2) if winter else (top - 3))


def smoke(c, cx0, base_y, seed):
    """A thin smoke wisp rising from (cx0, base_y), drawn after the outline so it stays soft."""
    for k in range(6):
        px_ = cx0 + int(round(1.6 * math.sin(k * 0.9 + seed)))
        py = base_y - k * 2
        if py < 0:
            break
        c.put(px_, py, "wool", 5 if k < 3 else 4)
        if k < 4:
            c.put(px_ + 1, py, "wool", 4)
            c.put(px_, py - 1, "wool", 4 if k < 2 else 3)


def snow_cap(c, x0, x1, top):
    """A rounded snow dome on a cap slab spanning x0 to x1."""
    c.rect(x0 + 1, top - 1, x1 - 1, top - 1, "lawn", 7)
    c.rect(x0, top, x1, top, "lawn", 7)
    c.rect(x0 + 2, top - 2, x1 - 3, top - 2, "lawn", 7)
    c.rect(x1 - 1, top - 1, x1 - 1, top - 1, "lawn", 6)
    c.put(x1, top, "lawn", 5)
    c.rect(x0 + 1, top + 1, x1 - 1, top + 1, "lawn", 5)
    c.put(x0, top + 1, "lawn", 6)


# ---- the roof and the front ----------------------------------------------------------------------

def roof(c, rng):
    y0, y1 = 100, 112
    for y in range(y0, y1 + 1):
        k = (y - y0) // 4
        r = (y - y0) % 4
        off = 3 if k % 2 else 0
        for x in range(0, W):
            u = (x + off) % 7
            if y == y1:
                s = 1  # the eave shadow line
            else:
                s = (2, 3, 3, 4)[r]
                if x < 50:
                    s += 1 if r in (1, 2) else 0
                elif x > 112:
                    s -= 1 if r in (1, 2) else 0
                if u == 0:
                    s = 2 if r < 3 else 1
            c.put(x, y, "roof", max(1, min(5, s)))
    # a few varied tiles: a lighter new tile, a darker aged one, a mossy one
    for (tx, ty, kind) in ((14, 100, 1), (31, 108, 2), (58, 104, 1), (77, 108, 2), (96, 100, 2), (118, 104, 1), (141, 108, 2), (131, 100, 2)):
        k = (ty - y0) // 4
        off = 3 if k % 2 else 0
        sx = tx - ((tx + off) % 7)
        for yy in range(ty, ty + 4):
            for xx in range(sx + 1, sx + 7):
                r = yy - ty
                if kind == 1:
                    c.put(xx, yy, "roof", (3, 4, 4, 5)[r])
                elif kind == 2:
                    c.put(xx, yy, "roof", (1, 2, 2, 3)[r])
                else:
                    c.put(xx, yy, "leaf", (2, 3, 3, 4)[r])
    # the fascia board and the shadow under the eave
    c.rect(0, 113, W - 1, 114, "post", 2)
    c.rect(0, 113, W - 1, 113, "post", 4)
    c.rect(0, 114, W - 1, 114, "post", 1)


def front(c):
    x0, x1 = 3, 156
    # the hung tile front: one joint rhythm, calm, with the eave shadow on top
    for y in range(115, 136):
        row = (y - 115) // 4
        v = (y - 115) % 4
        off = 3 if row % 2 else 0
        for x in range(x0, x1 + 1):
            u = (x + off) % 8
            s = 3
            if v == 3:
                s = 2
            elif u == 0 and v < 3:
                s = 2
            elif v == 0:
                s = 3
            if x < 70 and v in (1, 2):
                s = 4 if s == 3 else s
            if y <= 116:
                s = 1 if y == 115 else 2
            c.put(x, y, "roof", s)
    c.planks(x0, 136, x1, 167, "siding", 4, 5, 3, pitch=5)
    c.rect(x0, 135, x1, 135, "post", 1)
    c.rect(x0, 136, x1, 136, "post", 2)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 115, px_ + 5, 167, "post", 3)
        c.rect(px_, 115, px_, 167, "post", 4)
        c.rect(px_ + 5, 115, px_ + 5, 167, "post", 1)


def emblem(c, kind, cx):
    if kind == "jar":
        c.rect(cx - 1, 123, cx + 1, 123, "gold", 2)
        c.rect(cx - 2, 124, cx + 2, 128, "gold", 3)
        c.rect(cx - 2, 124, cx - 2, 128, "gold", 4)
        c.rect(cx + 2, 125, cx + 2, 128, "gold", 2)
        c.rect(cx - 1, 126, cx + 1, 127, "cream", 4)
    elif kind == "loaf":
        c.rect(cx - 2, 125, cx + 2, 125, "amber", 3)
        c.rect(cx - 3, 126, cx + 3, 127, "amber", 3)
        c.rect(cx - 2, 128, cx + 2, 128, "amber", 2)
        c.rect(cx - 3, 126, cx - 3, 127, "amber", 2)
        for sx in (cx - 1, cx + 1):
            c.put(sx, 126, "amber", 4)
        c.rect(cx - 2, 125, cx - 1, 125, "amber", 4)
    else:  # a bolt of cloth
        c.rect(cx - 3, 124, cx + 3, 128, "cloth", 3)
        c.rect(cx - 3, 124, cx + 3, 124, "cloth", 4)
        c.rect(cx - 3, 126, cx + 3, 126, "cream", 3)
        c.rect(cx + 2, 125, cx + 3, 128, "cloth", 2)
        c.put(cx + 3, 126, "cream", 2)


def flat_cap(c, cx, by):
    """A flat cap: a low wide dome, a hatband, a button and a visor sticking out to the right, in
    blue cloth with a lit left, outlined dark so it reads as a cap at 1x on the cream plaque."""
    top = by - 8
    for y in range(top, by - 1):
        t = (y - top) / 6.0  # 0 at the crown, 1 at the band
        hw = 4.5 + 5.5 * math.sqrt(t)
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            k = (x - cx) / hw
            s = 3 if k < -0.35 and y < by - 3 else 1 if k > 0.55 else 2
            c.put(x, y, "azure", s)
    for x in range(cx - 10, cx + 11):  # the band
        c.put(x, by - 1, "azure", 1)
        c.put(x, by, "azure", 1)
    c.rect(cx - 9, by - 1, cx - 3, by - 1, "azure", 2)
    for x in range(cx + 4, cx + 14):  # the visor, a lit top edge and a shade under it
        c.put(x, by, "azure", 3 if x < cx + 12 else 2)
        c.put(x, by + 1, "azure", 1)
    c.put(cx, top - 1, "azure", 3)  # the button
    c.put(cx, top, "azure", 4)
    c.put(cx - 4, top + 2, "azure", 4)
    c.put(cx - 5, top + 3, "azure", 4)
    cap = {(x, y) for y in range(top - 3, by + 4) for x in range(cx - 13, cx + 16) if c.ramp_at(x, y) == "azure"}
    for x, y in cap:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in cap:
                c.put(x + dx, y + dy, "azure", 0)


def sign(c):
    # the board: a timber frame round a dark painted panel with goods emblems
    c.box(28, 120, 148, 131, ("post", 3), ("post", 1))
    c.rect(28, 120, 148, 120, "post", 4)
    c.rect(29, 121, 147, 121, "post", 2)
    c.rect(30, 122, 146, 129, "needle", 2)
    c.rect(30, 129, 146, 129, "needle", 1)
    c.rect(30, 122, 146, 122, "needle", 3)
    c.rect(29, 130, 147, 130, "post", 2)
    for cx, kind in ((41, "jar"), (54, "loaf"), (66, "bolt"), (110, "bolt"), (122, "loaf"), (135, "jar")):
        emblem(c, kind, cx)
    # the plaque with the carved flat cap, centred over the door
    for y in range(116, 133):
        for x in range(74, 103):
            rx = 0
            if y == 116:
                rx = 2
            elif y == 117:
                rx = 1
            if x < 74 + rx or x > 102 - rx:
                continue
            edge = x in (74 + rx, 102 - rx) or y in (116, 132)
            c.put(x, y, "post", 1 if edge else 3)
            if not edge:
                c.put(x, y, "cream", 3 if y < 128 else 2)
    c.rect(76, 118, 100, 118, "cream", 4)
    flat_cap(c, 85, 127)
    c.rect(76, 131, 100, 131, "post", 2)


def bay(c):
    c.box(22, 138, 72, 167, ("post", 3), ("post", 1))
    c.rect(22, 138, 72, 138, "post", 4)
    c.rect(24, 140, 70, 156, "glass", 1)
    for y in range(140, 157):
        for x in range(24, 71):
            if (x + y * 2) % 9 == 0 and y % 3 == 0:
                c.put(x, y, "glass", 2)
    rng = np.random.default_rng(5)
    mull = (39, 40, 55, 56)

    def jar(x, by, col):
        c.rect(x, by - 4, x + 3, by - 1, *col)
        c.rect(x, by - 4, x, by - 1, col[0], min(col[1] + 1, 4))
        c.rect(x + 3, by - 3, x + 3, by - 1, col[0], max(col[1] - 1, 1))
        c.rect(x, by - 5, x + 3, by - 5, "stone", 3)
        c.put(x + 1, by - 3, "cream", 4)

    def loaf(x, by, _):
        c.rect(x + 1, by - 3, x + 5, by - 3, "amber", 4)
        c.rect(x, by - 2, x + 6, by - 1, "amber", 3)
        c.rect(x + 1, by, x + 5, by, "amber", 2)
        c.put(x + 2, by - 2, "amber", 4)
        c.put(x + 4, by - 2, "amber", 4)
        c.rect(x + 6, by - 2, x + 6, by - 1, "amber", 2)

    def cloth(x, by, col):
        for k in range(3):
            r, s = col if k != 1 else (col[0], max(col[1] - 1, 1))
            c.rect(x, by - k * 2 - 1, x + 5, by - k * 2, r, s)
            c.rect(x, by - k * 2 - 1, x + 5, by - k * 2 - 1, r, min(s + 1, 5 if r == "cloth" else 4))
        c.rect(x + 5, by - 5, x + 5, by, col[0], max(col[1] - 2, 1))

    plan = {
        147: [(jar, ("fruit", 3)), (jar, ("gold", 3)), (jar, ("sage", 3)), (loaf, None), (loaf, None), (jar, ("fruit", 3)), (jar, ("azure", 3)), (jar, ("gold", 3))],
        155: [(cloth, ("azure", 3)), (cloth, ("cloth", 3)), (loaf, None), (jar, ("sage", 3)), (jar, ("fruit", 3)), (cloth, ("gold", 3)), (loaf, None), (cloth, ("sage", 3))],
    }
    for sy, items in plan.items():
        c.rect(24, sy + 1, 70, sy + 1, "post", 4)
        c.rect(24, sy + 2, 70, sy + 2, "post", 1)
        x = 26
        for fn, col in items:
            wd = 7 if fn is loaf else 6 if fn is cloth else 4
            if any(m in range(x, x + wd) for m in mull):
                x = 58 if x >= 39 and x < 56 else 42 if x < 39 else x
            if x + wd > 69:
                break
            fn(x, sy + 1, col)
            x += wd + 2
    for mx in (39, 55):
        c.rect(mx, 140, mx + 1, 156, "post", 3)
        c.rect(mx, 140, mx, 156, "post", 4)
        c.rect(mx + 1, 140, mx + 1, 156, "post", 1)
    c.rect(22, 156, 72, 157, "post", 4)
    c.rect(22, 157, 72, 157, "post", 2)
    c.planks(24, 159, 70, 166, "post", 3, 4, 1, pitch=3)


def door(c):
    mb.front_door(c, 78, 166, 20, 30, ("azure", 3), ("azure", 4), ("azure", 1))
    # the glass: a framed pane with a mullion cross and a light streak
    c.rect(81, 139, 94, 149, "post", 1)
    c.rect(82, 140, 93, 148, "glass", 1)
    c.rect(82, 140, 93, 140, "glass", 0)
    for k in range(4):
        c.put(83 + k, 146 - k, "glass", 3)
        c.put(88 + k, 147 - k, "glass", 2)
    c.rect(87, 140, 88, 148, "post", 3)
    c.rect(87, 140, 87, 148, "post", 4)
    c.rect(82, 144, 93, 144, "post", 3)
    c.rect(82, 144, 93, 144, "post", 3)
    c.rect(82, 145, 93, 145, "post", 1)
    # the stone step, lit on its upper edge
    c.rect(75, 166, 101, 166, "stone", 4)
    c.rect(75, 167, 101, 167, "stone", 3)
    for x in (75, 101):
        c.put(x, 166, "stone", 3)
        c.put(x, 167, "stone", 2)
    for x in (82, 89, 95):
        c.put(x, 167, "stone", 1)
    for x in range(88, 102):
        c.put(x, 167, "stone", 2)
    for x in (95,):
        c.put(x, 167, "stone", 1)


def hat_peg(c):
    c.rect(102, 139, 108, 140, "post", 2)
    c.rect(102, 139, 108, 139, "post", 4)
    c.rect(105, 141, 106, 143, "post", 4)
    c.rect(106, 141, 106, 143, "post", 2)
    # a small round hat hung on the peg
    for y in range(143, 150):
        t = (y - 143) / 6
        hw = 2.0 + 2.2 * t ** 0.8
        if y == 149:
            hw = 5
        for x in range(int(105.5 - hw), int(105.5 + hw) + 1):
            s = 4 if x < 104 and y < 148 else 2 if x > 107 else 3
            if y == 149:
                s = 1
            if y == 148:
                s = 1
            c.put(x, y, "cloth", s)
    c.rect(102, 147, 109, 147, "linen", 3)
    c.put(105, 143, "cloth", 4)


def notice(c):
    c.box(112, 138, 134, 158, ("post", 3), ("post", 1))
    c.rect(112, 138, 134, 138, "post", 4)
    c.rect(113, 139, 133, 157, "bark", 4)
    c.rect(113, 139, 133, 139, "bark", 5)
    c.rect(131, 140, 133, 157, "bark", 3)
    c.rect(114, 140, 132, 143, "fruit", 2)
    c.rect(114, 140, 132, 140, "fruit", 3)
    c.rect(114, 143, 132, 143, "fruit", 1)
    for x in range(116, 131, 3):
        c.rect(x, 141, x + 1, 142, "cream", 3)
    c.rect(113, 144, 133, 144, "bark", 2)

    def note(x, y, w, h, col, lines=True, curl=False):
        c.rect(x + 1, y + 1, x + w, y + h, "bark", 2)  # the shadow
        c.rect(x, y, x + w - 1, y + h - 1, "cream", col)
        c.rect(x, y, x + w - 1, y, "cream", 4)
        if lines:
            for ly in range(y + 3, y + h - 1, 2):
                c.rect(x + 1, ly, x + w - 3 - (ly % 3 == 0), ly, "wool", 3)
        c.put(x + w // 2, y, "fruit", 3)  # the pin
        if curl:
            c.put(x + w - 1, y + h - 1, "cream", 2)
            c.put(x + w - 2, y + h - 1, "cream", 2)
            c.put(x + w - 1, y + h - 2, "cream", 2)

    note(115, 146, 7, 8, 4)
    note(124, 146, 7, 6, 3, curl=True)
    note(117, 154, 6, 3, 3, lines=False)
    note(125, 153, 6, 4, 4, lines=False, curl=True)
    c.put(118, 155, "wool", 3)
    c.put(120, 155, "wool", 3)


def crate(c, x, y, w, h):
    c.box(x, y, x + w - 1, y + h - 1, ("post", 3), ("post", 1))
    for yy in range(y + 3, y + h - 1, 3):
        c.rect(x + 1, yy, x + w - 2, yy, "post", 2)
    c.rect(x + 1, y + 1, x + w - 2, y + 1, "post", 4)
    c.rect(x + 1, y + 1, x + 2, y + h - 2, "post", 4)
    c.rect(x + w - 3, y + 2, x + w - 2, y + h - 2, "post", 2)
    for ny in (y + 1, y + h - 2):
        c.put(x + 1, ny, "stone", 3)
        c.put(x + w - 2, ny, "stone", 3)


def sack(c, x, y, w, h, r, s):
    """A sack: a wide belly, a tied neck with a rope and a small flared top."""
    cxs = x + (w - 1) / 2
    neck = y + 4
    for yy in range(y, y + h):
        if yy < neck:
            hw = 2.2 + (1.2 if yy == y else 0.0)
        else:
            t = (yy - neck) / max(1, y + h - 1 - neck)
            hw = (w / 2) * (0.55 + 0.45 * math.sin(min(1.0, t * 1.1 + 0.15) * math.pi / 2 + 0.3))
            if t > 0.9:
                hw -= 0.8
        for xx in range(int(cxs - hw + 0.5), int(cxs + hw + 0.5) + 1):
            k = (xx - cxs) / max(hw, 1)
            c.put(xx, yy, r, s + 1 if k < -0.45 and yy > neck else s - 1 if k > 0.4 else s)
    # the edge
    for yy in range(y, y + h):
        xs = [xx for xx in range(x - 2, x + w + 2) if c.ramp_at(xx, yy) == r]
        if xs:
            c.put(xs[0], yy, r, 1)
            c.put(xs[-1], yy, r, 1)
    for xx in range(int(cxs - 3), int(cxs + 4)):
        if c.ramp_at(xx, y + h - 1) == r:
            c.put(xx, y + h - 1, r, 1)
    # the tie
    for xx in range(int(cxs - 2), int(cxs + 3)):
        c.put(xx, neck, "timber", 2)
        c.put(xx, neck + 1, "timber", 1)
    c.put(int(cxs + 2), neck + 2, "timber", 2)
    c.put(int(cxs - 2), neck + 2, "timber", 2)
    c.put(int(cxs), y + 1, r, max(1, s - 2))
    c.put(int(cxs) + 1, y + 1, r, max(1, s - 1))
    # a soft fold shadow
    for yy in range(neck + 3, y + h - 3):
        c.put(int(cxs + 1), yy, r, s - 1) if (yy % 4 == 0) else None


def barrel(c, x, y, w, h):
    for yy in range(h):
        bulge = 1 if 0 < yy < h - 1 and (yy % 3 != 2) else 0
        bulge = 1 if 1 < yy < h - 2 else 0
        for xx in range(-bulge, w + bulge):
            k = (xx + bulge) / (w + 2 * bulge)
            s = 4 if k < 0.28 else 3 if k < 0.66 else 2
            if (xx % 3) == 2:
                s = max(1, s - 1)  # a stave joint
            c.put(x + xx, y + yy, "post", s)
        c.put(x - bulge, y + yy, "post", 1)
        c.put(x + w - 1 + bulge, y + yy, "post", 1)
    c.rect(x, y, x + w - 1, y, "post", 1)
    c.rect(x + 1, y + 1, x + w - 2, y + 1, "post", 4)  # the lid
    for yy in (y + 2, y + h - 3):
        for xx in range(x - 1, x + w + 1):
            c.put(xx, yy, "stone", 3 if xx < x + w - 3 else 2)
            c.put(xx, yy + 1, "stone", 1)
        c.put(x - 1, yy, "stone", 4)
    c.rect(x, y + h - 1, x + w - 1, y + h - 1, "post", 1)


# ---- winter ------------------------------------------------------------------------------------

def winter_snow(a, m):
    """Snow: a clean rounded cap on the mound, a dusting on the earth, and ledge snow."""
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    # the mound cap: snow where a pixel is closer than the thickness to an open pixel above or beside it
    mm = m.copy()
    mm[: , :] = m
    # include the chimneys and window as 'solid' but only mound pixels get snow
    snow = np.zeros((h, w), bool)
    for y in range(TOP, 72):
        for x in range(w):
            if not mm[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue  # the chimneys and their caps stay clear of the mound snow
            thick = 1.4 + 5.2 * max(0.0, 1 - (y - TOP) / 62.0) ** 1.5
            dist = 99.0
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, -1), (1, -1)):
                k = 1
                while k < 9:
                    xx, yy = x + dx * k, y + dy * k
                    if not (0 <= yy < h and 0 <= xx < w) or not mm[yy, xx]:
                        break
                    k += 1
                dist = min(dist, k * (1.0 if dx == 0 or dy == 0 else 0.8))
            if dist <= thick:
                snow[y, x] = True
    for _ in range(2):
        p = np.pad(snow, 1)
        n = sum(p[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        pm = np.pad(~mm, 1)
        out_n = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = mm & ((n + out_n >= 5) | (snow & (n + out_n >= 4)))
    for y in range(h):
        for x in range(w):
            if ramp(x, y) in ("stone", "lawn"):
                snow[y, x] = False
    for y in range(h):
        for x in range(w):
            if not snow[y, x]:
                continue
            below = snow[y + 1, x] if y + 1 < h else False
            above = (y > 0 and snow[y - 1, x]) or not mm[y - 1, x]
            left_lit = x < CX
            if not below:
                s = S5 if left_lit else S4
            elif not (y > 0 and mm[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    # a dusting of snow on the earth face: on stones' tops and a few layer ledges
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, BASE - 1):
        for x in range(40, 137):
            if not mm[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            up = ramp(x, y - 1)
            if up == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    # ledge snow on open-air horizontal tops (sign, sill, props), rounded at the ends
    for y in range(72, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None:
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    edge = xx in (x, x1)
                    if not edge or x1 - x < 3:
                        out[y - 1, xx] = S7
                    out[y, xx] = S5 if not edge else out[y, xx]
                x = x1
            x += 1
    # the roof's top edge under the turf: a rounded drip of snow, 2 to 3 rows
    for x in range(w):
        if ramp(x, 100) == "roof":
            depth = 2 + int(round(0.6 + 0.9 * math.sin(x * 0.35)))
            for d in range(depth):
                out[100 + d, x] = S7 if d < depth - 1 else S5
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 31)
    c.winter = winter
    m = mound(c, winter)
    window(c, 56, 89)
    window(c, 120, 89)
    smokes = [(chimney(c, 62, 15, 46, 10, winter), 62), (chimney(c, 104, 13, 42, 10, winter), 104)]
    rng = np.random.default_rng(3)
    roof(c, rng)
    # the roof join: turf over the shingle top row (re-applied over the roof)
    r2 = np.random.default_rng(8)
    for x in range(40, 137):
        if r2.random() < 0.5:
            ln = int(r2.integers(1, 4))
            for k in range(ln):
                c.put(x, 100 + k, "leaf", 3 if k < ln - 1 else 2)
    front(c)
    sign(c)
    bay(c)
    door(c)
    hat_peg(c)
    notice(c)
    barrel(c, 101, 155, 9, 12)
    crate(c, 138, 152, 12, 12)
    crate(c, 134, 160, 10, 8)
    sack(c, 5, 150, 12, 17, "cream", 3)
    sack(c, 14, 155, 11, 12, "gold", 3)
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    c.outline()
    for (cx0, by), sd in smokes:
        smoke(c, cx0, by, sd)
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 8, 340, 1))
    for off, im in ((0, sp), (180, wi)):
        reg = out[:H, off : off + 160]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize((340 * z, (H + 8) * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "st1b-store-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "store.png"))
    px.write_indexed(wi, os.path.join(HERE, "store-winter.png"))
    print("wrote store and store-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)
