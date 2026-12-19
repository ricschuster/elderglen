#!/usr/bin/env python3
"""fisher-hut-burrow: rebuild the fisher's hut burrow from the approved hatter mound code (note 138).

The hatter (hatter-shape-pass.py, mound() and helpers, copied here with the fisher's numbers) builds
the burrow as ONE loaf mound: the earth face sits inside the mound outline, the turf is lit from
the upper left with blade strokes, a hanging blade fringe and roots over a warm earth face with
layer lines, stones and pebbles, and the turf spills over the top eave rows. The fisher's old dome
sat on a straight sided soil box. This script reads the current fisher-hut.png and
fisher-hut-winter.png, clears everything above the tile eave (row 90), draws the new mound with the
chimney and the round window, and writes both PNGs. Everything from row 90 down is kept as is.
Smoke wisps (rows above 19) are kept. The dome is flatter and wider than the hatter's (the
burrow-gardener's crown). Run from art-source/ to redo the burrow:
    python3 objects/fisher-hut-burrow.py [--review]
The door overlays are not touched (they cover only the doorway, below the eave).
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
W, H = 144, 144
CX, TOP, BASE = 67, 24, 89
HALF = 65  # the eave runs x 1 to 131; the mound ends on it, at most a pixel or two over
TEND, NEXP = 0.78, 2.2  # the profile is cut at this fraction of the ellipse, so the sides still curve out at the eave
FACE = 64  # the turf lip over the earth face
XL, XR = CX - HALF + 7, CX + HALF - 7  # where stones, specks and blades may land
WIN = (30, 78)  # the round window in the earth face
CHIM = (98, 19, 56, 12)  # chimney x, cap top, foot, width


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp, which
    survives the winter palette (the leaf ramp turns brown there)."""

    winter = False

    def put(self, x, y, r, s):
        if self.winter and r in ("leaf", "turf"):
            r, s = "needle", max(1, min(6, s))
        while (r, s) not in I and s > 0:
            s -= 1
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
    """The mound's loaf profile: a rounded crown whose sides keep curving out to the eave
    (the superellipse is cut short of its full width, then scaled so the eave is HALF)."""
    def prof(t):
        t = min(max(t, 0.0), 1.0)
        return (1 - (1 - t) ** NEXP) ** (1 / NEXP)
    t = (y - TOP) / (BASE - TOP) * TEND
    hw = HALF * prof(t) / prof(TEND)
    return hw + 1.0 * math.sin(y * 0.21) * min(1, (y - TOP) / 40.0) * (1 if y < BASE - 6 else 0.3)


def mound_mask():
    m = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        hw = half_width(y)
        for x in range(int(math.ceil(CX - hw)), int(CX + hw) + 1):
            m[y, x] = True
    return m




def lip_of(x, rng):
    u = abs(x - CX) / HALF
    return FACE + int(round(2.0 * math.sin(x * 0.31 + 1.0) + 0.8 * math.sin(x * 0.83) + 9 * min(1.0, u) ** 3))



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
            if (y - FACE - 4) % 6 == 0 or (y - FACE - 4 + int(2 * math.sin(x * 0.2))) % 6 == 0:
                lvl -= 1.3  # a layer line
            elif (y - FACE - 5) % 6 == 0:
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
    for _ in range(125):
        x, y = int(rng.integers(XL, XR)), int(rng.integers(FACE + 3, BASE - 2))
        if m[y, x] and not (25 <= x <= 35 and 72 <= y <= 84):
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    # stones in the earth: (cx, cy, rx, ry)
    for (sx, sy, rx, ry) in ((16, 80, 3, 2), (47, 73, 3, 2), (58, 81, 4, 3), (84, 75, 3, 2), (96, 82, 3, 2), (116, 74, 4, 2), (112, 84, 2, 1), (70, 68, 2, 1),
                           (66, 77, 2, 1), (70, 79, 1, 1), (101, 78, 2, 1), (105, 80, 1, 1), (50, 85, 2, 1), (54, 86, 1, 1), (125, 82, 2, 1), (121, 85, 1, 1)):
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
    for (rx0, steps) in ((38, ((0, 3), (1, 3), (0, 3), (-1, 2))), (90, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (114, ((0, 3), (1, 2), (0, 3), (-1, 3))),
                         (66, ((0, 2), (1, 2), (0, 2), (-1, 2))), (104, ((0, 2), (-1, 2), (0, 2), (1, 2))), (24, ((0, 2), (1, 2), (0, 2)))):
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
    for _ in range(170):
        x, y = int(rng.integers(XL, XR)), int(rng.integers(TOP + 3, FACE - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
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
    # turf rims running down the mound's sides, curving out to the eave
    for y in range(TOP, BASE - 1):
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y < lip[xs[0]] - 1:
            continue
        lx, rx = xs[0], xs[-1]
        c.put(lx, y, "leaf", 4 if y % 3 else 3)
        c.put(rx, y, "leaf", 2 if y % 3 else 1)
        if rng.random() < 0.6:
            c.put(lx + 1, y, "leaf", 3)
        if rng.random() < 0.6:
            c.put(rx - 1, y, "leaf", 2)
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
        for (fx, fy, cols) in ((26, 48, (("bloom", 2), ("cream", 4), ("bloom", 1))), (46, 34, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                               (122, 38, (("bloom", 1), ("cream", 4), ("bloom", 2))), (128, 52, (("cream", 4), ("fruit", 4), ("bloom", 2))),
                               (62, 50, (("bloom", 2), ("bloom", 1), ("cream", 4))), (82, 30, (("cream", 4), ("bloom", 2), ("cream", 3))),
                               (38, 58, (("bloom", 1), ("cream", 4), ("fruit", 4))), (88, 54, (("cream", 4), ("bloom", 2), ("bloom", 1)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    # the join with the roof: a turf fringe over the first shingle rows, the dark shade above
    # the eave, and tufts spilling at the mound's two ends
    for x in range(int(CX - half_width(BASE)) - 1, int(CX + half_width(BASE)) + 2):
        c.put(x, BASE, "soil", 1)
    for x in range(XL - 2, XR + 3):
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



# ---- helpers -----------------------------------------------------------------------------------

def winter_snow(a, m):
    """Snow: a clean rounded cap on the mound and a dusting on the earth (the hatter's winter
    path; the roof, which already carries its own snow, is not touched)."""
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    mm = m
    snow = np.zeros((h, w), bool)
    lump = smooth_noise(41, 2)
    lump2 = smooth_noise(57, 2)
    for y in range(TOP, FACE + 4):
        for x in range(w):
            if not mm[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue
            # a cover over the crown: thick on top, thinning down the flanks, with a soft lumpy lower edge
            thick = 2.0 + 5.5 * max(0.0, 1 - (y - TOP) / 44.0) ** 1.2 + 8.0 * (lump[y, x] - 0.5) + (2.0 if lump2[y, x] > 0.7 else 0.0)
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
    patch = smooth_noise(63, 5)
    for y in range(TOP + 16, FACE - 1):  # a few drifts and patches lower down
        for x in range(XL - 4, XR + 5):
            if mm[y, x] and patch[y, x] > 0.68 and y < FACE - 1:
                snow[y, x] = True
    for y in range(h):
        for x in range(w):
            if ramp(x, y) in ("stone", "lawn"):
                snow[y, x] = False
    for y in range(h):
        for x in range(w):
            if not snow[y, x]:
                continue
            below = snow[y + 1, x] if y + 1 < h else False
            left_lit = x < CX
            if not below:
                s = S5 if left_lit else S4
            elif not (y > 0 and mm[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, BASE - 1):
        for x in range(XL - 2, XR + 3):
            if not mm[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            up = ramp(x, y - 1)
            if up == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    return out


def side_wall(c, winter):
    """The hut's wooden end wall at the right, below the eave end: vertical planks on the front's wood
    ramp, a darker side face, a dark top cap and a shaded corner. The trap, jetty and stone foot in
    front of it are kept."""
    rng = np.random.default_rng(5)
    X0, X1, Y0, Y1 = 128, 141, 102, 127
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            cur = c.a[y, x]
            if cur and px.RAMP_OF[cur] in ("thatch", "limewash", "stone") or (cur and px.RAMP_OF[cur] == "post" and y > 125):
                continue
            if cur and px.RAMP_OF[cur] not in ("soil", "post", "roof"):
                continue
            k = y - Y0
            if y == Y0:
                st = 1
            elif k == 1:
                st = 4  # the cap board's lit edge
            elif k == 2:
                st = 1  # shadow under the cap
            elif k == 3:
                st = 2
            elif x == X0:
                st = 1  # the corner post's shaded edge
            elif x in (133, 138):
                st = 1  # plank seams
            else:
                st = 2
                if x in (129, 134, 139) and rng.random() < 0.7:
                    st = 3  # lit left edge of a plank
                elif rng.random() < 0.07:
                    st = 1  # a grain fleck
            c.put(x, y, "post", st)
    for (hx, hy) in ((131, 108), (136, 114), (141, 110), (130, 120), (135, 122), (140, 118)):  # plank joints
        c.put(hx, hy, "post", 1)
        c.put(hx + 1, hy, "post", 1)
    if winter:
        for x in range(X0 + 1, X1 + 1):
            c.put(x, Y0 + 1, "lawn", 6 if x % 3 else 7)
            if x % 4 == 0:
                c.put(x, Y0 + 2, "lawn", 5)


def build(winter):
    old = px.read_indexed(os.path.join(HERE, "fisher-hut-winter.png" if winter else "fisher-hut.png"))
    smoke = [(x, y, old[y, x]) for y in range(19) for x in range(W) if old[y, x] and px.RAMP_OF[old[y, x]] == "wool"]
    c = Canvas(W, H, 31)
    c.winter = winter
    c.a = old.copy()
    c.a[: BASE + 1, :] = 0  # the old dome, soil box and chimney go; the tile eave starts at 90
    c.a[BASE + 1 : 103, 132:] = 0  # the old soil strip beyond the eave end
    m = mound(c, winter)
    side_wall(c, winter)
    # hand placed marks: lit soil on layer lines, moss at stone feet, corner tufts at the eave ends
    for (hx, hy) in ((14, 85), (38, 87), (74, 85), (92, 78), (104, 86), (126, 80)):
        c.put(hx, hy, "soil", 4)
        c.put(hx + 1, hy, "soil", 4)
    for (hx, hy) in ((58, 86), (46, 78), (84, 80), (95, 87)):
        c.put(hx, hy, "leaf", 3)
    for (hx, hy, k) in ((4, 87, 1), (3, 88, 1), (131, 87, -1), (132, 88, -1), (133, 86, -1)):
        c.put(hx, hy, "leaf", 3 if k > 0 else 2)
    mb.window_round(c, *WIN, r=4)
    for dx in (-3, 0, 3):
        c.put(WIN[0] + dx, WIN[1] - 6, "leaf", 2)
    cx, top, bot, w = CHIM
    chimney(c, cx, top, bot, w, winter)
    for xx in range(cx - 2, cx + w + 1):  # turf round the chimney's foot
        c.put(xx, bot + 1, "leaf", 3 if xx % 2 else 2)
        if xx in (cx - 2, cx - 1, cx + w - 1, cx + w):
            c.put(xx, bot, "leaf", 4)
    if winter:
        vn, vn2 = smooth_noise(71, 3), smooth_noise(73, 1)
        for y in range(TOP, FACE):  # value variation in the needle turf under the snow
            for x in range(W):
                if m[y, x] and px.RAMP_OF[c.a[y, x]] == "needle":
                    st = px.STEP_OF[c.a[y, x]]
                    d = (vn[y, x] - 0.5) * 2.6 + (vn2[y, x] - 0.5) * 0.8 - 0.5 * (x - CX) / HALF
                    st2 = st + (1 if d > 0.55 else -1 if d < -0.7 else 0)
                    c.a[y, x] = I[("needle", max(1, min(6, st2)))]
        c.a = winter_snow(c.a.copy(), m)
    c.outline()
    for x, y, v in smoke:
        c.a[y, x] = v
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 8, 300, 1))
    for off, im in ((0, sp), (150, wi)):
        reg = out[:H, off : off + W]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize((300 * z, (H + 8) * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "o3-fisher-burrow-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "fisher-hut.png"))
    px.write_indexed(wi, os.path.join(HERE, "fisher-hut-winter.png"))
    print("wrote fisher-hut and fisher-hut-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)
