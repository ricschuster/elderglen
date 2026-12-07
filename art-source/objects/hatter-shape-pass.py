#!/usr/bin/env python3
"""hatter-shape-pass: the HT1b shape pass on the Brimmer hatter (note 126), one shot.

Redraws the HT1 seed (160 by 168, door at x 88, anchor (88, 167); size, anchor and door position
do not change) and keeps the owner's MB3 design: a turf burrow mound with three round windows
and a chimney, a shingle eave, a painted multicoloured facade between two posts, a striped
awning, a hat window, a door, hat pegs, a hat on a post and the top hat bracket sign.
Changes:
  - the mound follows the approved ST1b store pattern (deep muted greens, lit left and shaded
    right, tufts on the silhouette, wildflower clusters, a turf fringe, a rammed earth face with
    stones and roots; in winter the needle ramp under a rounded snow cap, the earth dusted);
  - the facade is five painted wood bays (blue, purple, teal, yellow, red), muted one step, with
    plank lines, a lit left, a skirting panel, cream trim, purple end posts and a stone plinth;
  - the roof is staggered cedar shake courses (a brown, not the store's red), lit left, with an
    eave shadow line and a cream trim board;
  - the awning is red and cream stripes with lit stripe edges, a scalloped valance with a slight
    sag, a cast shadow on the wall; in winter a rounded snow drift along its slope;
  - the hat window: clean glass with a mullion, four stands with four distinct hats (top hat,
    bonnet, flat cap, feathered hat); four peg hats; a hat box stack and a bowler on a post;
  - the sign is a top hat with a lit crown, gold band with a buckle and a wide brim, on a bracket;
  - the door is red plank with glass and a mullion cross, a lower panel, and a lit stone step.
Written once; the two PNGs are the source now and hatter-seed.py is frozen. Run from art-source/
only to redo the whole pass:
    python3 objects/hatter-shape-pass.py            (writes hatter.png and hatter-winter.png)
    python3 objects/hatter-shape-pass.py --review   (also build/review/ht1b-hatter-3x.png)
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
CX, TOP, BASE = 88, 6, 99
HALF = 62
FACE = 76  # the turf lip over the earth face
LEDGE = {"post", "wool", "cream", "gold", "stone", "bark", "linen", "root", "cloth", "azure", "sage", "hair", "timber", "needle"}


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
        x, y = int(rng.integers(28, 149)), int(rng.integers(FACE + 3, BASE - 2))
        if m[y, x]:
            c.put(x, y, "dirt", 1 if rng.random() < 0.6 else 2)
    # stones in the earth: (cx, cy, rx, ry)
    for (sx, sy, rx, ry) in ((32, 91, 3, 2), (60, 85, 3, 2), (70, 94, 4, 3), (104, 86, 3, 2), (114, 94, 3, 2), (143, 90, 3, 2), (88, 80, 2, 1), (146, 82, 2, 1)):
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
    for (rx0, steps) in ((54, ((0, 3), (1, 3), (0, 3), (-1, 2))), (101, ((0, 2), (-1, 3), (0, 3), (1, 3), (1, 2))),
                         (140, ((0, 3), (1, 2), (0, 3), (-1, 3)))):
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
        x, y = int(rng.integers(28, 149)), int(rng.integers(TOP + 3, FACE - 2))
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
        for (fx, fy, cols) in ((42, 56, (("bloom", 2), ("cream", 4), ("bloom", 1))), (62, 30, (("fruit", 4), ("bloom", 2), ("cream", 4))),
                               (132, 40, (("bloom", 1), ("cream", 4), ("bloom", 2))), (138, 62, (("cream", 4), ("fruit", 4), ("bloom", 2))),
                               (70, 62, (("bloom", 2), ("bloom", 1), ("cream", 4))), (96, 22, (("cream", 4), ("bloom", 2), ("cream", 3))),
                               (50, 38, (("bloom", 1), ("cream", 4), ("fruit", 4))), (108, 56, (("cream", 4), ("bloom", 2), ("bloom", 1)))):
            for k, (dx, dy) in enumerate(((0, 0), (3, 1), (-2, 2), (2, -2))):
                if m[fy + dy, fx + dx]:
                    c.put(fx + dx, fy + dy, *cols[k % 3])
                    c.put(fx + dx, fy + dy + 1, "leaf", 2)
    # the join with the roof: a turf fringe over the first shingle rows, the dark shade above
    # the eave, and tufts spilling at the mound's two ends
    for x in range(int(CX - half_width(BASE)) - 1, int(CX + half_width(BASE)) + 2):
        c.put(x, BASE, "soil", 1)
    for x in range(26, 151):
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

def blit(c, cx, by, rows, leg):
    """Draw an ASCII hat standing on row by, centred on cx; '.' is empty."""
    w = len(rows[0])
    x0 = cx - w // 2
    y0 = by - len(rows) + 1
    for j, row in enumerate(rows):
        assert len(row) == w, row
        for i, ch in enumerate(row):
            if ch != ".":
                c.put(x0 + i, y0 + j, *leg[ch])


def lg(r, s):
    top = {"cloth": 5, "azure": 4, "gold": 4, "amber": 4, "root": 5, "wool": 5, "cream": 4, "linen": 4, "fruit": 4, "sage": 4}[r]
    return {"o": (r, 0), "D": (r, max(1, s - 1)), "M": (r, s), "L": (r, min(top, s + 1)), "H": (r, min(top, s + 2))}


# ---- hats --------------------------------------------------------------------------------------

def top_hat(c, cx, by):
    leg = lg("wool", 2)
    leg.update({"B": ("cloth", 3), "g": ("gold", 4)})
    blit(c, cx, by, [
        "..ooooooo..",
        ".oHLMMMMDo.",
        ".oLLMMMMDo.",
        ".oLMMMMMDo.",
        ".oBBBBBBBo.",
        ".oBBBBgBBo.",
        ".oLMMMMMDo.",
        ".oLMMMMMDo.",
        "oHLLMMMMDDo",
        "ooooooooooo",
    ], leg)


def bonnet(c, cx, by):
    leg = lg("cream", 3)
    leg.update({"o": ("cream", 1), "R": ("cloth", 3), "r": ("cloth", 2), "H": ("cream", 4), "L": ("cream", 4), "M": ("cream", 3), "D": ("cream", 2)})
    blit(c, cx, by, [
        "...ooooo...",
        "..oHLMMMo..",
        ".oHLMMMMMo.",
        "oHLMMMMMMDo",
        "oLMMMMMMMDo",
        "oMRRRRRRrDo",
        "oMMMMMMMDDo",
        ".oDDDDDDDo.",
        "..ooooooo..",
    ], leg)


def flat_cap(c, cx, by):
    leg = lg("amber", 3)
    blit(c, cx, by, [
        "....ooooo.....",
        "..ooHLLMMoo...",
        ".oHLLMMMMMDo..",
        "oLLMMMMMMMMDo.",
        "oLMMMMMMMMMDDo",
        "ooooooooooDDDo",
        "..........oooo",
    ], leg)


def feather_hat(c, cx, by):
    leg = lg("root", 3)
    leg.update({"B": ("gold", 3), "F": ("gold", 4), "f": ("fruit", 3), "G": ("gold", 2)})
    blit(c, cx, by, [
        "..........fo..",
        ".........Ffo..",
        "........FFo...",
        "....ooooFGo...",
        "...oHLMMBGo...",
        "...oLMMMDGo...",
        "...oBBBBBBo...",
        "..oHLMMMMMDo..",
        "ooLLMMMMMMDDoo",
        "oooooooooooooo",
    ], leg)


def boater(c, cx, by):
    leg = lg("gold", 3)
    leg.update({"R": ("cloth", 3)})
    blit(c, cx, by, [
        "..ooooo..",
        ".oHLLMMo.",
        ".oLMMMMo.",
        ".oRRRRRo.",
        "oHLLMMMDo",
        "ooooooooo",
    ], leg)


def beret(c, cx, by):
    leg = lg("fruit", 3)
    blit(c, cx, by, [
        "...oo....",
        "..ooooo..",
        ".oHLMMMo.",
        "oHLMMMMMo",
        "oLMMMMMDo",
        ".oDDDDDo.",
        "..ooooo..",
    ], leg)


def cloche(c, cx, by):
    leg = lg("azure", 2)
    leg.update({"B": ("cream", 4)})
    blit(c, cx, by, [
        "..ooooo..",
        ".oHLMMDo.",
        "oHLMMMMDo",
        "oLMMMMMDo",
        "oBBBBBBBo",
        "oLMMMMMDo",
        "ooDDDDDoo",
    ], leg)


def tricorn(c, cx, by):
    leg = lg("wool", 1)
    leg.update({"g": ("gold", 4), "G": ("gold", 3)})
    blit(c, cx, by, [
        "ooo.....ooo",
        "oLLo.g.oDDo",
        "oLLLoooDDDo",
        ".oLLMMMDDo.",
        "..ooooooo..",
    ], leg)


def bowler(c, cx, by):
    leg = lg("azure", 2)
    leg.update({"B": ("cream", 4)})
    blit(c, cx, by, [
        "..oooo...",
        ".oHLMMo..",
        "oHLMMMMDo",
        "oLMMMMMDo",
        "oBBBBBBBo",
        "oLMMMMMDo",
        "ooooooooo",
    ], leg)


def stand(c, cx, top, bot):
    c.rect(cx, top, cx, bot - 1, "post", 3)
    c.put(cx + 1, top, "post", 2)
    c.rect(cx + 1, top + 1, cx + 1, bot - 1, "post", 2)
    c.rect(cx - 3, bot, cx + 3, bot, "post", 4)
    c.rect(cx - 3, bot + 1, cx + 3, bot + 1, "post", 1)
    c.rect(cx - 2, bot - 1, cx - 2, bot - 1, "post", 4)


def hatbox(c, cx, by, w, h, body, lid, rib, bow=True):
    x0 = cx - w // 2
    x1 = x0 + w - 1
    y0 = by - h + 1
    for y in range(y0 + 3, by + 1):
        for x in range(x0, x1 + 1):
            s = body[1]
            if x - x0 < 2:
                s += 1
            elif x1 - x < 2:
                s -= 1
            if y == by:
                s -= 1
            c.put(x, y, body[0], max(1, s))
    for y in range(y0, y0 + 3):
        for x in range(x0 - 1, x1 + 2):
            s = lid[1]
            if x - x0 < 1:
                s += 1
            elif x1 - x < 1:
                s -= 1
            if y == y0 + 2:
                s -= 1
            if y == y0:
                s += 1
            c.put(x, y, lid[0], max(1, s))
    c.rect(cx, y0, cx + 1, by, *rib)  # a ribbon round the box
    if bow:
        c.put(cx - 1, y0 - 1, *rib)
        c.put(cx + 2, y0 - 1, *rib)
        c.put(cx, y0 - 1, rib[0], max(1, rib[1] - 1))
        c.put(cx + 1, y0 - 1, rib[0], max(1, rib[1] - 1))


def sign_hat(c, cx):
    """The bracket sign's top hat: a dark purple felt crown with a lit left, a gold band with a
    buckle, a wide brim with a lit top edge; a layer, outlined by the caller."""
    top, band0, band1, brim = 139, 146, 148, 150
    for y in range(top, brim):
        hw = 5 if y < 144 else 6
        for x in range(cx - hw, cx + hw + 1):
            k = x - (cx - hw)
            s = 2 if k < 3 else 1 if x < cx + hw - 1 else 0
            if y == top:
                s = 3 if x < cx else 2
            if k == 1 and top < y < band0 - 1:
                s = 3  # a lit stripe
            c.put(x, y, "root", s)
    for y in range(band0, band1 + 1):
        for x in range(cx - 6, cx + 7):
            s = 4 if y == band0 else 2 if y == band1 else 3
            if x < cx - 3:
                s = min(4, s + 1)
            elif x > cx + 3:
                s -= 1
            c.put(x, y, "gold", s)
    c.rect(cx + 1, band0, cx + 3, band1, "cream", 3)  # the buckle
    c.rect(cx + 2, band0 + 1, cx + 2, band1 - 1, "gold", 1)
    for x in range(cx - 8, cx + 9):  # the brim, a flat ellipse
        e = abs(x - cx)
        if e <= 6:
            c.put(x, brim, "root", 4 if x < cx - 1 else 3)
        if e <= 8:
            c.put(x, brim + 1, "root", 3 if x < cx - 3 else 2 if e < 7 else 1)
        if e <= 6:
            c.put(x, brim + 2, "root", 1)
    c.put(cx - 7, brim, "root", 4)


def ledge_snow(a):
    """Rounded snow on the open-air tops of a prop layer (a)."""
    h, w = a.shape
    out = a.copy()
    S7, S6, S5 = I[("lawn", 7)], I[("lawn", 6)], I[("lawn", 5)]
    for y in range(2, h):
        x = 0
        while x < w:
            if a[y, x] and not a[y - 1, x]:
                x1 = x
                while x1 + 1 < w and a[y, x1 + 1] and not a[y - 1, x1 + 1]:
                    x1 += 1
                n = x1 - x + 1
                if n >= 3:
                    if n >= 7:
                        for xx in range(x + 2, x1 - 1):
                            out[y - 2, xx] = S7
                    for xx in range(x + (1 if n >= 5 else 0), x1 + 1 - (1 if n >= 5 else 0)):
                        out[y - 1, xx] = S7
                    for xx in range(x, x1 + 1):
                        out[y, xx] = S6 if xx > x + n * 0.6 else S7
                    out[y, x1] = S5
                    out[y, x] = S5 if n < 5 else out[y, x]
                x = x1
            x += 1
    return out


def sign_arm(c):
    c.rect(150, 132, 153, 138, "stone", 2)  # the plate on the post
    c.rect(150, 132, 150, 138, "stone", 3)
    c.put(151, 134, "stone", 4)
    c.put(151, 137, "stone", 4)
    c.rect(141, 135, 153, 135, "stone", 3)
    c.rect(141, 136, 153, 136, "stone", 1)
    c.put(141, 134, "stone", 3)
    c.put(141, 135, "stone", 4)
    c.line(146, 135, 150, 131, "stone", 2)  # the brace
    for x in (144, 154):  # two short chains
        c.rect(x, 137, x, 138, "stone", 2)
        c.put(x, 137, "stone", 4)


# ---- roof and front ----------------------------------------------------------------------------

def roof(c):
    # FX1: shakes, not bricks. Each course is cut into shakes of uneven width (4 to 9) with no
    # regular stagger; every shake has its own tone, a dark left seam, a grain streak, and a
    # ragged bottom that runs 1 to 2 rows long or short, so the courses overlap unevenly.
    y0, y1 = 100, 113
    rr = np.random.default_rng(21)
    cols = {}  # (course, x) -> (shake id, left edge, width, tone, grain column, drop)
    for k in range(4):
        x, n = -int(rr.integers(0, 6)), 0
        while x < W:
            w = int(rr.integers(4, 7))
            tone = int(rr.choice([-1, 0, 0]))
            grain = int(rr.integers(1, max(2, w - 1)))
            drop = int(rr.integers(-1, 2))
            for xx in range(max(0, x), min(W, x + w)):
                cols[(k, xx)] = (n, x, w, tone, grain, drop)
            x, n = x + w, n + 1
    for y in range(y0, y1 + 1):
        for x in range(W):
            if y == y1:
                c.put(x, y, "bark", 1)  # the eave shadow line
                continue
            k = min(3, (y - y0) // 4)
            r = (y - y0) - k * 4  # 0 to 3 within the course
            n, sx, w, tone, grain, drop = cols[(k, x)]
            if r == 0:
                s = 2 if 1 < x - sx < w - 1 else 3  # the course above casts a shadow; each shake's corners round off
            else:
                s = 4 + tone  # whole shakes differ in tone
                if x == sx:
                    s = 2  # the seam between shakes, dark and unbroken
                if x < 55 and r in (1, 2):
                    s += 1
                elif x > 110 and r in (1, 2):
                    s -= 1
            c.put(x, y, "bark", max(1, min(5, s)))
    # the trim board under the eave
    c.rect(0, 114, W - 1, 114, "cream", 4)
    c.rect(0, 115, W - 1, 115, "cream", 3)
    c.rect(0, 116, W - 1, 116, "cream", 1)


BAYS = [(9, 75, "azure", 2), (76, 99, "root", 2), (100, 118, "sage", 2), (119, 135, "gold", 2), (136, 150, "cloth", 2)]


def front(c):
    for (bx0, bx1, r, s0) in BAYS:
        for y in range(117, 164):
            for x in range(bx0, bx1 + 1):
                u = (x - bx0) % 4
                s = s0 - 1 if u == 0 else s0 + 1 if u == 1 else s0
                if y >= 160:
                    s = s0 - 1 if y > 160 else s0 + 1
                    if u == 0:
                        s = s0 - 1
                c.put(x, y, r, max(1, s))
    # the plinth: stone courses
    for y in range(164, 168):
        for x in range(3, 157):
            row = y - 164
            off = 5 if row % 2 else 0
            s = (4, 3, 3, 2)[row]
            if (x + off) % 10 == 0 and row > 0:
                s = 1
            c.put(x, y, "stone", s)
    # the end posts, painted purple, with a cream cap and foot
    for px_ in (3, 151):
        c.rect(px_, 117, px_ + 5, 163, "root", 2)
        c.rect(px_, 117, px_, 163, "root", 3)
        c.rect(px_ + 1, 117, px_ + 1, 163, "root", 4)
        c.rect(px_ + 5, 117, px_ + 5, 163, "root", 1)
        c.rect(px_ - 1, 117, px_ + 6, 118, "cream", 3)
        c.rect(px_ - 1, 117, px_ + 6, 117, "cream", 4)
        c.rect(px_ - 1, 118, px_ + 6, 118, "cream", 2)
        c.rect(px_ - 1, 162, px_ + 6, 163, "cream", 3)
        c.rect(px_ - 1, 163, px_ + 6, 163, "cream", 2)
        c.rect(px_ - 1, 162, px_ + 6, 162, "cream", 4)


def awning(c):
    x0, x1, y0, slope = 9, 150, 120, 7
    cols = [("cloth", 2), ("cream", 3)]
    for x in range(x0, x1 + 1):
        st = ((x - x0) // 6) % 2
        r, s0 = cols[st]
        u = (x - x0) % 6
        sag = int(round(0.9 * math.sin(x * 0.11 + 0.5)))
        lit = 1 if x < 60 else -1 if x > 118 else 0
        for y in range(y0, y0 + slope):
            s = s0 + (1 if u <= 1 else 0) - (1 if u == 5 else 0)
            if y == y0:
                s += 1
            elif y >= y0 + slope - 2:
                s -= 1
            if r == "cloth":
                s += lit if y > y0 else 0
            c.put(x, y, r, max(1, min(5 if r == "cloth" else 4, s)))
        drop = (2, 3, 4, 4, 3, 2)[u] + sag
        for k in range(drop):
            yy = y0 + slope + k
            s = s0 - 1 + (1 if u <= 1 else 0) + (1 if lit > 0 and r == "cloth" else 0)
            if k == drop - 1:
                s -= 1
            if k == 0:
                s -= 0
            c.put(x, yy, r, max(1, s))
        c.put(x, y0 + slope + drop, r, 0)
    # the shadow it casts on the wall
    for x in range(x0, x1 + 1):
        u = (x - x0) % 6
        sag = int(round(0.9 * math.sin(x * 0.11 + 0.5)))
        yb = y0 + slope + (2, 3, 4, 4, 3, 2)[u] + sag + 1
        for dy in (1, 2):
            yy = yb + dy
            if yy < 138 and c.ramp_at(x, yy) in ("azure", "root", "sage", "gold", "cloth", "cream"):
                s = int(px.STEP_OF[c.a[yy, x]])
                c.put(x, yy, c.ramp_at(x, yy), max(1, s - 1))


def window(c):
    wl, wr, wt, wb = 11, 68, 138, 163
    c.rect(wl, wt, wr, wb, "cream", 3)
    c.rect(wl, wt, wr, wt, "cream", 4)
    c.rect(wl, wt, wl, wb, "cream", 4)
    c.rect(wr, wt, wr, wb, "cream", 2)
    c.rect(wl, wb, wr, wb, "cream", 1)
    gl, gr, gt, gb = 14, 65, 141, 158
    c.rect(gl - 1, gt - 1, gr + 1, gb + 1, "cream", 1)
    c.rect(gl, gt, gr, gb, "glass", 1)
    # clean light: a soft upper pane band and two diagonal streaks
    c.rect(gl, gt, gr, gt, "glass", 2)
    for k in range(7):
        c.put(gl + 3 + k, gt + 7 - k, "glass", 2)
        c.put(gl + 4 + k, gt + 7 - k, "glass", 3) if k in (2, 3, 4) else None
        c.put(gl + 30 + k, gt + 7 - k, "glass", 2)
    # the mullion
    c.rect(40, gt, 41, gb, "cream", 3)
    c.rect(40, gt, 40, gb, "cream", 4)
    c.rect(41, gt, 41, gb, "cream", 2)
    # the display floor and the sill
    c.rect(gl, 157, gr, 158, "post", 3)
    c.rect(gl, 157, gr, 157, "post", 4)
    c.rect(gl, 158, gr, 158, "post", 1)
    c.rect(wl - 2, 159, wr + 2, 162, "cream", 3)
    c.rect(wl - 2, 159, wr + 2, 159, "cream", 4)
    c.rect(wl - 2, 162, wr + 2, 162, "cream", 1)
    c.rect(wl - 2, 161, wr + 2, 161, "cream", 2)
    # four stands, four distinct hats
    for sx, fn, by in ((22, top_hat, 151), (33, bonnet, 151), (48, flat_cap, 151), (59, feather_hat, 151)):
        stand(c, sx, by + 1, 155)
        fn(c, sx, by)


def door(c):
    c.rect(75, 134, 100, 165, "cream", 1)
    c.rect(76, 135, 99, 165, "cream", 3)
    c.rect(76, 135, 99, 135, "cream", 4)
    c.rect(76, 135, 76, 165, "cream", 4)
    c.rect(99, 135, 99, 165, "cream", 2)
    c.rect(78, 137, 97, 165, "cloth", 2)
    for x in range(78, 98):
        u = (x - 78) % 4
        for y in range(137, 166):
            c.put(x, y, "cloth", 1 if u == 0 else 3 if u == 1 else 2)
    # the glass and its mullion cross
    c.rect(81, 139, 94, 146, "cream", 1)
    c.rect(82, 140, 93, 145, "glass", 1)
    c.rect(82, 140, 93, 140, "glass", 2)
    c.put(83, 144, "glass", 3)
    c.put(84, 143, "glass", 3)
    c.put(85, 142, "glass", 3)
    c.rect(87, 140, 88, 145, "cream", 3)
    c.rect(87, 140, 87, 145, "cream", 4)
    c.rect(82, 142, 93, 143, "cream", 3)
    c.rect(82, 142, 93, 142, "cream", 4)
    # the lower panel with a moulding, and a gold handle
    c.box(81, 151, 94, 162, ("cloth", 2), ("cloth", 1))
    c.rect(82, 152, 93, 152, "cloth", 3)
    c.rect(82, 152, 82, 161, "cloth", 3)
    c.rect(93, 153, 93, 161, "cloth", 1)
    c.rect(93, 150, 94, 151, "gold", 3)
    c.put(93, 150, "gold", 4)
    # the stone step, lit on its upper edge
    c.rect(73, 166, 102, 166, "stone", 4)
    c.rect(73, 167, 102, 167, "stone", 3)
    for x in (73, 102):
        c.put(x, 166, "stone", 3)
        c.put(x, 167, "stone", 2)
    for x in range(90, 103):
        c.put(x, 167, "stone", 2)
    for x in (80, 87, 96):
        c.put(x, 167, "stone", 1)
        c.put(x, 166, "stone", 3)
    c.rect(75, 165, 100, 165, "stone", 1)
    # a window box of flowers under the glass
    mb.flower_boxes(c, 80, 146, 16, [("fruit", 4), ("gold", 4), ("linen", 4), ("azure", 4)])


def pegs(c):
    for cx, by, fn, h in ((105, 148, boater, 6), (114, 148, beret, 7), (105, 159, cloche, 7), (114, 159, tricorn, 6)):
        fn(c, cx, by)
        c.put(cx, by - h, "post", 4)
        c.put(cx + 1, by - h, "post", 2)
        c.put(cx - 1, by - h, "post", 3)


# ---- props with open air above them (a layer, so winter can cap them with snow) ----------------

def layer(winter):
    L = Canvas(W, H, 5)
    L.winter = winter
    return L


def stamp(c, L, winter):
    L.outline()
    a = L.a.copy()
    if winter:
        a = ledge_snow(a)
        # the outline above the snow, so the cap reads
        L.a = a
        L.outline()
        a = L.a.copy()
    m = a > 0
    c.a[m] = a[m]


def props(c, winter):
    # the hat box stack on the yellow bay
    L = layer(winter)
    hatbox(L, 125, 166, 13, 8, ("root", 2), ("root", 3), ("gold", 3))
    hatbox(L, 125, 158, 10, 7, ("azure", 2), ("azure", 3), ("cloth", 3))
    hatbox(L, 125, 151, 8, 6, ("cream", 3), ("cream", 4), ("fruit", 3), bow=False)
    stamp(c, L, winter)
    # a hat on a post
    L = layer(winter)
    L.rect(139, 162, 139, 166, "post", 3)
    L.rect(140, 162, 140, 166, "post", 2)
    L.rect(137, 166, 142, 166, "post", 4)
    bowler(L, 139, 161)
    stamp(c, L, winter)
    # the sign
    sign_arm(c)
    L = layer(winter)
    sign_hat(L, 149)
    stamp(c, L, winter)



# ---- winter ------------------------------------------------------------------------------------

def winter_snow(a, m):
    """Snow: a clean rounded cap on the mound, a dusting on the earth, the roof's top edge and a
    rounded drift along the awning's top."""
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S6, S5, S4 = (I[("lawn", k)] for k in (7, 6, 5, 4))
    mm = m
    snow = np.zeros((h, w), bool)
    for y in range(TOP, 74):
        for x in range(w):
            if not mm[y, x] or ramp(x, y) in ("stone", "lawn"):
                continue
            thick = 1.4 + 5.6 * max(0.0, 1 - (y - TOP) / 66.0) ** 1.5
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
            left_lit = x < CX
            if not below:
                s = S5 if left_lit else S4
            elif not (y > 0 and mm[y - 1, x]) or not snow[y - 1, x]:
                s = S7
            else:
                s = S7 if left_lit else S6
            out[y, x] = s
    # a dusting of snow on the earth face: stones' tops and a few layer ledges
    rng = np.random.default_rng(31)
    for y in range(FACE + 3, BASE - 1):
        for x in range(26, 151):
            if not mm[y, x] or ramp(x, y) not in ("soil", "stone"):
                continue
            up = ramp(x, y - 1)
            if up == "soil" and ramp(x, y) == "stone" and rng.random() < 0.8:
                out[y, x] = S5
            elif ramp(x, y) == "soil" and px.STEP_OF[a[y, x]] == 4 and rng.random() < 0.18:
                out[y, x] = S5
    # the roof's top edge under the turf: a rounded drip of snow, 2 to 3 rows
    for x in range(w):
        depth = 3 + int(round(0.6 * math.sin(x * 0.23)))
        for d in range(depth):
            if ramp(x, 100 + d) in ("bark", "needle", "soil"):
                out[100 + d, x] = S7 if d < depth - 1 else S5
    # a rounded drift along the awning's slope: thick in the middle of each stripe, 2 to 3 rows
    for x in range(9, 151):
        depth = 2 + (1 if math.sin(x * 0.42) > 0.3 else 0)
        for d in range(depth):
            if ramp(x, 120 + d) in ("cloth", "cream"):
                out[120 + d, x] = S7 if d < depth - 1 else S5
    # trim snow on the post caps
    return out


# ---- assembly ----------------------------------------------------------------------------------

def build(winter):
    c = Canvas(W, H, 31)
    c.winter = winter
    m = mound(c, winter)
    window_ring(c, 44, 89, 5, "cloth")
    window_ring(c, 132, 89, 5, "cloth")
    window_ring(c, 88, 62, 4, "gold")
    cx0, cy0 = chimney(c, 112, 3, 40, 9, winter)
    for xx in range(110, 123):  # turf round the chimney's foot
        c.put(xx, 41, "leaf", 3 if xx % 2 else 2)
        if xx in (110, 111, 121, 122):
            c.put(xx, 40, "leaf", 4)
    roof(c)
    r2 = np.random.default_rng(8)
    for x in range(26, 151):
        if r2.random() < 0.5:
            ln = int(r2.integers(1, 4))
            for k in range(ln):
                c.put(x, 100 + k, "leaf", 3 if k < ln - 1 else 2)
    front(c)
    window(c)
    door(c)
    pegs(c)
    awning(c)
    props(c, winter)
    if winter:
        c.a = winter_snow(c.a.copy(), m)
    c.outline()
    smoke(c, cx0, cy0, 112)
    return c.a.copy()


def window_ring(c, cx, cy, r, ramp):
    mb.window_round(c, cx, cy, r=r)
    mb.paint_frame(c, cx, cy, r, ramp, -1)
    for dx in (-5, -2, 1, 4):
        c.put(cx + dx, cy - r - 2, "leaf", 2)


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
    path = os.path.join(HERE, "..", "build", "review", "ht1b-hatter-3x.png")
    img.save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sp = build(False)
    wi = build(True)
    px.write_indexed(sp, os.path.join(HERE, "hatter.png"))
    px.write_indexed(wi, os.path.join(HERE, "hatter-winter.png"))
    print("wrote hatter and hatter-winter", sp.shape)
    if "--review" in sys.argv:
        review(sp, wi)
