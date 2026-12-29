"""Paint shot `crossroads` of the story film (note 151): the empty meeting place at house eleven fills up.

Writes art-source/film/pictures/crossroads*.png and crossroads.json; refuses to overwrite them without --force.
Every part is painted once and lit three times: dusk (stage 0), with the cooking fire and the
stalls' lanterns (stage 1), and with the great lamp and the windows of the house (stage 2).
`compose(t)` in this file puts a moment of the shot together and is the reference for the cut.
"""

import json
import math
import sys

import numpy as np
from crowd_tools import KIN, OUT, H, Art, Image, Lamp, Mood, W, crop_of, folk, hexes, lantern, over, pbp, save
from paint_bridge import depth_noise, lane
from title_common import clean, noise1, noise2

YY, XX = np.mgrid[0:H, 0:W]
HORIZON = 128
DUSK = Mood("12132c", "6468ac", 0.40, "aeb0da", dim=0.9)
LAMP = (345, 197)  # the flame of the great lamp
POST = (357, 274)
FIRE = (196, 297)
LAMPS = [
    Lamp(FIRE[0], FIRE[1] - 9, FIRE[1], 56, 1.35, 1, True),
    Lamp(50, 218, 266, 26, 0.95, 1),
    Lamp(560, 201, 262, 26, 0.9, 1),
    Lamp(477, 296, 334, 24, 0.85, 1),
    Lamp(340, 197, 222, 15, 0.8, 1),
    Lamp(LAMP[0], LAMP[1], POST[1] + 2, 150, 2.7, 2, True),
    Lamp(428, 206, 238, 20, 0.7, 2),
    Lamp(511, 206, 238, 20, 0.7, 2),
    Lamp(467, 208, 236, 26, 0.9, 2),
]


def size(y):
    """How large a person is whose feet are at this row; 1 is 76 pixels tall."""
    return 0.44 * (y - HORIZON) / 76


ROAD_A = lane([(96, 136, 1.2), (132, 142, 1.8), (118, 152, 2.8), (146, 166, 4.4), (196, 184, 6.5), (226, 212, 10), (262, 246, 16), (318, 284, 21), (420, 326, 27), (560, 366, 34), (640, 392, 40)])
ROAD_B = lane([(-60, 338, 25), (40, 326, 24), (150, 306, 21), (250, 280, 17), (340, 260, 14.5), (430, 251, 13), (530, 246, 12), (600, 236, 10), (660, 226, 8.5)])

# ---------------------------------------------------------------- the empty place


def sky():
    c = hexes("161b40 20264f 2e3162 433e76 5f4c85 825c8c ab6f88 d28a7e eba878 f6c589")
    v = np.interp(YY, [0, 26, 52, 78, 98, 114, 130], [0.2, 1.1, 2.2, 3.5, 4.7, 5.8, 6.6])
    v = v + 2.7 * np.exp(-(((XX - 118) / 150) ** 2) - ((YY - 124) / 26) ** 2) - 1.1 * np.clip((XX - 330) / 310, 0, 1)
    v = v + 0.35 * noise2(H, W, 5, 90, 3) + 0.15 * noise2(H, W, 3, 34, 4)
    img = c[clean(np.clip(np.floor(v), 0, 9).astype(int), np.ones((H, W), bool), 3)]
    r = np.random.default_rng(4)
    for _ in range(64):
        x, y = int(r.integers(4, W - 4)), int(60 * r.random() ** 1.3)
        if x < 220 and y > 30:
            continue
        img[y, x] = pbp.rgb("a9aed6" if r.random() < 0.7 else "e6e2ee")
    for cx, cy, wide, high, a, b in ((250, 74, 260, 7, "56477c", "a4708c"), (92, 92, 190, 6, "7b5786", "e09a80"), (430, 56, 210, 6, "37366c", "5d4b82"), (330, 104, 190, 4, "7e5a88", "c98586"), (590, 88, 150, 5, "473f76", "74558a"), (40, 60, 130, 4, "4a4179", "86618c")):
        up, low = noise1(W, 13, cx), noise1(W, 21, cx + 1)
        t = np.clip(1 - ((np.arange(W) - cx) / (wide / 2)) ** 2, 0, 1)
        top, bot = cy - high * t * (0.6 + 0.6 * up), cy + high * 0.4 * t * (0.7 + 0.8 * low)
        m = (YY >= top) & (YY <= bot) & (t > 0.02)
        img[m] = pbp.rgb(a)
        img[m & (YY > bot - 1.2)] = pbp.rgb(b)
    return img


def far_land(img):
    """Hills, one behind the other, and the last trees; all still in the sky's colour."""
    rows = [
        ([(0, 108), (60, 100), (118, 112), (190, 104), (250, 94), (300, 102), (360, 110), (440, 98), (520, 90), (580, 100), (640, 94)], "6a5a8c 5d5386 50497d", 5),
        ([(0, 121), (90, 118), (160, 124), (250, 117), (340, 120), (420, 114), (500, 118), (570, 110), (640, 114)], "4b4a78 40426f 363a64", 8),
    ]
    for pts, tones, seed in rows:
        top = np.interp(np.arange(W), *zip(*pts)) + 1.5 * noise1(W, 11, seed) + 0.8 * noise1(W, 4, seed + 1)
        c, d = hexes(tones), YY - top
        v = 0.4 + d / 9 + 0.8 * noise2(H, W, 7, 16, seed + 2) + 0.35 * noise2(H, W, 3, 6, seed + 3)
        m = d >= 0
        img[m] = c[clean(np.clip(np.floor(v), 0, 2).astype(int), m, 2)[m]]
    return img


def bushes(f, spots, dye, seed):
    """Heaped leaves: x, foot, half width, height."""
    rag = noise2(f.h, f.w, 2.4, 3, seed) + 0.6 * noise2(f.h, f.w, 1.2, 1.6, seed + 1)
    r = np.random.default_rng(seed)
    for x, y, w, h in spots:
        puffs = [(x + w * r.uniform(-0.75, 0.75), y - h * r.uniform(0.2, 0.75), w * r.uniform(0.24, 0.4), h * r.uniform(0.2, 0.32)) for _ in range(max(6, int(w / 2)))]
        for px, py, a, b in sorted(puffs, key=lambda p: p[1]):
            du, dv = (XX + 0.5 - px) / a, (YY + 0.5 - py) / b
            q = du * du + dv * dv + 0.28 * rag
            m = (q < 1) & (YY < y)
            f.fill(m, dye, 2.5 + 0.7 * rag - 1.1 * dv - 0.5 * np.clip((YY - y + h * 0.3) / (h * 0.3), 0, 1), np.clip(du, -0.9, 0.9) * 0.6, np.clip(dv, -0.9, 0.9) * 0.6, ground=y)


def tree(f, x, y, h, seed, dye="bush"):
    s = h / 100
    f.at(x, y, 1, s)
    f.limb([(0, 0, 5), (1, -26, 3.6), (-2, -50, 2.6)], "timber", -0.4)
    f.limb([(1, -30, 2.4), (14, -50, 1.5)], "timber", -0.5)
    f.limb([(0, -34, 2.2), (-15, -52, 1.4)], "timber", -0.3)
    bushes(f, [(x + 2 * s, y - 30 * s, 34 * s, 72 * s), (x - 14 * s, y - 34 * s, 26 * s, 46 * s), (x + 20 * s, y - 32 * s, 22 * s, 42 * s)], dye, seed)


def ground(f):
    land = YY >= 128 + 1.6 * noise1(W, 23, 9) + 0.8 * noise1(W, 7, 10)
    n = 0.75 * depth_noise(21, 41, 6) + 0.55 * depth_noise(8, 42, 6) + 0.3 * depth_noise(3, 43, 5)
    base = np.interp(YY, [128, 160, 220, 300, 360], [2.6, 2.7, 2.9, 2.8, 2.2])
    f.fill(land, "grass", base + n, flat=True)
    for near, inner in ((ROAD_A, YY > 190), (ROAD_B, True)):
        edge = 1 + 0.17 * noise2(H, W, 3, 9, 66)
        m = land & (near < edge)
        rut = 3.1 + 0.6 * depth_noise(8, 67, 9) + 0.35 * depth_noise(3, 68, 6) - 0.9 * (np.abs(near - 0.45) < 0.07) * inner - 0.8 * (near > edge - 0.13)
        f.fill(m, "earth", rut, flat=True)
    # Where so many have stood before, the grass between the roads is trodden thin.
    worn = land & (((XX - 312) / 128) ** 2 + ((YY - 272) / 30) ** 2 + 0.4 * noise2(H, W, 5, 14, 71) + 0.25 * noise2(H, W, 2, 6, 72) < 0.85) & ~np.isin(f.dye, [f.index("earth")])
    f.fill(worn, "earth", 2.9 + 0.6 * depth_noise(6, 73, 7) + 0.3 * depth_noise(3, 74, 5), flat=True)
    # Tufts and stones
    r = np.random.default_rng(12)
    grassy = f.dye == f.index("grass")
    for _ in range(520):
        y, x = int(150 + 206 * r.random() ** 0.8), int(r.integers(3, W - 6))
        if not grassy[y, x] or n[y, x] < -0.1:
            continue
        tall = 2 + int((y - 140) / 38 + r.integers(0, 2))
        for k in range(3 + tall // 3):
            for i in range(tall - abs(k - 2) // 2):
                px, py = x + k + (i * (k - 1)) // 5, y - i
                if 0 <= px < W and grassy[py, px]:
                    f.lev[py, px] = 1.8 + i * 1.7 / tall + 0.5 * (k % 2) + base[y, x] - 2.4
    for x, y, w in ((286, 246, 4), (292, 249, 3), (402, 268, 5), (409, 270, 3), (232, 268, 4), (150, 288, 4), (610, 300, 6), (618, 303, 4), (30, 300, 5), (372, 300, 4), (268, 330, 6), (277, 333, 4)):
        f.at(x, y)
        f.shadows.append((x + 1, y, w, 1.5, 0))
        f.poly([(-w, 0), (-w * 0.8, -w * 0.7), (0, -w), (w * 0.8, -w * 0.6), (w, 0)], "stone", 0.2, soft=1)


def thatch(f, m, top, low, seed, ground_y):
    """Straw laid down the slope in three coats, with a sewn cap along the ridge."""
    t = np.clip((YY - top) / np.maximum(1, low - top), 0, 1)
    jag = 0.07 * noise1(W, 2.4, seed) + 0.05 * noise1(W, 11, seed + 1)
    s = 3.2 + 0.75 * noise2(H, W, 13, 1.7, seed) + 0.5 * noise2(H, W, 9, 8, seed + 1) - 0.5 * t
    for part in (0.42, 0.72):
        d = (t - part - jag) * (low - top)
        s = s + 0.7 * ((d > -2.4) & (d < 0)) - 1.5 * ((d >= 0) & (d < 1.7))
    cap = 7 + 2.2 * np.abs(((XX + 3) % 11) / 5.5 - 1)
    d = YY - top
    s = s + 0.6 * (d < cap) - 1.3 * ((d >= cap) & (d < cap + 1.3))
    s = s - 0.9 * (low - YY < 2.2)
    f.fill(m, "thatch", s, 0, np.where(t < 0.12, -0.7, 0.05), ground=ground_y)
    old = m & (noise2(H, W, 5, 11, seed + 7) + 0.3 * noise2(H, W, 2, 3, seed + 8) > 0.62)
    f.fill(old, "mossy", s - 0.1, 0, 0.0, ground=ground_y)


def house(f):
    """House eleven: a low road house, its back to the hills and its door to the crossing."""
    y, x0, x1, eave = 236, 398, 556, 181
    f.at(476, y, 1, 1)
    f.shadows.append((476, y + 1, 84, 4, 0))
    yard = (np.abs(XX - 467) < 13 + (YY - 236) * 0.9 + 3 * noise1(H, 5, 3)[:, None]) & (YY >= 235) & (YY < 246)
    f.fill(yard, "earth", 3.1 + 0.5 * noise2(H, W, 2, 7, 5), flat=True)
    # Chimney behind the ridge
    m = (XX >= 520) & (XX < 536) & (YY >= 105) & (YY < 150)
    course = (YY // 4 + (XX + (YY // 4 % 2) * 4) // 7 * 3) % 5
    s = 2.6 + 0.25 * course + 0.5 * noise2(H, W, 3, 4, 31) - 1.1 * (YY % 4 == 0) - 0.9 * ((XX + (YY // 4 % 2) * 4) % 7 == 0)
    f.fill(m, "stone", s - 1.0 * (XX > 530), np.where(XX < 523, -0.5, 0.2), 0, ground=y)
    f.fill((XX >= 518) & (XX < 538) & (YY >= 103) & (YY < 107), "stone", 3.6 - 0.8 * (YY > 105), 0, -0.4, ground=y)
    # Walls: cob over a stone foot, held by a few crooked posts
    wall = (XX >= x0) & (XX < x1) & (YY >= eave - 6) & (YY < y)
    s = 3.2 + 0.45 * noise2(H, W, 9, 17, 21) + 0.3 * noise2(H, W, 4, 5, 22) - 0.7 * (YY < eave + 7) - 0.7 * (YY < eave + 4)
    f.fill(wall, "cob", s, np.where(XX < x0 + 2, -0.6, 0), 0, ground=y)
    foot = wall & (YY > 219 + 1.8 * noise1(W, 9, 23)[None, :])
    bare = wall & (((XX - 536) / 13) ** 2 + ((YY - 212) / 9) ** 2 + 0.5 * noise2(H, W, 4, 5, 24) < 0.8)
    stones(f, foot | bare, 25, "stone", 7, 5, y)
    for px, lean in ((x0, 1), (440, -1), (492, 1), (x1 - 5, 0)):
        for yy in range(eave, 220):
            q = px + round(lean * math.sin((yy - eave) / 13))
            f.fill((YY == yy) & (XX >= q) & (XX < q + 4), "timber", 3.0 - 0.8 * (XX - q) / 3 + 0.4 * noise2(H, W, 9, 2, 26), ground=y)
    f.fill(wall & (YY >= 199) & (YY < 202) & (XX > 492) & (np.abs(XX - 511) > 11), "timber", 3.2 - 0.9 * (YY - 199) / 2, ground=y)
    f.fill(wall & (YY >= 199) & (YY < 202) & (XX < 440) & (np.abs(XX - 420) > 11), "timber", 3.2 - 0.9 * (YY - 199) / 2, ground=y)
    for cx in (420, 511):
        window(f, cx, 208, 8, 8, y)
    # Door
    f.at(0, 0, 1, 1, y)
    f.poly([(453, 236), (453, 191), (480, 191), (480, 236)], "timber", -0.6, smooth=False, soft=1)
    d = (XX >= 456) & (XX < 477) & (YY >= 194) & (YY < 236)
    f.fill(d, "door", 2.7 + 0.4 * noise2(H, W, 9, 1.6, 27) - 1.4 * ((XX - 456) % 5 == 4), ground=y)
    f.poly([(452, 188), (481, 187), (482, 191.4), (451, 192)], "timber", 0.6, smooth=False, soft=1)
    for q in (200, 226):
        f.ink([(456, q), (470, q)], "iron", 0.2)
    f.dot(473, 215, "straw")
    f.poly([(449, 239), (450, 235), (483, 235), (485, 239)], "stone", 0.7, smooth=False, soft=1)
    # Light through the open top of the door later on: a warm line round the leaf
    for a in range(194, 236):
        f.spark(476, a, "f2a244", 2)
    # Roof
    prof = lambda u: np.interp(u, [-93, -84, -66, -40, 0, 40, 66, 84, 93], [178, 158, 135, 126, 124, 126, 134, 157, 178])  # noqa: E731
    top = prof(XX[0] - 477) + 0.9 * noise1(W, 17, 28)
    low = 186 + 1.4 * noise1(W, 3, 29) + 2.4 * noise1(W, 29, 30) - 3.0 * np.exp(-(((XX[0] - 467) / 22) ** 2))
    m = (YY >= top) & (YY < low) & (np.abs(XX - 477) < 93)
    thatch(f, m, top, low, 33, y)
    f.nx[m] = np.clip((XX[m] - 477) / 93, -1, 1) ** 3 * 0.8
    # What time leaves by a wall
    f.at(545, 238, 1, 0.62)
    barrel(f, 0, 0)
    f.at(404, 239, 1, 0.6)
    f.poly([(-9, 0), (-7, -10), (8, -11), (9, 0)], "timber", -0.3, smooth=False)
    f.line([(-8, -5), (8, -6)], -1)
    bushes(f, [(568, 241, 13, 13), (391, 240, 8, 9)], "bush", 35)


def stones(f, m, seed, dye, wide, high, ground_y):
    row = np.floor(YY / high).astype(int)
    r = np.random.default_rng(seed)
    off = r.integers(0, wide, H)[row]
    jit = (2.0 * noise2(H, W, high, wide, seed + 1)).round().astype(int)
    col = np.floor((XX + off + jit) / wide).astype(int)
    tone = r.uniform(-0.7, 0.8, (H, W))[row, np.clip(col, 0, W - 1)]
    i, j = (XX + off + jit) % wide, YY % high
    s = 3.0 + tone + 0.5 * (j == 0) - 1.6 * (j == high - 1) - 1.5 * (i == wide - 1) + 0.3 * noise2(H, W, 2, 3, seed + 2)
    f.fill(m, dye, s, ground=ground_y)


def window(f, x, y, w, h, ground_y):
    """Small panes behind a wooden cross; dark at dusk, warm at the end."""
    f.at(x, y, 1, 1, ground_y)
    for q in (-1, 1):
        f.poly([(q * (w + 1), -h - 1), (q * (w + 7), -h - 1), (q * (w + 7), h), (q * (w + 1), h)], "slate", -0.4, smooth=False, soft=1)
        f.line([(q * (w + 4), -h), (q * (w + 4), h - 1)], -0.9)
    f.poly([(-w - 1, -h - 2), (w + 1, -h - 2), (w + 1, h + 1), (-w - 1, h + 1)], "timber", -0.2, smooth=False, soft=1)
    f.poly([(-w + 1, -h), (w - 1, -h), (w - 1, h - 1), (-w + 1, h - 1)], "crow", -1.6, smooth=False, soft=0.8, force=0.2)
    f.shine([(-w + 1, -h), (w - 1, -h), (w - 1, h - 1), (-w + 1, h - 1)], "e99539", 2, False)
    f.shine([(-w + 2, -h + 5), (w - 3, -h + 5), (w - 4, h - 2), (-w + 3, h - 2)], "ffc65e", 2, False)
    f.shine([(-2, -1), (3, -1), (3, h - 2), (-2, h - 2)], "ffe79c", 2, False)
    f.ink([(0, -h), (0, h - 2)], "timber", -0.4)
    f.ink([(-w + 1, -1), (w - 2, -1)], "timber", -0.4)
    f.poly([(-w - 3, h), (w + 3, h), (w + 2, h + 2), (-w - 2, h + 2)], "timber", 0.8, smooth=False, soft=0.8)


def barrel(f, x, y):
    m = f.poly([(x - 9, y), (x - 11, y - 13), (x - 9, y - 26), (x + 9, y - 26), (x + 11, y - 13), (x + 9, y)], "wood", 0, soft=3)
    for q in (-5, -20):
        f.ink([(x - 10, y + q), (x, y + q + 1), (x + 10, y + q)], "iron", 0.3)
    f.line([(x - 3, y - 25), (x - 3, y - 1)], -0.7, m)
    f.line([(x + 4, y - 25), (x + 4, y - 1)], -0.7, m)
    f.oval(x, y - 26, 9, 2.2, "wood", 0.9, soft=1)


def lamp_post(f):
    """The post on the corner: an old oak with an iron arm, its lamp in the film's own shape."""
    x, y = POST
    f.at(x, y)
    f.shadows.append((x, y, 6, 2.2, 60))
    f.poly([(-8, 1), (-7, -4), (0, -6), (7, -4), (9, 1), (0, 3)], "stone", 0.2)
    f.line([(-3, -4), (-2, 1)], -1.2)
    f.line([(3, -5), (4, 0)], -1.2)
    m = f.poly([(-3, -4), (-2.6, -96), (2.4, -97), (3.2, -4)], "timber", 0.3, smooth=False, soft=2)
    f.line([(0, -92), (0, -60), (1, -30), (0, -8)], -0.8, m)
    f.line([(-1, -50), (-1, -22)], 0.7, m)
    f.poly([(-4, -96), (3.6, -97), (0, -102)], "timber", 0.6, smooth=False, soft=1)
    f.limb([(-1, -95, 0.9), (-13, -95, 0.9)], "iron", 0.7)
    f.limb([(-2, -78, 0.8), (-9, -94, 0.7)], "iron", 0.3)
    f.ink([(-14, -95), (-15, -97), (-13, -98)], "iron", 0.8)
    road_lamp(f, LAMP[0] - x, LAMP[1] - y)


def road_lamp(f, x, y, lit=0):
    """art-source/film/pictures/road-lamp.png, drawn again at under half its size; x, y is the flame."""
    f.at(f.dx + f.x0 + x, f.dy + f.y0 + y, 1, 1.25, POST[1])
    x = y = 0
    f.oval(x, y - 13.6, 2.4, 2.2, "iron", 0.4, soft=0.7)
    f.dot(x, y - 14, "crow", -2)
    f.poly([(x - 1.5, y - 11.6), (x + 1.5, y - 11.6), (x + 1.5, y - 9.6), (x - 1.5, y - 9.6)], "iron", 0.4, smooth=False, soft=0.7)
    f.poly([(x - 6, y - 5), (x - 1.4, y - 10), (x + 1.4, y - 10), (x + 6, y - 5)], "iron", 0.2, smooth=False, soft=1.2)
    f.poly([(x - 4.6, y - 5), (x + 4.6, y - 5), (x + 4.6, y + 5), (x - 4.6, y + 5)], "iron", -0.9, smooth=False, soft=0.8)
    f.poly([(x - 3.6, y - 4.6), (x + 3.6, y - 4.6), (x + 3.6, y + 4.6), (x - 3.6, y + 4.6)], "slate", -1.8, smooth=False, soft=0.8, force=0.3)
    f.ink([(x - 2, y - 3), (x - 2, y + 2)], "slate", -0.4)
    if lit:
        sway = (0, 0, -0.8, 0.8)[lit]
        f.shine([(x - 3.6, y - 4.6), (x + 3.6, y - 4.6), (x + 3.6, y + 4.6), (x - 3.6, y + 4.6)], "d9802f", 1, False)
        f.shine([(x - 2.6, y - 3), (x + 2.6, y - 3), (x + 2.6, y + 4.6), (x - 2.6, y + 4.6)], "f6b048", 1, False)
        f.shine([(x + sway, y - 3), (x + 1.6, y + 1), (x + 1, y + 3.6), (x - 1, y + 3.6), (x - 1.6, y + 1)], "fff4c4", 1, False)
    f.ink([(x - 4, y - 1.4), (x + 3.4, y - 1.4)], "iron", -1 if lit else -0.6)
    f.poly([(x - 5.6, y + 4.6), (x + 5.6, y + 4.6), (x + 5.6, y + 6.4), (x - 5.6, y + 6.4)], "iron", 0.2, smooth=False, soft=0.7)
    f.poly([(x - 4.4, y + 6.4), (x + 4.4, y + 6.4), (x + 4.4, y + 7.6), (x - 4.4, y + 7.6)], "iron", -1, smooth=False, soft=0.7)


def base():
    f = Art()
    land = far_land(sky())
    f.dye[:] = f.index("grass")
    f.keep[:], f.glow[:] = 1, land
    ground(f)
    bushes(f, [(30, 134, 40, 15), (84, 133, 24, 10), (214, 135, 34, 12), (262, 134, 26, 10), (318, 137, 40, 17), (372, 139, 30, 20), (584, 143, 40, 26), (628, 148, 34, 34), (420, 140, 40, 18), (160, 134, 18, 7)], "bush", 51)
    bushes(f, [(24, 170, 22, 14), (60, 174, 13, 8), (290, 166, 16, 10), (322, 170, 11, 7), (606, 196, 24, 20), (636, 204, 18, 22)], "bush", 52)
    tree(f, 34, 212, 118, 53)
    tree(f, 612, 222, 128, 54)
    house(f)
    lamp_post(f)
    f.at(0, 0, 1, 1, 380)
    r = np.random.default_rng(8)
    for x in list(range(-4, 118, 4)) + list(range(330, 470, 7)) + list(range(596, 644, 4)):  # grass at our feet
        for _ in range(3):
            a, tall = x + r.uniform(-3, 3), r.uniform(6, 17)
            f.limb([(a, 362, 1.0), (a + r.uniform(-1, 3), 362 - tall * 0.6, 0.8), (a + r.uniform(-2, 7), 362 - tall, 0.4)], "grass", r.uniform(-2.0, -1.0), contact=0.3)
    return f


# ---------------------------------------------------------------- what they bring


def wheel(f, x, y, r, dye="wood", spokes=10, through=False, tone=0.0):
    """A wheel; with through=True what lies behind it shows between the spokes."""
    if through:
        ring = [(x + (r - 1.3) * math.cos(a), y + (r - 1.3) * math.sin(a), 1.4) for a in np.linspace(0, 2 * math.pi, 40)]
        f.limb(ring, dye, 0.2 + tone, soft=1.2, contact=0)
        for i in range(spokes):
            a = math.pi * 2 * i / spokes + 0.2
            f.limb([(x, y, 0.8), (x + (r - 1.6) * math.cos(a), y + (r - 1.6) * math.sin(a), 0.6)], dye, -0.2 + tone, contact=0)
        f.oval(x, y, 2.4, 2.4, dye, 0.8 + tone, soft=1)
        return
    f.oval(x, y, r, r, dye, 0.2, soft=1.2)
    f.oval(x, y, r - 2.6, r - 2.6, "crow", -2.0, soft=1, contact=0, force=0.2)
    for i in range(spokes):
        a = math.pi * 2 * i / spokes + 0.2
        f.ink([(x, y), (x + (r - 1.6) * math.cos(a), y + (r - 1.6) * math.sin(a))], dye, 0.2)
    f.oval(x, y, 2.4, 2.4, dye, 0.8, soft=1)


def stripes(f, m, a, b, n, dye, tone=0.0):
    """Every second strip of a cloth in another colour; a and b are its top and lower edge (x0, x1, y)."""
    if not m.any():
        return
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    (ax0, ay), (ax1, _) = f.to(a[0], a[2]), f.to(a[1], a[2])
    (bx0, by), (bx1, _) = f.to(b[0], b[2]), f.to(b[1], b[2])
    t = np.clip((yy + 0.5 - ay) / (by - ay + 1e-6), 0, 1.2)
    u = (xx + 0.5 - (ax0 + (bx0 - ax0) * t)) / ((ax1 - ax0) + (bx1 - bx0 - ax1 + ax0) * t)
    k = m & (np.floor(u * n) % 2 == 0)
    f.dye[k] = f.index(dye)
    f.lev[k] += tone


def tent(f, w, h, deep, dye, side, stripe=None, open_=0.5, inside=False):
    """A ridge tent, its mouth to us and its long side running away to the right."""
    f.cast(deep * 0.4, 0, w * 0.62 + deep * 0.3, 5)
    m = f.poly([(0, -h), (deep, -h - deep * 0.10), (w / 2 + deep * 0.96, -deep * 0.30), (w / 2, 0)], side, -0.5, smooth=False, soft=3)
    if stripe:
        stripes(f, m, (0, deep, -h), (w / 2, w / 2 + deep, 0), 6, stripe)
    for q in (0.3, 0.62):
        f.line([(deep * q, -h - 2), (w / 2 + deep * q, -deep * 0.3 * q)], -0.9, m)
    m = f.poly([(0, -h), (w / 2, 0), (-w / 2, 0)], dye, 0.4, smooth=False, soft=3)
    if stripe:
        stripes(f, m, (-1, 1, -h), (-w / 2, w / 2, 0), 9, stripe)
    f.line([(-2, -h + 8), (-w * 0.32, -2)], -0.8, m)
    o = open_ * w / 2
    f.poly([(0, -h * 0.84), (o * 0.86, 0), (-o * 0.7, 0)], "crow", -1.2 if not inside else 0.2, smooth=False, soft=3, force=0.4)
    f.poly([(0, -h * 0.84), (o * 0.5, -h * 0.36), (o * 1.3, -h * 0.2), (o * 0.95, 0), (o * 1.5, -1), (w * 0.16, -h * 0.55)], dye, 1.0, smooth=False, soft=2)  # the flap thrown back
    f.limb([(0, -h - 7, 1.1), (0, -h + 3, 1.2)], "wood", 0.3)
    f.ink([(0, -h), (-w * 0.72, 0)], "rope", -0.4)
    f.ink([(deep, -h - deep * 0.1), (w / 2 + deep * 1.35, -deep * 0.28)], "rope", -0.6)


def awning(f, w, h, dye, stripe, drop=16, back=11, lean=0.0):
    """The poles and the cloth of a stall. The table is painted by whoever sells."""
    for x, y in ((-w / 2 + 3, -back), (w / 2 - 3, -back)):
        f.limb([(x, y, 1.5), (x, -h - 5, 1.4)], "wood", -0.8)
    return lambda: _cloth(f, w, h, dye, stripe, drop, lean)


def _cloth(f, w, h, dye, stripe, drop, lean):
    for x in (-w / 2, w / 2):
        f.limb([(x, 0, 1.6), (x + lean, -h, 1.5)], "wood", 0.2)
    a, b = (-w / 2 + 8, w / 2 - 4, -h - drop), (-w / 2 - 5, w / 2 + 5, -h + 3)
    m = f.poly([(a[0], a[2]), (0, a[2] + 2.5), (a[1], a[2]), (b[1], b[2]), (0, b[2] + 3), (b[0], b[2])], dye, 0.7, smooth=False, soft=3)
    stripes(f, m, a, b, 9, stripe, 0.2)
    n = 9
    for i in range(n):  # the cut edge that hangs down
        x0, x1 = b[0] + (b[1] - b[0]) * i / n, b[0] + (b[1] - b[0]) * (i + 1) / n
        y = b[2] + 3 * (1 - abs((i + 0.5) / n * 2 - 1))
        f.poly([(x0, y - 1), (x1, y - 1), (x1 - 0.6, y + 5), ((x0 + x1) / 2, y + 7.6), (x0 + 0.6, y + 5)], stripe if i % 2 == 0 else dye, -0.5, smooth=False, soft=1.4)


def table(f, x0, x1, h, cloth=None):
    f.poly([(x0, -h - 6), (x1, -h - 6), (x1 + 2, -h), (x0 - 2, -h)], "wood", 0.9, smooth=False, soft=1)
    if cloth:
        m = f.poly([(x0 - 2, -h), (x1 + 2, -h), (x1 + 1, -h * 0.3), ((x0 + x1) / 2, -h * 0.24), (x0 - 1, -h * 0.32)], cloth, -0.1, smooth=False, soft=2)
        for q in np.linspace(x0 + 5, x1 - 5, 5):
            f.line([(q, -h + 1), (q + 1.5, -h * 0.34)], -0.9, m)
    else:
        f.poly([(x0 - 2, -h), (x1 + 2, -h), (x1 + 2, -h + 3), (x0 - 2, -h + 3)], "wood", -0.3, smooth=False, soft=1)
    for x in (x0 + 2, x1 - 2):
        f.limb([(x, -h * 0.32 if cloth else -h + 3, 1.4), (x, 0, 1.4)], "wood", -0.6)


def heap(f, x, y, n, r, dye, seed):
    g = np.random.default_rng(seed)
    rows, left = [], n
    wide = math.ceil((math.sqrt(8 * n + 1) - 1) / 2)
    while left > 0:
        k = min(left, max(1, wide - len(rows)))
        rows.append(k)
        left -= k
    for i, k in enumerate(rows):
        for q in range(k):
            f.oval(x + (q - (k - 1) / 2) * r * 1.8 + g.uniform(-0.4, 0.4), y - r - i * r * 1.5, r, r, dye, g.uniform(-0.3, 0.6), soft=1)


def loaf(f, x, y, w=5):
    m = f.oval(x, y - 2.4, w, 2.8, "bread", 0.4, soft=1.4)
    for q in (-0.4, 0.1, 0.6):
        f.line([(x + q * w - 1, y - 4), (x + q * w + 1, y - 2)], 1.0, m)


def basket(f, x, y, w=8, h=8):
    m = f.poly([(x - w, y - h), (x + w, y - h), (x + w * 0.76, y), (x - w * 0.76, y)], "straw", -0.6, smooth=False, soft=2)
    for q in range(2, int(h), 3):
        f.line([(x - w, y - h + q), (x + w, y - h + q)], -0.9, m)
    f.oval(x, y - h, w, 1.6, "straw", 0.6, soft=1)


def crate(f, x, y, w, h, dye="wood"):
    f.poly([(x, y - h), (x + 4, y - h - 4), (x + w + 4, y - h - 4), (x + w, y - h)], dye, 0.9, smooth=False, soft=1)
    f.poly([(x + w, y - h), (x + w + 4, y - h - 4), (x + w + 4, y - 3), (x + w, y)], dye, -1.0, smooth=False, soft=1)
    m = f.poly([(x, y - h), (x + w, y - h), (x + w, y), (x, y)], dye, 0, smooth=False, soft=1)
    for q in (0.34, 0.67):
        f.line([(x + 1, y - h * q), (x + w - 1, y - h * q)], -1.1, m)
    for q in (x + 1, x + w - 2):
        f.line([(q, y - h + 1), (q, y - 1)], 0.6, m)


def horse(f, dye, mane, down=0.0, saddle=None, step=0.0, load=None):
    """A horse from the side, facing its own right; down lowers the head to the grass."""
    f.cast(0, 0, 34, 4)
    for x, s, tone in ((-19, -step, -1.1), (15, step, -1.1)):
        f.limb([(x + 4, -36, 5), (x + 4 + s, -18, 2.8), (x + 3 + s, -5, 2.0)], dye, tone)
        f.limb([(x + 3 + s, -3, 2.2), (x + 4.6 + s, -1.6, 2.2)], mane, tone + 0.4)
    m = f.poly([(-28, -50), (-22, -56), (-6, -54), (10, -56), (22, -58), (25, -44), (18, -32), (0, -29), (-16, -31), (-28, -36)], dye, 0.1, soft=5)
    f.line([(14, -34), (17, -44)], -0.8, m)
    f.line([(-16, -34), (-20, -42)], -0.8, m)
    for x, s, tone in ((-23, step, 0.1), (17, -step, 0.1)):
        f.limb([(x, -40, 6.4 if x < 0 else 5), (x - (2 if x < 0 else 0) + s, -20, 3.1), (x + s, -5, 2.2)], dye, tone)
        f.limb([(x + s, -3, 2.4), (x + 1.8 + s, -1.6, 2.4)], mane, 0.4)
    nx, ny = 40 + 4 * down, -74 + 56 * down
    f.poly([(12, -55), (22, -59 + 6 * down), (nx - 5, ny - 5), (nx + 1, ny + 3), (nx - 5 - 4 * down, ny + 12), (25, -42), (16, -40)], dye, 0.2, soft=3)
    a = 40 + 26 * down
    head = pbp.turn([(-7, -5), (0, -6.5), (13, -3), (17, 0), (16, 4), (10, 5), (0, 6), (-7, 3)], nx, ny, a)
    f.poly(head, dye, 0.4, soft=2.4)
    e = pbp.turn([(1, -2.6), (15.4, 0.6), (-6, -6), (-3, -12), (-1, -6)], nx, ny, a)
    f.dot(*e[0], "1a1420")
    f.dot(*e[1], "3a2626")
    f.poly(e[2:], dye, 0.6, smooth=False, soft=1)
    f.limb([(14, -57, 2.2), (nx - 8, ny - 1, 2.4), (nx - 3, ny - 7, 1.4)], mane, 0)
    f.limb([(-27, -51, 2.2), (-32, -42, 2.6), (-32, -24, 1.4)], mane, 0)
    f.limb([pbp.turn([(6, -4.4)], nx, ny, a)[0] + (0.6,), pbp.turn([(6, 5)], nx, ny, a)[0] + (0.6,)], "leather", 0.2)
    if saddle:
        f.poly([(-9, -57), (9, -57), (11, -40), (-10, -39)], saddle, 0.2, soft=2)
        f.poly([(-6, -60), (6, -61), (8, -55), (-7, -54)], "leather", 0.4)
        f.ink([(1, -40), (1, -30)], "leather", -0.6)
    if load:
        f.poly([(-13, -62), (-2, -66), (9, -62), (12, -44), (-14, -43)], load, 0.2, soft=3)
        f.line([(-3, -65), (-3, -44)], -1.2)
        f.line([(-14, -54), (12, -54)], -1.0)


def fire_ground(f):
    """Ring of stones, logs, tripod and pot."""
    x, y = FIRE
    f.at(x, y, 1, 1.0)
    f.oval(0, 0, 14, 4.4, "crow", -1.4, soft=1)
    for a in np.arange(9) * 0.7:
        px, py = 13.4 * math.cos(a), 4.4 * math.sin(a)
        f.at(x, y, 1, 1.0, y + py)
        f.oval(px, py - 0.6, 3.1, 2.3, "stone", -0.3 + 0.5 * math.sin(a * 5), soft=1.2)
    f.at(x, y)
    f.limb([(-7, 1, 1.5), (4, -4, 1.3)], "timber", -0.2)
    f.limb([(7, 1.6, 1.5), (-3, -3.4, 1.3)], "timber", 0.2)


def fire_pot(f):
    x, y = FIRE
    f.at(x, y, 1, 1.0, y + 6)
    f.limb([(-17, 3, 1.2), (0.6, -48, 1.1)], "wood", 0.0)
    f.limb([(17, 2, 1.2), (-0.6, -48, 1.1)], "wood", -0.4)
    f.ink([(0, -47), (0, -30)], "iron", 0.4)
    f.poly([(-8, -26), (8, -26), (10, -20), (7, -13.4), (0, -12), (-7, -13.4), (-10, -20)], "pot", -0.2, soft=2.4)
    f.oval(0, -26.6, 8.6, 2.2, "pot", 0.8, soft=1)
    f.oval(0, -26.4, 6.8, 1.3, "bread", -0.5, soft=1)
    f.limb([(-8, -27, 0.5), (-4, -32, 0.5), (4, -32, 0.5), (8, -27, 0.5)], "iron", 0.4)


def flames(k):
    f = Art(FIRE[0] - 16, FIRE[1] - 26, 32, 30)
    f.at(*FIRE)
    r = np.random.default_rng(70 + k)
    tips = [(-6, 9), (-2.4, 15), (2, 17), (6, 10)]
    for colour, much, wide in (("b5481f", 1.0, 4.4), ("ec8a2c", 0.78, 3.4), ("ffc552", 0.54, 2.4), ("fff0b0", 0.3, 1.5)):
        for x, tall in tips:
            t = (tall + r.uniform(-3, 3)) * much
            lean = r.uniform(-2.4, 2.4)
            f.shine([(x * 0.9 - wide, -1), (x - wide * 0.5 + lean * 0.3, -t * 0.5), (x + lean, -t), (x + wide * 0.6 + lean * 0.2, -t * 0.45), (x * 0.9 + wide, -1), (x * 0.9, 1.4)], colour)
    if k % 2:
        f.spark(r.uniform(-6, 6), -r.uniform(17, 24), "ffb84e")
    f.spark(r.uniform(-7, 7), -r.uniform(16, 22), "e8792c")
    return f


def smoke(k, wide=34, tall=96, n=4, foot=6):
    """A thread of smoke that opens as it climbs; the cells follow each other without a jump."""
    yy, xx = np.mgrid[0:tall, 0:wide].astype(float)
    t = (tall - foot - yy) / (tall - foot)
    p = k / n
    r = np.random.default_rng(17)
    v = np.zeros((tall, wide))
    for i in range(20):
        q = (i + p * 5) / 20 % 1  # five beads on for a whole round, so the last cell meets the first
        y = tall - foot - q * (tall - foot) * 0.98
        x = wide * 0.36 + 4.2 * math.sin(q * 7 + 0.6) + q * 7
        a, b = (1.8 + 6.0 * q) * (0.8 + 0.3 * math.sin(q * 19)), 4.4 + 6.0 * q
        ph = r.uniform(0, 0.1) + q * 9
        rag = 0.16 * np.sin(xx * 0.9 + ph) + 0.16 * np.sin(yy * 0.7 + ph * 2)
        v = np.maximum(v, (1 - ((xx - x) / a) ** 2 - ((yy - y) / b) ** 2 + rag) * (1 - q) ** 0.7)
    out = np.zeros((tall, wide, 4), np.uint8)
    warm = np.clip(1 - t * 2.4, 0, 1)[..., None]
    for low, a, c in ((0.04, 62, "8d88ae"), (0.26, 104, "a19bb8"), (0.52, 140, "b9b0c4")):
        m = v > low
        out[m] = np.dstack([np.round((pbp.rgb(c) * (1 - 0.5 * warm) + pbp.rgb("f0a868") * 0.5 * warm) / 6) * 6, np.full((tall, wide), a)])[m]
    return out


# ---------------------------------------------------------------- the additions
# Each is a function that paints on the canvas it is given; ADDED says when it comes and what lies over what.


def cooks(f):
    fire_ground(f)


def pot(f):
    fire_pot(f)


def logs(f):
    f.at(150, 309, 1, 1.0)
    f.cast(0, 0, 19, 3)
    f.limb([(-17, -5, 5), (17, -4, 5)], "timber", 0.4, soft=2.4)
    f.oval(18, -4, 3.6, 5, "bread", -0.4, soft=1)
    f.dot(18, -4, "timber")


def sitter(f):
    """A dwarf lamplighter on the log, warming his hands."""
    s = 1.02
    f.at(148, 311, 1, s)
    f.limb([(-3, -12, 4.6), (7, -11, 4.2), (9, -4, 3.2)], "slate", -0.5)
    f.limb([(8, -1.8, 2.1), (14, -1.4, 1.8)], "leather", 0)
    f.poly([(-9, -9), (-10.6, -22), (-7, -32), (1, -33.6), (7, -30), (8, -19), (6, -9)], "wine", 0.1, soft=2.8)
    f.poly([(-9, -9), (-10.6, -22), (-7, -32), (-1, -33), (0, -9)], "leather", 0, soft=2.4)
    pbp.head(f, 1.6, -39, KIN["dwarf"], "side", "ruddy", "silver", "short", "silver", 5, "cap", "umber", "ochre")
    for a, tone in ((0, -0.6), (1.6, 0.3)):
        f.limb([(0, -27, 3.6), (6, -20.6 + a, 3.2), (14, -22 + a, 2.6)], "wine", tone)
        f.limb([(15, -22 + a, 2), (17, -23 + a, 1.6)], "ruddy", tone + 0.2)


def far_camp(f):
    """Small and far: a tent, and a wagon on its way in."""
    s = size(188)
    f.at(243, 190, 1, s)
    tent(f, 92, 72, 60, "canvas", "canvas", None, 0.5)
    f.at(285, 189, -1, size(189))
    folk(f, "human", "side", skin="tan", hair="dark", top="rust", low="umber", near=(8, -44), far=(10, -40), far_front=True)
    f.at(262, 177, 1, size(177))
    tent(f, 86, 66, 50, "green", "green", None, 0.4)


def wagon(f):
    """A covered wagon, unhitched; its horse grazes beside it."""
    s = size(221)
    f.at(304, 221, -1, s)
    f.cast(0, 0, 62, 6)
    wheel(f, -30, -15, 15)
    f.poly([(-52, -42), (50, -42), (47, -20), (-49, -20)], "tile", 0.1, smooth=False, soft=3)
    f.line([(-50, -31), (48, -31)], -1.0)
    f.poly([(-54, -44), (52, -44), (52, -40), (-54, -40)], "wood", 0.8, smooth=False, soft=1)
    m = f.poly([(-51, -44), (-56, -72), (-44, -93), (-20, -99), (0, -97), (22, -99), (45, -92), (56, -72), (49, -44)], "canvas", 0.3, soft=5)
    for x in (-30, -10, 11, 31):
        f.line([(x, -45), (x * 1.1, -74), (x * 1.02, -95)], -1.1, m)
        f.line([(x + 2, -45), (x * 1.1 + 2, -74), (x * 1.02 + 2, -94)], 0.6, m)
    f.poly([(36, -46), (39, -72), (45, -84), (51, -72), (47, -46)], "crow", -0.8, soft=2)
    wheel(f, 28, -13, 13)
    f.limb([(52, -26, 1.6), (84, -4, 1.4)], "wood", 0)
    f.limb([(-54, -58, 0.8), (-60, -62, 0.7)], "iron", 0.4)
    lantern(f, -60, -58, 1.5)
    f.at(176, 214, -1, size(214))
    horse(f, "bay", "mane", 1.0)


def wagoner(f):
    """Two people lifting a trunk down from the wagon."""
    f.at(243, 224, 1, size(224))
    folk(f, "human", "side", skin="brown", hair="crow", beard="crow", top="ochre", low="slate", belt="leather", near=(16, -38), far=(17, -40), lean=1, step=(4, -3))
    crate(f, 12, -31, 26, 14, "leather")
    f.at(269, 224, -1, size(224))
    folk(f, "brim", "side", skin="tan", hair="ginger", style="plait", top="linen", skirt="pine", vest="wine", shoes="tan", near=(8, -21), far=(8, -23), lean=0.6, gear="flat", gear_dye="straw", band="pine", r=10)


def bread_stall(f):
    """A Brimmer's stall, red and cream, with bread, apples and cabbages."""
    s = size(268)
    f.at(82, 268, 1, s)
    f.cast(0, -2, 52, 7)
    cloth = awning(f, 104, 82, "cream", "red", 18)
    f.at(85, 263, 1, size(264), 262)
    folk(f, "brim", "q", skin="ruddy", hair="ginger", style="bun", top="cream", skirt="moss", vest="teal", apron="cream", shoes="ruddy", gear="round", gear_dye="straw", band="wine", r=11.4, near=(-5, -26), far=(13, -28), far_front=True, mouth=True, drop=-7)
    f.at(82, 268, 1, s)
    table(f, -46, 46, 24, "moss")
    for x, y in ((-38, -26), (-28, -25), (-34, -30)):
        loaf(f, x, y, 5.4)
    basket(f, -14, -25, 8, 6)
    heap(f, -14, -30, 6, 2.2, "apple", 3)
    heap(f, 20, -25, 3, 3.4, "cabbage", 4)
    f.poly([(31, -25), (46, -25), (44, -31), (33, -31)], "gold", 0.2, smooth=False)
    f.poly([(31, -31), (38, -33), (46, -31), (38, -30)], "gold", 1, smooth=False)
    cloth()
    f.ink([(-40, -78), (-40, -68)], "iron", 0.3)
    lantern(f, -40, -68, 1.3)
    f.at(38, 276, 1, size(272))
    f.cast(0, 0, 10, 3)
    basket(f, 0, 0, 9, 11)
    heap(f, 0, -9, 5, 3, "cabbage", 5)


def buyer(f):
    """An elf choosing an apple, with a long braid."""
    f.at(130, 277, -1, size(277))
    folk(f, "elf", "r", skin="fair", hair="blond", style="plait", top="elfblue", coat=True, hem=-9, low="slate", belt="straw", near=(9, -44), far=(12, -40), look=0.8, bend=(1, 1))


def green_stall(f):
    """An elf's green cloth on the grass at the right, with pots, jars and rolled cloth."""
    s = size(262)
    f.at(590, 262, 1, s)
    f.cast(4, -2, 60, 7)
    cloth = awning(f, 96, 101, "elfgreen", "gold", 16, lean=1.5)
    f.at(592, 258, -1, size(258), 256)
    folk(f, "elf", "q", skin="fair", hair="dark", style="long", top="plum", skirt="plum", near=(-7, -46), far=(13, -44), far_front=True)
    f.at(590, 262, 1, s)
    table(f, -42, 42, 28, "dusk")
    for x, d, h in ((-34, "teal", 11), (-25, "rust", 8), (-17, "slate", 12)):
        f.poly([(x - 3.6, -30), (x - 4.4, -30 - h * 0.6), (x - 1.8, -30 - h), (x + 1.8, -30 - h), (x + 4.4, -30 - h * 0.6), (x + 3.6, -30)], d, 0.4, soft=1.6)
    for i, d in enumerate(("bluecloth", "rose", "gold", "cream")):
        f.limb([(2 + i * 9, -32 - (i % 2), 2.8), (6 + i * 9, -37 - (i % 2), 2.8)], d, 0.3)
    cloth()
    f.ink([(-39, -94), (-39, -82)], "iron", 0.3)
    lantern(f, -39, -82, 1.3)


def blue_tent(f):
    f.at(572, 222, -1, size(226), 226)
    tent(f, 104, 92, 66, "bluecloth", "bluecloth", "cream", 0.5)


def ochre_tent(f):
    f.at(34, 240, 1, size(240))
    tent(f, 104, 86, 74, "gold", "gold", None, 0.5)


def handcart(f):
    """In front on the right: a two wheeled cart with sacks, a lantern and rolled rugs."""
    f.at(520, 338, 1, 1.08)
    f.cast(0, 0, 50, 6)
    wheel(f, 13, -23, 18, through=True, tone=-1.4)  # the far one
    f.limb([(-34, -22, 1.8), (-72, -26, 1.7)], "wood", -0.6)
    f.poly([(-40, -44), (46, -44), (42, -20), (-36, -20)], "wood", 0, smooth=False, soft=3)
    for q in (-36, -28):
        f.line([(-38, q), (44, q)], -1)
    for x, d, w, h in ((-24, "canvas", 13, 21), (0, "wool", 14, 25), (24, "canvas", 12, 19)):
        m = f.poly([(x - w, -44), (x - w * 1.12, -44 - h * 0.45), (x - w * 0.8, -44 - h * 0.8), (x - 3, -44 - h * 0.92), (x + 3, -44 - h * 0.92), (x + w * 0.8, -44 - h * 0.76), (x + w * 1.12, -44 - h * 0.4), (x + w, -44)], d, 0.3, soft=4)
        f.oval(x + 0.5, -45 - h, 3.4, 2.6, d, 0.4, soft=1.2)
        f.line([(x - 3, -44 - h * 0.86), (x - 5, -50)], -0.9, m)
        f.line([(x + 4, -44 - h * 0.84), (x + 5, -52)], -0.8, m)
        f.ink([(x - 3, -44 - h * 0.9), (x + 3, -44 - h * 0.9)], "leather", 0)
    f.limb([(-30, -50, 4.6), (16, -49, 4.6)], "wine", 0.4, soft=2)
    for q in (-22, -9, 4):
        f.line([(q, -54), (q + 1, -45)], 1.1)
    f.poly([(-42, -47), (48, -47), (48, -43), (-42, -43)], "wood", 0.9, smooth=False, soft=1)
    wheel(f, 6, -20, 19, through=True)
    f.limb([(-40, -44, 1.2), (-40, -62, 1.1), (-46, -62, 0.9)], "wood", 0.3)
    lantern(f, -46, -61, 1.6)


def carter(f):
    f.at(438, 342, 1, size(330))
    folk(f, "human", "q", skin="olive", hair="dark", beard="dark", top="moss", low="umber", vest="post", belt="leather", scarf="ochre", near=(-7, -36), far=(15, -47), far_front=True, gear="felt", gear_dye="umber", band="ochre", r=10.6, look=0.6)
    f.limb([(-9, -58, 1), (0, -46, 1), (9, -36, 1)], "leather", 0.2)
    f.poly([(4, -41), (15, -39), (14, -28), (3, -30)], "leather", 0.5, smooth=False, soft=1.6)
    f.line([(4, -36), (14, -34)], -1)


def trader(f):
    """A dwarf at the tail of the cart, weighing a sack, his back half to us."""
    f.at(594, 344, -1, 1.1)
    folk(f, "dwarf", "r", skin="ruddy", hair="dark", top="rust", low="umber", vest="umber", belt="leather", gear="cap", gear_dye="leather", band="wool", near=(8, -26), far=(13, -28), look=0.8)
    f.poly([(7, -24), (6, -34), (12, -39), (19, -35), (20, -25), (13, -22)], "canvas", 0.4, soft=2.6)
    f.ink([(9, -37), (16, -37)], "rope", 0)


def carrier(f):
    """A post carrier with a full bag, just come down the road."""
    f.at(288, 252, -1, size(252))
    folk(f, "human", "q", skin="fair", hair="blond", style="bun", top="post", low="slate", coat=True, hem=-26, belt="leather", near=(-10, -34), far=(13, -46), far_front=True, look=0.6, mouth=True)
    f.limb([(-7, -58, 1), (6, -38, 1)], "straw", 0)
    f.poly([(2, -40), (13, -39), (12, -27), (1, -28)], "leather", 0.6, smooth=False, soft=1.6)
    f.at(257, 257, 1, size(257))
    folk(f, "brim", "q", skin="tan", hair="silver", top="gold", low="pine", vest="umber", shoes="tan", gear="tall", gear_dye="moss", band="straw", r=9.6, near=(-7, -15), far=(14, -28), far_front=True, mouth=True)


def three_right(f):
    """By the house: an elf with a jug, a woman with bread, an old man on the step."""
    f.at(436, 252, 1, size(252))
    folk(f, "human", "q", skin="deep", hair="crow", style="bun", top="rose", skirt="wine", apron="cream", near=(-3, -44), far=(9, -44), far_front=True, mouth=True)
    f.poly([(-6, -48), (12, -48), (10, -43), (-4, -43)], "straw", -0.3, smooth=False)
    loaf(f, 0, -47, 5)
    loaf(f, 7, -47, 4.4)
    f.at(414, 249, 1, size(249))
    folk(f, "elf", "side", skin="fair", hair="blond", style="long", top="elfgreen", skirt="elfgreen", hem=-3, belt="straw", near=(10, -45), far=(12, -43), look=0.8)
    f.poly([(9, -44), (15, -44), (16, -36), (12, -33), (8, -36)], "bluecloth", 0.5)
    f.at(497, 246, -1, size(246))
    folk(f, "dwarf", "q", skin="tan", hair="silver", beard="silver", beardlong=7, top="slate", low="umber", vest="moss", belt="leather", near=(-6, -20), far=(11, -26), far_front=True, gear="felt", gear_dye="wine", band="straw", r=10)
    f.limb([(12, -30, 0.9), (13, 0, 0.9)], "wood", 0.2)


def bunting(f):
    """Little flags from the lamp's post to the eave, without any sign on them."""
    pts = [(361, 184), (372, 193), (384, 198), (396, 198), (407, 194)]
    f.at(0, 0, 1, 1, 262)
    line = pbp.curve(pts + pts[::-1], 6)[: 6 * 4 + 1]
    f.ink(line, "rope", -0.6)
    for i, d in enumerate(("red", "cream", "bluecloth", "gold", "elfgreen", "rose")):
        x, y = line[2 + i * 4]
        f.poly([(x - 2.6, y), (x + 2.8, y + 0.4), (x + 0.4 + (i % 2), y + 7)], d, 0.4, smooth=False, soft=0.9)


def far_people(f, near=False):
    """On the road behind: more of them, still coming."""
    who = [
        (212, 229, 1, "dwarf", dict(view="q", skin="ruddy", hair="ginger", beard="ginger", beardlong=4, top="bluecloth", low="umber", gear="cap", gear_dye="slate", band="wool", near=(-11, -26))),
        (219, 208, 1, "human", dict(view="q", skin="tan", hair="dark", top="linen", low="slate", vest="moss", near=(-9, -38), far=(10, -40))),
        (208, 209, 1, "child", dict(view="q", skin="tan", hair="dark", top="rose", skirt="wine", near=(-6, -18), far=(8, -30))),
        (196, 192, 1, "elf", dict(view="q", skin="fair", hair="silver", top="elfblue", skirt="elfblue", near=(-8, -44))),
        (178, 183, 1, "human", dict(view="q", skin="fair", hair="chestnut", top="wine", low="umber", gear="felt", gear_dye="umber")),
        (166, 178, 1, "brim", dict(view="q", skin="fair", hair="dark", top="gold", low="moss", gear="round", r=11)),
        (146, 168, 1, "human", dict(view="q", skin="fair", hair="dark", top="slate", low="umber")),
        (138, 163, 1, "dwarf", dict(view="q", skin="fair", hair="dark", beard="dark", top="rust", low="umber")),
        (122, 155, 1, "human", dict(view="q", skin="fair", hair="dark", top="moss", low="umber")),
    ]
    for i, (x, y, way, kind, k) in reversed(list(enumerate(who))):
        if (y > 200) != near:
            continue
        f.at(x, y, way, size(y))
        folk(f, kind, **k)
        if i in (0, 3, 6, 8):
            hx, hy = k.get("near", (-9, -36))
            lantern(f, hx, hy, 1.5 if size(y) > 0.35 else 2.6)


def bench_family(f):
    """At our side of the fire, backs to us: two Brimmers on a bale."""
    f.at(74, 352, 1, 1.2)
    f.cast(0, 0, 32, 5)
    m = f.poly([(-31, -17), (31, -17), (32, 0), (-32, 0)], "straw", -0.4, smooth=False, soft=2.5)
    for q in (-13, -8, -4):
        f.line([(-30, q), (30, q)], -0.6, m)
    for q in (-14, 14):
        f.ink([(q, -17), (q, 0)], "rope", -1)
    for x, hair, top, vest, dye, band, style in ((-13, "dark", "rust", None, "straw", "teal", "plait"), (13, "silver", "linen", "slate", "umber", "wine", "short")):
        b = f.poly([(x - 9, -15), (x - 9.4, -24), (x - 6, -35), (x, -36.4), (x + 6, -35), (x + 9.4, -24), (x + 9, -15)], top, 0, soft=2.8)
        if vest:
            f.poly([(x - 8, -15), (x - 8, -25), (x - 4, -35), (x + 4, -35), (x + 8, -25), (x + 8, -15)], vest, 0, soft=2.4, under=b)
        f.line([(x - 2, -17), (x + 1, -30)], -0.9, b)
        for q in (-1, 1):
            f.limb([(x + q * 7, -31, 2.8), (x + q * 10.4, -23, 2.5), (x + q * 7, -17, 2.1)], top, 0.1)
        pbp.head(f, x, -41, KIN["brim"], "back", "fair", hair, style, None, 0, "round" if x < 0 else "felt", dye, band, -3 if x < 0 else 4, 11)


# --- people who move: name, step, order, window, cells


def stirrer(f, i):
    """A Brimmer cook at the pot, her spoon going round."""
    f.at(228, 301, -1, 1.0)
    hx, hy = ((14, -33), (17, -34.4), (19.6, -32.6))[i]
    f.limb([(hx, hy, 0.9), (30 + (i - 1) * 2.4, -26, 0.9)], "wood", 0.7)
    folk(f, "brim", "side", skin="fair", hair="chestnut", style="bun", top="linen", skirt="bluecloth", vest="wine", apron="cream", shoes="fair", gear="flat", gear_dye="straw", band="wine", r=10.6, near=(hx, hy), far=(hx + 2, hy + 1), lean=1 + i * 0.4, bow=0.4 * i)


def toaster(f, i):
    """A dwarf woman by the fire who lifts her mug to someone."""
    f.at(252, 318, -1, size(306))
    up = (0, 7, 14)[i]
    folk(f, "dwarf", "q", skin="fair", hair="ginger", style="plait", top="green", skirt="umber", vest="gold", belt="leather", near=(-9, -17), far=(14, -27 - up), far_front=True, look=0.4, bow=-0.3 * i, mouth=i > 0)
    f.poly([(12, -27 - up), (19, -27 - up), (19, -34 - up), (12, -34 - up)], "wood", 0.6, smooth=False, soft=1.4)
    f.ink([(12, -34 - up), (18, -34 - up)], "cream", 0.8)


def greeter(f, i):
    """A rider beside the grey horse; the arm goes up to a friend when the farmer is past."""
    f.at(392, 306, -1, size(302))
    hand = ((11, -33), (16, -62), (12, -82))[i]
    folk(f, "human", "q", skin="brown", hair="crow", top="ochre", low="umber", vest="leather", scarf="red", belt="leather", near=(-9, -34), far=hand, far_front=True, bend=(1, 1), look=0.4, bow=-0.4 * i, mouth=i > 0)
    if i:  # the open hand: palm, fingers, thumb, a step lighter than the face
        x, y = hand
        f.limb([(x, y, 1.6), (x + 0.2, y - 2.2, 2.0)], "brown", 1.0)
        for u, v in ((-3.4, -3.6), (-1.6, -7), (0.4, -7.6), (2.4, -6.6)):
            f.limb([(x + u * 0.5, y - 2, 0.5), (x + u, y + v, 0.5)], "brown", 1.2)


def hopper(f, i):
    """A Brimmer child who sees the flame go up, and hops."""
    f.at(306, 330, 1, 0.94)
    folk(f, "child", "r", skin="tan", hair="ginger", top="ochre", low="pine", shoes="tan", gear="round", gear_dye="straw", band="red", r=9.4, look=0.6,
         near=((6, -16), (8, -17), (10.4, -46))[i], far=((-6, -16), (-8, -17), (-14, -41))[i], step=(1.6, -1.6), lift=((0, 0), (0, 0), (5, 6))[i], drop=(0, 2, -6)[i])


def grey_horse(f):
    f.at(424, 304, 1, size(300))
    horse(f, "horsegrey", "mane", 0.25, "wine")


def dressed(f, near, end, flame, **k):
    """The farmer of `arrival`, from behind: straw hat, brown hair, blue shirt, brown trousers, a taper in the hand."""
    folk(f, "human", "r", skin="fair", hair="chestnut", top="blue", low="umber", shoes="leather", belt="leather", gear="round", gear_dye="straw", band="umber", r=11.8, near=near, look=0.5, **k)
    f.line([(3, -53), (2, -40)], -0.8)
    f.limb([(near[0] - 1, near[1] + 6, 0.6), end + (0.6,)], "bread", 0.6, contact=0)
    f.limb([(near[0], near[1] + 1, 1.8), (near[0] + 0.6, near[1] - 1.6, 1.6)], "fair", 0.5)
    ex, ey = end
    if flame:
        f.shine([(ex, ey - 6), (ex + 1.8, ey - 1.6), (ex, ey + 1), (ex - 1.8, ey - 1.6)], "ffb84e")
        f.shine([(ex, ey - 3.6), (ex + 1, ey - 1.4), (ex, ey + 0.2), (ex - 1, ey - 1.4)], "fff4c4")


def patch(f):
    f.poly([(1.6, -18), (5.4, -18), (5.4, -13), (1.6, -13)], "slate", 0.6, smooth=False, soft=0.8)


STAND = (326, 294)


def farmer(f, i):
    """At the post. 0 arrives with the flame, 1 lifts it, 2 holds it to the wick, 3 the arm comes down and the taper
    still burns, 4 it is out, the farmer looks up."""
    s = size(290)
    x, y = STAND
    f.at(x, y, 1, s)
    tip = (LAMP[0] - x) / s, (LAMP[1] + 9 - y) / s
    near = ((14, -50), (14.6, -66), (13.4, -80), (15.6, -68), (16, -58))[i]
    end = ((21, -66), (20.4, -83), tip, (22, -85), (22.6, -74))[i]
    dressed(f, near, end, i != 4, far=(-9, -35), bow=(0.3, 0, -0.5, -0.5, -0.6)[i], tilt=(0, -3, -6, -5, -5)[i], step=(2.2, -2.2))
    patch(f)


WALK = 18  # cells from behind the hand cart to the post
WALK_COLUMNS = 6
WALK_BOX = (300, 186, 240, 160)


def on_ground(y):
    """How far off, in metres, somebody with the feet on this row is."""
    return 3.91 * 391 / (y - HORIZON)


def walk_place(c):
    """The spot in cell c: a straight line over the ground, x and row, and the way as a vector in metres."""
    (xa, ya), (xb, yb) = (508, 335), STAND
    za, zb = on_ground(ya), on_ground(yb)
    ua, ub = (xa - 320) * za / 391, (xb - 320) * zb / 391
    q = min(1.0, c / (WALK - 1))
    u, z = ua + (ub - ua) * q, za + (zb - za) * q
    way = np.array([ub - ua, zb - za])
    return u, z, way


def walks(f, c):
    """Going away from us, over the crossing: the foot on the ground stays where it is."""
    u, z, way = walk_place(c)

    def seen(u, z):
        return 320 + u * 391 / z, HORIZON + 3.91 * 391 / z

    x, y = seen(u, z)
    s = size(y)
    f.at(x, y, -1, s)
    pace = float(np.hypot(*way)) / (WALK - 1)
    along = way / np.hypot(*way)
    beat, steps, lifts = 6, [], []
    for q in ((c + 2) % beat, (c + 5) % beat):
        if q < 3:
            off, up = (1 - q) * pace, 0.0
        else:
            t = (q - 2) / 4
            off, up = (t * 4 - 2) * pace * 0.75, 3.6 * math.sin(math.pi * t)
        fx, fy = seen(u + along[0] * off, z + along[1] * off)
        steps.append(-(fx - x) / s)
        lifts.append(up - (fy - y) / s)
    swing = math.cos(2 * math.pi * (c + 2) / beat)
    bob = -0.8 * (abs(swing) < 0.6)
    dressed(f, (13, -50 + 0.6 * swing), (19, -66 + 0.6 * swing), True, far=(-9 - 3 * swing, -34), bow=0.6 + bob, step=tuple(steps), lift=tuple(lifts))


# name, step, ground row that orders it, painter
ADDED = [
    ("fire", 1, 297, cooks),
    ("far-camp", 2, 190, far_camp),
    ("ochre-tent", 5, 240, ochre_tent),
    ("wagon", 1, 219, wagon),
    ("wagoner", 1, 225.5, wagoner),
    ("blue-tent", 3, 224, blue_tent),
    ("far-people", 6, 193, far_people),
    ("road-people", 5, 227, lambda f: far_people(f, True)),
    ("carrier", 5, 250, carrier),
    ("by-the-house", 5, 253, three_right),
    ("green-stall", 3, 262, green_stall),
    ("bread-stall", 2, 268, bread_stall),
    ("buyer", 5, 277, buyer),
    ("bunting", 6, 274.5, bunting),
    ("logs", 1, 309, logs),
    ("dwarf-on-log", 2, 311, sitter),
    ("pot", 1, 300, pot),
    ("grey-horse", 4, 304, grey_horse),
    ("handcart", 3, 338, handcart),
    ("carter", 3, 342, carter),
    ("trader", 5, 344, trader),
    ("bale", 6, 352, bench_family),
]
MOVING = [  # name, step, ground row, painter, window, cells, order, frames a second
    ("cook", 1, 301, stirrer, (182, 240, 64, 68), 3, [0, 1, 2, 1], 4),
    ("mug", 3, 318, toaster, (218, 246, 60, 78), 3, [0, 0, 0, 1, 2, 2, 2, 1], 4),
    ("rider", 4, 306, greeter, (358, 214, 58, 98), 3, [0, 0, 1, 2, 1, 2, 1, 2, 2, 1, 0, 0], 5),
    ("child", 6, 330, hopper, (280, 268, 52, 68), 3, [0, 0, 0, 1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 0, 0, 0], 8),
]
FARMER = (296, 196, 70, 104)


def build():
    """Everything painted, not yet lit."""
    parts = []
    for name, step, order, fn in ADDED:
        f = Art()
        fn(f)
        parts.append((name, step, order, f))
    moving = []
    for name, step, order, fn, box, n, seq, fps in MOVING:
        cells = []
        for i in range(n):
            f = Art(*box)
            fn(f, i)
            cells.append(f)
        moving.append((name, step, order, cells, box, seq, fps))
    farm = []
    for i in range(5):
        f = Art(*FARMER)
        farmer(f, i)
        farm.append(f)
    for c in range(WALK):
        f = Art(*WALK_BOX)
        walks(f, c)
        farm.append(f)
    return base(), parts, moving, farm


def lit(parts, moving, farm, b):
    out = {}
    casters = list(b.shadows)
    for p in parts:
        casters += p[3].shadows
    casters += [s for m in moving for s in m[3][0].shadows] + farm[0].shadows
    empty = b.lev.copy()
    b.shade_ground()
    out["base"] = b.render(DUSK, LAMPS, 0)[..., :3]
    own = [s for p in parts if p[0] not in ("far-people", "road-people") for s in p[3].shadows]
    out["base1"] = b.render(DUSK, LAMPS[:1], 1, [c for c in casters if c[1] > 262 and abs(c[0] - FIRE[0]) > 16])[..., :3]
    b.lev = empty
    b.shade_ground(b.shadows + own)
    out["base2"] = b.render(DUSK, LAMPS, 2, [c for c in casters if abs(c[0] - POST[0]) > 4 and c[2] < 60 and (abs(c[0] - FIRE[0]) > 16 or c[2] < 12)])[..., :3]
    out["parts"] = [(n, s, o, f.picture(DUSK, LAMPS, 1), f.picture(DUSK, LAMPS, 2, dark=70)) for n, s, o, f in parts]
    out["moving"] = [(n, s, o, [(c.picture(DUSK, LAMPS, 1), c.picture(DUSK, LAMPS, 2, dark=70)) for c in cells], box, seq, fps) for n, s, o, cells, box, seq, fps in moving]
    tapers = [Lamp(342, 238, 288, 13, 0.9, 1), Lamp(342, 222, 288, 14, 0.9, 1), Lamp(LAMP[0] - 1, LAMP[1] + 5, 288, 15, 0.9, 1), Lamp(343, 220, 288, 14, 0.9, 1), None]
    for c in range(WALK):
        u, z, _ = walk_place(c)
        y = HORIZON + 3.91 * 391 / z
        tapers.append(Lamp(320 + u * 391 / z - 19 * size(y), y - 66 * size(y), y - 4, 13, 0.9, 1))
    done = [(c.picture(DUSK, [*LAMPS, q] if q else LAMPS, 1), c.picture(DUSK, LAMPS, 2, dark=70)) for c, q in zip(farm, tapers)]
    out["farmer"], out["walk"] = done[:5], done[5:]
    # The first cells straighten up behind the load of the hand cart, so that nobody appears out of the air.
    for c, down in enumerate((42, 24, 9)):
        pair = []
        for p in out["walk"][c]:
            q = np.zeros_like(p)
            q[down : 300 - WALK_BOX[1]] = p[: 300 - WALK_BOX[1] - down]
            pair.append(q)
        out["walk"][c] = tuple(pair)
    x, y = LAMP
    out["lamp"] = []
    for k in range(4):
        f = Art(x - 10, y - 21, 20, 32)
        f.at(0, 0, 1, 1, POST[1])
        road_lamp(f, x, y, k)
        out["lamp"].append(f.render(DUSK, LAMPS, 2 if k else 1))
    for k in range(2):  # only the wick has caught: a small flame behind dark glass
        f = Art(x - 10, y - 21, 20, 32)
        f.at(0, 0, 1, 1, POST[1])
        road_lamp(f, x, y, 0)
        f.shine([(-2.4, -1 - k), (2.4, -1 - k), (3.4, 4.6), (-3.4, 4.6)], "7a4a34", 1, False)
        f.shine([(0, -1.6 - k), (1.6, 2.4), (0.8, 4.4), (-0.8, 4.4), (-1.6, 2.4)], "f6a83e", 1, False)
        f.shine([(0, 1 - k), (0.8, 3.2), (0, 4.2), (-0.8, 3.2)], "fff0b8", 1, False)
        f.ink([(-4, -1.4), (3.4, -1.4)], "iron", -0.8)
        out["lamp"].append(f.render(DUSK, [*LAMPS, Lamp(x, y + 2, POST[1], 9, 0.7, 1)], 1))
    out["flames"] = [flames(k).render(DUSK) for k in range(4)]
    out["smoke"] = [smoke(k) for k in range(4)]
    return out


def stack(o, stage, steps, tick=0, farm=None, only_still=False):
    """The picture with everything of these steps in place, lit for one stage."""
    pic = o["base2" if stage == 2 else "base1" if 1 in steps else "base"].copy()
    things = [(q, p[4 if stage == 2 else 3], 0, 0) for p in o["parts"] if p[1] in steps for q in [p[2]]]
    if not only_still:
        for name, s, q, cells, box, seq, fps in o["moving"]:
            if s in steps:
                things.append((q, cells[seq[int(tick / 24 * fps) % len(seq)]][stage == 2], box[0], box[1]))
        if farm is not None:
            things.append((294, o["farmer"][farm][stage == 2], FARMER[0], FARMER[1]))
        if stage == 2:
            things.append((274, o["lamp"][1 + (tick // 4) % 3], LAMP[0] - 10, LAMP[1] - 21))
        if 1 in steps:
            things.append((298, o["flames"][(tick // 3) % 4], FIRE[0] - 16, FIRE[1] - 26))
            things.append((299, o["smoke"][(tick // 5) % 4], FIRE[0] - 12, FIRE[1] - 122))
    for _, p, x, y in sorted(things, key=lambda t: t[0]):
        over(pic, p, x, y)
    return pic


def pack(parts, wide=640):
    """All parts on one sheet, trimmed; both lights get the same places."""
    boxes = [crop_of(np.maximum(a, b), 0) for _, _, _, a, b in parts]
    x = y = row = 0
    places = []
    for x0, y0, x1, y1 in boxes:
        w, h = x1 - x0, y1 - y0
        if x + w > wide:
            x, y, row = 0, y + row, 0
        places.append((x, y))
        x, row = x + w, max(row, h)
    sheets = [np.zeros((y + row, wide, 4), np.uint8) for _ in range(2)]
    info = []
    for (name, step, order, a, b), (x0, y0, x1, y1), (px, py) in zip(parts, boxes, places):
        for sheet, p in zip(sheets, (a, b)):
            sheet[py : py + y1 - y0, px : px + x1 - x0] = p[y0:y1, x0:x1]
        info.append(dict(name=name, step=step, order=order, rect=[px, py, x1 - x0, y1 - y0], at=[x0, y0]))
    return sheets, info


STEPS = {"1": 0.7, "2": 1.3, "3": 1.9, "4": 2.45, "5": 3.0, "6": 3.5}  # seconds
SHOT = dict(length=7.46, steps=STEPS, step_fade=0.3, walk_from=2.3, wave_from=4.0, farmer_cells=[[4.55, 0], [4.8, 1], [4.95, 2], [6.0, 3], [6.35, 4]], wick=5.2, light=[5.6, 6.6], light_steps=10)


def write(o):
    b0, b1, b2 = o["base"], o["base1"], o["base2"]
    save("crossroads.png", b0)
    save("crossroads-lit.png", b2)
    glow = np.dstack([b1, np.where((b1 != b0).any(2), 255, 0).astype(np.uint8)])
    glow[glow[..., 3] == 0] = 0
    x0, y0, x1, y1 = crop_of(glow)
    save("crossroads-fireglow.png", glow[y0:y1, x0:x1])
    sheets, info = pack(o["parts"])
    save("crossroads-parts.png", sheets[0])
    save("crossroads-parts-lit.png", sheets[1])
    people = []
    for name, step, order, cells, box, seq, fps in o["moving"]:
        save(f"crossroads-{name}.png", np.vstack([np.hstack([c[q] for c in cells]) for q in (0, 1)]))
        people.append(dict(name=name, file=f"crossroads-{name}.png", cell=[box[2], box[3]], cells=len(cells), rows=["dusk", "lit"], at=[box[0], box[1]], step=step, order=order, frames=seq, fps=fps))
    save("crossroads-farmer.png", np.vstack([np.hstack([c[q] for c in o["farmer"]]) for q in (0, 1)]))
    save("crossroads-farmer-walk.png", np.vstack([np.hstack([c[q] for c in o["walk"][a : a + WALK_COLUMNS]]) for q in (0, 1) for a in range(0, WALK, WALK_COLUMNS)]))
    save("crossroads-lamp.png", np.hstack(o["lamp"]))
    save("crossroads-fire.png", np.hstack(o["flames"]))
    save("crossroads-smoke.png", np.hstack(o["smoke"]))
    full = stack(o, 2, range(1, 7), only_still=True)
    save("crossroads-full.png", full)
    data = dict(
        size=[W, H],
        note="Make two finished pictures and blend them: DUSK = crossroads.png, then from step 1 on the fire glow, then every part, person and fire by rising order; LIT = the same with crossroads-lit.png, crossroads-parts-lit.png and row 1 of each person. "
        "Blend DUSK to LIT over shot.light in shot.light_steps equal steps, or smoothly. No fire glow and no unlit lamp in LIT. compose(t) in art-source/film/paint_crossroads.py does all of this from the files.",
        light_layer="crossroads-full.png is LIT with all still parts and without anybody who moves: a single layer to lay over everything if two stacks are too much; people, farmer, fire and lamp go on top of it again from their lit rows",
        fireglow=dict(file="crossroads-fireglow.png", at=[x0, y0], step=1, order=0),
        parts=dict(file="crossroads-parts.png", lit="crossroads-parts-lit.png", list=info),
        people=people,
        farmer=dict(file="crossroads-farmer.png", cell=[FARMER[2], FARMER[3]], cells=5, rows=["dusk", "lit"], names=["brings the flame", "lifts it", "holds it to the wick", "the arm comes down, the taper burns", "it is out, looks up"], at=[FARMER[0], FARMER[1]], order=294),
        farmer_walk=dict(file="crossroads-farmer-walk.png", cell=[WALK_BOX[2], WALK_BOX[3]], cells=WALK, columns=WALK_COLUMNS, at=[WALK_BOX[0], WALK_BOX[1]], fps=8, order=[round(HORIZON + 3.91 * 391 / walk_place(c)[1], 1) for c in range(WALK)], note="cells 0 to 17 dusk, then the same lit; never fades: from shot.walk_from the farmer straightens up (cells 0 to 2) and comes out from behind the hand cart, which stands there since step 3; order changes from cell to cell"),
        lamp=dict(file="crossroads-lamp.png", cell=[20, 32], cells=6, at=[LAMP[0] - 10, LAMP[1] - 21], flame=list(LAMP), order=274, names=["cold", "lit", "lit, left", "lit, right", "wick", "wick, taller"], wick=[4, 5], frames=[1, 2, 1, 3], fps=6, note="cell 0 is already in crossroads.png and needs no pasting; cells 1 to 3 only in LIT, 4 and 5 only in DUSK from shot.wick on"),
        fire=dict(file="crossroads-fire.png", cell=[32, 30], cells=4, at=[FIRE[0] - 16, FIRE[1] - 26], order=298, step=1, fps=8),
        smoke=dict(file="crossroads-smoke.png", cell=[34, 96], cells=4, at=[FIRE[0] - 12, FIRE[1] - 128], order=299.5, step=1, fps=5, note="half clear; loops without a jump"),
        shot=SHOT,
    )
    (OUT / "crossroads.json").write_text(json.dumps(data, indent=1) + "\n")


_FILES = {}


def _file(name):
    if name not in _FILES:
        im = Image.open(OUT / name)
        _FILES[name] = np.array(im.convert("RGBA" if im.mode == "RGBA" else "RGB"))
    return _FILES[name]


_MERGED = {}


def _still(lit_, info, names):
    """Parts that stand fully there and follow each other in depth, as one trimmed layer; kept for the next frame."""
    key = (lit_, names)
    if key not in _MERGED:
        sheet = _file(info["parts"]["lit" if lit_ else "file"])
        rgb, clear = np.zeros((H, W, 3)), np.ones((H, W, 1))
        for p in info["parts"]["list"]:  # by rising order
            if p["name"] in names:
                (x, y, w, h), (ax, ay) = p["rect"], p["at"]
                q = sheet[y : y + h, x : x + w]
                a = q[..., 3:] / 255
                box = np.s_[ay : ay + h, ax : ax + w]
                rgb[box] = rgb[box] * (1 - a) + q[..., :3] * a
                clear[box] *= 1 - a
        a = 1 - clear
        out = np.dstack([np.divide(rgb, a, out=np.zeros_like(rgb), where=a > 0), a * 255])
        out = np.round(out).astype(np.uint8)
        x0, y0, x1, y1 = crop_of(out)
        _MERGED[key] = (out[y0:y1, x0:x1], (x0, y0))
    return _MERGED[key]


def compose(t):
    """The picture at t seconds, put together from the saved files."""
    if "json" not in _FILES:
        _FILES["json"] = json.loads((OUT / "crossroads.json").read_text())
        _FILES["json"]["parts"]["list"].sort(key=lambda p: p["order"])
    j = _FILES["json"]
    shot = j["shot"]
    k = np.clip((t - shot["light"][0]) / (shot["light"][1] - shot["light"][0]), 0, 1)
    k = math.floor(k * shot["light_steps"] + 1e-6) / shot["light_steps"]
    come = {int(s): float(np.clip((t - at) / shot["step_fade"], 0, 1)) for s, at in shot["steps"].items()}
    pics = []
    for lit_ in (0, 1):
        if k == 1 - lit_:  # nothing of this one is seen
            pics.append(0.0)
            continue
        pic = _file("crossroads-lit.png" if lit_ else "crossroads.png").copy()

        def cell(p, i, row=0):
            w, h = p["cell"]
            return _file(p["file"])[row * h : row * h + h, i * w : i * w + w]

        since = {"rider": shot["wave_from"]}  # the others move all the time
        moves = [(p["order"], cell(p, p["frames"][int(max(0, t - since.get(p["name"], 0)) * p["fps"]) % len(p["frames"])], lit_), p["at"], come[p["step"]]) for p in j["people"]]
        for q in ("fire", "smoke"):
            moves.append((j[q]["order"], cell(j[q], int(t * j[q]["fps"]) % 4), j[q]["at"], come[1]))
        lamp = j["lamp"]
        if lit_:
            moves.append((lamp["order"], cell(lamp, lamp["frames"][int(t * 6) % 4]), lamp["at"], 1))
        elif t >= shot["wick"]:
            moves.append((lamp["order"], cell(lamp, lamp["wick"][int(t * 6) % 2]), lamp["at"], 1))
        c = math.floor((t - shot["walk_from"]) * j["farmer_walk"]["fps"] + 1e-6)
        if t >= shot["farmer_cells"][0][0]:
            i = max(c for at, c in shot["farmer_cells"] if t >= at)
            moves.append((j["farmer"]["order"], cell(j["farmer"], i, lit_), j["farmer"]["at"], 1))
        elif c >= 0:
            p = j["farmer_walk"]
            c, n = min(c, p["cells"] - 1), p["columns"]
            moves.append((p["order"][c], cell(p, c % n, c // n + p["cells"] // n * lit_), p["at"], 1))
        moves = sorted((m for m in moves if m[3] > 0), key=lambda m: m[0])
        if not lit_ and come[1] > 0:
            moves.insert(0, (0, _file("crossroads-fireglow.png"), j["fireglow"]["at"], come[1]))
        things, run = [], []
        sheet = _file(j["parts"]["lit" if lit_ else "file"])

        def close():
            if run:
                things.append((*_still(lit_, j, tuple(run)), 1))
                run.clear()

        for p in j["parts"]["list"]:
            a = come[p["step"]]
            if a == 0:
                continue
            while moves and moves[0][0] <= p["order"]:
                close()
                things.append(moves.pop(0)[1:])
            if a < 1:
                close()
                x, y, w, h = p["rect"]
                things.append((sheet[y : y + h, x : x + w], p["at"], a))
            else:
                run.append(p["name"])
        close()
        things += [m[1:] for m in moves]
        for p, (x, y), a in things:
            if a < 1:
                p = p.copy()
                p[..., 3] = np.round(p[..., 3] * a)
            over(pic, p, x, y)
        pics.append(pic.astype(float))
    return np.round(pics[0] * (1 - k) + pics[1] * k).astype(np.uint8)


def main():
    if "--draft" in sys.argv:
        b, p, m, f = build()
        o = lit(p, m, f, b)
        where = sys.argv[sys.argv.index("--draft") + 1]
        Image.fromarray(o["base"]).save(where + "-empty.png")
        Image.fromarray(stack(o, 1, range(1, 7), 0, 1)).save(where + "-dusk.png")
        Image.fromarray(stack(o, 2, range(1, 7), 0, 2)).save(where + "-lit.png")
        return
    if (OUT / "crossroads.png").exists() and "--force" not in sys.argv:
        sys.exit("art-source/film/pictures/crossroads.png is there already; use --force to paint it again")
    b, p, m, f = build()
    write(lit(p, m, f, b))


if __name__ == "__main__":
    main()
