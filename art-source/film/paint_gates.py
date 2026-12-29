"""Paint shot `gates` of the story film (note 151): the gates of Highsill open, and everybody comes.

Writes art-source/film/pictures/gates*.png and gates.json; refuses to overwrite them without --force. We stand inside,
some steps up, behind a few people of the city. The ground is measured in metres: a person who walks
is drawn anew in every cell at the size of that spot, so nothing is ever enlarged and no boot slides.
`compose(t)` in this file puts a moment of the shot together and is the reference for the cut.
"""

import json
import math
import sys

import numpy as np
from crowd_tools import DYES, KIN, OUT, H, Art, Image, Lamp, Mood, W, folk, hexes, lantern, over, pbp, save, shift
from title_common import clean, noise1, noise2

YY, XX = np.mgrid[0:H, 0:W]
CX, HOR, FOC, EYE, WALL = 330, 158, 391.0, 3.07, 12.0  # the eye in the picture, its reach, its height, how far off the gate stands
HALF, SPRING, CROWN = 3.19, 4.24, 6.56  # the arch in metres
THICK = 2.5  # how deep the gateway is
NIGHT = Mood("0b0d22", "4a5596", 0.46, "8088bc", dim=0.5, way=(-0.3, -0.85))
DAWN = Mood("1d1735", "8a86bc", 0.27, "d6cde0", dim=0.86, warm_ink="3a1c26", fire="ffc684", top="fff0c0", way=(-0.3, -0.85))
CROWD = Mood("2a1a38", "9a84ac", 0.2, "e8d2cc", dim=0.95, warm_ink="4a2228", fire="ffc684", top="fff3cc", way=(-0.2, -0.9))
FRONT_NIGHT = Mood("080919", "3c477f", 0.5, "6670a4", dim=0.42, way=(0, -0.9))
FRONT_DAWN = Mood("110d22", "5c5688", 0.4, "8c82a8", dim=0.5, warm_ink="45202a", fire="ffbe78", top="ffefc0", way=(0, -0.9))
DYES.update(stonelit="a09484", cobble="8f8a86", oak="7a5236", ironband="565a6c", roofred="8e4a44", plaster="b7a48c")
TORCH = Lamp(197, 172, 262, 46, 1.0, 1)


def row_of(z):
    return HOR + EYE * FOC / z


def col_of(x, z):
    return CX + x * FOC / z


def size(z):
    """How large a person is at this distance; 1 is 76 pixels tall, and 1.72 metres."""
    return 1.72 * FOC / z / 76


# ---------------------------------------------------------------- the city side


def arch(z, grow=0.0):
    """Pixels inside the arch as it would stand at distance z."""
    k = FOC / z
    half, spring, crown = (HALF + grow) * k, HOR - (SPRING - EYE) * k, HOR - (CROWN + grow - EYE) * k
    u = (XX + 0.5 - CX) / half
    top = spring - (spring - crown) * np.sqrt(np.clip(1 - u * u, 0, 1))
    return (np.abs(u) < 1) & (YY + 0.5 > top) & (YY + 0.5 < row_of(z))


def stones(f, m, seed, dye, wide, high, ground_y, u=None, v=None, tone=3.0, nx=0.0, grow=None):
    """Rough courses; u and v let them run round a tower or into the gateway."""
    u = XX + 0.0 if u is None else u
    v = YY + 0.0 if v is None else v
    r = np.random.default_rng(seed)
    row = np.floor(v / high).astype(int) % 400
    off = r.uniform(0, wide, 400)[row]
    uu = u + off + 1.6 * noise2(H, W, high, wide, seed + 1)
    col = np.floor(uu / wide).astype(int)
    joined = r.random((400, 200))[row, col % 200] < 0.28  # some stones run on under their neighbour
    t = r.uniform(-0.75, 0.75, (400, 200))[row, (col - joined) % 200]
    i, j = uu - col * wide, v - np.floor(v / high) * high
    s = tone + t + 0.55 * (j < 1) - 1.5 * (j >= high - 1) - 1.5 * ((i >= wide - 1) & ~np.roll(joined, 1, 1)) + 0.35 * noise2(H, W, 2, 3, seed + 2) + 0.5 * noise2(H, W, 22, 34, seed + 3)
    f.fill(m, dye, s, nx, 0, ground=ground_y)


def paving(f):
    """The street inside the gate: worn setts, each course smaller the farther it lies."""
    m = (YY >= row_of(WALL + THICK)) & (YY < H)
    z = EYE * FOC / np.maximum(1, YY + 0.5 - HOR)
    x = (XX + 0.5 - CX) * z / FOC
    bend = 0.10 * noise2(H, W, 26, 60, 3)
    row = np.floor((z + bend) / 0.46).astype(int)
    r = np.random.default_rng(5)
    off = r.uniform(0, 3, 200)[row % 200]
    wide = r.uniform(0.44, 0.62, 200)[row % 200]
    col = np.floor((x + off + 40) / wide).astype(int)
    tone = r.uniform(-0.65, 0.65, (200, 400))[row % 200, col % 400]
    a = (z + bend) / 0.46 - row  # 1 is the far edge
    b = (x + off + 40) / wide - col
    px = FOC / z  # pixels to a metre
    s = 3.0 + tone + 0.45 * (a > 0.72) - 1.35 * (a * 0.46 * px * EYE / z < 1.0) - 1.2 * (b * wide * px < 1.0) + 0.3 * noise2(H, W, 2, 4, 7) + 0.4 * noise2(H, W, 14, 50, 8)
    rut = np.exp(-(((np.abs(x) - 0.85) / 0.16) ** 2))
    f.fill(m, "cobble", s - 0.5 * rut, flat=True)
    tuft = m & (np.abs(x) > 3.2) & (noise2(H, W, 3, 9, 9) > 0.5) & (YY > 262)
    f.dye[tuft] = f.index("mossy")


def tower(f, x0, x1, seed):
    u = (XX + 0.5 - x0) / (x1 - x0) * 2 - 1
    ground_y = 268
    foot = ground_y + 5 * np.sqrt(np.clip(1 - u * u, 0, 1))
    m = (np.abs(u) < 1) & (YY < foot)
    s = np.arcsin(np.clip(u, -1, 1)) * (x1 - x0) / 2
    stones(f, m, seed, "wall", 15, 9, ground_y, s + 200, YY - 5 * np.sqrt(np.clip(1 - u * u, 0, 1)) * (YY - 60) / 200 + 20, 3.0, np.clip(u, -0.95, 0.95) * 0.85)
    for y in (96, 30):  # string courses
        b = m & (np.abs(YY - y + 2 - 4 * np.sqrt(np.clip(1 - u * u, 0, 1))) < 2.2)
        f.lev[b] += 0.8
        f.lev[shift(b, 3, 0) & m & ~b] -= 1.1


def slit(f, x, y, h=16, lit=False):
    f.at(x, y, 1, 1, 268)
    f.poly([(-5, -h - 3), (5, -h - 3), (5, 3), (-5, 3)], "stonelit", 0.4, smooth=False, soft=1)
    f.poly([(-2, -h), (2, -h), (2, 0), (-2, 0)], "crow", -1.6, smooth=False, soft=0.8, force=0.2)
    if lit:
        f.shine([(-2, -h), (2, -h), (2, 0), (-2, 0)], "d9822e", 1, False)
        f.shine([(-1, -h + 5), (1, -h + 5), (1, 0), (-1, 0)], "ffc862", 1, False)


def house(f, x0, x1, base, eave, seed, windows, side):
    """A town house at the edge of the picture: stone below, timber and plaster above."""
    f.shadows.append(((x0 + x1) / 2, base, (x1 - x0) / 2, 5, 0))
    m = (XX >= x0) & (XX < x1) & (YY >= eave) & (YY < base)
    f.fill(m, "plaster", 3.0 + 0.45 * noise2(H, W, 9, 17, seed) + 0.3 * noise2(H, W, 4, 5, seed + 1) - 0.9 * (YY < eave + 9) - 0.6 * (YY < eave + 4), ground=base)
    floor = base - 66
    stones(f, m & (YY > floor), seed + 2, "wall", 14, 9, base)
    f.at(0, 0, 1, 1, base)
    jet = side * 7
    f.poly([(x0 - 7 * (side < 0), floor - 6), (x1 + 7 * (side > 0), floor - 6), (x1 + 7 * (side > 0), floor + 2), (x0 - 7 * (side < 0), floor + 2)], "timber", 0.4, smooth=False, soft=1.4)
    for x in (x0 + 2, (x0 + x1) // 2, x1 - 5):
        f.poly([(x, eave), (x + 5, eave), (x + 5, floor - 6), (x, floor - 6)], "timber", 0.1, smooth=False, soft=1.4)
    f.poly([(x0, (eave + floor) // 2), (x1, (eave + floor) // 2), (x1, (eave + floor) // 2 + 4), (x0, (eave + floor) // 2 + 4)], "timber", 0.0, smooth=False, soft=1.4)
    a, b = ((x0 + x1) // 2 + 6, x1 - 6) if side > 0 else (x0 + 8, (x0 + x1) // 2 - 1)
    f.limb([(a, floor - 8, 2.2), (b, (eave + floor) // 2 + 5, 2.2)], "timber", -0.1)
    for x, y, w, h, lit in windows:
        f.at(x, y, 1, 1, base)
        f.poly([(-w - 2, -h - 2), (w + 2, -h - 2), (w + 2, h + 2), (-w - 2, h + 2)], "timber", 0.2, smooth=False, soft=1)
        f.poly([(-w, -h), (w, -h), (w, h), (-w, h)], "crow", -1.5, smooth=False, soft=0.8, force=0.2)
        if lit:
            f.shine([(-w, -h), (w, -h), (w, h), (-w, h)], "c97228", 1, False)
            f.shine([(-w + 2, -h + 5), (w - 2, -h + 5), (w - 3, h), (-w + 3, h)], "eea043", 1, False)
            f.shine([(-w + 5, 0), (w - 6, 0), (w - 5, h), (-w + 5, h)], "ffd078", 1, False)
        f.ink([(0, -h), (0, h - 1)], "timber", -0.2)
        f.ink([(-w, -1), (w - 1, -1)], "timber", -0.2)
        f.poly([(-w - 4, h + 1), (w + 4, h + 1), (w + 3, h + 4), (-w - 3, h + 4)], "timber", 0.8, smooth=False, soft=0.8)
    # Tiles over the eave
    top = eave - 70
    e = eave + 4 + 1.2 * noise1(W, 14, seed + 5)
    inner = x1 + 14 if side > 0 else x0 - 14
    slope = (inner - XX) * side + (YY - eave) * 0.35
    m = (YY < e) & (YY > top) & (slope > 0) & ((XX - (x0 - 14)) > 0) & (XX < x1 + 14)
    row = np.floor((YY + 0.6 * noise2(H, W, 30, 17, seed + 6)) / 7).astype(int)
    r = np.random.default_rng(seed + 7)
    off = (row % 2) * 4 + r.uniform(0, 1.5, 400)[row % 400]
    col = np.floor((XX + off) / 8).astype(int)
    s = 2.9 + r.uniform(-0.8, 0.8, (400, 200))[row % 400, col % 200] - 1.2 * (YY % 7 == 0) - 0.8 * ((XX + off) % 8 < 1) + 0.6 * noise2(H, W, 13, 22, seed + 8) - 0.9 * (e - YY < 2)
    f.fill(m, "roofred", s, 0.2 * side, -0.3, ground=base)
    return jet


def city():
    f = Art()
    f.dye[:] = f.index("cobble")
    f.keep[:] = 9  # the sky over the wall is painted by `heaven`
    paving(f)
    top = 25
    wall = (XX > 120) & (XX < 540) & (YY >= top) & (YY < row_of(WALL))
    stones(f, wall, 11, "wall", 17, 10, row_of(WALL))
    low = ((XX <= 120) | (XX >= 540)) & (YY >= 74 + 7 * ((XX // 13) % 2)) & (YY < 262)
    stones(f, low, 17, "wall", 14, 9, 262, tone=2.6)
    crenel = (XX > 120) & (XX < 540) & (YY < top) & (YY >= 9 + 2 * (np.floor((XX - 7) / 44) % 2)) & ((XX - 7) % 44 < 27)
    stones(f, crenel, 12, "wall", 14, 8, row_of(WALL))
    edge = (XX > 120) & (XX < 540) & (YY >= top) & (YY < top + 4)
    f.fill(edge, "stonelit", 3.6 - 0.6 * (YY - top) + 0.3 * noise2(H, W, 2, 9, 13), 0, -0.3, ground=258)
    f.lev[(XX > 120) & (XX < 540) & (YY >= top + 4) & (YY < top + 7)] -= 1.0
    # The ring of cut stones round the arch
    k = FOC / WALL
    cx, cy = CX, HOR - (SPRING - EYE) * k
    ring = arch(WALL, 0.42) & ~arch(WALL)
    ang = np.arctan2((cy - YY - 0.5) / (CROWN - SPRING), (XX + 0.5 - cx) / HALF)
    above = YY < cy
    piece = np.where(above, np.floor(ang / math.pi * 19).astype(int), 40 + np.floor((YY - cy) / 13).astype(int) + 20 * (XX > cx))
    near = (piece != np.roll(piece, 1, 1)) | (piece != np.roll(piece, 1, 0))
    r = np.random.default_rng(14)
    rim = shift(arch(WALL), -1, 0) | shift(arch(WALL), 0, 1) | shift(arch(WALL), 0, -1)
    s = 3.5 + r.uniform(-0.6, 0.6, 100)[piece % 100] - 1.6 * near + 0.3 * noise2(H, W, 2, 3, 15) + 0.5 * rim
    f.fill(ring, "stonelit", s, ground=258)
    outer = arch(WALL, 0.5) & ~arch(WALL, 0.42) & wall
    f.lev[outer] -= 1.3
    # The gateway: its sides run away from us, course by course
    inner, hole = arch(WALL), arch(WALL + THICK)
    way = inner & ~hole & (YY < row_of(WALL + THICK) + 40)
    k0 = FOC / WALL
    q = np.maximum(np.abs(XX + 0.5 - CX) / HALF, 1e-3)
    q = np.where(YY < cy, np.hypot((XX + 0.5 - CX) / HALF, (HOR - YY - 0.5) / (CROWN - EYE + 0.0)), q)
    depth = np.clip(FOC / np.maximum(q, 1), WALL, WALL + THICK + 0.6)
    side = way & (YY < HOR + EYE * FOC / depth)
    run = np.where(YY < cy, ang * 90, (YY - HOR) * depth / WALL)
    stones(f, side, 16, "stonelit", 12, 13, 250, (depth - WALL) * k0 * 0.9 + 30, run + 400, 2.8, np.where(XX < CX, 0.5, -0.5))
    f.at(0, 0)
    tower(f, 116, 206, 21)
    tower(f, 458, 552, 22)
    slit(f, 160, 140, 18, True)
    slit(f, 506, 76, 18, False)
    house(f, -30, 96, 292, 118, 31, ((26, 150, 9, 12, True), (66, 152, 9, 12, False), (34, 254, 10, 12, False)), 1)
    house(f, 566, 672, 296, 104, 41, ((588, 142, 9, 12, False), (626, 140, 9, 12, True)), -1)
    f.at(600, 297, 1, 1, 297)  # a door in the right house
    f.poly([(-15, 0), (-15, -48), (0, -56), (15, -48), (15, 0)], "stonelit", 0.2, smooth=False, soft=1.4)
    m = f.poly([(-11, 0), (-11, -45), (0, -51), (11, -45), (11, 0)], "door", -0.4, smooth=False, soft=1.4)
    for q in (-6, 0, 6):
        f.line([(q, -46), (q, -1)], -1.1, m)
    f.at(71, 293, 1, 1, 293)
    f.poly([(-14, 0), (-14, -50), (14, -50), (14, 0)], "timber", 0.2, smooth=False, soft=1.4)
    m = f.poly([(-10, 0), (-10, -46), (10, -46), (10, 0)], "door", -0.2, smooth=False, soft=1.4)
    for q in (-4, 3):
        f.line([(q, -45), (q, -1)], -1.1, m)
    # The watch's lantern on its bracket by the gate
    f.at(208, 168, 1, 1, 262)
    f.limb([(-6, -8, 0.9), (-11, -8, 0.9)], "iron", 0.6)
    lantern(f, -11, -7, 2.2)
    f.dye[hole] = -1
    f.keep[hole] = 0
    f.shade_ground()
    return f


def heaven(dark):
    """The sky over the wall: before dawn, and when the light has come."""
    c = hexes("0d1130 131a40 1b2450 273262 36427a 4a5490") if dark else hexes("35467e 465892 6070a6 8488b4 a99bb8 d2aeb4")
    v = np.interp(YY, [0, 20, 60, 110, 160], [0.4, 1.3, 2.7, 4.0, 5.2]) + 0.4 * noise2(H, W, 5, 70, 51) + 0.2 * noise2(H, W, 3, 24, 52)
    v = v + 0.7 * np.exp(-(((XX - 320) / 240) ** 2))
    return c[clean(np.clip(np.floor(v), 0, 5).astype(int), np.ones((H, W), bool), 3)]


# ---------------------------------------------------------------- the land outside

FAR_CELLS = 48
ROAD = [(362, 333, 78), (250, 332, 58), (238, 333, 47), (226, 332, 36), (214, 322, 24), (205, 305, 15), (198, 294, 10.5), (192, 300, 8), (187, 322, 6.4), (182.5, 350, 5), (178.5, 368, 3.9), (175, 366, 3.1), (171.5, 346, 2.4), (168.5, 324, 1.9), (166, 314, 1.5), (163.6, 324, 1.1), (161.4, 340, 0.8)]


def road_at(y):
    ys = [p[0] for p in ROAD][::-1]
    return np.interp(y, ys, [p[1] for p in ROAD][::-1]), np.interp(y, ys, [p[2] for p in ROAD][::-1])


def outside():
    """Morning: the sun has just come over the hills, and the road runs down to them."""
    img = np.zeros((H, W, 3))
    c = hexes("5b74b0 7f8dbe a79fc4 cdaabc ecb8a4 fbcb95 ffdf9f fff0bd fffadd")
    sx, sy = 306, 150
    v = np.interp(YY, [50, 80, 104, 124, 142, 158], [0.4, 1.7, 3.0, 4.2, 5.2, 6.0]) + 2.6 * np.exp(-np.hypot((XX - sx) / 44, (YY - sy) / 26) ** 1.3)
    v = v + 0.35 * noise2(H, W, 4, 60, 61) + 0.18 * noise2(H, W, 2.4, 22, 62)
    img[:] = c[clean(np.clip(np.floor(v), 0, 8).astype(int), np.ones((H, W), bool), 3)]
    for cx, cy, wide, high in ((286, 92, 80, 4), (378, 80, 96, 5), (352, 112, 84, 3), (268, 121, 60, 3), (398, 128, 60, 2)):
        t = np.clip(1 - ((np.arange(W) - cx) / (wide / 2)) ** 2, 0, 1)
        a, b = cy - high * t * (0.7 + 0.5 * noise1(W, 9, cx)), cy + high * 0.4 * t
        m = (YY >= a) & (YY <= b) & (t > 0.03)
        img[m] = pbp.rgb("b893ae" if cy < 100 else "dd9f98")
        img[m & (YY > b - 1.1)] = pbp.rgb("ffd49a")
    disc = np.hypot(XX - sx, (YY - sy)) < 7.4
    img[disc] = pbp.rgb("fffdee")
    for pts, tones, seed in (
        ([(230, 146), (262, 139), (288, 149), (316, 152), (346, 141), (372, 133), (398, 142), (430, 136)], "d99f9c c48d9b ad7f9b", 71),
        ([(230, 153), (270, 150), (300, 155), (336, 154), (380, 149), (430, 152)], "b98a8c 9f7a8c 87708c", 72),
    ):
        top = np.interp(np.arange(W), *zip(*pts)) + 1.0 * noise1(W, 9, seed)
        d, cc = YY - top, hexes(tones)
        m = d >= 0
        img[m] = cc[np.clip(np.floor(d / 5 + 0.6 * noise2(H, W, 4, 9, seed)), 0, 2).astype(int)[m]]
        img[m & (d < 1) & (np.abs(XX - sx) < 34)] = pbp.rgb("ffd9a0")
    land = YY >= 158 + 0.8 * noise1(W, 14, 73)
    g = hexes("4b5a4c 5f6d4e 7a7f55 9a945f bfab6e e2c684")
    fall = np.interp(YY, [158, 166, 180, 205, 250], [4.4, 3.9, 3.3, 2.6, 2.0])
    v = fall + 1.0 * noise2(H, W, 3, 26, 74) + 0.5 * noise2(H, W, 2, 9, 75) + 1.0 * np.exp(-(((XX - sx) / 40) ** 2)) * np.clip((200 - YY) / 40, 0, 1)
    img[land] = g[clean(np.clip(np.floor(v), 0, 5).astype(int), land, 2)[land]]
    r = np.random.default_rng(76)
    for _ in range(34):  # hedges and small woods, each with a long shadow this way
        y = 161 + 46 * r.random() ** 1.6
        x, w = r.uniform(240, 420), 2 + (y - 158) * 0.17
        c0, half = road_at(y)
        if abs(x - c0) < half + w + 2:
            continue
        rag = noise2(H, W, 1.8, 2.2, int(y * 9))
        m = ((XX - x) / w) ** 2 + ((YY - y + w * 0.5) / (w * 0.7)) ** 2 + 0.4 * rag < 1
        img[m] = pbp.rgb("5a5f58" if y < 175 else "46524a")
        img[m & ~shift(m, 1, 0)] = pbp.rgb("d6b474" if y < 180 else "a99a62")
        img[(np.abs(XX - x - 1) < w * 0.8) & (YY >= y) & (YY < y + w * 0.5) & land] = pbp.rgb("56604f")
    c0, half = road_at(YY + 0.5)
    q = np.abs(XX + 0.5 - c0) / (half * (1 + 0.1 * noise2(H, W, 2, 5, 77)))
    m = land & (q < 1)
    e = hexes("8a6a5c a9826a c79c78 e2bb8a f6d79f")
    v = np.interp(YY, [160, 185, 215, 250], [4.0, 3.5, 2.9, 2.5]) + 0.6 * noise2(H, W, 2.4, 10, 78) - 0.7 * (q > 0.86) - 0.5 * (np.abs(q - 0.45) < 0.08) * (YY > 200)
    img[m] = e[clean(np.clip(np.floor(v), 0, 4).astype(int), m, 2)[m]]
    return img


def far_stream(c):
    """The far end of the stream in cell c. Every one of them comes nearer all the time and grows; others come over
    the last rise. Round shoulders, a head or a hat, and lamps: no upright line in it, which would be a spear."""
    out = np.zeros((H, W, 4), np.uint8)
    r = np.random.default_rng(83)
    coats = hexes("6a4c58 7a5a58 5a6078 86604e 5f6a52 85525a 565272 8a6f4e")
    skins, hats = hexes("d8a27c a8724e e4b48c 7c5240"), hexes("d9b468 5c4438 c9a05c 6e4a44 3e3444")
    folks = []
    for n in range(48):
        back = n / 47  # 0 is the first of them, 1 comes last
        folks.append((back, r.uniform(-0.8, 0.8), r.integers(8), r.integers(4), r.integers(5), r.random() < 0.5, r.integers(4), r.random() < 0.3))
    for back, side, coat, skin, hat, lamp, beat, small in folks[::-1]:
        q = 1.02 - back * 1.35 + 0.35 * c / (FAR_CELLS - 1)  # 0 on the rise, 1 where the middle people begin
        if q < 0:
            continue
        y = 161.2 + 11.6 * q**1.7
        c0, half = road_at(y)
        x = c0 + side * (half + 0.8)
        tall = 0.52 * (y - HOR) * (0.72 if small else 1.0)
        px, py = int(round(x)), int(round(y))
        coat, skin, hat = coats[coat], skins[skin], hats[hat]
        glow = pbp.rgb("ffd59a")
        dots = []
        if tall < 2.6:  # a dot with a bright shoulder
            dots = [(0, 0, coat), (1, 0, coat * 0.8), (0, 1, coat * 0.4 + glow * 0.6)]
        elif tall < 4.6:
            dots = [(0, 0, coat * 0.7), (1, 0, coat * 0.7), (0, 1, coat * 0.6 + glow * 0.4), (1, 1, coat), (0, 2, hat)]
        else:
            step = (c // 2 + beat) % 2
            dots = [(step, 0, coat * 0.55), (1, 1, coat * 0.7), (0, 1, coat * 0.7)]
            top = 4 if tall > 6 else 3
            for v in range(2, top + 1):
                dots += [(-1, v, coat * 0.5 + glow * 0.5), (0, v, coat), (1, v, coat * 0.85)]
            dots = [d for d in dots if not (d[1] == top and d[0] == -1)]
            dots += [(0, top + 1, skin), (1, top + 1, skin * 0.8), (0, top + 2, hat), (1, top + 2, hat * 0.85)]
            if beat % 2:
                dots += [(-1, top + 1.0, hat * 0.5 + glow * 0.5), (2, top + 1, hat)]
        for u, v, col in dots:
            out[py - int(v), px + u] = (*np.clip(col, 0, 255), 255)
        if lamp:
            a = ("ffe9a8", "ffc45c", "fff6d2", "ffb347")[(c // 2 + beat) % 4]
            u, v = (2 if side > 0 else -2, 2) if tall >= 4.6 else (1, 1)
            out[py - v, px + u] = (*pbp.rgb(a), 255)
            if tall >= 4.6:
                out[py - v + 1, px + u] = (*pbp.rgb("f0983c"), 255)
    return out


# ---------------------------------------------------------------- the leaves of the gate

ANGLES = [round(float(v), 1) for v in np.interp(np.linspace(0, 12, 24), range(13), [0, 3, 8, 15, 24, 34, 45, 56, 67, 78, 88, 96, 102])]
LAST = len(ANGLES) - 1


def leaf(f, side, deg):
    """One leaf, hinged at its jamb and swung toward us; side is -1 for the left one."""
    a = math.radians(deg)
    s = -side  # from its hinge the leaf runs toward the middle
    ca, sa = math.cos(a), math.sin(a)
    long, fat = HALF - 0.015, 0.2
    dx, dy = (XX + 0.5 - CX) / FOC, (HOR - YY - 0.5) / FOC

    def plane(off):
        """Where the sight line meets the leaf's inner (off 0) or outer face."""
        x0, z0 = side * HALF + s * sa * off, WALL + ca * off
        with np.errstate(divide="ignore", invalid="ignore"):
            r = (dx * z0 - x0) / (s * ca + dx * sa)
            z = z0 - r * sa
        return r, dy * z + EYE, z

    seen = side * -1 * (0 - side * HALF) * sa - 0  # the eye stands in the middle
    inside = (WALL * ca - HALF * sa) > 0  # which face we see
    # The free edge, a hand and a half thick
    tip = [(side * HALF + s * (long * ca + sa * o), WALL - long * sa + ca * o) for o in (0, fat)]
    xs = [CX + x * FOC / z for x, z in tip]
    lo, hi = sorted(xs)
    if hi - lo > 0.6:
        t = np.clip((XX + 0.5 - xs[0]) / (xs[1] - xs[0]), 0, 1)
        z = tip[0][1] + (tip[1][1] - tip[0][1]) * t
        h = dy * z + EYE
        m = (XX + 0.5 >= lo) & (XX + 0.5 < hi) & (h > 0.05) & (h < CROWN - 0.05)
        f.fill(m, "oak", 3.6 + 0.4 * noise2(H, W, 9, 2, 91) - 0.8 * (np.floor(h / 0.9) != np.floor((h + 0.03) / 0.9)), side * -0.5, ground=260)
        f.who[m] = 5
    r, h, z = plane(0 if inside else fat)
    top = SPRING + (CROWN - SPRING) * np.sqrt(np.clip(1 - ((HALF - r) / HALF) ** 2, 0, 1)) - 0.04
    m = (r >= 0.0) & (r < long) & (h > 0.05) & (h < top) & (z > 1)
    px = FOC / np.maximum(z, 1)
    board = np.floor(r / 0.355)
    g = np.random.default_rng(92 + (side > 0))
    tone = g.uniform(-0.55, 0.55, 40)[np.clip(board, 0, 39).astype(int)]
    grain = 0.55 * noise2(H, W, 26, 2.2, 93) + 0.3 * noise2(H, W, 9, 1.6, 94)
    squeeze = max(0.12, abs(ca if inside else 1) if deg < 60 else 0.3)
    v = 3.0 + tone + grain - 1.4 * ((r - board * 0.355) * px * squeeze < 1.0)
    f.fill(m, "oak", v, (s if inside else -s) * sa * 0.5, 0, ground=260)
    if inside:  # rails and a brace hold the boards together
        for y0 in (0.5, 2.35, 4.2):
            b = m & (h > y0) & (h < y0 + 0.34)
            f.fill(b, "oak", 3.7 + 0.3 * noise2(H, W, 2, 13, 95) + 0.6 * (h > y0 + 0.3) - 0.9 * (h < y0 + 0.05), 0, 0, ground=260)
            f.lev[m & (h <= y0) & (h > y0 - 0.09)] -= 1.2
        for y0 in (0.84, 2.69):
            line = y0 + (r / long) * 1.5
            b = m & (h > line - 0.17) & (h < line + 0.17) & (h > y0) & (h < y0 + 1.5)
            f.fill(b, "oak", 3.5 + 0.3 * noise2(H, W, 4, 8, 96) - 0.9 * (h < line - 0.12), 0, 0, ground=260)
        bar = m & (np.abs(r - long + 0.32) < 0.07) & (np.abs(h - 1.55) < 0.32)  # the ring to pull it by
        f.fill(bar, "ironband", 3.6, ground=260)
    for y0 in (0.62, 2.47, 4.32) if inside else (0.5, 1.7, 2.9, 4.1):
        b = m & (np.abs(h - y0 - 0.05) < 0.085) & (r < long * 0.86)
        f.fill(b, "ironband", 3.1 + 0.5 * (h > y0 + 0.08), 0, -0.2, ground=260)
        nail = b & (np.abs(r / 0.355 - board - 0.5) * px * 0.355 < 1.0) & (np.abs(h - y0 - 0.05) * px < 1.2)
        f.lev[nail] += 1.6
    for q in (0.03, long - 0.06):
        f.lev[m & (np.abs(r - q) * px < 1.2)] += 0.5
    f.who[m] = 5
    return m, seen


def leaves_cell(i):
    """Both leaves at one step of their swing, dark on this side, with the morning on their edges."""
    f = Art()
    deg = ANGLES[i]
    for side in (-1, 1):
        leaf(f, side, deg)
    k = openness(i)
    extra = np.zeros((H, W))
    if i:
        inside = f.dye >= 0
        extra += 0.10 * k
        left, right = shift(inside, 0, 1), shift(inside, 0, -1)
        far = inside & np.where(XX < CX, ~right, ~left)
        extra += 1.3 * far + 0.5 * (inside & np.where(XX < CX, shift(~inside, 0, -2), shift(~inside, 0, 2)))
        if WALL * math.cos(math.radians(deg)) < HALF * math.sin(math.radians(deg)):  # now we see the outer face, in the sun
            extra += np.where(inside, 0.62 + 0.18 * noise2(H, W, 8, 14, 97) - 0.0016 * np.abs(XX - CX), 0)
    mood = blend_mood(k)
    pic = f.render(mood, [TORCH], 1, extra=extra)
    if i == 0:  # morning is already waiting behind the boards
        gap = (np.abs(XX - CX + 0.5) < 1) & (YY > 47) & (YY < 257)
        pic[gap, :3], pic[gap, 3] = pbp.rgb("e8a868"), 255
        pic[gap & (noise2(H, W, 6, 2, 98) < -0.35), :3] = pbp.rgb("8a5a50")
        foot = (YY >= 256) & (YY < 258) & (np.abs(XX - CX) < 101)
        pic[foot, :3], pic[foot, 3] = pbp.rgb("c4865c"), 255
        pic[foot & (noise2(H, W, 2, 7, 99) < 0.0), :3] = pbp.rgb("553a48")
    return pic


def openness(i):
    """How much of the morning is in the street at this step, 0 to 1."""
    return round(math.sin(math.radians(min(90, ANGLES[i] * 90 / 102))) ** 1.15, 3)


def blend_mood(k):
    m = Mood.__new__(Mood)
    for q in vars(DAWN):
        a, b = getattr(NIGHT, q), getattr(DAWN, q)
        setattr(m, q, tuple(np.array(a) * (1 - k) + np.array(b) * k) if isinstance(a, tuple) else a * (1 - k) + b * k)
    return m


def morning(i):
    """How much sun falls on every spot of the city side when the leaves stand at step i."""
    if i == 0:
        return np.zeros((H, W))
    a = math.radians(ANGLES[i])
    k = openness(i)
    z = EYE * FOC / np.maximum(1, YY + 0.5 - HOR)
    x = (XX + 0.5 - CX) * z / FOC
    gap, tip = HALF * (1 - math.cos(a)), WALL - HALF * math.sin(a)
    if ANGLES[i] >= 90:
        gap, tip = HALF, WALL
    slant = 0.045  # the sun stands a little to the left
    at = x - (tip - z) * slant
    soft = 0.10 + 0.05 * np.clip(tip - z, 0, 9)
    rag = 0.10 * noise2(H, W, 3, 14, 101) + 0.05 * noise2(H, W, 2, 5, 102)
    pool = np.clip((gap - np.abs(at) + rag) / soft + 0.5, 0, 1) * (z < tip + 0.3)
    way = np.clip((gap * 1.25 - np.abs(x) + rag) / 0.3 + 0.5, 0, 1) * (z >= tip + 0.3)
    ground = np.maximum(pool, way) * np.interp(z, [5.5, 8, 11, 14.5], [0.72, 0.98, 1.3, 1.6])
    out = np.where(YY >= row_of(WALL + THICK), ground + 0.12 * k, 0.10 * k)
    # The sides of the gateway, and what comes back from the street to the wall beside it
    near = np.hypot((XX - CX) / 150, (YY - 210) / 120)
    back = 0.34 * k * np.clip(1.5 - near, 0, 1)
    return np.where(YY < row_of(WALL + THICK), out + back, out)


def city_pictures(f):
    """Dark, open without sun on the street, and the lit street for every step of the leaves."""
    inside = arch(WALL) & (YY < row_of(WALL + THICK) + 17) & ~arch(WALL + THICK)
    z = np.clip(FOC * HALF / np.maximum(1, np.abs(XX + 0.5 - CX)), WALL, WALL + THICK)
    pics = []
    for i in range(len(ANGLES)):
        k = openness(i)
        extra = morning(i)
        side = inside & (f.gy == 250)
        extra = np.where(side, k * (0.35 + 0.42 * (z - WALL) / THICK + 0.2 * noise2(H, W, 5, 9, 103)), extra)
        p = f.render(blend_mood(k), [TORCH], 1, extra=extra)
        h = heaven(True) * (1 - k) + heaven(False) * k
        sky = f.keep == 9
        p[sky, :3] = h[sky]
        p[f.dye < 0] = 0
        pics.append(p)
    return pics


# ---------------------------------------------------------------- the people on the road

STRIDE = 0.2  # metres a cell


def horse_front(f, dye, mane, beat, cloth):
    """A horse that comes toward us, its head a little to one side."""
    f.cast(0, 0, 15, 3)
    lift = [(0, 0), (4, -1.4), (0, 0), (-1.4, 4)][beat % 4]
    for x, q, tone in ((-7, 1, -1.2), (7, 0, -1.2)):
        f.limb([(x, -40, 5), (x, -20, 3), (x, -8 - lift[q], 2.2)], dye, tone)
    f.oval(0, -49, 14.6, 16, dye, -0.5, soft=4)
    f.poly([(-14, -56), (-9, -65), (9, -65), (14, -56), (15, -44), (-15, -44)], cloth, 0.1, soft=3)
    f.poly([(-7, -64), (0, -69), (7, -64), (6, -59), (-6, -59)], "leather", 0.2, soft=2)
    f.poly([(-12, -52), (-7, -60), (6, -60), (12, -52), (12, -40), (6, -33), (-6, -33), (-12, -40)], dye, 0.3, soft=4)
    f.line([(0, -46), (0, -35)], -0.9)
    for x, q in ((-7.4, 0), (7.4, 1)):
        f.limb([(x, -39, 4.6), (x * 1.02, -21 - lift[q], 3.2), (x, -6 - lift[q], 2.4)], dye, 0.1)
        f.limb([(x, -3.4 - lift[q], 2.4), (x, -1.6 - lift[q], 2.9)], mane, 0.3)
    bob = -0.8 if beat % 2 else 0
    f.poly([(-7, -52), (-5, -72 + bob), (3, -78 + bob), (8, -70 + bob), (8, -52)], dye, 0.2, soft=3)
    f.limb([(-4, -78 + bob, 2.4), (-6, -64, 2.6), (-7, -54, 1.8)], mane, 0)
    y = -74 + bob
    for q in (-1, 1):
        f.poly([(2 + q * 3, y - 5), (2 + q * 5.4, y - 13), (2 + q * 0.8, y - 7)], dye, 0.4, smooth=False, soft=1)
    f.poly([(-2.6, y - 6), (6.6, y - 6), (7.4, y + 2), (5.4, y + 13), (4.6, y + 18), (0, y + 18), (-1.2, y + 13), (-3.4, y + 2)], dye, 0.6, soft=2.4)
    f.poly([(0.6, y - 5), (3.4, y - 5), (3, y + 10), (1, y + 10)], "cream", 0.2, soft=1.4)
    f.limb([(-0.6, y + 14.6, 1.8), (4.6, y + 14.6, 1.8)], mane, 0.6)
    for q in (-3, 7):
        f.dot(q, y, "1a1420")
        f.dot(q, y + 1, "1a1420")
    for q in (0, 4):
        f.dot(q, y + 15, "2a1c20")
    f.ink([(-2, y + 9), (6, y + 9)], "leather", 0)
    f.poly([(-0.6, y - 7), (5, y - 7), (3, y - 1)], mane, 0.2, smooth=False, soft=1)


def banner(f, x, y, dye, trim, sway):
    """A long cloth on a pole, with a plain border and nothing on it."""
    f.limb([(x, y + 30, 1), (x + 0.6, y - 62, 0.9)], "wood", 0.2)
    f.limb([(x - 1, y - 60, 0.8), (x + 20, y - 61, 0.8)], "wood", 0.4)
    m = f.poly([(x + 2, y - 60), (x + 19, y - 61), (x + 20 + sway, y - 44), (x + 18 + sway * 1.8, y - 26), (x + 11 + sway * 1.4, y - 21), (x + 3 + sway * 1.6, y - 27), (x + 2.6 + sway * 0.6, y - 44)], dye, 0.4, smooth=False, soft=3)
    f.line([(x + 7, y - 58), (x + 8 + sway * 1.3, y - 27)], -0.8, m)
    f.line([(x + 14, y - 58), (x + 14 + sway * 1.4, y - 26)], -0.8, m)
    f.line([(x + 10, y - 58), (x + 11 + sway * 1.3, y - 25)], 0.8, m)
    f.ink([(x + 3 + sway * 1.5, y - 29), (x + 11 + sway * 1.4, y - 23), (x + 18 + sway * 1.8, y - 28)], trim, 0.6)


# Metres to the side, metres behind the first, who, which way they half turn, cells in a double step, start of the step, what they carry
def cast_list():
    c = []

    def one(x, back, kind, way, beat, phase, thing=None, scale=1.0, **k):
        c.append(dict(x=x, back=back, kind=kind, way=way, beat=beat, phase=phase, thing=thing, scale=scale, k=k))

    one(-0.55, 0.0, "brim", 1, 4, 0, "basket", skin="ruddy", hair="ginger", style="bun", top="cream", skirt="moss", vest="teal", apron="cream", shoes="ruddy", gear="round", gear_dye="straw", band="wine", r=11.4, near=(-6, -19), far=(9, -20), far_front=True, mouth=True)
    one(0.75, 0.7, "dwarf", -1, 4, 1, "polelamp", skin="ruddy", hair="silver", beard="silver", beardlong=6, top="wine", low="slate", vest="leather", belt="leather", gear="cap", gear_dye="umber", band="ochre", far=(14, -30), far_front=True)
    one(-1.75, 1.3, "elf", 1, 6, 2, "lamp", skin="fair", hair="blond", style="long", top="elfblue", coat=True, hem=-10, low="slate", belt="straw", near=(-12, -33))
    one(1.95, 1.7, "human", -1, 6, 4, "satchel", skin="tan", hair="dark", top="post", coat=True, hem=-26, low="slate", belt="leather", near=(-9, -36), gear="felt", gear_dye="umber", band="straw", r=10.4, mouth=True)
    one(-0.95, 2.5, "brim", -1, 4, 2, "lamp", skin="tan", hair="dark", top="gold", low="pine", vest="umber", shoes="tan", gear="tall", gear_dye="wine", band="straw", r=9.4, near=(-9, -21))
    one(0.30, 2.6, "human", 1, 6, 1, "rein", skin="brown", hair="crow", top="bluecloth", low="umber", vest="leather", scarf="red", belt="leather", near=(-9, -35), far=(13, -46), far_front=True)
    one(1.02, 3.3, "horse", 1, 4, 0, None, dye="horsegrey", mane="mane", cloth="wine")
    one(-2.35, 3.0, "human", 1, 6, 3, "bread", skin="olive", hair="chestnut", style="plait", top="rose", skirt="plum", apron="cream", near=(-3, -45), far=(9, -45), far_front=True)
    one(-1.42, 3.7, "child", 1, 4, 1, None, skin="tan", hair="ginger", top="green", low="umber", shoes="tan", gear="flat", gear_dye="straw", band="red", r=9.4, near=(-8, -30), mouth=True)
    one(2.15, 3.9, "dwarf", 1, 4, 3, "crate", skin="fair", hair="ginger", style="plait", beard=None, top="green", skirt="umber", belt="leather", vest="gold", near=(-7, -23), far=(9, -23), far_front=True)
    one(-0.35, 4.4, "elf", -1, 6, 5, "banner-green", skin="fair", hair="dark", style="long", top="elfgreen", skirt="elfgreen", hem=-3, near=(-6, -44))
    one(1.75, 5.2, "human", -1, 6, 0, "banner-gold", skin="deep", hair="crow", top="linen", low="umber", vest="wine", belt="leather", near=(-8, -44))
    one(-1.9, 5.4, "dwarf", 1, 4, 2, "lamp", skin="tan", hair="dark", beard="dark", beardlong=4, top="rust", low="umber", vest="slate", gear="cap", gear_dye="slate", band="wool", near=(-12, -26))
    one(0.45, 5.9, "brim", 1, 4, 3, "basket", skin="brown", hair="crow", style="bun", top="cream", skirt="rust", vest="plum", shoes="brown", gear="flat", gear_dye="cream", band="wine", r=10.6, near=(-6, -19), far=(9, -20), far_front=True)
    one(-2.6, 4.6, "human", 1, 6, 2, "polelamp", skin="deep", hair="silver", top="moss", low="umber", vest="umber", scarf="ochre", far=(13, -44), far_front=True)
    one(2.65, 3.1, "child", -1, 4, 2, None, skin="fair", hair="dark", style="plait", top="wine", skirt="slate", shoes="umber", near=(-9, -31))
    one(2.6, 5.0, "human", 1, 6, 5, "bread", skin="ruddy", hair="silver", beard="silver", beardlong=3, top="bluecloth", low="slate", vest="moss", gear="felt", gear_dye="straw", band="green", r=10.8, near=(-3, -45), far=(9, -45), far_front=True)
    one(-2.65, 6.1, "elf", -1, 6, 4, "lamp", skin="tan", hair="chestnut", style="long", top="ochre", coat=True, hem=-10, low="umber", belt="wine", near=(-12, -33))
    one(2.55, 6.4, "dwarf", -1, 4, 0, "polelamp", skin="brown", hair="crow", beard="crow", beardlong=5, top="teal", low="umber", vest="leather", gear="cap", gear_dye="wine", band="straw", far=(13, -30), far_front=True)
    r = np.random.default_rng(111)
    tops = ["linen", "wine", "moss", "slate", "ochre", "rust", "teal", "plum", "bluecloth", "rose", "green", "gold", "elfblue", "elfgreen", "grey"]
    back = 7.0
    n = 0
    while back < 72:
        kind = str(r.choice(["human", "human", "brim", "brim", "dwarf", "dwarf", "elf", "elf", "child", "horse"]))
        if kind == "horse" and n % 4:
            kind = "human"
        way = int(r.choice([-1, 1]))
        x = float(r.uniform(-2.1, 2.1))
        thing = [None, "lamp", "satchel", "lamp", "basket", "banner", None, "polelamp", "crate", "lamp"][n % 10]
        if back > 16 and thing in ("banner", "polelamp"):  # so far off a pole is a spear
            thing = "lamp"
        gap = back > 14 and n % 5 in (1, 3)  # far off the road shows between them
        if kind == "horse" and gap:
            r.random(2)  # the dice the horse would have used
        elif kind == "horse":
            one(x, back, kind, way, 4, n, None, dye=str(r.choice(["bay", "umber", "horsegrey", "wool"])), mane="mane", cloth=str(r.choice(["moss", "bluecloth", "ochre"])))
        else:
            k = dict(skin=str(r.choice(["fair", "tan", "brown", "ruddy", "olive", "deep"])), hair=str(r.choice(["dark", "chestnut", "silver", "blond", "ginger", "crow"])), top=str(r.choice(tops)), low=str(r.choice(["umber", "slate", "moss", "crow"])))
            if kind == "dwarf" and r.random() < 0.7:
                k.update(beard=k["hair"], beardlong=float(r.uniform(2, 7)), gear="cap", gear_dye=str(r.choice(["umber", "slate", "leather"])))
            if kind in ("brim", "child"):
                k.update(gear=str(r.choice(["round", "flat", "tall", "felt"])), gear_dye=str(r.choice(["straw", "straw", "umber", "wine", "cream", "moss"])), r=float(r.uniform(9.4, 11.4)), shoes=k["skin"] if k["skin"] in ("fair", "tan", "brown", "ruddy") else "leather")
            if kind == "elf":
                k.update(style=str(r.choice(["long", "plait"])), coat=True, hem=-9, skin=str(r.choice(["fair", "fair", "tan"])))
            if r.random() < 0.35 and kind != "elf":
                k.update(skirt=str(r.choice(tops)), beard=None)
            if thing in ("lamp",):
                k.update(near=(-9, -KIN[kind]["hip"] - 9))
            elif thing in ("basket", "crate"):
                k.update(near=(-6, -KIN[kind]["hip"] - 7), far=(9, -KIN[kind]["hip"] - 7), far_front=True)
            tall = float(r.uniform(0.93, 1.05))
            if not gap:
                one(x, back, kind, way, 6 if kind in ("human", "elf") else 4, n, thing, tall, **k)
        back += float(r.uniform(0.3, 0.75)) * (1 + back / 34)
        n += 1
    return c


FIRST = 16.4  # metres from us, where the first of them is in cell 0
CELLS = 44


def place(p, cell):
    """Distance and side of somebody in this cell."""
    z = FIRST + p["back"] - STRIDE * cell
    y = row_of(z)
    fan = 1 + 0.20 * max(0.0, WALL - z)
    c0, half = road_at(y)
    x = c0 + p["x"] / 2.4 * min(2.4 * fan * FOC / z, half * 0.95 + 1.5)
    return z, x, y


def walker(f, p, cell):
    """Somebody on the way toward us. The foot on the ground stays on its spot; the other one swings."""
    z, x, y = place(p, cell)
    s = size(z) * p["scale"]
    f.tag += 1
    f.at(x, y, p["way"], s)
    beat, i = p["beat"], (cell + p["phase"]) % p["beat"]
    if p["kind"] == "horse":
        horse_front(f, beat=i, **p["k"])
        return
    half = beat / 2

    def foot(q):
        q %= beat
        if q < half:  # on the ground, left behind as the body goes on
            return (half / 2 - q) * STRIDE, 0.0
        t = (q - half + 0.5) / half
        return (t * 2 - 1) * half / 2 * STRIDE, 3.4 * math.sin(math.pi * t)

    lifts = []
    for q in (i, i + half):
        dz, up = foot(q)
        lifts.append(up - (row_of(z - dz) - y) / s)
    swing = math.cos(2 * math.pi * i / beat)
    bob = 0.0 if abs(swing) > 0.6 else -0.9
    k = dict(p["k"])
    n = KIN[p["kind"]]
    k.setdefault("near", (-n["bs"] * 1.05, -n["hip"] + 7 + 2 * swing))
    k.setdefault("far", (n["bs"] * 0.95, -n["hip"] + 7 - 2 * swing))
    k["bow"] = k.get("bow", 0) + bob
    k["lean"] = k.get("lean", 0) + 0.5 * swing
    hand, hand2 = k["near"], k["far"]
    t = p["thing"]
    if t and t.startswith("banner"):
        dye, trim = {"banner-green": ("elfgreen", "cream"), "banner-gold": ("gold", "red")}.get(t, (("bluecloth", "cream"), ("rose", "gold"), ("cream", "wine"))[int(p["back"] * 10) % 3])
        banner(f, hand[0], hand[1] if p["kind"] in ("human", "elf") else -30, dye, trim, 1.6 * math.sin(cell * 0.9 + p["phase"]))
    folk(f, p["kind"], "q", step=(0.5, -0.5), lift=tuple(lifts), toe=0.35, **k)
    if t == "basket":
        yb = hand[1] - 1
        f.poly([(-8, yb - 5), (11, yb - 5), (9, yb + 3), (-6, yb + 3)], "straw", -0.4, smooth=False, soft=2)
        for q, d in ((-5, "bread"), (0, "bread"), (5, "apple"), (8, "bread")):
            f.oval(q, yb - 6, 3.4, 2.6, d, 0.5, soft=1.2)
    elif t == "bread":
        f.poly([(-7, -48), (13, -48), (11, -43), (-5, -43)], "straw", -0.3, smooth=False)
        for q in (-3, 3, 9):
            f.oval(q, -50, 4, 2.8, "bread", 0.5, soft=1.2)
    elif t == "crate":
        yb = hand[1]
        f.poly([(-9, yb - 9), (12, yb - 9), (12, yb + 3), (-9, yb + 3)], "wood", 0.4, smooth=False, soft=1.6)
        f.line([(-8, yb - 3), (11, yb - 3)], -1)
        for q in (-5, 1, 7):
            f.oval(q, yb - 10, 3, 2.4, ("cabbage", "apple", "bread")[(q + 5) // 6], 0.4, soft=1)
    elif t == "satchel":
        f.limb([(7, -n["sh"] + 2, 1), (-6, -n["hip"] - 1, 1)], "leather", 0.2)
        f.poly([(-13, -n["hip"] - 3), (-1, -n["hip"] - 3), (-2, -n["hip"] + 9), (-13, -n["hip"] + 8)], "leather", 0.6, smooth=False, soft=1.6)
        f.line([(-12, -n["hip"] + 2), (-2, -n["hip"] + 2)], -1)
    elif t == "lamp":
        lantern(f, hand[0], hand[1] + 2, 1.5 if s > 0.45 else 2.0)
    elif t == "polelamp":
        x0, y0 = (hand2 if "far" in p["k"] else hand)
        f.limb([(x0, 0, 0.9), (x0, y0 - 38, 0.9)], "wood", 0.3)
        f.limb([(x0, y0 - 37, 0.7), (x0 + 7, y0 - 38, 0.7)], "wood", 0.3)
        lantern(f, x0 + 7, y0 - 36 + 0.6 * swing, 1.7)


def crowd_cell(people, cell, box):
    """One moment of the stream, those behind first, with their shadows on the road."""
    f = Art(*box)
    order = sorted(people, key=lambda p: -p["back"])
    for p in order:
        walker(f, p, cell)
    lamps = []
    for p in order:
        if p["thing"] in ("lamp", "polelamp"):
            z, x, y = place(p, cell)
            s = size(z) * p["scale"]
            hx, hy = p["k"].get("near", (0, 0)) if p["thing"] == "lamp" else (p["k"].get("far", (6, 0))[0] + 7, p["k"].get("far", (0, -26))[1] - 34)
            lamps.append(Lamp(x + hx * s * p["way"], y + (hy + 5) * s, y + 1, 13 * s + 3, 0.5, 1))
    rim = f.rim(1.0, 0.75, 1.0)
    pic = f.render(CROWD, lamps[-7:], 1, extra=rim * 1.15 + 0.10)
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    dark = np.zeros((f.h, f.w), bool)
    for p in order:  # the sun is low behind them: long shadows toward us
        z, x, y = place(p, cell)
        n = KIN.get(p["kind"], dict(head=70, bs=14))
        tall = (n["head"] + 6) / 76 * 1.72 * p["scale"]
        wide = n["bs"] / 76 * 1.72 * 0.85
        gz = EYE * FOC / np.maximum(1, yy + f.y0 + 0.5 - HOR)
        gx = (xx + f.x0 + 0.5 - road_at(yy + f.y0 + 0.5)[0]) * gz / FOC
        x0 = (x - road_at(y)[0]) * z / FOC
        t = z - gz
        long = tall * 2.3
        w = wide * np.where(t < long * 0.8, 1.0, 0.62) * (0.85 + 0.15 * np.cos(t * 5 + p["phase"]))
        dark |= (t > -0.08) & (t < long) & (np.abs(gx - x0 - t * 0.045) < w)
    dark &= pic[..., 3] == 0
    pic[dark] = (58, 34, 62, 118)
    return pic


# ---------------------------------------------------------------- those who wait


def watchers():
    """People of Highsill between us and the gate, from behind: where, how large, and what they do."""
    def plain(kind, view="back", more=None, **k):
        def fn(f, i):
            folk(f, kind, view, shadow=False, **k)
            if more:
                more(f)

        return fn

    def locks(x=0.0, y=-69.0, w=4.4, n=4, down=5.0):
        """Hair, combed from the crown: a few darker and a few brighter threads."""
        def fn(f):
            for q in range(n):
                u = (q + 0.5) / n * 2 - 1
                f.line([(x + u * w * 0.25, y - 5), (x + u * w * 0.9, y - 1), (x + u * w * 0.8, y + down)], -0.9 if q % 2 else 0.8)
        return fn

    def cloak(f):
        """The watch's short cape and its folds."""
        m = f.poly([(-3, -63), (4, -63), (9.4, -57), (12, -40), (5, -36.5), (-4, -36), (-12, -40), (-9.4, -57)], "slate", 0.5, soft=2.6)
        for a, b in ((-5, -8), (-2, -3), (2, 3.4), (5, 8.4)):
            f.line([(a, -58), (b, -38)], -0.9 if a in (-5, 2) else 0.7, m)
        f.limb([(-4, -62, 1.8), (4.6, -62, 1.8)], "slate", 0.9)

    def kerchief(f):
        """Folds in the cloth on her hair, its knot and two ends."""
        f.line([(-4, -73), (0, -65), (0.6, -61)], -0.9)
        f.line([(5, -73), (2, -65)], -0.9)
        f.line([(-1, -75), (1, -67)], 0.7)
        f.oval(0.6, -61, 2, 1.6, "linen", 0.4)
        f.poly([(0, -61), (-4, -53), (-1, -52), (1, -60)], "linen", 0.2, smooth=False, soft=1)
        f.poly([(1, -61), (4.4, -54), (6, -55), (2, -61)], "linen", -0.2, smooth=False, soft=1)
        f.limb([(-9, -57, 1.0), (-3, -61, 1.0)], "umber", 0.8)

    def straps(f):
        """An apron tied behind."""
        f.ink([(-6, -60), (4, -40)], "cream", 0.9)
        f.ink([(6, -60), (-4, -40)], "cream", 0.9)
        f.ink([(-6.4, -38), (6.4, -38)], "cream", 0.9)
        for q in (-1, 1):
            f.poly([(0, -38), (q * 5, -41), (q * 5, -36)], "cream", 0.7, smooth=False, soft=1)
        locks(0, -69, 4.4, 5)(f)

    def shawl(f, i):
        """An old woman who lifts a hand to her mouth."""
        folk(f, "human", "r", shadow=False, skin="fair", hair="silver", style="bun", bend=(-1, 1), top="plum", skirt="slate", near=(None, (5.8, -59), (5.4, -64))[i], look=0.6, bow=1.4)
        m = f.poly([(-10, -58), (-4, -63), (4, -63), (10, -57), (10, -44), (2, -34), (-7, -42)], "grey", 0.2, soft=2.6)
        f.line([(-6, -56), (0, -38)], -0.9, m)
        f.line([(6, -57), (2, -38)], -0.8, m)
        for q in range(-6, 8, 2):  # the fringe
            f.ink([(q * 1.05 + 0.5, -45 + (8 - abs(q - 1)) * 1.1), (q * 1.05 + 0.7, -42 + (8 - abs(q - 1)) * 1.1)], "grey", 0.6)
        f.line([(-8, -50), (-1, -38), (3, -37), (9, -48)], 0.8, m)
        for a, b in ((-3, -2), (0.6, 0.8), (3.4, 2.4)):
            f.line([(a, -73), (b, -69.5)], -0.9)

    def hatman(f, i):
        """A man who takes his hat off, and then holds it up."""
        folk(f, "human", "back", shadow=False, skin="tan", hair="dark", top="umber", low="crow", vest="leather", belt="leather", gear="felt" if i == 0 else "none", gear_dye="slate", band="wine", r=10.6,
             near=(None, (13, -66), (15.5, -83))[i], bow=(0.6, 0, -0.8)[i], held=(None if i == 0 else pbp.in_hand("felt", "slate", "wine", 18, 10.6), None))
        if i:
            locks(0, -69 - 0.8 * (i == 2), 4.4, 5)(f)
        if i == 2:  # the hand on the brim, the cuff and the folds of the sleeve
            f.oval(15.4, -83.6, 2.7, 2.5, "tan", 0.4, soft=1.2)
            f.line([(14, -84.6), (14.4, -82)], -1)
            f.line([(12.6, -79), (17, -78.4)], -1.2)
            f.line([(11, -66), (14.6, -68.6)], -1)
            f.line([(9.6, -62), (13.6, -65)], -0.8)
        f.line([(-6, -56), (-7, -40)], -0.8)
        f.line([(5, -56), (6, -40)], 0.7)

    def shoulders(f, i):
        """A child up on her father's shoulders; at the end both arms are in the air."""
        folk(f, "human", "back", shadow=False, skin="brown", hair="crow", top="moss", low="umber", near=(6, -56), far=(-6, -56))
        f.at(f.dx + f.x0, f.dy + f.y0 - 52 * f.size, f.dir, f.size * 0.92)
        for q in (-1, 1):
            f.limb([(q * 4, -15, 2.4), (q * 7, -9, 2.2), (q * 6.6, -1, 1.7)], "wine", 0)
        up = ((9, -24), (12, -44), (10, -50))[i]
        folk(f, "child", "back", shadow=False, skin="brown", hair="crow", style="plait", top="ochre", low="wine", near=up, far=(-up[0], up[1] + 1), step=(5, -5), lift=(16, 16), shoes="brown")
        locks(0, -39.4, 4.2, 4, 3.5)(f)

    def child(f, i):
        """A small one on tiptoe."""
        folk(f, "child", "back", shadow=False, skin="fair", hair="blond", top="bluecloth", low="umber", near=(None, (8, -30), (7, -46))[i], drop=(0, -1, -3)[i])
        locks(0, -39.4 + (0, -1, -3)[i], 4.2, 5, 3.5)(f)

    return [
        ("watchman", 22, 366, 1.62, 1, plain("human", "r", cloak, skin="fair", hair="dark", top="slate", coat=True, hem=-14, low="crow", gear="felt", gear_dye="umber", band="leather", r=11)),
        ("father", 104, 384, 1.70, 1, shoulders),
        ("shawl", 160, 420, 1.92, 1, shawl),
        ("neighbour", 62, 428, 2.0, 1, plain("human", "r", kerchief, skin="tan", hair="chestnut", style="plait", top="rust", skirt="umber", gear="scarf", gear_dye="linen")),
        ("small", 232, 362, 1.55, 1, child),
        ("hat", 500, 398, 1.78, 1, hatman),
        ("tall", 612, 384, 1.75, -1, plain("human", "r", locks(), skin="deep", hair="crow", top="teal", coat=True, hem=-20, low="umber", scarf="wool")),
        ("baker", 560, 432, 2.05, -1, plain("human", "r", straps, skin="fair", hair="ginger", style="bun", top="cream", skirt="slate", near=None)),
        ("boy", 452, 372, 1.6, -1, plain("child", "r", skin="tan", hair="dark", top="moss", low="crow", gear="cap", gear_dye="leather")),
    ]


ACTS = {"shawl": (1.4, [[0.0, 0], [2.6, 1], [3.1, 2]]), "hat": (1.4, [[0.0, 0], [4.6, 1], [5.1, 2]]), "father": (1.4, [[0.0, 0], [3.7, 1], [4.0, 2]]), "small": (1.4, [[0.0, 0], [2.2, 1], [2.6, 2]])}


def front(state):
    """Everybody who waits, in one picture; state gives the cell of those who move."""
    f = Art()
    for name, x, y, s, way, fn in sorted(watchers(), key=lambda w: w[2]):
        f.tag += 1
        f.at(x, y, way, s)
        fn(f, state.get(name, 0))
    dark = f.render(FRONT_NIGHT, [TORCH], 1)
    toward = np.clip(1.15 - np.abs(XX - CX) / 420, 0.4, 1)
    left, right = f.rim(1, 0, 0), f.rim(0, 1, 0)
    side = np.where(XX < CX, np.maximum(right, 0.35 * left), np.maximum(left, 0.35 * right))
    wide = np.where(XX < CX, shift(right, 0, -1), shift(left, 0, 1)) * (f.who > 0)
    light = f.render(FRONT_DAWN, [], 1, extra=(np.maximum(side, 0.8 * f.rim(0, 0, 1)) * 1.5 + 0.45 * wide + 0.04) * toward)
    return dark, light


def build(quick=False):
    f = city()
    o = dict(city=city_pictures(f), view=outside(), far=[far_stream(k) for k in range(FAR_CELLS)], leaves=[leaves_cell(i) for i in range(len(ANGLES))])
    people = cast_list()
    o["near"] = [p for p in people if p["back"] < 6.5]
    o["middle"] = [p for p in people if p["back"] >= 6.5]
    o["quick"] = quick
    return o


NEAR_BOX, MID_BOX = (150, 116, 360, 244), (240, 130, 180, 120)


def moment(o, i, cell, state, k=None):
    """A still for a look: leaves at step i, the crowd in this cell."""
    pic = o["view"].copy()
    over(pic, o["far"][cell or 0])
    if cell is not None:
        over(pic, crowd_cell(o["middle"], cell, MID_BOX), *MID_BOX[:2])
    over(pic, o["city"][i])
    if cell is not None and ANGLES[i] > 70:
        over(pic, o["leaves"][i])
        over(pic, crowd_cell(o["near"], cell, NEAR_BOX), *NEAR_BOX[:2])
    else:
        over(pic, o["leaves"][i])
    dark, light = front(state)
    k = openness(i) if k is None else k
    a = dark.astype(float) * (1 - k) + light.astype(float) * k
    over(pic, a)
    return np.round(pic).astype(np.uint8)


FPS_WALK = 6
SHOT = dict(length=8.0, leaves=[0.35, 3.0], walk_from=0.7)


def grid(cells, wide):
    rows = [cells[i : i + wide] for i in range(0, len(cells), wide)]
    rows[-1] = rows[-1] + [np.zeros_like(cells[0])] * (wide - len(rows[-1]))
    return np.vstack([np.hstack(q) for q in rows])


STREET = 241  # the row where the lit street begins
LEAF_BOX = (150, 0, 360, 310)


def write_still(o):
    x, y, w, h = LEAF_BOX
    view = o["view"][46:256, 236:426]
    save("gates-view.png", view)
    save("gates-far.png", grid([p[150:182, 280:400] for p in o["far"]], 8))
    shut, opened = o["city"][0].copy(), o["city"][LAST].copy()
    shut[STREET:], opened[STREET:] = 0, 0
    save("gates-wall-shut.png", shut)
    save("gates-wall-open.png", opened)
    save("gates-street.png", np.vstack([p[STREET:] for p in o["city"]]))
    save("gates-leaves.png", grid([p[y : y + h, x : x + w] for p in o["leaves"]], 6))
    # The people who wait: three cells for each of those who move, everybody at rest in one picture.
    both = [front({}), *[front({n: i}) for n in ACTS for i in (1, 2)]]
    save("gates-front.png", np.vstack([p[200:] for p in both[0]]))
    acts = []
    for q, n in enumerate(ACTS):
        a, b = both[1 + 2 * q], both[2 + 2 * q]
        diff = np.any([(p[c] != both[0][c]).any(2) for p in (a, b) for c in (0, 1)], 0)
        ys, xs = np.nonzero(diff)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        rows = []
        for c in (0, 1):
            rows.append(np.hstack([p[c][y0:y1, x0:x1] for p in (both[0], a, b)]))
        save(f"gates-front-{n}.png", np.vstack(rows))
        acts.append(dict(name=n, file=f"gates-front-{n}.png", cell=[x1 - x0, y1 - y0], cells=3, rows=["dark", "lit"], at=[x0, y0], when=ACTS[n][1]))
    data = dict(
        size=[W, H],
        order=["view", "far", "middle", "wall", "street", "near while the leaves stand at less than 70 degrees", "leaves", "near from then on", "front"],
        note="k is how much morning is in the street at this step of the leaves (list openness). wall and front are blended from shut to open by k, the front row by row: dark * (1 - k) + lit * k. street and leaves have a cell for each step. "
        "compose(t) in art-source/film/paint_gates.py does all of this from the files.",
        angles=ANGLES,
        openness=[openness(i) for i in range(LAST + 1)],
        view=dict(file="gates-view.png", at=[236, 46]),
        far=dict(file="gates-far.png", cell=[120, 32], cells=FAR_CELLS, columns=8, at=[280, 150], fps=6, note="plays once from t = 0; they come nearer in every cell"),
        middle=dict(file="gates-middle.png", cell=[MID_BOX[2], MID_BOX[3]], cells=CELLS, columns=11, at=list(MID_BOX[:2]), fps=FPS_WALK, note="plays once with near, the same cell number"),
        near=dict(file="gates-near.png", cell=[NEAR_BOX[2], NEAR_BOX[3]], cells=CELLS, columns=6, at=list(NEAR_BOX[:2]), fps=FPS_WALK, note="plays once; every person has a step of 4 or 6 cells, each begins at another moment; the walk goes on to the last cell, so cut or fade before it stops"),
        wall=dict(shut="gates-wall-shut.png", open="gates-wall-open.png", at=[0, 0]),
        street=dict(file="gates-street.png", cell=[W, H - STREET], cells=LAST + 1, columns=1, at=[0, STREET]),
        leaves=dict(file="gates-leaves.png", cell=[w, h], cells=LAST + 1, columns=6, at=[x, y]),
        front=dict(file="gates-front.png", cell=[W, H - 200], rows=["dark", "lit"], at=[0, 200], note="everybody who waits, at rest"),
        acts=acts,
        acts_note="paste a cell over front as whole pixels: first clear front in that box, since an arm may leave a place",
        shot=SHOT,
    )
    (OUT / "gates.json").write_text(json.dumps(data, indent=1) + "\n")
    save("gates.png", moment(o, 0, None, {}))


def write_crowd(o, half):
    """Half the work each, so that two short runs can do it."""
    if half in (0, 2):
        save("gates-near.png", grid([crowd_cell(o["near"], c, NEAR_BOX) for c in range(CELLS)], 6))
    if half in (1, 2):
        save("gates-middle.png", grid([crowd_cell(o["middle"], c, MID_BOX) for c in range(CELLS)], 11))


_FILES = {}


def _file(name):
    if name not in _FILES:
        im = Image.open(OUT / name)
        _FILES[name] = np.array(im.convert("RGBA" if im.mode == "RGBA" else "RGB"))
    return _FILES[name]


def compose(t):
    """The picture at t seconds, put together from the saved files."""
    j = json.loads((OUT / "gates.json").read_text())
    shot = j["shot"]

    def cell(p, i, name="file"):
        w, h = p["cell"]
        n = p.get("columns", p.get("cells", 1))
        y, x = i // n * h, i % n * w
        return _file(p[name])[y : y + h, x : x + w]

    a, b = shot["leaves"]
    q = float(np.clip((t - a) / (b - a), 0, 1))
    i = min(len(j["angles"]) - 1, int((q * q * (3 - 2 * q) * 0.55 + q * 0.45) * (len(j["angles"]) - 1) + 1e-6))
    k = j["openness"][i]
    c = int(np.clip((t - shot["walk_from"]) * j["near"]["fps"], 0, j["near"]["cells"] - 1))
    pic = np.zeros((H, W, 3), np.uint8)
    over(pic, np.dstack([_file("gates-view.png"), np.full(_file("gates-view.png").shape[:2], 255)]), *j["view"]["at"])
    over(pic, cell(j["far"], int(np.clip(t * j["far"]["fps"], 0, j["far"]["cells"] - 1))), *j["far"]["at"])
    over(pic, cell(j["middle"], c), *j["middle"]["at"])
    wall = _file(j["wall"]["shut"]).astype(float) * (1 - k) + _file(j["wall"]["open"]).astype(float) * k
    over(pic, wall)
    over(pic, cell(j["street"], i), *j["street"]["at"])
    things = [("near", c), ("leaves", i)]
    for name, n in things if j["angles"][i] < 70 else things[::-1]:
        over(pic, cell(j[name], n), *j[name]["at"])
    fx, fy = j["front"]["at"]
    w, h = j["front"]["cell"]
    rows = [_file("gates-front.png")[r * h : r * h + h].copy() for r in (0, 1)]
    for p in j["acts"]:
        n = max(q for at, q in p["when"] if t >= at)
        x, y = p["at"][0] - fx, p["at"][1] - fy
        pw, ph = p["cell"]
        for r in (0, 1):
            sheet = _file(p["file"])[r * ph : r * ph + ph, n * pw : n * pw + pw]
            top = max(0, -y)
            rows[r][y + top : y + ph, x : x + pw] = sheet[top:]
    over(pic, rows[0].astype(float) * (1 - k) + rows[1].astype(float) * k, fx, fy)
    return pic


def main():
    if "--draft" in sys.argv:
        where = sys.argv[sys.argv.index("--draft") + 1]
        o = build()
        Image.fromarray(moment(o, 0, None, {})).save(where + "-shut.png")
        Image.fromarray(moment(o, ANGLES.index(min(ANGLES, key=lambda a: abs(a - 45))), 6, {})).save(where + "-half.png")
        Image.fromarray(moment(o, LAST, 38, {"shawl": 2, "hat": 2, "father": 2, "small": 2})).save(where + "-open.png")
        return
    if (OUT / "gates.png").exists() and "--force" not in sys.argv:
        sys.exit("art-source/film/pictures/gates.png is there already; use --force to paint it again")
    o = build()
    if "--crowd" not in sys.argv:
        write_still(o)
        save("gates-open.png", moment(o, LAST, CELLS - 4, {"shawl": 2, "hat": 2, "father": 2, "small": 2}))
    if "--still" not in sys.argv:
        write_crowd(o, int(sys.argv[sys.argv.index("--crowd") + 1]) if "--crowd" in sys.argv else 2)


if __name__ == "__main__":
    main()
