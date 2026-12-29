"""Paint the second picture of shot `three-shares` (note 151): the dwarves' unfinished job.

Writes art-source/film/pictures/three-shares-lamps.png (640x360, all lamps out), three-shares-lamps-light.png
(the picture again with one, two, three and four lamps burning), -hands.png and -flame.png, and
three-shares-lamps.json, which says where each cell goes. Refuses to overwrite them unless
given --force; --draft PATH [n] paints the picture alone with n lamps burning.

Every pixel is a material and a tone on its ramp (evenglade_tools.py). The lamps are the
film's own road lamp, pixel for pixel, laid in as iron or brass so that they take the light.
"""

import copy
import json
import math
import sys
from functools import lru_cache

import evenglade_tools as T
import numpy as np
import paint_evenglade as E
from evenglade_tools import EVERY, NAMES, OUT, H, W, XX, YY, Frame, Scene, clean, ear, face, hand, move, noise2, rgb, shape, sheet, smoothstep, vnoise
from PIL import Image

BACK, TABLE = 236, 62  # where floor and wall meet; the height of the bench
OLD, YOUNG = 1, 2
T.material("rock", [rgb(c) for c in "11111b 1e1e2b 312f3d 484452 645d67 877b7a b09d8c d8c19c f6e4b8".split()], 0.2)
T.material("brass", [rgb(c) for c in "20151a 3d2722 634026 8c5f2b b68335 d6a645 eac668 f8e39a fffbe0".split()], 0.12)
T.material("dusty", [rgb(c) for c in "19171f 2a2731 413c45 5a535a 766c6d 93877f b0a394 cdbfa8 e6dabf".split()], 0.2)
T.material("sheet", [rgb(c) for c in "261d24 40333a 5e4d50 7f6b68 a08a7f bfa993 d9c5a6 eddcba fcf0d4".split()], 0.2)
RAMPS = E.dusk_ramps()
INK = [np.array(E.T.door.INK[c]) for c in "kdmlh"]
# The four that will burn: middle, foot, how high the foot stands, how far from the back wall.
LIT = {1: (148, 247), 2: (346, 252), 3: (408, 113), 4: (52, 172)}
SPOT = {1: (148, TABLE + 20, 247 + TABLE - BACK), 2: (346, TABLE + 20, 252 + TABLE - BACK), 3: (408, 160, 44), 4: (52, 83, 16)}


def on_bench(s, y):
    s.ground, s.lift = y, TABLE


# ---------------------------------------------------------------- the hall


def ashlar(s, m, seed, high=27, wide=(38, 78), tone=0.0, nrm=(0.0, 0.0, 1.0), z=0.0, y0=-6):
    """Dressed stone in level courses, each block with its own chisel marks and worn arrises."""
    r = np.random.default_rng(seed)
    t = np.zeros((H, W)) + tone
    nx, ny = np.zeros((H, W)), np.zeros((H, W))
    chisel = noise2(H, W, 1.6, 6, seed + 1)
    chip = noise2(H, W, 4, 5, seed + 2)
    y = y0
    while y < H:
        h = high + int(r.integers(-3, 4))
        x = -int(r.integers(0, wide[1]))
        while x < W:
            w = int(r.integers(*wide))
            k = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)
            t[k] += r.choice([-0.55, -0.2, 0.1, 0.45])
            left, right, top, low = XX - x, x + w - 1 - XX, YY - y, y + h - 1 - YY
            edge = np.minimum(np.minimum(left, right), np.minimum(top, low)) + 0.9 * (chip > 0.7)
            t[k & (edge < 1)] -= 1.9
            t[k & (edge >= 1) & (edge < 2) & ((top < 2) | (left < 2))] += 0.8
            t[k & (edge >= 1) & (edge < 2) & ((low < 2) | (right < 2))] -= 0.6
            ny += k * (np.clip(3 - top, 0, 2) - np.clip(3 - low, 0, 2)) * 0.25
            nx += k * (np.clip(3 - right, 0, 2) - np.clip(3 - left, 0, 2)) * 0.25
            x += w
        y += h
    t += 0.45 * (chisel > 0.45) - 0.45 * (chisel < -0.5)
    n = np.dstack([nx + nrm[0], ny + nrm[1], np.zeros((H, W)) + nrm[2]])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    pos = np.dstack([XX, BACK - YY + 0 * XX, np.zeros((H, W)) + z]).astype(float)
    s.lay(m, "rock", t, n, pos)


def arch_mask(x, half, spring, foot=400):
    return (np.abs(XX - x) < half) & (YY >= spring) & (YY < foot) | (np.hypot(XX - x, (YY - spring) * 1.05) < half)


ARCHES = [(158, 82, 104), (408, 96, 112)]


def draw_hall(s):
    ashlar(s, EVERY, 401)
    # Through the arches the hall goes on: pillar behind pillar, each deeper in the dark.
    deep = np.zeros((H, W), bool)
    for x, half, spring in ARCHES:
        deep |= arch_mask(x, half, spring)
    s.lay(deep, "rock", -2.6 + 0.5 * (noise2(H, W, 14, 40, 402) > 0.1), (0, 0, 1), np.dstack([XX, BACK - YY, 0 * XX - 260]).astype(float))
    for row, (z, tone, w, step, y0) in enumerate(((-230, -0.6, 7, 52, 226), (-160, 0.1, 12, 104, 236), (-90, 0.6, 19, 214, 250))):
        for i, x in enumerate(np.arange(30 + 23 * row, W, step)):
            k = deep & (np.abs(XX - x) < w + (YY < 74 + 5 * row) * 3 + (YY < 66 + 5 * row) * 3 * (row + 1))
            n = np.dstack([(XX - x) / w * 0.8, 0 * XX + 0.05, np.sqrt(np.clip(1 - ((XX - x) / (w + 9)) ** 2, 0.05, 1))])
            s.lay(k, "rock", tone - 0.3 + 0.4 * (noise2(H, W, 9, 3, 410 + i) > 0.35), n, np.dstack([XX, BACK - YY, 0 * XX + z]).astype(float))
            for y in (74 + 5 * row, 66 + 5 * row):
                s.tone[k & (YY == y)] -= 1.3
            s.lay(k & (np.abs(YY - 90 - 4 * row) < 2 + row * 0.6), "brass", tone - 0.6, n, np.dstack([XX, BACK - YY, 0 * XX + z]).astype(float))
        rib = deep & (np.abs(YY - (84 + 5 * row) + (22 + 14 * row) * np.abs(np.sin((XX - 30 - 23 * row) * math.pi / step)) ** 0.7) < 2.5 + 1.5 * row)
        s.lay(rib, "rock", tone - 0.7, (0, -0.4, 0.8), np.dstack([XX, BACK - YY, 0 * XX + z]).astype(float))
    # The arches' own stones, cut like wedges, with an inner face that shows the wall's thickness.
    for i, (x, half, spring) in enumerate(ARCHES):
        d = np.where(YY < spring, np.hypot(XX - x, (YY - spring) * 1.05), np.abs(XX - x))
        a = np.arctan2((spring - YY) * 1.05, XX - x)
        inner = (d < half) & (d >= half - 9) & (XX > x - 200)
        side = np.dstack([-np.sign(XX - x) * np.where(YY < spring, np.abs(np.cos(a)), 1), np.where(YY < spring, -np.sin(a), 0), 0 * XX + 0.35])
        pos = np.dstack([XX, BACK - YY, (half - 9 - d) * 3.0]).astype(float)
        s.lay(inner, "rock", -0.5, side, pos)
        ringed = (d >= half) & (d < half + 17)
        wedge = np.where(YY < spring, np.floor(a / math.pi * 13 + 0.5), 20 + np.floor((YY - spring) / 25))
        part = np.where(YY < spring, (a / math.pi * 13 + 0.5) % 1 * math.pi * half / 13, (YY - spring) % 25)
        tint = np.random.default_rng(420 + i).choice([-0.4, 0.0, 0.3, 0.6], 60)
        g = noise2(H, W, 2, 5, 430 + i)
        s.lay(ringed, "rock", 0.5 + tint[wedge.astype(int) % 60] + 0.45 * (g > 0.4) - 0.45 * (g < -0.5), (0, 0.05, 1))
        s.tone[ringed & (part < 1.2)] -= 1.9
        s.tone[ringed & (d < half + 1.2)] += 0.9
        s.tone[ringed & (d > half + 15.6)] -= 1.6
        band = (d >= half + 6) & (d < half + 10)  # brass let into the stone, a plain running line
        s.lay(band, "brass", -0.4 + 0.5 * (g > 0.2), (0, 0.1, 1))
        s.tone[band & (d > half + 9)] -= 1.2
    # A great pier stands forward between them.
    for x0, x1, seed in ((256, 296, 450), (524, 640, 452), (-10, 58, 454)):
        m = (XX >= x0) & (XX < x1)
        s.shadow(m, 9, 0, 1.1, 4)
        ashlar(s, m, seed, 34, (70, 90) if x1 - x0 < 60 else (44, 80), 0.25, z=14)
        s.pos[m, 2] = 14
        for edge, d in ((x0, 1), (x1 - 1, -1)):
            k = m & (np.abs(XX - edge) < 4)
            s.nrm[k] = (-0.8 * d, 0, 0.6)
            s.tone[XX == edge] += 0.4 if d > 0 else -0.6
        for y, h in ((86, 9), (70, 5)):
            k = (XX >= x0 - 3) & (XX < x1 + 3) & (YY >= y) & (YY < y + h)
            s.lay(k, "brass", 0.1 + 0.4 * (noise2(H, W, 3, 9, seed + 3) > 0.3), (0, 0.25, 1), np.dstack([XX, BACK - YY, 0 * XX + 17]).astype(float))
            s.tone[k & (YY == y)] += 1.2
            s.tone[k & (YY == y + h - 1)] -= 1.6
            if h > 8:  # a row of lozenges cut in the band
                q = np.abs((XX - x0) % 13 - 6) + np.abs(YY - y - 4) * 1.4
                s.tone[k & (q < 3.6)] -= 1.7
                s.tone[k & (q < 1.6)] += 2.6
        k = (XX >= x0 - 7) & (XX < x1 + 7) & (YY < 70) & (YY >= 58)
        s.lay(k, "rock", 0.5, (0, -0.3, 0.9), np.dstack([XX, BACK - YY, 0 * XX + 20]).astype(float))
        s.tone[k & (YY == 58)] += 0.8
        s.tone[k & (YY > 67)] -= 1.0


def draw_back_things(s):
    """The niche with one lamp in it, tools on their pegs, and the chain the hanging lamp is on."""
    s.ground, s.lift = 172, BACK - 172 + 0
    nich = arch_mask(52, 31, 128, 173) & (XX < 84)
    s.lay(nich, "rock", -1.3 + 0.4 * (noise2(H, W, 5, 9, 461) > 0.3), (0.1, 0, 1), np.dstack([XX, BACK - YY, 0 * XX + 2]).astype(float))
    s.dull[nich] = 0.8
    edge = T.grow(nich) & ~nich & (YY < 172)
    s.lay(edge, "rock", 1.0, (0, 0.1, 1), np.dstack([XX, BACK - YY, 0 * XX + 15]).astype(float))
    ledge = (XX < 90) & (YY >= 172) & (YY < 181)
    s.lay(ledge, "rock", 0.7, (0, 0.7, 0.7), np.dstack([XX, BACK - YY, 0 * XX + 24]).astype(float))
    s.tone[ledge & (YY == 172)] += 0.8
    s.tone[ledge & (YY == 180)] -= 1.8
    s.shadow(ledge, 2, 7, 1.0, 2)
    s.ground, s.lift = 224, 0
    # Tools hang on the pier: tongs, a hammer, snips, a coil of wire. No two alike.
    s.limb([(262, 118, 1.2), (291, 117, 1.2)], "wood", 0.8, cast=(1, 3, 1.0))
    s.limb([(266, 119, 1.1), (268, 136, 1.1), (265, 153, 1.0)], "iron", 1.2, cast=(3, 1, 0.8))
    s.limb([(270, 119, 1.1), (267, 136, 1.1), (270, 154, 1.0)], "iron", 0.9)
    s.limb([(279, 119, 1.3), (280, 146, 1.4)], "wood", 1.2, cast=(3, 1, 0.8))
    s.part([(274, 144), (285, 143), (286, 149), (275, 150)], "iron", 1.4, 2, smooth=False, cast=(2, 1, 0.8))
    s.limb([(289 + 4 * math.cos(a), 127 + 6 * math.sin(a), 0.9) for a in np.linspace(0, 6.3, 12)], "copper", 1.0)


def chain(s, x, y0, y1):
    for i, y in enumerate(range(y0, y1, 5)):
        if i % 2:
            s.limb([(x, y, 0.8), (x, y + 5, 0.8)], "iron", 1.0, rim=0.5)
        else:
            s.limb([(x - 1.4, y + 0.5, 0.6), (x - 1.6, y + 4, 0.6), (x, y + 5.4, 0.6), (x + 1.6, y + 4, 0.6), (x + 1.4, y + 0.5, 0.6), (x, y - 0.6, 0.6)], "iron", 1.4, rim=0.3)


# ---------------------------------------------------------------- the lamps


@lru_cache(4)
def lamp_cells(kind):
    return np.array(T.door.road_lamp(kind)).astype(int)


def lamp(s, x, foot, metal="iron", tone=0.0, who=0, cut=0, tilt=0.0, side=False, broken=False, dusty=False, no_glass=False):
    """The road lamp at its own size, foot on row `foot`. who names it among those that will burn."""
    a, b = lamp_cells(0), lamp_cells(1)
    s.who = 0
    done = np.zeros((H, W), bool)
    todo = []
    for j in range(80):
        for i in range(48):
            if a[j, i, 3] == 0 or j < cut:
                continue
            c = a[j, i, :3]
            d = [np.abs(c - k).sum() for k in INK]
            step = int(np.argmin(d))
            glass = 13 < i < 35 and 46 <= j < 73 and i != 16 and i != 32 and j != 55
            u, v = i - 24, j - 79
            if side:  # it lies as it fell, long ago
                u, v = -v - 34, u - 12
            else:
                u += round(-v * tilt)
            px, py = x + u, foot + v
            if 0 <= px < W and 0 <= py < H:
                todo.append((px, py, i, j, step, glass, c))
                done[py, px] = True
    s.shadow(done, 4, 1, 0.9, 1.6)
    rng = noise2(H, W, 3, 4, 470 + int(x))
    g = s.ground + s.lift
    for px, py, i, j, step, glass, c in todo:
        bend = np.clip((i - 24) / 14, -1, 1)
        n = np.array((bend * 0.85, 0.5 if 33 <= j < 45 or j in (73, 74) else 0.1, math.sqrt(1 - 0.7 * bend * bend)))
        s.nrm[py, px] = n / np.linalg.norm(n)
        s.pos[py, px] = (px, g - py, s.ground - s.back + s.lift)
        s.own[py, px], s.fog[py, px], s.fix[py, px], s.dull[py, px], s.sunless[py, px] = 0, 0, -1, 0, 0
        s.lamp[py, px] = 0
        if glass:
            if no_glass:
                s.mat[py, px], s.tone[py, px] = NAMES["void"], 0.5
                continue
            s.mat[py, px] = NAMES["dusty"]
            s.tone[py, px] = -2.6 + c.sum() / 70 + (0.8 * (rng[py, px] > 0.1) if dusty else 0)
            if broken and abs((i - 25) * 0.8 - (j - 58) * 0.5) + abs(j - 60) * 0.35 < 5 + 1.5 * rng[py, px]:
                s.mat[py, px], s.tone[py, px] = NAMES["void"], 0
            elif broken and ((i - j + 40) % 13 == 0 or (i + 2 * j) % 29 == 0):
                s.tone[py, px] += 1.5
        else:
            s.mat[py, px] = NAMES[metal]
            s.tone[py, px] = tone + (-2.3, -1.2, 0.0, 1.0, 2.0)[step]
            if dusty and rng[py, px] > -0.1 and (n[1] > 0.3 or rng[py, px] > 0.5):
                s.mat[py, px], s.tone[py, px] = NAMES["dusty"], 0.6 * s.tone[py, px] + 0.4
        if who and (a[j, i] != b[j, i]).any():
            s.lamp[py, px], s.out[py, px] = who, b[j, i, :3]
    return done


# ---------------------------------------------------------------- the bench


def draw_bench(s):
    s.who = 0
    s.ground, s.lift = 300, 0
    floor = YY > BACK
    g = noise2(H, W, 3, 14, 480)
    s.lay(floor, "rock", -0.6 + 0.4 * (g > 0.4) - 0.4 * (g < -0.4), (0, 1, 0.1), np.dstack([XX, 0 * XX, YY - BACK]).astype(float))
    for y in (300, 322, 350):
        s.tone[floor & (YY == y)] -= 1.6
    r = np.random.default_rng(481)
    for y0, y1 in ((237, 300), (300, 322), (322, 350), (350, 361)):
        for x in range(int(r.integers(0, 60)), W, 86):
            s.stroke([(x + (x - 320) * (y0 - 300) * 0.004, y0), (x + (x - 320) * (y1 - 300) * 0.004, y1)], -1.6)
    # Under the bench it is dark; crates and spare parts stand there.
    s.dull[(YY > 262) & (YY < 330)] = 1.8
    s.sunless[(YY > 262) & (YY < 324)] = 0.75
    s.ground = 326
    lamp(s, 116, 322, "dusty", -0.4, dusty=True)
    lamp(s, 143, 326, "iron", -0.2, dusty=True, tilt=0.12, cut=27)
    lamp(s, 444, 325, "iron", -0.2, dusty=True, tilt=-0.1)
    lamp(s, 520, 331, "dusty", -0.3, dusty=True, broken=True, cut=33)
    s.ground, s.lift = 326, 0
    for x, w, h, k in ((98, 62, 27, 1), (418, 70, 24, 2)):  # open crates, with more of them inside
        E.plank(s, [(x, 328 - h), (x + w, 328 - h), (x + w, 328), (x, 328)], 0.2, 490 + k, name="hide")
        s.stroke([(x, 328 - h // 2), (x + w - 1, 328 - h // 2)], -1.8)
        for xx in (x + 3, x + w - 7):
            E.plank(s, [(xx, 327 - h), (xx + 4, 327 - h), (xx + 4, 329), (xx, 329)], 0.6, 495 + k, along="y", name="hide")
    s.dull[(YY > 270) & (YY < 330)] = np.maximum(s.dull, 1.3)[(YY > 270) & (YY < 330)]
    # Stone feet, then the front board, then the top: planks as long as the hall is wide.
    for x, w in ((22, 34), (246, 40), (556, 44)):
        m = (XX >= x) & (XX < x + w) & (YY >= 262) & (YY < 338)
        ashlar(s, m, 500 + x, 24, (60, 70), 0.0, z=88, y0=266)
        s.tone[m & (XX == x)] += 0.6
        s.tone[m & (XX > x + w - 3)] -= 1.0
        E.foot_shade(s, x + w / 2 + 5, 338, w * 0.8, 5, 1.2)
    top = (YY >= 230) & (YY < 262)
    row = np.searchsorted([230, 236, 243, 252], YY[:, 0], side="right")[:, None] + 0 * XX
    joint = {1: (90, 330, 580), 2: (210, 470), 3: (120, 400), 4: (290, 540)}
    grain = np.where(True, vnoise(YY / 1.5, XX / 26 + row * 7, 505), 0)
    t = np.array([0, 0.1, -0.2, 0.2, 0.0])[row] + 0.55 * (grain > 0.35) - 0.55 * (grain < -0.4)
    s.lay(top, "wood", t, (0, 1, 0.08), np.dstack([XX, 0 * XX + TABLE, YY + TABLE - BACK]).astype(float))
    for y in (236, 243, 252):
        s.tone[top & (YY == y)] -= 1.7
        s.tone[top & (YY == y + 1)] += 0.4
    for k, xs in joint.items():
        for x in xs:
            s.tone[top & (row == k) & (XX == x)] -= 1.8
    face_ = (YY >= 262) & (YY < 274)
    g2 = vnoise(YY / 1.6, XX / 22, 506)
    s.lay(face_, "wood", 0.1 + 0.5 * (g2 > 0.35) - 0.6 * (g2 < -0.35), (0, 0, 1), np.dstack([XX, TABLE + 262 - YY, 0 * XX + 88]).astype(float))
    s.tone[YY == 262] += 1.3
    s.tone[YY == 273] -= 1.4
    for x in (64, 214, 390, 600):  # brass straps over the edge
        k = (np.abs(XX - x) < 5) & (YY >= 256) & (YY < 274)
        s.lay(k, "brass", 0.0, (0, 0.2, 1), np.dstack([XX, TABLE + 262 - YY, 0 * XX + 89]).astype(float))
        s.tone[k & (XX == x - 4)] += 1.0
        s.tone[k & (XX == x + 4)] -= 1.4
        for y in (264, 270):
            s.tone[k & (np.abs(XX - x) < 1) & (YY == y)] += 1.8


def draw_small_things(s):
    """What lies on the bench between the lamps."""
    on_bench(s, 256)
    # A roof waiting for its lamp, a hoop, two panes of horn, a pot of polish, a heap of rag.
    s.part([(193, 256), (203, 243), (209, 243), (220, 256)], "iron", 1.0, 7, smooth=False, cast=(4, 1, 1.0))
    s.stroke([(203, 244), (199, 255)], -1.4)
    s.stroke([(209, 244), (213, 255)], -1.8)
    s.limb([(192, 256.5, 1.1), (221, 256.5, 1.1)], "iron", 1.4)
    for x, y, a in ((306, 257, 9),):
        s.limb([(x + a * math.cos(t), y + a * 0.34 * math.sin(t), 1.0) for t in np.linspace(0, 6.3, 16)], "brass", 1.0, cast=(2, 2, 0.8))
    s.part([(105, 246), (117, 246), (118, 257), (104, 257)], "clay", 0.6, 6, smooth=False, cast=(3, 1, 1.0))
    s.lay(np.hypot((XX - 111) / 6.2, (YY - 246) / 2) < 1, "umber", -0.6, (0, 1, 0))
    s.part([(82, 257), (87, 251), (96, 250), (101, 254), (100, 259), (88, 260)], "wine", 0.4, 4, [([(85, 256), (94, 253), (100, 257)], 1.2, -2)], cast=(3, 1, 1.0))
    on_bench(s, 238)
    s.part([(306, 226), (318, 226), (317, 239), (307, 239)], "copper", 0.6, 6, smooth=False, cast=(3, 1, 1.0))  # an oil can
    s.limb([(317, 236, 1.1), (324, 228, 1.0), (326, 221, 0.8)], "copper", 0.8)
    s.limb([(306, 228, 0.9), (301, 231, 0.9), (306, 236, 0.9)], "copper", 0.4)


# ---------------------------------------------------------------- the dwarves


def beard_marks(f, xs, end, amp=2.4):
    return [(f([(x, 0.9), (x * 1.1, 1.2), (x * 0.5, end)]), 1.1, amp if i % 2 else -amp) for i, x in enumerate(xs)]


def old_dwarf(s, k):
    """He has the lamp his own teacher left half done, and he takes his time over it."""
    s.who, s.ground, s.lift = OLD, 262, 0
    s.ground = 270
    T.LEAN[0] = None
    body = [(196, 168), (207, 161), (232, 160), (246, 167), (254, 184), (256, 240), (186, 240), (188, 186)]
    s.part(body, "slate", 0.0, 20, [([(240, 172), (246, 222)], 3, 3.2), ([(200, 174), (196, 222)], 3, -3)], cast=(8, 3, 1.0, 3))
    s.part([(206, 172), (238, 172), (244, 240), (198, 240)], "leather", 0.4, 14, [([(212, 190), (208, 240)], 2, -2.6)], smooth=False)
    s.limb([(206, 172, 1.7), (203, 160, 1.7)], "leather", 0.6)
    s.limb([(238, 172, 1.7), (240, 161, 1.7)], "leather", 0.6)
    f = Frame(226, 149 + 0.7 * k, 28, 11 + 1.5 * k, True)
    s.part(f([(-0.4, 0.5), (-0.42, 0.14), (-0.16, -0.06), (0.2, -0.06), (0.5, 0.12), (0.58, 0.6), (0.5, 1.0), (0.2, 1.1), (-0.3, 0.9)]), "silver", -0.7, 7, tex=1.2, seed=9)
    face(s, f, "ruddy", 0.5, "down", "smile", "silver", 0.08, old=True, broad=1.14)
    s.part(f([(0.3, 0.3), (0.44, 0.06), (0.56, 0.2), (0.6, 0.62), (0.5, 0.86), (0.4, 0.6)]), "silver", 0.2, 4, tex=0.8, seed=11)  # bald on top, a fringe behind
    ear(s, f, "ruddy", False, 0.36)
    beard = f([(-0.5, 0.62), (-0.34, 0.76), (-0.12, 0.92), (0.04, 0.92), (0.26, 0.76), (0.42, 0.56), (0.52, 0.9), (0.46, 1.4), (0.26, 1.8), (0.02, 2.06), (-0.2, 1.8), (-0.42, 1.36), (-0.5, 0.96)])
    s.part(beard, "silver", 0.3, 9, beard_marks(f, (-0.38, -0.22, -0.06, 0.12, 0.28), 1.95), cast=(2, 4, 1.2))
    s.limb([(*p, 1.6) for p in f([(-0.13, 1.72), (0.18, 1.74)])], "brass", 1.0)
    s.part(f([(-0.34, 0.74), (-0.16, 0.68), (-0.07, 0.71), (0.08, 0.68), (0.28, 0.76), (0.36, 0.9), (0.14, 0.8), (-0.07, 0.77), (-0.28, 0.8), (-0.42, 0.88)]), "silver", 1.0, 2)
    # Small round spectacles, pushed down his nose.
    for x in (-0.31, 0.09):
        cx, cy = f([(x, 0.52)])[0]
        s.limb([(cx + 3.1 * math.cos(t), cy + 2.8 * math.sin(t), 0.55) for t in np.linspace(0, 6.3, 12)], "brass", -0.6, rim=0)
    s.ink(f([(-0.2, 0.5), (-0.03, 0.5)]), "brass", -0.6)


def old_hands(s, k):
    """The unfinished lamp, its roof still off, and the rag that goes round and round."""
    s.who, s.ground, s.lift = OLD, 270, 0
    # The far arm goes round behind the lamp.
    s.limb([(246, 178, 8), (272, 199, 6.8), (290, 219, 5)], "slate", -0.3, [([(262, 188), (264, 202)], 1.7, -2.4)], cast=(2, 4, 1.0))
    s.limb([(289, 218, 4.8), (291, 221, 4.7)], "linen", 0.2)
    s.limb([(291, 224, 3.4), (287, 230, 3.4)], "ruddy", 0.0)
    on_bench(s, 254)
    lamp(s, 268, 256, "brass", 0.3, cut=45)
    s.who = OLD
    # Inside: a wick holder without a pane before it.
    s.limb([(268, 247, 1.4), (268, 240, 1.0)], "copper", 0.8)
    for j in range(4):  # far fingers come round the post
        s.limb([(287, 226 + j * 2.6, 1.3), (280, 226.6 + j * 2.6, 1.2)], "ruddy", 0.7 - 0.7 * (j % 2), rim=0.6)
    dx, dy = ((0, 0), (3, -5), (6, 1))[k]
    hx, hy = 250 + dx, 228 + dy
    s.limb([(200, 180, 8.8), (213, 211 + dy * 0.3, 7.6), (236 + dx, 226 + dy, 5.6)], "slate", 0.4, [([(206, 204), (222, 206)], 1.8, -2.8), ([(222, 206), (226, 220)], 1.3, -1.8)], cast=(2, 5, 1.1))
    s.limb([(236 + dx, 225.6 + dy, 5.4), (239 + dx, 226 + dy, 5.2)], "linen", 0.6)
    s.part([(hx - 1, hy - 5), (hx + 7, hy - 7), (hx + 12, hy - 2), (hx + 11, hy + 5), (hx + 5, hy + 10), (hx - 1, hy + 6)], "ochre", 0.6, 4, [([(hx + 4, hy - 5), (hx + 6, hy + 8)], 1.1, -2)], cast=(2, 2, 1.0))
    s.limb([(hx - 6, hy - 1, 4), (hx, hy - 1, 4)], "ruddy", 0.4)
    for j in range(4):
        s.limb([(hx + 1, hy - 4.4 + j * 2.4, 1.4), (hx + 6.4, hy - 4.6 + j * 2.6, 1.2)], "ruddy", 0.8 - 0.8 * (j % 2), rim=0.6)


def young_dwarf(s, k):
    """She was told as a child what lay under the sheet. Now she looks."""
    s.who, s.ground, s.lift = YOUNG, 270, 0
    T.LEAN[0] = None
    up = -3.0 * k
    body = [(444, 163), (455, 156), (478, 156), (489, 163), (496, 180), (498, 240), (434, 240), (437, 180)]
    s.part(body, "moss", -0.2, 19, [([(482, 168), (488, 220)], 3, 3.2), ([(450, 170), (446, 220)], 3, -3), ([(466, 190), (468, 236)], 2, -2)], cast=(8, 3, 1.0, 3))
    s.limb([(437, 218, 2.2), (466, 221, 2.2), (497, 217, 2.2)], "leather", 0.6)
    s.part([(462, 216), (471, 216), (471, 225), (462, 225)], "brass", 0.6, 2, smooth=False)
    s.part([(450, 158), (466, 164), (484, 157), (489, 162), (467, 172), (445, 163)], "wine", 0.3, 4, [([(452, 162), (467, 168), (484, 161)], 1.2, -1.8)])
    f = Frame(470, 143 + 0.3 * up, 27, 4 - 1.5 * k, True)
    s.part(f([(-0.46, 0.5), (-0.46, 0.1), (-0.16, -0.12), (0.2, -0.12), (0.52, 0.12), (0.58, 0.6), (0.44, 0.9), (-0.3, 0.9)]), "ginger", -0.4, 7, tex=1.2, seed=9, cast=(6, 2, 0.8))
    face(s, f, "fair", 0.5, "open", "laugh" if k else "smile", "ginger", 0.02, broad=1.12)
    s.part(f([(-0.44, 0.34), (-0.4, 0.04), (-0.1, -0.12), (0.22, -0.1), (0.46, 0.1), (0.5, 0.46), (0.32, 0.24), (0.04, 0.17), (-0.24, 0.24)]), "ginger", 0.5, 4, [(f([(0, 0), (0.3, 0.16)]), 1.2, -1.6)], tex=0.8, seed=11)
    ear(s, f, "fair", False, 0.38)
    # Side whiskers in the dwarf women's fashion, and two plaits.
    s.part(f([(0.2, 0.56), (0.42, 0.46), (0.46, 0.8), (0.3, 1.06), (0.1, 1.02), (0.14, 0.86)]), "ginger", 0.5, 3)
    T.plait(s, 457, 160, -0.7, 4.6, 7, "ginger", 4.0, 0.2, "brass")
    T.plait(s, 484, 160, 0.4, 4.6, 5, "ginger", 3.6, -0.1, "brass")


def dust_sheet(s, k):
    on_bench(s, 258)
    s.who = YOUNG
    up = -4 * k
    x1, y1 = 512, 178 + up  # where she holds it
    # The far arm behind the cloth, then the cloth, then the near arm.
    s.ground, s.lift = 270, 0
    s.limb([(488, 172, 7.6), (506, 180 + up * 0.5, 6.4), (518, 176 + up, 5)], "moss", -0.4, cast=(2, 4, 1.0))
    s.limb([(519, 175 + up, 3.2), (523, 173 + up, 3.0)], "fair", 0.2)
    on_bench(s, 258)
    crown = [(x1 - 3, y1 + 1), (523, 170 + up), (530, 178 + up * 0.7), (538, 197 + up * 0.2), (545, 207), (552, 204), (560, 207), (570, 214), (580, 204), (588, 184), (598, 177), (608, 183), (616, 201), (626, 207), (634, 199), (650, 196)]
    hem = [(650, 262), (628, 259), (612, 263), (596, 259), (576, 264), (560, 260), (546, 259 + up * 0.2), (537, 250 + up * 0.5), (529, 232 + up * 0.8), (521, 212 + up), (513, 194 + up)]
    pts = [(a, b) for a, b, _ in T.spline([(*p, 1) for p in crown], 5)] + [(a, b) for a, b, _ in T.spline([(*p, 1) for p in hem], 5)]
    m = shape(pts, False)
    folds = [
        ([(520, 176 + up), (536, 214 + up * 0.4), (548, 256)], 2.2, 3.4), ([(527, 178 + up), (548, 222), (566, 258)], 2.0, -3.2), ([(516, 184 + up), (527, 216 + up * 0.7), (538, 246 + up * 0.4)], 1.6, -2.8),
        ([(590, 186), (582, 222), (584, 260)], 2.4, 3.4), ([(584, 196), (572, 226), (570, 260)], 2.2, -3.4), ([(607, 186), (614, 220), (618, 259)], 2.4, 3.2), ([(614, 200), (604, 236), (603, 260)], 1.8, -2.8),
        ([(552, 208), (556, 232), (558, 258)], 2.2, 3.0), ([(630, 206), (627, 232), (632, 258)], 2.2, -3.2), ([(600, 180), (600, 214)], 3, 2.6), ([(566, 216), (590, 208)], 1.6, -2.2)]
    s.part(None, "sheet", 0.2, 11, folds, tex=0.8, flat=0.7, seed=511, mask=m, cast=(-3, 3, 1.3, 2))
    for line, _, amp in folds:  # each fold has a lit ridge and a dark side, whatever the light
        q = T.spline([(*p, 1) for p in line], 6)[:, :2]
        s.stroke([(a + (1 if amp > 0 else 0), b) for a, b in q], -1.0 if amp > 0 else -1.3, m)
        s.stroke([(a - 1, b) for a, b in q], 0.7 if amp > 0 else -0.6, m)
    s.tone[m & ~move(m, -1, 0)] += 0.8
    # Square creases, from having been folded once and never since.
    s.stroke([(576, 214), (578, 262)], -0.6, m)
    s.ground, s.lift = 270, 0
    s.limb([(446, 176, 8.4), (468, 197 + up * 0.4, 7.2), (497, 188 + up, 5.4)], "moss", 0.3, [([(462, 188), (474, 206)], 1.8, -2.8), ([(478, 190), (482, 202)], 1.3, -1.8)], cast=(2, 5, 1.1))
    s.limb([(497, 188 + up, 5.2), (500, 187 + up, 5.0)], "hide", 0.6)
    s.limb([(503, 186 + up, 3.4), (508, 183 + up, 3.4)], "fair", 0.3)
    for j in range(4):
        s.limb([(508 + j * 0.6, 179.4 + up + j * 2.5, 1.4), (514 + j * 0.5, 179 + up + j * 2.6, 1.2)], "fair", 0.8 - 0.8 * (j % 2), rim=0.6)
    for x0, y0, x, y in ((516, 180, 528, 190), (517, 184, 526, 200)):
        s.stroke([(x0, y0 + up), (x, y + up * 0.8)], -1.4, m)


# ---------------------------------------------------------------- light


def shade(s, burning=()):
    n, p = s.nrm, s.pos
    # A little day falls down a shaft in the mountain, cold, from high on the left.
    beam = smoothstep(150, 0, np.abs(XX - 250 - (YY - 180) * 0.45)) * smoothstep(-160, 10, p[:, :, 2])
    down = np.array((-0.45, 0.7, 0.55))
    cold = 0.155 + 0.05 * n[:, :, 1] + 0.05 * n[:, :, 2] + (0.05 + 0.17 * beam) * np.clip((n * down).sum(2) + 0.1, 0, 1) * (1 - 0.6 * s.sunless)
    cold = cold * np.interp(p[:, :, 2], [-260, -90, 0], [0.3, 0.62, 1]) * np.interp(YY, [0, 70, 300, 360], [0.62, 1, 1, 0.75])
    glow = np.zeros((H, W))
    for i in burning:
        x, up, z = SPOT[i]
        light = 1.0 * T.toward(p, (x, up, z), 52, 0.3, n) + 0.27 * T.toward(p, (x, up + 10, z + 20), 190, 0.6, n)
        light *= 1 - 0.7 * s.sunless
        if i in (1, 2):  # the bench keeps its own light from what is under it
            light *= 1 - 0.85 * smoothstep(TABLE - 1, TABLE - 16, p[:, :, 1]) * (p[:, :, 2] < 87)
        glow += light
    glow = glow / (1 + 0.32 * glow)
    total = (cold + glow) * (1 - 0.3 * s.dull)
    people = s.own > 0
    skin = 0.6 * np.isin(s.mat, [NAMES[k] for k in T.SKINS]) * people
    level = skin + 0.35 * people + 7.9 * np.power(np.maximum(total, 0), 0.64) - 0.4 + s.tone + 0.14 * noise2(H, W, 6, 10, 640)
    rich = np.isin(s.mat, [NAMES[k] for k in ("slate", "rust", "moss", "ochre", "leather", "ginger", "copper", "wine")])
    level = np.where(rich & (level > 5), 5 + (level - 5) * 0.55, level)
    cloth = ~np.isin(s.mat, [NAMES[k] for k in T.SKINS])
    idx = clean(np.clip(np.floor(level), 0, 8).astype(int), cloth, 1)
    warm = glow / (total + 0.02)
    hue = clean(np.clip(np.floor(warm * 4.9 + 0.1 + 0.25 * noise2(H, W, 5, 8, 641)), 0, 4).astype(int), EVERY, 2)
    out = RAMPS[s.mat, hue, idx]
    for i in burning:
        k = s.lamp == i
        out[k] = s.out[k]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the whole picture


@lru_cache(1)
def stage():
    s = Scene(BACK)
    s.lamp, s.out = np.zeros((H, W), int), np.zeros((H, W, 3))
    draw_hall(s)
    draw_back_things(s)
    s.ground, s.lift = 172, BACK - 172
    fix_place(s, 4, 14, lamp(s, LIT[4][0], LIT[4][1], "iron", 0.6, who=4))
    chain(s, LIT[3][0], -4, LIT[3][1] - 62)
    dull, sunless = s.dull.copy(), s.sunless.copy()
    fix_place(s, 3, 44, lamp(s, LIT[3][0], LIT[3][1], "iron", 0.6, who=3))
    s.dull, s.sunless = dull, sunless  # it hangs free, far from any wall that could take its shade
    return s


def fix_place(s, i, z, done):
    """Puts a lamp that is not on the bench where it hangs or stands, for the light's sake."""
    x, foot = LIT[i]
    k = done
    s.pos[k, 1] = (SPOT[i][1] + foot - 16 - YY)[k]
    s.pos[k, 2] = np.maximum(s.pos[k, 2], z)


def paint(old=0, young=0):
    s = copy.deepcopy(stage())
    old_dwarf(s, old)
    young_dwarf(s, young)
    keep = {n: getattr(s, n).copy() for n in ("mat", "tone", "nrm", "pos", "sunless", "dull", "own", "fix", "fog", "lamp", "out")}
    draw_bench(s)
    above = YY < 230  # the bench hides what stands behind it, not what rises over it
    for n, a in keep.items():
        getattr(s, n)[above] = a[above]
    on_bench(s, 240)
    lamp(s, 184, 243, "dusty", 0.0, side=False, cut=33, tilt=-0.06, dusty=True, broken=True)
    on_bench(s, 247)
    lamp(s, LIT[1][0], LIT[1][1], "brass", 0.5, who=1)
    on_bench(s, 244)
    lamp(s, 424, 246, "iron", 0.6, dusty=True, tilt=0.05)
    on_bench(s, 252)
    lamp(s, LIT[2][0], LIT[2][1], "brass", 0.4, who=2)
    on_bench(s, 250)
    lamp(s, 534, 250, "iron", 0.4, dusty=True, broken=True)
    draw_small_things(s)
    old_hands(s, old)
    dust_sheet(s, young)
    on_bench(s, 260)
    lamp(s, 478, 262, "iron", 0.4, dusty=True, cut=24, side=True, broken=True)
    return s


def main():
    names = [f"three-shares-lamps{n}" for n in (".png", "-light.png", "-hands.png", "-flame.png", ".json")]
    if "--draft" in sys.argv:
        k = sys.argv.index("--draft")
        s = paint()
        for n in map(int, sys.argv[k + 2 :]):
            Image.fromarray(shade(s, range(1, n + 1))).save(f"{sys.argv[k + 1]}{n}.png")
        return
    if any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    states = [range(1, n + 1) for n in range(5)]
    s = paint()
    pics = [shade(s, b) for b in states]
    Image.fromarray(pics[0]).save(OUT / names[0])
    info = {"picture": names[0], "note": "The picture has every lamp out. Order: light, then hands, then flame. Paste each cell at its x and y; clear pixels leave what is under them. Cells abut: cell n starts at n * cell width."}
    cells = [np.dstack([p, np.full((H, W), 255, np.uint8)]) for p in pics[1:]]
    size = sheet([cells], OUT / names[1])
    info["light"] = {"file": names[1], "cell": size, "x": 0, "y": 0, "cells": 4, "starts": [0.5, 1.2, 1.8, 2.3], "fade": 0.25,
                     "lamps": [{"lamp": i, "at": LIT[i]} for i in LIT],
                     "note": "Cell n is the whole picture with lamps 1 to n+1 burning. Fade each cell in over the one before it (0.25 s from its start); when it is full the one below no longer matters. Together the fades are the hall coming alight lamp by lamp."}
    rows, places, taken = [], [], np.zeros((H, W), bool)
    for i, who in enumerate(("the old dwarf and his rag", "the young dwarf and the sheet")):
        poses = [s] + [paint(*((k, 0) if i == 0 else (0, k))) for k in (1, 2)]
        frames = [[shade(q, b) for q in poses] for b in states]
        px = np.any([(f[k] != f[0]).any(2) for f in frames for k in (1, 2)], 0)
        assert not (px & taken).any(), "the two dwarves' cells meet"
        taken |= px
        ys, xs = np.nonzero(px)
        row = []
        for f in frames:
            for q in f:
                c = np.dstack([q, np.where(px, 255, 0).astype(np.uint8)])
                c[~px] = 0
                row.append(c[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1])
        rows.append(row)
        places.append({"row": i, "who": who, "x": int(xs.min()), "y": int(ys.min())})
    size = sheet(rows, OUT / names[2])
    info["hands"] = {"file": names[2], "cell": size, "frames": 3, "states": 5, "places": places, "fps": [4, 2.5], "order": [[0, 1, 2, 1], [0, 1, 2, 2, 2, 1]],
                     "note": "Column = lamps burning (0 to 4) * 3 + frame, so the hands are lit as the hall is. Change state when a light cell has faded in, or lay the new state over the old with the same fade. fps and order are given a row each. Frame 0 is the picture itself."}
    flames = []
    moves = np.any([(lamp_cells(k) != lamp_cells(1)).any(2) for k in (2, 3)], 0)
    for kind in (1, 2, 3):
        a = lamp_cells(kind)
        c = np.zeros((27, 23, 4), np.uint8)
        c[:] = a[46:73, 13:36]
        c[~moves[46:73, 13:36]] = 0
        flames.append(c)
    size = sheet([flames], OUT / names[3])
    info["flame"] = {"file": names[3], "cell": size, "cells": 3, "rest": 0, "fps": 6, "order": [0, 1, 0, 2, 1, 2], "places": [{"lamp": i, "x": x - 11, "y": y - 33} for i, (x, y) in LIT.items()],
                     "note": "Only on a lamp that burns. Start each lamp at a different place in the order. Cell 0 is the lit picture itself."}
    (OUT / names[4]).write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
