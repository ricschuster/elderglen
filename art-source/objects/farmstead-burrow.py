#!/usr/bin/env python3
"""farmstead-burrow: the farmstead's burrow rebuilt from the approved hatter's mound code (note 138).

The O3 shape pass left the burrow as a turf cap on a rectangular soil box. This redraws the left
part of farmstead.png and farmstead-winter.png the way the hatter's mound is built (copied here from
hatter-shape-pass.py: Canvas, smooth_noise, half_width, mound_mask, lip_of, mound, chimney, smoke,
snow_cap, winter_snow; that script is not imported or edited):
  - one mound with a loaf profile, the earth face inside the outline, the sides curving to the
    ground (a flatter crown than the hatter, like the gardener's);
  - turf light as a broad slope from the upper left plus blade strokes, a lit left rim and a dark
    right rim, a hanging blade fringe over the face, roots trailing down;
  - a warm earth face with layer lines, a few stones in groups (lit side, shadow below), pebbles;
  - a turf bank spilling over the byre's left roof edge, a stone footing at the ground.
Kept from the current PNGs: the byre (everything right of its left edge), the two round windows
(copied before clearing), the door overlays (farmstead-door-*.png, not touched), the canvas, the red
door's place. The byre, farmstead-props.png and the overlays are not changed.

Run from art-source/ (reads and rewrites farmstead.png and farmstead-winter.png; run it once on a
fresh checkout, the byre is read from them and the burrow is replaced):
    python3 objects/farmstead-burrow.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402

FROZEN = True  # the pictures have had their hand pass (farmstead-hand.py); the PNGs are the source
import mock_buildings as mb  # noqa: E402

I = px.INDEX_OF
W, H = 256, 160
CX, TOP, BASE = 64, 40, 159
HALF = 61
FACE = 97  # the turf lip over the earth face
WIN = ((28, 122), (102, 118))  # the two round windows (centres), copied from the current PNG
BYRE = {"thatch", "limewash", "post", "timber", "water", "cream", "wool", "gold", "glass"}
DROP = {"leaf", "soil", "bloom", "fruit", "needle", "turf"}  # the old burrow's ramps


class Canvas(mb.C):
    """The mock canvas; in winter the leaf and turf greens are drawn as the needle ramp."""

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
    return (n - n.min()) / (n.max() - n.min())


def half_width(y):
    """The mound's loaf profile: rounded crown, flaring to the full width at the ground."""
    t = (y - TOP) / (BASE - TOP)
    t = min(max(t, 0.0), 1.0)
    n = 2.1
    hw = HALF * (1 - (1 - t) ** n) ** (1 / n)
    return hw + 1.3 * math.sin(y * 0.21) * min(1, t * 3)


def wing_top(x):
    """The turf bank over the byre's left roof edge: a hump from x 108 to 139."""
    d = (x - 114) / 25.0
    if abs(d) >= 1:
        return 10**6
    return int(round(100 - 13 * math.sqrt(1 - d * d)))


def mound_mask():
    m = np.zeros((H, W), bool)
    for y in range(TOP, BASE + 1):
        hw = half_width(y)
        for x in range(int(math.ceil(CX - hw)), int(CX + hw) + 1):
            m[y, x] = True
    for x in range(108, 140):
        for y in range(wing_top(x), 102):
            if y < H:
                m[y, x] = True
    return m


def lip_of(x):
    base = FACE + int(round(2.0 * math.sin(x * 0.31 + 1.0) + 0.8 * math.sin(x * 0.83)))
    return base + int(min(5, max(0, (x - 116) * 0.45)))  # the bank's lip runs down onto the roof


# ---- the mound ---------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(311)
    n1 = smooth_noise(5, 2)
    n2 = smooth_noise(9, 1)
    m = mound_mask()
    lip = {x: lip_of(x) for x in range(W)}
    # the earth face first
    face_noise = smooth_noise(13, 2)
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1:
                continue
            u = (x - CX) / HALF
            k = y - lip[x]
            v = (y - FACE) / (BASE - FACE)
            lvl = 3.1 - 0.9 * u - 0.45 * v + (face_noise[y, x] - 0.5) * 1.3
            if (y - 106) % 9 == 0 or (y - 106 + int(2 * math.sin(x * 0.2))) % 9 == 0:
                lvl -= 0.9  # a layer line
            elif (y - 107) % 9 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.4 else 3 if lvl < 3.6 else 4
            if k < 2:
                s = 1  # under the turf lip
            elif k == 2 and s > 2:
                s -= 1
            c.put(x, y, "soil", s)
    # earth speckle: pebbles and flecks
    for _ in range(110):
        x, y = int(rng.integers(8, 122)), int(rng.integers(FACE + 3, 150))
        if m[y, x]:
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    # stones in a few groups: (cx, cy, rx, ry); clear of the windows, the door and the footing
    for (sx, sy, rx, ry) in ((13, 137, 4, 3), (22, 143, 3, 2), (8, 128, 2, 1),
                             (12, 109, 3, 2), (20, 112, 2, 1),
                             (45, 108, 3, 2), (51, 112, 2, 1), (41, 134, 3, 2),
                             (108, 138, 4, 3), (116, 131, 3, 2), (100, 145, 3, 2),
                             (89, 108, 3, 2), (116, 112, 2, 1),
                             (72, 111, 3, 2), (78, 115, 2, 1), (56, 119, 2, 1), (93, 128, 2, 1), (34, 146, 2, 1), (30, 141, 3, 2)):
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
    for (rx0, steps) in ((36, ((0, 3), (1, 3), (0, 3), (-1, 2))), (76, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (112, ((0, 3), (1, 2), (0, 3), (-1, 3)))):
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
    # the turf: a broad light slope from the upper left
    for y in range(TOP, BASE + 1):
        for x in range(W):
            if not m[y, x] or y >= lip[x]:
                continue
            u = (x - CX) / HALF
            v = (y - TOP) / (FACE - TOP)
            d = 0.75 * u + 0.45 * v
            lvl = 3.4 - 2.3 * d + (n1[y, x] - 0.5) * 1.0 + (n2[y, x] - 0.5) * 0.5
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
    for _ in range(260):
        x, y = int(rng.integers(8, 135)), int(rng.integers(TOP + 3, FACE - 2))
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
        if rx < 118 or y >= 90:
            if y < lip[rx - 1]:
                c.put(rx, y, "leaf", 1)
                c.put(rx - 1, y, "leaf", 2)
        if y < FACE - 6 and y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    # the fringe of turf over the earth face (hanging blades)
    for x in range(W):
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.55:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                if m[lip[x] + k, x] or x > 125:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    # tufts on the silhouette and the crown: blades 1 to 3 pixels, lit on the left half
    if not winter:
        for x in range(W):
            ys = [y for y in range(H) if m[y, x]]
            if ys and ys[0] < lip[x] and rng.random() < 0.42:
                ln = int(rng.integers(1, 4))
                for k in range(ln):
                    yy = ys[0] - 1 - k
                    if yy >= 0:
                        c.put(x, yy, "leaf", (5 if x < CX else 4) if k == ln - 1 else 3)
        for y in range(TOP + 4, 100):
            xs = [x for x in range(W) if m[y, x] and x < 119]
            if not xs:
                continue
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3:
                    ln = int(rng.integers(1, 3))
                    for k in range(ln):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
    # wildflower clusters (spring)
    if not winter:
        for (fx, fy, cols) in ((22, 80, (("bloom", 2), ("cream", 4), ("bloom", 1))), (44, 70, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                               (90, 62, (("bloom", 1), ("cream", 4), ("bloom", 2))), (78, 84, (("cream", 4), ("fruit", 4), ("bloom", 2))),
                               (58, 52, (("bloom", 2), ("bloom", 1), ("cream", 4))), (106, 80, (("cream", 4), ("bloom", 2), ("cream", 3))),
                               (30, 90, (("bloom", 1), ("cream", 4), ("fruit", 4))), (122, 93, (("cream", 4), ("bloom", 2), ("bloom", 1)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m


def footing(c, m):
    """The mound's foot: two courses of set stone at the ground, a shadow above them."""
    for x in range(W):
        if not m[BASE - 1, x] and not m[BASE - 6, x]:
            continue
        c.put(x, 151, "soil", 1)
    rng = np.random.default_rng(23)
    for (y0, off) in ((152, 0), (156, 5)):
        x = 2 - off
        while x < 127:
            w = int(rng.integers(8, 13))
            for xx in range(x, x + w):
                for yy in range(y0, y0 + 4):
                    if 0 <= xx < W and (m[BASE - 2, xx] or m[BASE - 4, xx]):
                        s = 3
                        if yy == y0:
                            s = 4
                        elif yy == y0 + 3:
                            s = 2
                        if xx == x:
                            s = 1  # the joint
                        elif xx == x + w - 1 and s > 2:
                            s = 2
                        if rng.random() < 0.08:
                            s = max(1, s - 1)
                        c.put(xx, yy, "stone", s)
            x += w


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
    for xx in range(x, x + w):
        c.put(xx, top + 3, "stone", 1)  # the shadow under the cap
    c.rect(x - 1, top, x + w, top, "stone", 4)
    c.rect(x - 1, top + 1, x + w, top + 1, "stone", 3)
    c.rect(x - 1, top + 2, x + w, top + 2, "stone", 2)
    c.put(x + w, top + 1, "stone", 2)
    c.put(x + w, top, "stone", 3)
    c.put(x - 1, top, "stone", 4)
    if winter:
        snow_cap(c, x - 1, x + w, top)
    else:
        c.rect(x + 2, top - 2, x + w - 3, top - 1, "stone", 3)  # the flue pot
        c.rect(x + 3, top - 2, x + w - 4, top - 2, "stone", 0)
        c.put(x + 2, top - 1, "stone", 4)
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


def winter_snow(a, m):
    """Snow: a clean rounded cap on the mound, a dusting on the earth and the stone footing."""
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    snow = np.zeros((h, w), bool)
    for y in range(TOP, 92):
        for x in range(w):
            if not m[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue
            thick = 1.4 + 5.2 * max(0.0, 1 - (y - TOP) / 50.0) ** 1.5
            if x > 108:
                thick = max(thick, 3.2)  # the bank over the byre keeps its cap
            dist = 99.0
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, -1), (1, -1)):
                k = 1
                while k < 9:
                    xx, yy = x + dx * k, y + dy * k
                    if not (0 <= yy < h and 0 <= xx < w) or not m[yy, xx]:
                        break
                    k += 1
                dist = min(dist, k * (1.0 if dx == 0 or dy == 0 else 0.8))
            if dist <= thick:
                snow[y, x] = True
    for _ in range(2):
        p = np.pad(snow, 1)
        n = sum(p[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        pm = np.pad(~m, 1)
        out_n = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = m & ((n + out_n >= 5) | (snow & (n + out_n >= 4)))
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
            elif not (y > 0 and m[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, 150):  # a dusting on the earth: stones' tops and a few layer ledges
        for x in range(4, 126):
            if not m[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            up = ramp(x, y - 1)
            if up == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    for x in range(4, 126):  # snow along the top of the footing
        if ramp(x, 152) == "stone" and rng.random() < 0.55:
            out[152, x] = S5 if x % 2 else S7
    return out


def windows(c, win_px, m):
    """The two round windows copied from the current PNG, with a stone sill under each."""
    for (cx, cy), cells in zip(WIN, win_px):
        for xx in range(cx - 7, cx + 8):
            c.put(xx, cy + 6, "stone", 3)  # a sill ledge under the ring
        for xx in range(cx - 6, cx + 7):
            c.put(xx, cy + 7, "soil", 1)
        for xx in range(cx - 7, cx - 3):
            c.put(xx, cy + 6, "stone", 4)
        c.put(cx + 7, cy + 6, "stone", 2)
        for (x, y), v in cells.items():
            c.a[y, x] = v


def build(winter, src):
    # the old pictures: windows to copy, the byre to keep
    old = src
    win_px = []
    for (cx, cy) in WIN:
        cells = {}
        for y in range(cy - 7, cy + 8):
            for x in range(cx - 7, cx + 8):
                v = old[y, x]
                if v and px.RAMP_OF[v] in ("glass", "timber"):
                    cells[(x, y)] = int(v)
        win_px.append(cells)
    keep = np.zeros((H, W), np.uint8)
    for y in range(H):
        xs = [x for x in range(112, W) if old[y, x] and px.RAMP_OF[old[y, x]] in BYRE]
        if y >= 153:
            fx = 121
        elif xs:
            fx = xs[0] - 1
        else:
            continue
        for x in range(fx, W):
            v = old[y, x]
            if v and px.RAMP_OF[v] not in DROP:
                keep[y, x] = v
    # the burrow on its own canvas
    c = Canvas(W, H, 31)
    c.winter = winter
    m = mound(c, winter)
    footing(c, m)
    # a dark shade round the red door's frame (the overlay is drawn over it)
    door = px.read_indexed(os.path.join(HERE, "farmstead-door-shut.png"))
    near = np.zeros((H, W), bool)
    ys, xs = np.nonzero(door)
    for y, x in zip(ys, xs):
        near[max(0, y - 2) : y + 3, max(0, x - 2) : x + 3] = True
    for y in range(120, 151):
        for x in range(50, 96):
            if near[y, x] and c.ramp_at(x, y) in ("soil", None) and m[y, x]:
                c.put(x, y, "soil", 1)
    windows(c, win_px, m)
    # the chimney, redrawn on the new mound at about the old spot
    cx0, cy0 = chimney(c, 30, 17, 64, 9, winter)
    for xx in range(28, 41):  # turf round the chimney's foot
        yy = 63 + (1 if xx % 3 == 0 else 0)
        c.put(xx, yy, "leaf", 3 if xx % 2 else 2)
        if xx in (28, 29, 39, 40):
            c.put(xx, yy - 1, "leaf", 4)
    a = c.a.copy()
    if winter:
        a = winter_snow(a, m)
        c.a = a
    # the outline of the burrow alone, then the byre over it, then the bank over the byre's roof
    c.outline()
    mask_wing = np.zeros((H, W), bool)
    for x in range(108, 140):
        for y in range(wing_top(x), 105):
            if y < lip_of(x) + 3 and y < H:
                mask_wing[y, x] = True
    wing_near = np.zeros((H, W), bool)
    ys, xs = np.nonzero(mask_wing)
    for y, x in zip(ys, xs):
        wing_near[max(0, y - 1) : y + 2, max(0, x - 1) : x + 2] = True
    out = c.a.copy()
    out[(keep != 0) & ~(wing_near & (c.a != 0))] = keep[(keep != 0) & ~(wing_near & (c.a != 0))]
    c.a = out
    smoke(c, cx0, cy0, 112)
    return c.a.copy()


def main():
    if FROZEN and "--force" not in sys.argv:
        sys.exit("farmstead.png exists; it is the source now (use --force to overwrite it)")
    for name, winter in (("farmstead.png", False), ("farmstead-winter.png", True)):
        path = os.path.join(HERE, name)
        src = px.read_indexed(path)
        px.write_indexed(build(winter, src), path)
        print("wrote", name)


if __name__ == "__main__":
    main()
