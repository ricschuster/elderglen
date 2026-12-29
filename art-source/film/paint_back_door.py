"""Paint shot `back-door` of the story film (note 151): a stranger knocks, and the cook opens.

Writes art-source/film/pictures/back-door.png (640x360, the door shut), back-door-open.png (the same place with
the door open), back-door-opening.png (3 whole pictures side by side: her arm lowered, the door
ajar, the door half open), back-door-knock.png (2 cells of the knocking arm) and back-door.json. Refuses
to overwrite them unless given --force. With --draft PATH it only saves one picture there
(--open for the second). The falling snow is left to the film.

Brushes are the kitchen's and the scullery's. The light is this shot's own: a cloudy moon on
everything, and lamplight that has to come out through the doorway to reach the snow.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_doorsill as door  # noqa: E402
import paint_kitchen as kit  # noqa: E402
import paint_plates as inside  # noqa: E402
from paint_kitchen import HOUSE, NAMES, Frame, shape, smoothstep, toward, trace  # noqa: E402
from paint_plates import EVERY, braid, dot, front_face, straw_hat, timber  # noqa: E402
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
W, H = 640, 360
YY, XX = np.mgrid[0:H, 0:W]
BACK = 300  # the wall's foot
DEEP = 2.0  # each row of snow toward us is this far
DOORWAY = (382, 470, 122, 299)
SHUT, AJAR, HALF, OPEN = 0, 1, 2, 3
SWING = {AJAR: 40, HALF: 68}  # how far the leaf has turned inward, in degrees


def leaf_at(turned, part=1.0):
    """x, top and foot of the leaf at a part of its width from the hinge. The vanishing point is the
    one that the leaf of the open picture, seen nearly edge on, already has."""
    x0, x1, y0, y1 = DOORWAY
    a = math.radians(turned)
    k = 1 / (1 + (x1 - x0) * part * math.sin(a) / 1207)
    return 264 + (x1 - (x1 - x0) * part * math.cos(a) - 264) * k, 196 + (y0 - 196) * k, 196 + (y1 - 196) * k


def gap_end(opened):
    return leaf_at(SWING[opened])[0] if opened in SWING else DOORWAY[1]

if "snow" not in NAMES:
    kit.material("snow", kit.cloth_ramp("dfe5ec"), 0.3)
    kit.material("bark", kit.cloth_ramp("6a4a38"), 0.28)
    kit.material("heart", kit.cloth_ramp("c39a66"), 0.28)


def night_ramps():
    """Each material from deep blue night to lamplight, in nine shades."""
    out = []
    for r in np.array(kit.RAMPS):
        day = r[2]
        lum = (day @ np.array([0.3, 0.59, 0.11]))[:, None]
        cold = day * 0.3 + lum * np.array([0.42, 0.52, 0.86]) * 0.7
        cold = cold * np.linspace(0.8, 0.94, len(day))[:, None] + np.array([3, 4, 14])
        five = np.array([cold, cold * 0.5 + day * 0.5, day, r[3], r[4]])
        out.append([five[k // 2] if k % 2 == 0 else (five[k // 2] + five[k // 2 + 1]) / 2 for k in range(9)])
    return np.clip(np.array(out), 0, 255)


# ---------------------------------------------------------------- the night beyond the corner


def fir(s, x, y, tall, seed, tone):
    """A snow laden fir: uneven tiers, each with a white back and a dark underside."""
    r = np.random.default_rng(seed)
    n = max(4, round(tall / 9))
    s.limb([(x, y, 1.6), (x, y - tall * 0.3, 1.2)], "bark", tone - 0.6)
    for k in range(n):
        t = k / n
        cy, wide = y - tall * (0.14 + 0.8 * t), tall * 0.27 * (1 - t) ** 0.85 + 1.5
        a, b = wide * r.uniform(0.8, 1.2), wide * r.uniform(0.8, 1.2)
        deep = tall / n * 1.25
        s.part([(x - a, cy + 2), (x - a * 0.4, cy - deep * 0.5), (x, cy - deep), (x + b * 0.4, cy - deep * 0.5), (x + b, cy + 2), (x + b * 0.4, cy + 1), (x, cy + 3), (x - a * 0.5, cy + 1)], "teal", tone - 1.0, 4, smooth=False, rim=0.5)
        s.part([(x - a * 0.9, cy + 0.5), (x - a * 0.35, cy - deep * 0.5), (x, cy - deep), (x + b * 0.25, cy - deep * 0.5), (x + b * 0.5, cy - 1), (x - a * 0.2, cy - 1.5)], "snow", tone - 1.4, 3, smooth=False, rim=0.4)


def bare_tree(s, x, y, tall, seed, tone):
    r = np.random.default_rng(seed)

    def grow(ax, ay, way, far, thick):
        bx, by = ax + math.cos(way) * far, ay - math.sin(way) * far
        s.limb([(ax, ay, thick), (bx, by, thick * 0.7)], "bark", tone, rim=0.4)
        if thick > 0.75:
            s.stroke([(ax, ay - thick), (bx, by - thick * 0.7)], 1.5)
        if far > 5:
            for turn in (r.uniform(0.3, 0.7), -r.uniform(0.2, 0.7)):
                grow(bx, by, way + turn, far * r.uniform(0.62, 0.8), thick * 0.66)

    grow(x, y, math.pi / 2 + 0.1, tall * 0.36, 2.4)


def draw_night(s):
    sky = np.interp(YY, [0, 60, 130, 200, 235], [0.3, 0.9, 1.8, 2.9, 3.6]) + 0.55 * noise2(H, W, 11, 70, 901) + 0.25 * noise2(H, W, 5, 25, 902)
    tones = np.array([rgb(c) for c in "0f1330 161b3f 1f264f 2b3462 394374".split()], float)
    idx = clean(np.clip(np.floor(sky), 0, 4).astype(int), EVERY, 3)
    s.fix[:] = tones[idx]
    # A far white slope, a wood on it, and a nearer rise.
    ground = [
        ([(0, 214), (60, 204), (120, 212), (180, 206), (640, 206)], "4a5686", "5a6797", 911),
        ([(0, 244), (50, 238), (110, 246), (190, 236), (640, 236)], "5a6899", "6f7eae", 912),
    ]
    for k, (pts, low, high, seed) in enumerate(ground):
        top = door.line(pts, 1.0, seed)
        m = YY >= top[None, :]
        roll = noise2(H, W, 4, 34, seed + 5) - 0.05 * (YY - top[None, :])
        s.fix[m] = rgb(low)
        s.fix[m & ((roll > 0.1) | (YY < top[None, :] + 2))] = rgb(high)
        r = np.random.default_rng(seed + 9)
        for _ in range((46, 9)[k]):
            x = r.uniform(0, 176)
            if k == 0 and noise1(W, 24, 913)[int(x)] < -0.25:
                continue
            tall, y = r.uniform(6, 13) * (1 + k * 0.7), top[int(x)] + r.uniform(0, 3)
            for i in range(int(tall)):
                half = (i / tall) * tall * 0.24 * (0.7 + 0.5 * (i % 3 == 2))
                for px in range(round(x - half), round(x + half) + 1):
                    if 0 <= px < W:
                        s.fix[int(y - tall + i), px] = rgb("56659a" if px < x - half * 0.3 and i % 3 else "2a3563")


def draw_snow(s):
    """Deep snow, heaped at the wall and the wood pile, trodden only by her."""
    foot = 297 + 2.2 * noise1(W, 30, 920) + 0.8 * noise1(W, 9, 921)
    foot = foot - 5 * np.exp(-(((XX[0] - 500) / 22) ** 2)) - 5 * np.exp(-(((XX[0] - 340) / 20) ** 2)) - 6 * np.exp(-(((XX[0] - 628) / 30) ** 2))
    clear = (XX[0] > 377 - 3 * noise1(W, 4, 927)) & (XX[0] < 475)
    foot = np.where(clear, 305 + 0.8 * noise1(W, 6, 928), foot)
    left = door.line([(0, 268), (70, 274), (130, 284), (178, 294), (640, 300)], 1.0, 922)
    foot = np.where(XX[0] < 176, left, foot)
    m = YY >= foot[None, :]
    h = 3.4 * noise2(H, W, 12, 60, 923) + 1.7 * noise2(H, W, 7, 26, 924) + 0.5 * noise2(H, W, 3.4, 12, 925)
    h -= 7 * np.exp(-(((XX - 424) / 40) ** 2) - ((YY - 306) / 14) ** 2)  # swept a little before the door
    for i, (x, y) in enumerate(STEPS):  # her way here
        turn = 0.2 if i % 2 else 0.0
        a, b = 8 + (y - 320) * 0.07, 3.1 + (y - 320) * 0.03
        u, v = (XX - x) + (YY - y) * 1.2, (YY - y) - (XX - x) * (0.1 + turn * 0.3)
        q = np.hypot(u / a, v / b)
        h -= 3.6 * smoothstep(1.15, 0.7, q)
        h += 1.1 * np.exp(-(((q - 1.3) / 0.25) ** 2))
    gy, gx = np.gradient(h)
    n = np.dstack([-gx * 1.2, np.ones((H, W)), -gy * 1.1 + 0.15])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    pos = np.dstack([XX, np.maximum(0, h), (YY - BACK) * DEEP]).astype(float)
    s.lay(m, "snow", 0.0, n, pos)
    dent = np.zeros((H, W))
    for i, (x, y) in enumerate(STEPS):
        a, b = 8 + (y - 320) * 0.07, 3.1 + (y - 320) * 0.03
        q = np.hypot(((XX - x) + (YY - y) * 1.2) / a, ((YY - y) - (XX - x) * 0.1) / b)
        dent = np.maximum(dent, smoothstep(1.0, 0.7, q))
    s.tone[m] -= 1.5 * dent[m]
    s.dull[m] = np.clip((foot[None, :] + 4 - YY) / 5, 0, 1)[m] * 0.8
    r = np.random.default_rng(926)
    for _ in range(50):  # a grain of ice here and there
        x, y = int(r.integers(4, 630)), int(r.integers(306, 356))
        s.tone[y, x] += 1.3
    s.near = foot


STEPS = [(96, 356), (128, 351), (150, 358), (186, 349), (206, 353), (240, 342), (262, 347), (292, 336), (312, 341), (336, 331)]

# ---------------------------------------------------------------- the hall's back wall


def draw_wall(s, opened):
    door.mat[:] = 0
    x0 = 172
    m = (XX >= x0) & (YY < 304) & (YY > 20)
    v = 3.0 + 0.5 * noise2(H, W, 13, 24, 931) + 0.4 * noise2(H, W, 5, 8, 932)
    door.fill(m, door.COB, v)
    for path in CRACKS:
        for x, y in trace(path):
            door.lvl[y, x] = 1
            if door.lvl[y, x + 1] > 1:
                door.lvl[y, x + 1] = 4
    low = (XX >= x0 - 2) & (YY >= 236) & (YY < 304)
    door.fill(low, door.STONE, np.zeros((H, W)))
    door.rubble(x0 - 2, 384, [236, 15, 12, 16, 13, 14], 933, edge=True)
    door.rubble(468, 660, [236, 13, 16, 12, 15, 14], 934, edge=True)
    kit.borrow(s, m | low, HOUSE)
    timber(s, [(168, 40), (184, 40), (185, 236), (169, 236)], 935, 3, 3, cast=(4, 2, 0.9))
    timber(s, [(300, 40), (312, 40), (313, 230), (299, 230)], 936, 3, 2, cast=(4, 2, 0.9))
    timber(s, [(556, 40), (568, 40), (568, 230), (555, 230)], 937, 3, 2, cast=(4, 2, 0.9))
    slant = shape([(185, 176), (185, 164), (246, 229), (240, 236)], False)
    off = ((YY - 170) - (XX - 185) * 1.05) / 1.45
    grain = np.sin(off * 2.1 + 1.6 * noise2(H, W, 24, 24, 938)) + 0.5 * noise2(H, W, 9, 9, 939)
    s.lay(slant, "wood", 0.2 + (grain > 0.8) * 0.8 - (grain < -0.8) * 0.9, (0, 0, 1))
    s.tone[slant & ~kit.move(slant, 1, 0)] += 1.0
    s.tone[slant & ~kit.move(slant, -1, 0)] -= 1.4
    timber(s, [(166, 228), (384, 227), (384, 237), (166, 238)], 939, 4, 3, "x", cast=(0, 3, 0.9))
    timber(s, [(468, 227), (640, 229), (640, 239), (468, 237)], 940, 4, 2, "x", cast=(0, 3, 0.9))
    # A shuttered window, no light behind it.
    timber(s, [(584, 128), (626, 128), (626, 180), (584, 180)], 941, 2, 2)
    s.stroke([(605, 128), (605, 180)], -2.4)
    for y in (138, 166):
        timber(s, [(586, y), (624, y), (624, y + 4), (586, y + 4)], 942 + y, 3, 2, "x")
    timber(s, [(578, 121), (632, 120), (632, 128), (578, 129)], 943, 5, 2, "x", cast=(0, 4, 1.0))
    timber(s, [(578, 180), (632, 180), (634, 187), (576, 187)], 944, 6, 3, "x", cast=(0, 5, 1.0))
    timber(s, [(579, 128), (585, 128), (585, 181), (579, 181)], 945, 4, 2)
    timber(s, [(625, 128), (631, 128), (631, 181), (625, 181)], 946, 4, 2)
    s.part([(576, 180), (584, 177), (600, 178), (616, 176), (630, 178), (634, 181), (620, 183), (600, 182), (584, 183)], "snow", 0, 3)
    if opened:
        draw_inside(s, opened)
        if opened == HALF:  # she is still behind it, coming round with it
            cook(s, 421, 297)
            s.who, s.ground = 0, BACK
        if opened in SWING:
            draw_turned(s, opened)
    else:
        draw_leaf(s)
    timber(s, [(370, 118), (383, 118), (384, 302), (369, 302)], 947, 6, 3, cast=(-3, 2, 0.8))
    timber(s, [(469, 118), (482, 118), (483, 302), (469, 302)], 948, 6, 2, cast=(4, 2, 0.8))
    timber(s, [(360, 109), (392, 106), (426, 105), (460, 106), (492, 109), (492, 123), (460, 121), (426, 120), (392, 121), (360, 123)], 949, 8, 3, "x", cast=(0, 5, 1.2))
    s.part([(361, 110), (376, 105), (398, 103), (424, 102), (452, 102), (476, 104), (491, 109), (470, 108), (426, 106), (384, 108)], "snow", 0.1, 3)
    # The door stone.
    sill = shape([(376, 297), (476, 297), (480, 305), (372, 305)], False)
    nz = noise2(H, W, 2.4, 9, 950)
    s.ground = BACK
    s.lay(sill, "stone", 0.3 + (nz > 0.4) * 0.6 - (nz < -0.4) * 0.6, (0, 0.9, 0.4), np.dstack([XX, 0 * XX + 1, (YY - 298) * 2.0]).astype(float))
    s.lay(sill & (YY > 302), "stone", -0.8, (0, 0.1, 1), np.dstack([XX, 0 * XX + 1, 0 * XX + 9]).astype(float))


CRACKS = [
    [(224, 70), (220, 80), (226, 90), (222, 101), (228, 112)],
    [(222, 101), (214, 107), (212, 115)],
    [(340, 150), (344, 160), (339, 171), (343, 182)],
    [(520, 84), (524, 95), (518, 106)],
]


def draw_leaf(s):
    """The door, shut: five boards, two straps, and one thin line of light at its foot."""
    x0, x1, y0, y1 = DOORWAY
    edges = [x0, 400, 417, 436, 452, x1]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        timber(s, [(a, y0 - 2), (b - 1, y0 - 2), (b - 1, y1 - 4 + k % 2), (a, y1 - 4 + k % 2)], 960 + k, 1, (2, 3, 2, 2, 3)[k])
    for y in (152, 262):
        for d, t in ((-1, 1.6), (0, 0.6), (1, 0.4), (2, 0.2), (3, -1.2)):
            s.ink([(396, y + d), (469, y + d)], "iron", t)
        s.ink([(394, y - 3), (393, y - 1), (393, y + 3), (394, y + 5)], "iron", 1.2)
        for x in (404, 421, 440, 458):
            dot(s, x, y, "iron", 2.6)
            dot(s, x + 1, y + 1, "iron", -1.4)
    s.limb([(392, 214, 1.6), (392, 222, 1.6)], "iron", 0.8, cast=(1, 2, 0.8))
    s.ink([(389, 209), (395, 209), (395, 226), (389, 226), (389, 209)], "iron", 0.4)
    s.dull[(XX >= x0) & (XX < x1) & (YY < y0 + 5) & (YY > y0 - 4)] = 1.4
    under = (YY >= 295) & (YY < 298) & (XX >= x0 + 1) & (XX < x1 - 1)
    s.fix[under & (YY == 295)] = rgb("b8622a")
    s.fix[under & (YY == 296)] = rgb("ffd27a")
    s.fix[under & (YY == 297)] = rgb("f0a044")
    for x in (383, 384, 433, 434, 467, 468):
        s.fix[295:298, x] = rgb("8a4524")


def draw_turned(s, opened):
    """The leaf on its way inward: the same five boards and straps, drawn together by the turn."""
    turned = SWING[opened]
    a = math.radians(turned)
    x0, x1, _, _ = DOORWAY
    edges = [(x1 - x) / (x1 - x0) for x in (x0, 400, 417, 436, 452, x1)]
    face = (-math.sin(a), 0, math.cos(a))
    ends = [leaf_at(turned, e) for e in edges]
    whole = shape([(ends[0][0], ends[0][1]), (ends[-1][0], ends[-1][1] - 2), (ends[-1][0], ends[-1][2]), (ends[0][0], ends[0][2])], False)
    s.hot &= ~whole
    for k, (p, q) in enumerate(zip(ends, ends[1:])):
        timber(s, [(p[0], p[1]), (q[0], q[1]), (q[0], q[2]), (p[0], p[2])], 960 + k, -2, (2, 3, 2, 2, 3)[k], "y", face, cast=(0, 0, 0))
        if k:
            s.stroke([(p[0], p[1] + 1), (p[0], p[2] - 1)], -1.4, whole)
    for y in (152, 262):
        far, near = leaf_at(turned, 0.84), leaf_at(turned, 0.01)
        ya, yb = (196 + (y - 196) * (e[2] - e[1]) / 177 for e in (far, near))
        for d, tone in ((-1, 1.6), (0, 0.6), (1, 0.2), (2, -1.2)):
            s.ink([(far[0], ya + d), (near[0], yb + d)], "iron", tone)
    latch = leaf_at(turned, 0.89)
    s.ink([(latch[0], 209), (latch[0], 225)], "iron", 1.2)
    s.dull[whole] = 0.5 if opened == AJAR else 0.0
    s.dull[whole & (YY < 129)] = 1.6
    # The light behind it catches the arris of the free edge.
    x, y0, y1 = ends[0]
    for y in range(round(y0) + 1, round(y1)):
        s.fix[y, round(x)] = rgb("f0a044" if 134 < y < 268 else "b8622a")


def draw_inside(s, opened=OPEN):
    """What shows past the cook: a warm passage, flags, a shelf and a lantern."""
    x0, x1, y0, y1 = DOORWAY
    hole = (XX >= x0) & (XX < x1) & (YY >= y0 - 2) & (YY < y1)
    s.ground = BACK
    door.mat[:] = 0
    door.fill(hole, door.COB, 3.0 + 0.5 * noise2(H, W, 11, 18, 970) + 0.4 * noise2(H, W, 4, 7, 971))
    kit.borrow(s, hole & (YY < 270), HOUSE, -60.0)
    s.lay(hole & (YY < 136), "wood", -1.8, (0, 0, 1), np.dstack([XX, 300 - YY, 0 * XX - 30]).astype(float))
    timber(s, [(382, 131), (470, 131), (470, 138), (382, 138)], 972, -40, 2, "x", cast=(0, 4, 1.0))
    timber(s, [(382, 222), (470, 222), (470, 228), (382, 228)], 973, -58, 2, "x")
    floor = hole & (YY >= 268)
    joint = np.isin(YY, (268, 273, 280, 289)) | ((XX - 426) * 40 // np.maximum(8, YY - 240) + (YY > 273) * 5 + (YY > 280) * 11 + (YY > 289) * 4) % 23 == 0
    s.lay(floor, "flag", 0.2 + 0.5 * (noise2(H, W, 3, 9, 974) > 0.3) - 2.0 * joint, (0, 1, 0.1), np.dstack([XX, 0 * XX, (YY - 299) * 2.0]).astype(float))
    # A shelf of plates at the back, and one ladle on its nail.
    timber(s, [(384, 190), (420, 190), (420, 194), (384, 194)], 975, -54, 3, "x", cast=(2, 4, 1.0))
    for x, ry, name in ((391, 8, "clay"), (403, 7, "slate"), (413, 6, "clay")):
        q = np.hypot((XX - x) / ry, (YY - (189 - ry)) / ry)
        s.lay((q <= 1) & hole, name, 0.6, (0, 0.2, 0.9))
        s.tone[(np.abs(q - 0.66) < 0.1) & hole] -= 0.9
    # The leaf stands inward on its hinges at the right; we see it nearly edge on.
    if opened == OPEN:
        leaf = [(456, 127), (470, 122), (470, 299), (456, 292)]
        timber(s, leaf, 977, -14, 2, "y", (-0.8, 0, 0.4), cast=(-3, 2, 1.0))
        s.stroke([(463, 126), (463, 294)], -1.6)
        for y in (152, 262):
            s.ink([(457, y + 1), (469, y)], "iron", 0.4)
            s.ink([(457, y + 2), (469, y + 1)], "iron", -0.6)
        s.stroke([(456, 128), (456, 291)], 1.6)
    # The lantern on its hook under the beam.
    s.limb([(410, 138, 0.9), (410, 146, 0.9)], "iron", -0.6)
    s.part([(404, 151), (410, 145), (416, 151)], "iron", -1.6, 3, smooth=False)
    s.glow((XX >= 405) & (XX <= 415) & (YY >= 152) & (YY < 165), "ffcb5c")
    s.glow((XX >= 407) & (XX <= 413) & (YY >= 154) & (YY < 164), "ffe79a")
    s.glow((np.abs(XX - 410) <= 1) & (YY >= 156) & (YY < 163), "fffbe0")
    for x in (404, 416):
        s.ink([(x, 151), (x, 165)], "iron", -1.6)
    s.part([(403, 165), (417, 165), (416, 168), (404, 168)], "iron", -1.4, 2, smooth=False)
    s.hot |= hole


def draw_eave(s):
    """The thatch's cut edge over the wall, a thick quilt of snow on it, and icicles."""
    s.ground = BACK
    edge = np.round(38 + 2.0 * noise1(W, 44, 980) + 0.9 * noise1(W, 9, 981)).astype(int)
    left = 146
    under = (XX >= 168) & (YY < 58) & (YY >= 30)
    s.dull[under] = np.maximum(s.dull, np.clip((60 - YY) / 12, 0, 1.6))[under]
    s.tone[under] -= 0.8
    ends = noise2(H, W, 1.6, 2.6, 982)
    reed = (XX >= left + (38 - YY) * -0.2) & (YY >= edge[None, :] - 9) & (YY < edge[None, :] + 6)
    pos = np.dstack([XX, 0 * XX + 262, 0 * XX + 26]).astype(float)
    s.lay(reed, "thatch", 0.0 + (ends > 0.3) * 0.8 - (ends < -0.3) * 0.9, (0, -0.1, 1.0), pos)
    s.tone[reed & (YY > edge[None, :] + 3)] -= 1.0
    r = np.random.default_rng(983)
    for x in range(left, W):
        if r.random() < 0.2:
            for j in range(int(r.integers(1, 4))):
                s.mat[edge[x] + 6 + j, x], s.tone[edge[x] + 6 + j, x] = NAMES["thatch"], -0.6
                s.fix[edge[x] + 6 + j, x] = -1
    # The snow's lip bulges over the reed and has slipped in one place.
    lip = edge - 7 + 2.6 * noise1(W, 21, 984) + 1.3 * noise1(W, 8, 985) - 8 * np.exp(-(((XX[0] - 256) / 15) ** 2))
    bank = (XX >= left - 8 + np.abs(YY - 24) * 0.25) & (YY < lip[None, :])
    depth = lip[None, :] - YY
    h = 6 * np.sqrt(np.clip(1 - (1 - np.minimum(depth, 9) / 9) ** 2, 0, 1)) + 1.6 * noise2(H, W, 9, 34, 986)
    s.relief(bank, h, "snow", 0.1, 0.8)
    s.pos[bank] = pos[bank]
    for x, far in ((190, 9), (197, 5), (232, 13), (238, 7), (271, 6), (318, 15), (323, 8), (329, 5), (352, 10), (401, 6), (447, 12), (453, 6), (498, 8), (547, 17), (552, 10), (573, 6), (611, 12), (617, 5)):
        for j in range(far):
            half = 1 if j < far * 0.45 else 0
            for i in range(-half, half + 1):
                y = edge[x] + 5 + j
                s.mat[y, x + i], s.tone[y, x + i], s.fix[y, x + i] = NAMES["snow"], (1.6 if i < 0 or not half else -0.6), -1
                s.dull[y, x + i] = 0


def heap(s, pts, tone=-0.3):
    """Snow lying against something: a soft crest, and no edge where it joins the ground."""
    m = shape(pts)
    near = np.dstack([XX, 0 * XX + 3, (YY - BACK) * DEEP]).astype(float)
    crest = np.cumsum(m, 0)
    up = np.clip(0.55 + crest / 9, 0, 0.98)
    s.lay(m, "snow", tone, np.dstack([0 * XX - 0.1, up, np.sqrt(1 - up**2)]), near)
    s.tone[m & (crest <= 1)] += 0.6


def draw_wood(s):
    """Split logs stacked under the eave, no two ends alike, snow drifted over them."""
    r = np.random.default_rng(990)
    s.ground = BACK + 6
    back = shape([(196, 246), (318, 242), (324, 306), (190, 306)], False)
    s.shadow(back, 5, 3, 1.6, 3)
    s.lay(back, "bark", -2.6, (0, 0, 1))
    y, row = 301.0, 0
    while y > 246:
        x = 194 + (row % 2) * 4 + r.uniform(0, 3)
        tallest = 0
        while x < 319:
            a = r.uniform(4.8, 8.6)
            cx, cy = x + a, y - a * 0.7 + r.uniform(-1, 1)
            turn = r.uniform(0, 6.28)
            split = r.random() < 0.45
            if split:  # a quarter log: flat faces, one round back
                pts = [(cx + a * 1.05 * math.cos(turn + q), cy + a * 0.95 * math.sin(turn + q)) for q in (0, 0.5, 1.0, 1.5, 2.6, 4.3)]
            else:
                pts = [(cx + a * r.uniform(0.92, 1.05) * math.cos(q), cy + a * r.uniform(0.9, 1.02) * math.sin(q)) for q in np.arange(8) * math.pi / 4]
            m = s.part(pts, "bark", 0.0, 2, smooth=not split, cast=(1, 2, 0.8))
            core = kit.depth_in(m, 3) > 1.6
            t = r.choice([-0.5, 0, 0, 0.5])
            s.lay(core, "heart", t, (r.uniform(-0.15, 0.15), 0.1, 1.0))
            q = np.hypot(XX - cx, YY - cy)
            s.tone[core & (np.abs(q - a * 0.42) < 0.5)] -= 0.8
            if a > 6:
                e = r.uniform(0, 6.28)
                s.stroke([(cx, cy), (cx + a * 0.6 * math.cos(e), cy + a * 0.6 * math.sin(e))], -1.5, core)
            x += a * 2 - 0.6
            tallest = max(tallest, a)
        y -= tallest * 1.42
        row += 1
    for x in (192, 320):  # stakes hold the ends
        s.limb([(x, 238, 2.4), (x + 1, 304, 2.6)], "wood", 0.4, cast=(3, 2, 1.0))
    cap = [(188, 246), (196, 238), (214, 236), (236, 232), (262, 234), (286, 230), (308, 233), (322, 238), (326, 246), (314, 249), (298, 246), (280, 250), (258, 246), (240, 250), (222, 247), (204, 251)]
    s.part(cap, "snow", 0.0, 7, [([(210, 240), (240, 238), (280, 238)], 2.4, 1.6)], cast=(0, 4, 1.2))
    drift = [(184, 308), (188, 296), (200, 291), (220, 297), (246, 300), (276, 296), (300, 299), (322, 291), (334, 298), (340, 308)]
    heap(s, drift)


def draw_butt(s):
    """The water butt under its spout, frozen to a white lid, one tongue of ice down its side."""
    s.ground = BACK + 9
    s.limb([(533, 44, 3.2), (533, 206, 3.0)], "wood", 0.0, cast=(4, 1, 1.0))
    for y in (80, 150):
        s.ink([(529, y), (537, y)], "iron", 0.6)
        s.ink([(529, y + 1), (537, y + 1)], "iron", -0.8)
    s.limb([(533, 206, 3.0), (531, 214, 2.8)], "wood", 0.3)
    s.part([(529, 214), (534, 214), (533, 224), (531, 231), (530, 224)], "snow", 0.8, 2, smooth=False)
    b = [(508, 238), (558, 238), (563, 256), (564, 276), (561, 296), (556, 309), (510, 309), (505, 296), (502, 276), (503, 256)]
    m = s.part(b, "wood", 0.1, 25, smooth=False, cast=(7, 3, 1.5, 1))
    for i, x in enumerate((511, 519, 528, 538, 547, 555)):
        bow = (x - 533) * 0.14
        s.stroke([(x, 240), (x + bow, 272), (x, 308)], -1.5, m)
    for y in (248, 266, 290):
        for d, t in ((0, 1.6), (1, 0.6), (2, 0.2), (3, -1.2)):
            for x in range(500, 567):
                yy = y + d + round(2.4 * math.sqrt(max(0, 1 - ((x - 533) / 31) ** 2)))
                if m[yy, x]:
                    s.mat[yy, x], s.tone[yy, x] = NAMES["iron"], t
    rim = np.hypot((XX - 533) / 26, (YY - 238) / 5.6) <= 1
    ice = np.hypot((XX - 533) / 22.5, (YY - 238) / 3.9) <= 1
    s.lay(rim, "wood", 1.2, (0, 0.6, 0.7))
    s.lay(ice, "slate", 1.6, (0, 1, 0.1))
    s.tone[ice & (np.abs((XX - 533) * 0.3 + (YY - 238) * 2 + 3) < 1.2)] += 1.6
    for p in ([(521, 237), (529, 239), (533, 237), (541, 240)], [(533, 237), (536, 235)]):
        s.stroke(p, -1.2, ice)
    s.part([(506, 238), (508, 233), (518, 231), (526, 234), (520, 236), (512, 240)], "snow", 0.3, 3)
    s.part([(548, 241), (556, 238), (560, 240), (556, 243), (556, 252), (553, 258), (551, 250)], "snow", 0.2, 3)
    heap(s, [(494, 312), (500, 303), (516, 304), (536, 307), (558, 303), (570, 306), (576, 313)])


def draw_block(s):
    """The chopping block and the axe left standing in it."""
    s.ground = 338
    s.shadow(shape([(576, 334), (618, 334), (630, 342), (586, 343)]), 4, 2, 1.4, 2)
    m = s.part([(578, 312), (616, 312), (619, 332), (616, 341), (580, 341), (576, 332)], "bark", 0, 17, smooth=False)
    for x in (584, 591, 600, 608):
        s.stroke([(x, 318), (x + (x % 3) - 1, 340)], -1.4, m)
    top = np.hypot((XX - 597) / 20, (YY - 312) / 6) <= 1
    s.lay(top, "heart", 0.2, (0, 0.8, 0.5))
    q = np.hypot((XX - 597) / 20, (YY - 312) / 6)
    for ring in (0.35, 0.65):
        s.tone[np.abs(q - ring) < 0.05] -= 0.8
    s.part([(577, 311), (582, 306), (594, 305), (599, 308), (596, 312), (588, 313), (583, 316)], "snow", 0.2, 3, cast=(1, 1, 0.8))
    # The head bites into the wood; the haft leans back to the left.
    s.limb([(604, 304, 1.7), (585, 281, 1.6), (572, 268, 1.8)], "wood", 1.4, cast=(3, 3, 0.8))
    s.limb([(572, 268, 2.3), (570, 266, 2.0)], "wood", 1.0)
    s.part([(599, 300), (604, 297), (609, 302), (613, 309), (609, 314), (603, 314), (600, 308)], "iron", 2.2, 3, smooth=False, cast=(2, 2, 1.0))
    s.stroke([(603, 314), (609, 314), (613, 309)], 2.0)
    s.part([(566, 264), (572, 262), (577, 268), (573, 268)], "snow", 0.5, 2)
    heap(s, [(566, 345), (574, 337), (592, 339), (612, 338), (624, 341), (630, 347), (600, 349)])


# ---------------------------------------------------------------- the two of them

QX, QY, QS = 360, 328, 2.0


def q_at(pts):
    """The queen's own measure, as on the bridge: feet at 0, 0 and up as minus y; she leans in."""
    return [(QX + (x - y * 0.035) * QS, QY + y * QS) for x, y in pts]


def arm_places(pose):
    if pose == "down":  # both hands drawn in front of her, under the cape's edge, for the cold
        return (10, -55), (14.5, -46), (13, -39.5)
    return (10, -55.5), (16.6, -50.5), ((20.2, -62.5) if pose == "back" else (22.4, -61))


def queen(s, pose="back"):
    """Edony at the door: grey braid, somebody else's coat, snow on her shoulders."""
    s.who, s.ground = 1, QY
    s.shadow(shape([(QX - 26, QY - 2), (QX + 28, QY - 3), (QX + 22, QY + 5), (QX - 24, QY + 5)]), -4, 2, 1.6, 3)
    for x, y in ((-5, 0), (5, -1.6)):
        s.part(q_at([(x - 3.6, y - 7), (x + 3, y - 7), (x + 3.4, y - 3), (x + 6, y - 1), (x + 5, y + 1), (x - 3.4, y + 1)]), "leather", -0.2, 5, smooth=False)
    coat = [(-4, -61), (5, -61.4), (10.4, -57), (10.6, -44), (10, -36), (12.6, -20), (14.4, -7.6), (9, -5.4), (2, -7), (-4, -5), (-12, -7), (-11.4, -20), (-9.4, -36), (-10, -46), (-9.4, -57)]
    folds = [(q_at([(-5.4, -35), (-7, -20), (-9, -6)]), 3.2, 4.4), (q_at([(-2.4, -35), (-3, -20), (-4.6, -6)]), 2.6, -4.6), (q_at([(0.4, -35), (0.6, -20), (0.4, -7)]), 3, 4), (q_at([(3.4, -35), (4.6, -20), (5.6, -6)]), 2.6, -4.6), (q_at([(6.4, -35), (8.8, -20), (10.4, -6)]), 3, 4.2)]
    m = s.part(q_at(coat), "post", 0, 17, folds, cast=(-5, 4, 1.4, 1))
    s.stroke(q_at([(-11.6, -8.4), (-4, -6.4), (2, -8.4), (9, -6.8), (14, -9)]), -0.9, m)
    s.part(q_at([(-9.6, -37.6), (0, -36.2), (10, -37.6), (10, -34.6), (0, -33.2), (-9.6, -34.6)]), "post", 0.8, 3, smooth=False, cast=(0, 2, 0.9))
    for x in (-3, 3.4):
        px, py = q_at([(x, -35)])[0]
        dot(s, px, py, "ochre", 2.0)
        dot(s, px + 1, py, "ochre", 0.6)
    # The arm at her far side hangs, its cuff past her fingers.
    s.limb([(*q_at([(-8.6, -54)])[0], 8), (*q_at([(-11, -43)])[0], 7.8), (*q_at([(-11, -31)])[0], 7.4)], "post", -0.2, [(q_at([(-14, -44), (-7, -42)]), 1.8, -3), (q_at([(-13, -38), (-8, -36)]), 1.6, -2.4)], cast=(3, 3, 1.0))
    s.limb([(*q_at([(-14, -30.6)])[0], 2.6), (*q_at([(-8, -30)])[0], 2.6)], "post", 0.7)
    s.limb([(*q_at([(-11, -28)])[0], 3.2), (*q_at([(-10.6, -26.4)])[0], 2.8)], "fair", 0)
    draw_arm(s, pose)
    cape = [(-4, -62), (5, -62.4), (11.6, -57.4), (13, -50), (7, -47), (0, -45.6), (-7, -47), (-12.4, -49.8), (-11, -57.6)]
    c = s.part(q_at(cape), "post", 0.4, 11, [(q_at([(-5, -58), (-7, -47)]), 2.4, -3.4), (q_at([(0.4, -58), (0.4, -46)]), 2.6, 3), (q_at([(6, -58), (8, -47)]), 2.4, -3.4)], cast=(1, 4, 1.3))
    s.stroke(q_at([(-11.6, -50.8), (-7, -48.2), (0, -46.8), (7, -48.2), (12.4, -51)]), 0.7, c)
    s.part(q_at([(-3.6, -63), (4.8, -63.6), (7, -60.6), (2, -59), (-5, -60)]), "post", 0.9, 4, cast=(0, 2, 0.9))
    # Head from behind, turned to the door: hair, an ear's edge, the line of a cheek.
    f = Frame(*q_at([(2.9, -70)])[0], 27, 9, True)
    s.limb([(*q_at([(1.4, -63)])[0], 6), (*q_at([(2.2, -66)])[0], 5.6)], "fair", -0.8)
    face = s.part(f([(0.0, 0.06), (-0.34, 0.2), (-0.38, 0.4), (-0.36, 0.48), (-0.45, 0.61), (-0.37, 0.66), (-0.38, 0.78), (-0.33, 0.93), (-0.16, 0.95), (0.1, 0.8)]), "fair", 0.3, 9, smooth=False, rim=0.3, flat=0.5)
    s.stroke(f([(-0.37, 0.44), (-0.29, 0.45)]), -2.4, face)
    s.stroke(f([(-0.36, 0.32), (-0.27, 0.31)]), -1.0, face)
    s.stroke(f([(-0.37, 0.77), (-0.3, 0.78)]), -1.4, face)
    hair = [(-0.3, 0.2), (-0.22, 0.0), (0.02, -0.08), (0.28, -0.02), (0.44, 0.18), (0.46, 0.46), (0.38, 0.74), (0.2, 0.92), (0.04, 0.88), (-0.06, 0.7), (-0.12, 0.62), (-0.16, 0.44), (-0.22, 0.32)]
    k = s.part(f(hair), "silver", 0, 9, flat=0.7, rim=0.5)
    for q, by in (([(-0.2, 0.1), (0.0, 0.34), (0.14, 0.76)], -0.9), ([(-0.08, 0.0), (0.12, 0.3), (0.2, 0.76)], 0.8), ([(0.06, -0.02), (0.26, 0.3), (0.24, 0.74)], -1.0), ([(0.24, 0.04), (0.38, 0.34), (0.3, 0.72)], -0.8)):
        s.stroke(f(q), by, k)
    s.part(f([(-0.14, 0.46), (-0.07, 0.43), (-0.03, 0.51), (-0.07, 0.63), (-0.13, 0.62)]), "fair", 0.2, 2)
    s.ink(f([(-0.1, 0.66), (-0.16, 0.8), (-0.12, 0.92)]), "silver", 0.4)
    braid(s, q_at([(0.6, -64.5), (0, -58), (-0.8, -50), (-1.2, -42), (-1.0, -37)]), 15, "silver", 5.2, 0.4)
    # Snow that has had time to settle.
    for pts in (
        [(-10.4, -57.4), (-8, -60.4), (-5.4, -61.8), (-3.4, -61.6), (-4.4, -59.8), (-6.4, -59.6), (-7.4, -57), (-9, -57.4), (-10.6, -54.6), (-11.4, -55.4)],
        [(4.4, -61.8), (6.8, -61.4), (9.8, -59), (11.6, -56), (12.2, -53.4), (10.8, -54.4), (9.4, -56.8), (7.6, -57), (6.8, -59.4)],
        [(-11.8, -51.6), (-9.6, -51.4), (-8.8, -50.2), (-11.4, -50)],
    ):
        s.part(q_at(pts), "snow", -0.1, 2.4, rim=0.6, cast=(0, 1, 0.6))
    s.part(f([(-0.18, 0.02), (-0.04, -0.1), (0.2, -0.09), (0.36, 0.04), (0.3, 0.12), (0.2, 0.03), (0.08, 0.06), (-0.04, 0.0)]), "snow", 0.1, 2.4, rim=0.4)
    heap(s, [(QX - 32, QY + 5), (QX - 24, QY - 4), (QX - 10, QY - 1), (QX + 4, QY - 4), (QX + 18, QY - 6), (QX + 32, QY - 1), (QX + 44, QY + 3), (QX + 22, QY + 6), (QX + 4, QY + 5), (QX - 14, QY + 8), (QX - 44, QY + 6)])


def draw_arm(s, pose):
    """Her near arm: up at the boards, or drawn in once the door has opened."""
    a, b, c = (q_at([p])[0] for p in arm_places(pose))
    if pose == "down":
        s.limb([(*a, 8), (*b, 7.8), (*c, 7)], "post", 0.2, [(q_at([(11, -48), (18, -45)]), 1.8, -3)], cast=(0, 3, 1.0))
        s.limb([(c[0] - 1, c[1] - 6, 2.6), (c[0] + 2, c[1] + 7, 2.6)], "post", 0.9)
        return
    s.limb([(*a, 8), (*b, 8), (c[0] - 1.6, c[1] + 10, 7)], "post", 0.3, [(q_at([(11, -49), (16, -56)]), 1.8, -3.2), (q_at([(14, -47.5), (21, -53)]), 1.8, -2.8), (q_at([(12, -53), (17, -51)]), 2, 2.4)], cast=(3, 4, 1.1))
    s.limb([(c[0] - 8, c[1] + 6.6, 2.6), (c[0] + 5.4, c[1] + 4, 2.6)], "post", 1.0)  # the slipped cuff
    s.limb([(c[0] - 1, c[1] + 3, 3.4), (c[0], c[1] - 1, 3.6)], "fair", 0.3)
    s.part([(c[0] - 4, c[1] - 1), (c[0] - 3, c[1] - 6), (c[0] + 2, c[1] - 7.4), (c[0] + 5.4, c[1] - 5), (c[0] + 5, c[1]), (c[0] + 1, c[1] + 2)], "fair", 0.6, 4, cast=(2, 2, 0.9))
    for j in range(3):  # the knuckles, folded toward the wood
        s.stroke([(c[0] + 0.4, c[1] - 4.6 + j * 2), (c[0] + 4.6, c[1] - 4.4 + j * 2)], -1.2)
    s.limb([(c[0] - 2, c[1] - 1.4, 1.4), (c[0] + 1.6, c[1] - 2.4, 1.3)], "fair", 1.2, rim=0.4)


def cook(s, kit_x=437, foot=302):
    """In the doorway, head back to see who it is, a dish cloth still in one hand."""
    s.who, s.ground = 2, foot

    def p(pts):
        return [(kit_x + x, foot + y) for x, y in pts]

    s.shadow(shape(p([(-16, -2), (16, -2), (14, 3), (-14, 3)])), 0, 3, 1.4, 2)
    for x, t in ((-7, 0.0), (6, -0.3)):
        s.limb([(*p([(x, -18)])[0], 4.4), (*p([(x, -5)])[0], 3.3)], "tan", t)
        s.part(p([(x - 8, -1), (x - 4, -5), (x + 4, -6), (x + 5, 0), (x - 7, 2)]), "tan", t + 0.2, 3.4)
        for j in range(3):
            s.stroke(p([(x - 7 + j * 2, -1), (x - 7 + j * 2, 1)]), -1.2)
    skirt = [(-10, -44), (10, -44), (15, -30), (18, -13), (8, -10), (-2, -12), (-10, -10), (-18, -13), (-15, -30)]
    s.part(p(skirt), "moss", 0.1, 12, [(p([(-6, -42), (-10, -12)]), 2.4, 3.4), (p([(6, -42), (11, -12)]), 2.4, 3.4), (p([(1, -40), (2, -12)]), 2.2, -3)])
    s.part(p([(-10, -43), (6, -43), (7, -30), (5, -16), (-9, -16), (-13, -30)]), "cream", 0.3, 6, [(p([(-2, -40), (-3, -18)]), 1.8, -2.6)])
    s.part(p([(-10, -68), (0, -71), (10, -68), (13, -58), (11, -43), (-11, -43), (-12, -58)]), "linen", 0, 10)
    s.part(p([(-8, -68), (-3, -62), (5, -62), (9, -68), (11, -56), (10, -43), (-10, -43), (-10, -56)]), "umber", 0.3, 9, [(p([(-1, -62), (-1, -44)]), 1.8, -2.6)])
    s.part(p([(-11, -46), (0, -44), (11, -46), (11, -42), (0, -40), (-11, -42)]), "cream", 0.6, 2.6, smooth=False)
    # One hand on the door's edge, the other with the cloth.
    s.limb([(*p([(10, -63)])[0], 5), (*p([(17, -57)])[0], 4.8), (*p([(19, -66)])[0], 4.2)], "linen", 0.1, [(p([(12, -57), (19, -61)]), 1.4, -2.2)], cast=(1, 2, 0.8))
    s.limb([(*p([(19.5, -69)])[0], 2.6), (*p([(20.5, -76)])[0], 2.3)], "tan", 0.2)
    for j in range(4):
        s.limb([(*p([(19 + j * 0.3, -80.6 + j * 1.9)])[0], 1.2), (*p([(22.6, -81 + j * 1.9)])[0], 1.1)], "tan", 0.8 - (j % 2) * 0.7, rim=0.4)
    s.limb([(*p([(-10, -63)])[0], 5), (*p([(-15, -53)])[0], 4.8), (*p([(-12, -45)])[0], 4.2)], "linen", 0.3, [(p([(-19, -55), (-11, -53)]), 1.4, -2.2)], cast=(1, 3, 0.9))
    s.limb([(*p([(-12, -44)])[0], 2.6), (*p([(-14, -38)])[0], 2.4)], "tan", 0.3)
    s.part(p([(-19, -36), (-10, -37), (-8, -28), (-11, -14), (-15, -10), (-19, -16), (-21, -27)]), "slate", 0.6, 5, [(p([(-14, -35), (-15, -12)]), 1.6, -3), (p([(-18, -34), (-18, -18)]), 1.4, 2.4)], cast=(1, 2, 0.9))
    s.ink(p([(-20, -20), (-15, -18), (-10, -20)]), "linen", 0.6)
    s.limb([(*p([(-15, -37)])[0], 2.8), (*p([(-14, -35)])[0], 2.6)], "tan", 0.7)
    # Head tipped back, hat pushed after it.
    f = Frame(*p([(0, -81)])[0], 25, 11)
    s.limb([(*p([(0, -70)])[0], 5), (*p([(1, -74)])[0], 4.8)], "tan", -0.5)
    s.part(f([(-0.3, 0.3), (0.0, 0.0), (0.42, 0.1), (0.54, 0.5), (0.44, 0.84), (0.2, 0.9), (-0.2, 0.6)]), "ginger", -0.2, 6)
    front_face(s, f, "tan", 0.45, "open", "oh", "ginger", look=-1)
    s.part(f([(0.29, 0.46), (0.37, 0.42), (0.42, 0.5), (0.37, 0.64), (0.3, 0.63)]), "tan", 0.4, 2.2)
    s.part(f([(-0.42, 0.42), (-0.4, 0.2), (0, 0.06), (0.4, 0.18), (0.46, 0.5), (0.35, 0.46), (0.22, 0.28), (-0.05, 0.22), (-0.3, 0.28)]), "ginger", 0.4, 3)
    s.part(p([(-9, -70), (0, -66), (9, -71), (11, -67), (1, -61), (-10, -66)]), "wine", 0.4, 3, cast=(0, 2, 0.8))
    s.part(p([(-3, -65), (3, -65), (4, -57), (0, -54), (-3, -57)]), "wine", 0.1, 3, cast=(0, 2, 0.8))
    straw_hat(s, *p([(5, -97)])[0], 29, 13, dip=0.02)


# ---------------------------------------------------------------- light

SOURCES = [(398, 116, -90), (426, 122, -90), (452, 108, -90)]


def through(pos, end):
    """How much lamplight reaches each place past the door posts, sill and lintel."""
    x0, _, y0, _ = DOORWAY
    x1 = end
    x, up, z = pos[:, :, 0], pos[:, :, 1], pos[:, :, 2]
    out = np.zeros((H, W))
    for lx, ly, lz in SOURCES:
        t = np.clip(-lz / np.maximum(1, z - lz), 0, 1)
        cx, cy = lx + (x - lx) * t, ly + (up - ly) * t
        soft = 1.5 + np.maximum(0, z) * 0.13 + 3 * noise2(H, W, 2.2, 9, 992) * (z > 8)
        v = smoothstep(x0 - soft, x0 + soft, cx) * smoothstep(x1 + soft, x1 - soft, cx) * smoothstep(BACK - y0 + soft, BACK - y0 - soft, cy)
        out += v / len(SOURCES)
    return out * (z > 0.5)


def ground_shade(s, opened=OPEN):
    """The shapes they throw on the snow, away from the door."""
    m = shape([(338, 322), (380, 322), (352, 340), (306, 362), (236, 362), (286, 340)])
    c = shape([(424, 303), (450, 303), (462, 326), (482, 362), (410, 362), (418, 326)])
    soft = kit.blur(m.astype(float), 2.2)
    if opened != OPEN:  # the cook is behind the leaf, or not there yet
        return np.clip(soft, 0, 1) * (s.own == 0)
    return np.clip(soft + 0.8 * kit.blur(c.astype(float), 2.6), 0, 1) * (s.own == 0)


def shade(s, opened, shadows=None):
    n, p = s.nrm, s.pos
    snow = s.mat == NAMES["snow"]
    way = np.array((-0.55, 0.72, 0.42))
    way /= np.linalg.norm(way)
    moon = 0.3 * np.clip((n @ way + 0.25) / 1.25, 0, 1) * (1 - 0.35 * s.sunless)
    moon = moon + 0.09 + 0.04 * n[:, :, 1]
    moon = moon * (1 + 0.55 * snow) * np.interp(XX, [0, 60, 560, 640], [0.86, 1, 1, 0.84]) * np.interp(YY, [300, 360], [1, 0.84])
    warm = np.zeros((H, W))
    if opened:
        gate = through(p, gap_end(opened))
        wide = {AJAR: 0.2, HALF: 0.7}.get(opened, 1)  # how much of the light gets out
        for spot in SOURCES:
            warm += toward(p, spot, 170, 0.3, n) * 0.62
        flat = (n[:, :, 1] > 0.55) & (s.own == 0) & snow
        run = 1 + 0.3 * noise2(H, W, 2.4, 26, 990) + 0.22 * noise2(H, W, 5, 44, 991)
        warm = np.where(flat, 0.8 * np.exp(-np.maximum(0, p[:, :, 2]) * run / 62), 0.8 * warm)
        warm = warm * gate * (1 - 0.8 * (shadows if shadows is not None else 0))
        inner = s.hot & (s.own == 0)
        far = np.hypot(XX - 410, (YY - 158) * 0.8)
        warm = np.where(inner, 0.72 * np.exp(-far / 70) + 0.13, warm)
        # What the lit snow and walls throw back on faces and fronts.
        warm += 0.4 * wide * toward(p, (414, 26, 74), 62, 0.35, n) * (~inner) * np.where(s.own == 0, 0.6, 1) * (1 + 0.5 * (s.own == 2))
        warm += 0.5 * wide * toward(p, (398, 118, 40), 46, 0.25, n) * (s.own == 2)
    else:
        low = np.exp(-np.maximum(0, YY - 298) / (3.4 + 1.4 * noise2(H, W, 40, 7, 993))) * smoothstep(376, 392, XX) * smoothstep(476, 460, XX)
        warm += 0.34 * low * (YY >= 298) * (s.own == 0)
        warm += 0.16 * np.exp(-np.hypot((XX - 402) / 26, (YY - 322) / 12) ** 2) * (s.own == 1) * np.clip(n[:, :, 0], 0, 1)
    total = (moon + warm) * (1 - 0.26 * s.dull)
    skin = 0.5 * np.isin(s.mat, [NAMES[k] for k in ("fair", "tan", "ruddy")]) * (s.own > 0)
    level = skin + 0.75 * (s.own == 1) + 7.7 * np.power(np.maximum(total, 0), 0.62) - 0.2 + s.tone + 0.1 * noise2(H, W, 6, 11, 996)
    hue = warm * 1.15 / (total + 0.02) * np.where(snow & (s.own == 0), 6.2, 4.3) + 0.12 * noise2(H, W, 6, 9, 997)
    idx = clean(np.clip(np.floor(level), 0, kit.STEPS - 1).astype(int), s.own == 0, 2)
    out = night_ramps()[s.mat, np.clip(np.round(hue * 2), 0, 8).astype(int), idx]
    own = s.fix[:, :, 0] >= 0
    out[own] = s.fix[own]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def paint(opened=SHUT, pose="back"):
    kit.BACK = BACK
    s = kit.Scene()
    draw_night(s)
    s.ground = 262
    bare_tree(s, 118, 268, 92, 998, -0.6)
    fir(s, 30, 276, 74, 999, 0.0)
    fir(s, 66, 270, 46, 1000, -0.3)
    fir(s, 4, 282, 58, 1001, 0.2)
    draw_wall(s, opened)
    draw_eave(s)
    draw_snow(s)
    draw_wood(s)
    draw_butt(s)
    draw_block(s)
    if opened == OPEN:
        cook(s)
    s.who = 0
    shadows = ground_shade(s, opened) if opened else None
    queen(s, pose)
    if opened:
        shadows = shadows * (s.own == 0)
    return shade(s, opened, shadows)


def main():
    names = ("back-door.png", "back-door-open.png", "back-door-knock.png", "back-door-opening.png", "back-door.json")
    if "--draft" in sys.argv:
        o = "--open" in sys.argv
        Image.fromarray(paint(OPEN if o else SHUT, "down" if o else "back")).save(sys.argv[sys.argv.index("--draft") + 1])
        return
    if any((OUT / f).exists() for f in names) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    shut, hit, wide = paint(), paint(pose="hit"), paint(OPEN, "down")
    kit.strip([Image.fromarray(paint(k, "down")) for k in (SHUT, AJAR, HALF)], OUT / "back-door-opening.png")
    Image.fromarray(shut).save(OUT / "back-door.png")
    Image.fromarray(wide).save(OUT / "back-door-open.png")
    x0, y0, x1, y1 = inside.box_of([shut, hit])
    kit.strip([Image.fromarray(c[y0:y1, x0:x1]) for c in (shut, hit)], OUT / "back-door-knock.png")
    info = {
        "picture": "back-door.png",
        "open": "back-door-open.png",
        "note": "Once the knocking stops cut hard through the cells of opening, then to the open picture. No fade: it makes ghosts. Falling snow is the film's own.",
        "opening": {"file": "back-door-opening.png", "cell": [W, H], "x": 0, "y": 0, "cells": 3, "names": ["arm lowered, door shut", "ajar", "half open"],
                    "keys": [[0.0, 0], [0.12, 1], [0.24, 2]], "then": 0.36, "note": "[second, cell] from the start of the opening, each held until the next; back-door-open.png from second 0.36. Whole pictures: leave the knocking arm out."},
        "knock": {"file": "back-door-knock.png", "cell": [x1 - x0, y1 - y0], "x": x0, "y": y0, "cells": 2, "order": [0, 1, 0, 1, 0, 1, 0], "fps": 7, "with": "back-door.png"},
        "light": {"x": 426, "y": 210, "note": "middle of the open doorway"},
    }
    (OUT / "back-door.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
