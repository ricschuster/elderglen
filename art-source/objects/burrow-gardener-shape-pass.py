#!/usr/bin/env python3
"""burrow-gardener-shape-pass: the BG1b shape pass on the Brimmer gardener's burrow (note 126).

Redraws the BG1 seed (96 by 86, anchor (56, 85), door x 56, lot and door tile unchanged). The owner's
MB3 design stays: a turf hill with a roof garden, a round red door, round windows with flower boxes,
cold frames and vegetable beds. Changes:
  - the mound follows the approved store pattern as one broad low turf hill: deep muted greens in
    soft clumps, short rounded tufts, few wildflowers, a turf fringe over a rammed-earth face with
    stones and roots; winter: the needle ramp (frosted teal) under a rounded snow cap, the earth only
    dusted with soil and bark flecks (never dirt, which turns white in winter);
  - the roof garden is five tilled rows following the hill's curve (lit ridge, furrow shade) with
    clear crops: carrots, beans on canes, cabbages, lettuce; winter: soft snow ridges, teal between;
  - two cold frames: a low timber box under a sloped glass lid, a sky glint and green showing
    through; winter: snow on the lids;
  - the vegetable patch is two raised beds with plank edges and crops (winter: snow on the soil);
  - the chimney is a sturdy stack in courses with a cap slab, a flue pot and a smoke wisp;
  - round windows are stone rings shaded by angle with a plank flower box (as BY1c).
Written once; the two PNGs are the source now and burrow-gardener-seed.py is frozen. Run from
art-source/ only to redo the whole pass:
    python3 objects/burrow-gardener-shape-pass.py            (writes burrow-gardener.png and -winter)
    python3 objects/burrow-gardener-shape-pass.py --review   (also build/review/bg1b-burrow-gardener-3x.png)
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
import mock_buildings as mb  # noqa: E402

_spec = importlib.util.spec_from_file_location("br1b", os.path.join(HERE, "burrow-retired-shape-pass.py"))
br = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(br)  # the BR1b helpers: Canvas, chimney, smoke, window, snow_cap

I = px.INDEX_OF
W, H = 96, 86
CX = 56
HUMP = (56, 38, 12)  # cx, half width, top
BASE = 46  # where the hill reaches its full width
LIP = 60  # the turf lip over the earth face
ROWS = (25, 34, 43, 52)  # soil row tops of the roof garden
KINDS = ("carrot", "bean", "cabbage", "lettuce")
FRAMES = (31, 70)  # cold frame left edges (12 wide)
S = {k: I[("lawn", k)] for k in range(8)}


def smooth_noise(seed, passes=3):
    n = np.random.default_rng(seed).random((H, W))
    for _ in range(passes):
        p = np.pad(n, 1, mode="edge")
        n = sum(p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return (n - n.min()) / (n.max() - n.min())


def half_width(y):
    cx, half, top = HUMP
    t = min(max((y - top) / (BASE - top), 0.0), 1.0)
    n = 2.3
    return half * (1 - (1 - t) ** n) ** (1 / n) + 0.8 * math.sin(y * 0.21 + 2) * min(1, t * 3)


def hill_mask():
    m = np.zeros((H, W), bool)
    for y in range(HUMP[2], H):
        hw = half_width(y)
        for x in range(int(math.ceil(CX - hw)), int(CX + hw) + 1):
            if 0 <= x < W:
                m[y, x] = True
    return m


def lip_of(x):
    return LIP + int(round(1.5 * math.sin(x * 0.31 + 1.0) + 0.7 * math.sin(x * 0.83)))


def top_of(m, x):
    ys = np.nonzero(m[:, x])[0]
    return int(ys[0]) if len(ys) else 999


# ---- the mound ---------------------------------------------------------------------------------

def mound(c, winter):
    rng = np.random.default_rng(77)
    n1, n2, fn = smooth_noise(5, 2), smooth_noise(9, 1), smooth_noise(13, 2)
    m = hill_mask()
    lip = {x: lip_of(x) for x in range(W)}
    for y in range(LIP - 3, H):  # the rammed earth face
        for x in range(W):
            if not m[y, x] or y < lip[x] - 1:
                continue
            u, k, v = (x - CX) / 38, y - lip[x], (y - LIP) / (H - LIP)
            lvl = 3.0 - 0.9 * u - 0.5 * v + (fn[y, x] - 0.5) * 1.6
            if (y - 62) % 6 == 0 or (y - 62 + int(2 * math.sin(x * 0.2))) % 6 == 0:
                lvl -= 0.9
            elif (y - 63) % 6 == 0:
                lvl += 0.5
            s = 2 if lvl < 2.3 else 3 if lvl < 3.5 else 4
            if k < 2:
                s = 1
            elif k == 2 and s > 2:
                s -= 1
            c.put(x, y, "soil", s)
    for _ in range(40):  # flecks: soil and bark stay earth coloured in winter
        x, y = int(rng.integers(18, 94)), int(rng.integers(LIP + 3, H))
        if m[y, x] and c.ramp_at(x, y) == "soil":
            c.put(x, y, *(("soil", 4) if rng.random() < 0.5 else ("bark", 3)))
    for (sx, sy, rx, ry) in ((33, 65, 2, 1), (40, 68, 1, 2), (20, 62, 1, 1), (37, 72, 1, 1), (74, 66, 2, 1),
                             (80, 63, 1, 1), (78, 71, 1, 2), (92, 64, 1, 2), (74, 82, 2, 1), (27, 83, 2, 1)):
        for y in range(sy - ry - 1, sy + ry + 2):
            for x in range(sx - rx - 1, sx + rx + 2):
                d = ((x - sx) / (rx + 0.5)) ** 2 + ((y - sy) / (ry + 0.5)) ** 2
                if d <= 1.0 and m[y, x]:
                    s, e = 3, (x - sx) / (rx + 0.5) + (y - sy) / (ry + 0.5)
                    s = 4 if e < -0.7 else 2 if e > 0.7 else 3
                    if d > 0.62 and (y > sy or x > sx):
                        s = 1
                    c.put(x, y, "stone", s)
    for (rx0, steps) in ((30, ((0, 2), (1, 2), (0, 2))), (76, ((0, 2), (-1, 2), (0, 2), (1, 2))), (91, ((0, 3), (1, 2), (0, 2)))):
        x, y = rx0, lip[rx0]
        for dx, dy in steps:
            for _ in range(dy):
                y += 1
                c.put(x, y, "bark", 3)
                c.put(x + 1, y, "bark", 2)
            x += dx
        c.put(x, y + 1, "bark", 2)
    cx, half, top = HUMP
    for y in range(top, H):  # the turf, deep muted clumps lit left and shaded right
        for x in range(W):
            if not m[y, x] or y >= lip[x]:
                continue
            u, v = (x - cx) / half, (y - top) / max(1, LIP - top)
            lvl = 3.4 - 2.2 * (0.75 * u + 0.45 * v) + (n1[y, x] - 0.5) * 2.0 + (n2[y, x] - 0.5) * 0.6
            r, s = ("leaf", 5) if lvl > 4.6 else ("leaf", 4) if lvl > 3.5 else ("leaf", 3) if lvl > 2.5 else ("leaf", 2) if lvl > 1.5 else ("turf", 2)
            c.put(x, y, r, s)
    for _ in range(100):  # blade strokes
        x, y = int(rng.integers(20, 93)), int(rng.integers(16, LIP - 2))
        if m[y, x] and m[y + 1, x] and y + 1 < lip[x] and c.ramp_at(x, y) in ("leaf", "turf"):
            cur = px.STEP_OF[c.a[y, x]]
            if c.ramp_at(x, y) == "leaf" and 2 <= cur <= 5:
                c.put(x, y, "leaf", min(cur + 1, 6))
                c.put(x, y + 1, "leaf", max(cur - 1, 1))
    for y in range(top, H):  # shaded rim right, lit rim left
        xs = [x for x in range(W) if m[y, x]]
        if not xs or y >= lip[xs[0]]:
            continue
        lx, rx = xs[0], xs[-1]
        if y < lip[rx - 1]:
            c.put(rx, y, "leaf", 1)
            c.put(rx - 1, y, "leaf", 2)
        if y % 3 != 0:
            c.put(lx, y, "leaf", 5)
    for x in range(W):  # the fringe of turf over the earth face
        if not m[lip[x], x] and not m[lip[x] - 1, x]:
            continue
        if rng.random() < 0.55:
            ln = int(rng.integers(1, 4))
            for k in range(ln):
                if m[lip[x] + k, x]:
                    c.put(x, lip[x] + k, "leaf", 3 if k < ln - 1 else 2)
    if not winter:
        for x in range(W):  # short rounded tufts on the silhouette
            if not m[:, x].any():
                continue
            y0 = top_of(m, x)
            if y0 < lip[x] and rng.random() < 0.4:
                for k in range(int(rng.integers(1, 3))):
                    if y0 - 1 - k >= 0:
                        c.put(x, y0 - 1 - k, "leaf", 4 if x < CX else 3)
        for y in range(top + 8, LIP - 4):
            xs = [x for x in range(W) if m[y, x]]
            for side, x0 in ((-1, xs[0]), (1, xs[-1])):
                if rng.random() < 0.3 and 0 <= x0 + side * 2 < W:
                    for k in range(int(rng.integers(1, 3))):
                        c.put(x0 + side * (1 + k), y, "leaf", 4 if side < 0 else 2)
        for (fx, fy, cols3) in ((24, 57, (("bloom", 2), ("cream", 4), ("bloom", 1))), (38, 56, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                                (74, 57, (("cream", 4), ("bloom", 2), ("cream", 3))), (88, 56, (("bloom", 1), ("cream", 4), ("fruit", 3))),
                                (28, 44, (("cream", 4), ("fruit", 4), ("bloom", 2)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx] and fy + dy < lip[fx + dx] - 2:
                    c.put(fx + dx, fy + dy, *cols3[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    return m


# ---- the roof garden ---------------------------------------------------------------------------

def sag(x):
    return int(round(2.2 * ((x - CX) / 38.0) ** 2))


def crop(c, kind, x, y0, k):
    """One plant standing on the row whose soil top is y0 (crops reach up to y0 - 5)."""
    if kind == "carrot":  # a feathery top, a gold shoulder in the soil
        c.put(x, y0, "gold", 2)
        for dy, hw, s in ((-4, 0, 5), (-3, 1, 4), (-2, 1, 4), (-1, 2, 3)):
            for dx in range(-hw, hw + 1):
                c.put(x + dx, y0 + dy, "leaf", s if dx >= 0 or hw == 0 else s + 1)
        c.put(x, y0 - 5 + (k % 2), "leaf", 5)
    elif kind == "bean":  # a cane with leaf pairs and a red flower
        for yy in range(y0 - 5, y0):
            c.put(x, yy, "post", 3)
        c.put(x, y0 - 5, "post", 4)
        for yy, dx in ((y0 - 1, -1), (y0 - 2, 1), (y0 - 3, -1), (y0 - 4, 1)):
            c.put(x + dx, yy, "leaf", 5 if dx < 0 else 3)
            c.put(x + dx * 2, yy, "leaf", 4)
        c.put(x, y0 - 2, "leaf", 4)
        c.put(x, y0 - 4, "leaf", 4)
        if k % 2 == 0:
            c.put(x + 1, y0 - 5, "cloth", 4)
            c.put(x - 1, y0 - 3, "cloth", 3)
    elif kind == "cabbage":  # a round head, folded leaves, a lit crown
        for dy, hw, s in ((-5, 0, 5), (-4, 1, 4), (-3, 2, 4), (-2, 3, 3), (-1, 3, 3)):
            for dx in range(-hw, hw + 1):
                c.put(x + dx, y0 + dy, "crop", s if dx <= 0 else max(2, s - 1))
        c.put(x - 1, y0 - 3, "crop", 5)
        c.put(x, y0 - 4, "crop", 5)
        c.rect(x, y0 - 2, x, y0 - 1, "crop", 2)
        c.put(x + 3, y0 - 1, "crop", 2)
        c.put(x - 3, y0 - 1, "crop", 2)
    else:  # lettuce: a low frilly rosette
        for dx, s in ((-1, 5), (0, 6), (1, 5)):
            c.put(x + dx, y0 - 3, "leaf", s)
        for dx, s in ((-2, 4), (-1, 5), (0, 5), (1, 4), (2, 3)):
            c.put(x + dx, y0 - 2, "leaf", s)
        for dx, s in ((-3, 3), (-2, 4), (-1, 4), (0, 4), (1, 3), (2, 3), (3, 2)):
            c.put(x + dx, y0 - 1, "leaf", s)


def roof_garden(c, m, winter):
    for i, y0 in enumerate(ROWS):
        hw = half_width(y0 - 4) - 5
        xlo, xhi = int(math.ceil(CX - hw)), int(CX + hw)
        for x in range(xlo, xhi + 1):
            y = y0 + sag(x)
            edge = min(x - xlo, xhi - x)
            if winter:  # soft snow ridges: a lit crest, a blue shaded furrow
                if edge >= 1:
                    if edge >= 2:
                        c.a[y - 1, x] = S[7]
                    c.a[y, x] = S[6] if x < CX else S[5]
                    c.a[y + 1, x] = S[4] if x < CX else S[3]
                    c.a[y + 2, x] = S[2]
                continue
            c.put(x, y, "soil", 4 if (x + i) % 3 else 3)  # a lit ridge, broken by clods
            c.put(x, y + 1, "soil", 3 if (x // 2 + i) % 3 else 2)
            c.put(x, y + 2, "soil", 2 if x % 4 else 1)  # the furrow, shaded
        if winter:
            continue
        pitch = {"carrot": 3, "bean": 6, "cabbage": 8, "lettuce": 6}[KINDS[i]]
        k = 0
        for x in range(xlo + 3, xhi - 2, pitch):
            crop(c, KINDS[i], x, y0 + sag(x), k)
            k += 1


# ---- cold frames and beds ----------------------------------------------------------------------

def cold_frame(c, fx, winter):
    x0, x1 = fx, fx + 11
    # the box: planks, lit left edge, a dark foot
    c.rect(x0, 79, x1, 84, "post", 3)
    c.rect(x0, 79, x1, 79, "post", 4)
    c.rect(x0, 82, x1, 82, "post", 2)
    c.rect(x0, 84, x1, 84, "post", 1)
    c.rect(x0, 79, x0, 84, "post", 4)
    c.rect(x1, 79, x1, 84, "post", 1)
    # the sloped lid: a pane under a frame, the back edge raised
    c.rect(x0 + 1, 74, x1 - 1, 78, "glass", 1)
    c.rect(x0 + 1, 74, x1 - 1, 74, "glass", 2)
    for k in range(5):  # sky glint on a slant
        c.put(x0 + 2 + k, 78 - k, "glass", 3)
        if k % 2 == 0:
            c.put(x0 + 3 + k, 78 - k, "glass", 3)
    if not winter:
        for x in range(x0 + 2, x1 - 1):  # green showing through
            if (x + fx) % 3:
                c.put(x, 77, "leaf", 3)
            if (x + fx) % 2:
                c.put(x, 78, "leaf", 4)
    c.rect(x0, 73, x1, 73, "post", 4)  # frame: back bar, front bar, a muntin, side rails
    c.rect(x0, 74, x0, 78, "post", 3)
    c.rect(x1, 74, x1, 78, "post", 2)
    c.rect(x0 + 6, 74, x0 + 6, 78, "post", 3)
    c.rect(x0, 78, x1, 78, "post", 2)
    if winter:  # snow on the lid: a rounded hat over the back bar and the upper pane
        c.rect(x0 + 1, 72, x1 - 1, 72, "lawn", 7)
        c.rect(x0 + 3, 71, x1 - 3, 71, "lawn", 7)
        c.rect(x0, 73, x1, 73, "lawn", 6)
        c.rect(x0 + 1, 74, x1 - 1, 75, "lawn", 6)
        c.rect(x0 + 1, 76, x1 - 1, 76, "lawn", 4)
        c.rect(x0 + 2, 76, x0 + 3, 76, "lawn", 5)
        c.rect(x0 + 6, 74, x0 + 6, 75, "lawn", 5)


def bed(c, y_soil, x0, x1, kind, winter):
    """A raised bed: plank front (3 rows and a foot shade), a soil top (3 rows), crops above."""
    c.rect(x0, y_soil, x1, y_soil + 2, "soil", 3)
    c.rect(x0, y_soil, x1, y_soil, "soil", 4)
    c.rect(x0, y_soil + 3, x1, y_soil + 5, "post", 3)
    c.rect(x0, y_soil + 3, x1, y_soil + 3, "post", 4)
    c.rect(x0, y_soil + 5, x1, y_soil + 5, "post", 2)
    c.rect(x0, y_soil + 6, x1, y_soil + 6, "post", 1)
    c.rect(x0, y_soil + 3, x0, y_soil + 5, "post", 4)
    c.rect(x1, y_soil + 3, x1, y_soil + 5, "post", 1)
    for xx in range(x0 + 4, x1, 5):  # plank joins
        c.rect(xx, y_soil + 4, xx, y_soil + 5, "post", 1)
    c.rect(x0, y_soil - 1, x0, y_soil + 2, "post", 3)  # corner posts rise past the soil
    c.rect(x1, y_soil - 1, x1, y_soil + 2, "post", 2)
    c.put(x0, y_soil - 1, "post", 4)
    if winter:
        c.rect(x0 + 1, y_soil - 1, x1 - 1, y_soil - 1, "lawn", 6)
        c.rect(x0 + 2, y_soil - 2, x1 - 2, y_soil - 2, "lawn", 7)
        c.rect(x0 + 1, y_soil, x1 - 1, y_soil, "lawn", 7)
        c.rect(x0 + 1, y_soil + 1, x1 - 1, y_soil + 1, "lawn", 5)
        c.rect(x0 + 1, y_soil + 2, x1 - 1, y_soil + 2, "lawn", 3)
        c.rect(x0, y_soil - 1, x0, y_soil - 1, "lawn", 7)
        c.rect(x1, y_soil - 1, x1, y_soil - 1, "lawn", 6)
        return
    for k, x in enumerate(range(x0 + 3, x1 - 1, 4)):
        crop(c, kind, x, y_soil + 1, k)


def chimney_stack(c, winter):
    return br.chimney(c, 80, 9, 44, 9, winter)


# ---- winter snow -------------------------------------------------------------------------------

def winter_snow(a, m):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    snow = np.zeros((h, w), bool)
    for y in range(HUMP[2], LIP + 2):
        for x in range(w):
            if not m[y, x] or ramp(x, y) != "needle" or y >= lip_of(x):
                continue
            thick = 2.0 + 3.4 * max(0.0, 1 - (y - 14) / 34.0) ** 1.2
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
        on = sum(pm[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        snow = m & ((n + on >= 5) | (snow & (n + on >= 4)))
    for y in range(h):
        for x in range(w):
            if ramp(x, y) != "needle" or y >= lip_of(x):
                snow[y, x] = False
    for y in range(h):
        for x in range(w):
            if not snow[y, x]:
                continue
            below = snow[y + 1, x] if y + 1 < h else False
            if not below:
                s = S[5] if x < CX else S[4]
            elif not (y > 0 and m[y - 1, x]) or not snow[y - 1, x]:
                s = S[7]
            else:
                s = S[7] if x < CX else S[6]
            out[y, x] = s
    for y in range(HUMP[2], 20):  # any crown pixel the cap missed
        for x in range(w):
            if ramp(x, y) == "needle" and m[y, x]:
                out[y, x] = S[7]
    rng = np.random.default_rng(31)
    for y in range(LIP + 2, h):  # a dusting on the earth: stone tops and a few ledges
        for x in range(w):
            if not m[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            if ramp(x, y - 1) == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S[5]
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.05:
                out[y, x] = S[5]
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = br.Canvas(W, H, 41)
    c.winter = winter
    smk = chimney_stack(c, winter)
    m = mound(c, winter)
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    roof_garden(c, m, winter)
    br.window(c, 23, 72, True)
    br.window(c, 89, 72, True)
    mb.door_round(c, 56, 84, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    mb.hat_peg(c, 70, 66, 2)
    bed(c, 69, 1, 14, "cabbage", winter)
    bed(c, 79, 1, 14, "carrot", winter)
    for fx in FRAMES:
        cold_frame(c, fx, winter)
    c.outline()
    if winter:  # a one pixel crown bump the cap missed: flatten it to the snow outline
        c.a[11, 55:57] = 0
        c.a[12, 54:57] = S[0]
    br.smoke(c, smk[0], smk[1] - 2)
    return c.a.copy()


def review(spring, winter):
    from PIL import Image
    z = 3
    sp = px.to_rgba(spring, px.variant_palette("home"))
    wi = px.to_rgba(winter, px.variant_palette("home-winter"))
    bg = np.array([112, 148, 98, 255], np.uint8)
    out = np.tile(bg, (H + 6, 2 * W + 24, 1))
    for off, im in ((0, sp), (W + 12, wi)):
        reg = out[:H, off : off + W]
        mk = im[..., 3] > 0
        reg[mk] = im[mk]
    img = Image.fromarray(out).resize((out.shape[1] * z, out.shape[0] * z), Image.NEAREST)
    path = os.path.join(HERE, "..", "build", "review", "bg1b-burrow-gardener-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "burrow-gardener.png"))
    px.write_indexed(wi, os.path.join(HERE, "burrow-gardener-winter.png"))
    print("wrote burrow-gardener and burrow-gardener-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)
