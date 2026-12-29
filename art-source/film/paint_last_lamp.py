"""Paint shot `last-lamp` of the story film (note 151): the doorstep of shot 1, 500 years on.

The house is the one from paint_doorsill.py, built from the same calls and then aged; the
city round it is built with the houses of paint_highsill.py at a nearer scale. Writes in
art-source/film/pictures: last-lamp.png (all dark), last-lamp-lit.png (the same pixels in the lamp's
light), last-lamp-windows.png (3 cells: more and more windows lit, to lay over the lit
picture), last-lamp-hand.png (a hand with a taper, 2 flames), last-lamp-hand-lit.png (the same by the lit lamp) and last-lamp.json. Refuses
to overwrite them unless given --force.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art-source" / "title"))
sys.path.insert(0, str(ROOT / "art-source" / "film"))
import paint_doorsill as door  # noqa: E402
import paint_highsill as city  # noqa: E402
from paint_doorsill import (  # noqa: E402
    COB, IRON, PATH, STONE, THATCH, VOID, WOOD, H, W, XX, YY, beam, polymask, put, ramp, tuft,
)
from title_common import clean, noise1, noise2, rgb  # noqa: E402

OUT = ROOT / "art-source" / "film" / "pictures"
SLATE, TILE = city.SLATE, city.TILE
mat, lvl, dim, cell = door.mat, door.lvl, door.dim, door.cell
for m_ in (SLATE, TILE):
    door.NIGHT[m_], door.GLOW[m_] = city.NIGHT[m_], city.GLOW[m_]
    door.DUSK[m_] = door.dusk(m_)


# ---------------------------------------------------------------- the city, where the open hill was

plain_stroke = city.stroke
beams = {"k": 1.0}


def stroke(x0, y0, x1, y1, th, m, v):
    """Timbers grow with the house: the city's own are drawn for a far view."""
    plain_stroke(x0, y0, x1, y1, max(1, round(th * beams["k"])) if m == WOOD else th, m, v)


def house(*args, **kw):
    near = args[8]
    beams["k"] = max(1.0, 0.45 + 0.62 * near)
    me = city.house(*args, **kw)
    beams["k"] = 1.0
    return me


def level(points):
    xs, ys = zip(*points)
    return np.round(np.interp(np.arange(W), xs, ys) + 0.6 * noise1(W, 19, 5)).astype(int)


plain_doorway = city.doorway


def doorway(x, base, w, h, seed, near=1.0, light=False, stoop=True, round_top=False):
    """Near doors get broad planks, straps and a frame of their own."""
    if near < 1.4:
        return plain_doorway(x, base, w, h, seed, near, light, stoop, round_top)
    x, base, w, h = (int(round(q)) for q in (x, base, w, h))
    n = 4
    for i in range(w):
        k = i * n // w
        first = i == 0 or (i - 1) * n // w != k
        last = i == w - 1 or (i + 1) * n // w != k
        for j in range(h):
            v = 2 + (city.hash2(k, seed, 3) > 0.6) + (city.vn(i, j, 1.3, 11, seed) > 0.4) - (city.vn(i, j, 1.3, 11, seed) < -0.45)
            city.put(x + i, base - h + j, WOOD, 0 if last else v + 0.6 * first)
    for j in (h // 5, h - h // 4):
        city.bar(x, base - h + j, w - 4, 1, IRON, 4)
        city.bar(x, base - h + j + 1, w - 4, 1, IRON, 1)
    for a, b in ((0, 4), (1, 3), (0, 1)):
        city.put(x + w - 5 + (b == 3) * 1, base - h // 2 + a + (b == 4) * 2, IRON, b)
    for j in range(-3, h):
        for t, v in ((-3, 3), (-2, 2), (-1, 0)):
            city.put(x + t, base - h + j, WOOD, v)
        for t, v in ((0, 0), (1, 2), (2, 1)):
            city.put(x + w + t, base - h + j, WOOD, v)
    for i in range(-5, w + 5):
        for t, v in ((-4, 4), (-3, 2), (-2, 2), (-1, 0)):
            city.put(x + i, base - h + t, WOOD, v)
    if light:
        for i in range(1, w - 1):
            for j in range(1, 6):
                city.put(x + i, base - h + j, WOOD if i % 5 == 4 or j == 5 else city.GLASS, (4 if j > 2 else 3) if i % 5 != 4 and j < 5 else 1)
        city.windows.append([x + 1, base - h + 1, w - 2, 4, city.state["own"]])
        city.lights.append(dict(x=x + w / 2, y=base - h + 3, r=24, p=0.42, own=city.state["own"]))
    if stoop:
        city.bar(x - 4, base, w + 8, 1, STONE, 4)
        city.bar(x - 4, base + 1, w + 8, 3, STONE, 2)
        city.bar(x - 4, base + 3, w + 8, 1, STONE, 0)


FACING = {}  # houses that the lamp can reach, and how well


def draw_city():
    city.stroke, city.doorway = stroke, doorway
    S, T, L, C, B, D = SLATE, TILE, THATCH, COB, STONE, WOOD
    # The far top of the hill, solid behind its houses.
    city.new(0.34)
    ys, xs = np.nonzero((city.YY > 74) & (city.YY < 110) & (city.XX < 345))
    city.lay(ys, xs, STONE, 0.5 + 0.8 * city.vn(xs, ys, 9, 4, 17))
    city.terrace(level([(0, 92), (150, 80), (340, 96)]), 0, 345, 0.5, 0.34, 11, 30, 3, 60)
    for a in (
        ("E", -8, 92, 50, 22, 17, S, C, 0.62, 0, ["WwW"]),
        ("G", 44, 87, 28, 25, 20, T, C, 0.62, 12, ["WS"], "W"),
        ("E", 84, 84, 46, 19, 16, L, B, 0.62, 8, ["wWW"]),
        ("G", 137, 82, 25, 29, 18, S, C, 0.62, -9, ["Ww", "WW"], "w"),
        ("E", 170, 83, 54, 23, 18, T, C, 0.62, 0, ["WwWW"]),
        ("G", 229, 88, 30, 24, 21, S, B, 0.62, 12, ["Ww"], "W"),
        ("E", 270, 94, 60, 24, 18, S, C, 0.62, 0, ["wWsW"]),
    ):
        k = a[1] + 200
        house(*a, haze=0.34, seed=k, frame=k % 4, chim=[(0.3 + (k % 5) / 10, 5, 9, k % 2 == 0, 1, 0)])
    # The next street down.
    city.terrace(level([(0, 152), (120, 141), (240, 146), (340, 158)]), 0, 345, 0.9, 0.2, 12, 80, 4, 20)
    city.stairs(206, 146, 199, 95, 15, 11, 0.8, 0.24, 31)
    for a in (
        ("G", -14, 151, 46, 38, 30, T, C, 1.0, 17, ["Ww", "wW"], "S"),
        ("E", 50, 146, 62, 30, 24, S, B, 1.0, 0, ["WwW"], "", 1),
        ("G", 119, 143, 38, 44, 27, L, C, 1.0, 16, ["WW", "Sw"], "W"),
        ("G", 218, 146, 42, 36, 29, S, C, 1.0, -8, ["wW", "WE"], "o"),
        ("E", 268, 153, 78, 34, 26, T, C, 1.0, 0, ["WSwW", "wWDw"], "", 2),
    ):
        k = a[1] + 300
        kw = dict(dorm=[(0.3, 15, "W"), (0.74, 14, "w")]) if len(a) > 12 else {}
        house(*a[:12], haze=0.2, seed=k, frame=1 + k % 7, jet=k % 2, chim=[(0.62, 7, 14, k % 2 == 1, 1 + k % 2, 0)], **kw)
    city.washing(158, 112, 219, 116, 9, 1.0, 0.2, 7)
    # The street behind the square, and the stair that climbs to it.
    city.terrace(level([(0, 231), (90, 222), (200, 220), (340, 230)]), 0, 345, 1.6, 0.08, 13, 36, 6, 60)
    house("E", 28, 224, 84, 50, 34, S, C, 1.6, 0, ["WwWS"], "", [(0.7, 12, 24, True, 2, 0)], frame=3, haze=0.08, seed=431, dorm=[(0.36, 21, "W")])
    house("G", 199, 223, 66, 60, 44, T, C, 1.6, 26, ["WsW", "wED"], "W", [(0.55, 11, 22, False, 2, 0)], frame=7, haze=0.08, seed=432, jet=1, flank="w")
    house("G", 112, 222, 40, 66, 34, L, B, 1.5, -12, ["W", "wW", "D"], "w", [(0.4, 10, 20, False, 1, 0)], haze=0.08, seed=433)
    city.stairs(174, 298, 173, 224, 40, 26, 1.7, 0.03, 32)
    # Round the square itself: a tall neighbour built against the old house, and one across the way.
    FACING[house("E", 206, 303, 132, 84, 40, S, B, 2.3, 0, ["WwW", "ES."], "", [(0.24, 15, 26, False, 2, 0)], haze=0, seed=441, sag=1.6)] = 0.5
    FACING[house("G", 62, 309, 74, 92, 52, T, C, 2.4, 22, ["SW", "wE"], "W", [(0.7, 14, 26, True, 2, 0)], frame=7, haze=0, seed=442, jet=1, flank="")] = 0.62
    FACING[house("G", -58, 330, 104, 150, 70, L, C, 3.0, 28, ["wS", "WW", "wD"], "W", [], frame=5, haze=0, seed=443, jet=1, flank="")] = 0.5
    city.stroke = plain_stroke


# ---------------------------------------------------------------- the square

EDGE = door.line([(0, 330), (50, 326), (96, 309), (140, 304), (210, 301), (345, 301), (640, 306)], 0.4, 71)


def draw_square():
    """Paving laid and mended for centuries; feet have worn a path from the stair to the step."""
    ground = YY >= EDGE[None, :]
    ys, xs = np.nonzero(ground)
    big = 0.82 + (ys - 296) / 64 * 0.28  # stones are larger toward us
    u, v = (xs - 330) / big, 5.2 * 14 * np.log(4 + (ys - 296) / 14)
    s, cu, cv = city.tex_stone(u, v, 71, 5.2, 21, 2.5, 0.15)
    way = np.interp(ys, [298, 312, 330, 360], [190, 262, 330, 372])
    worn = np.exp(-(((xs - way) / (46 + (ys - 298))) ** 2))
    s = s + 0.5 * worn - 0.9 * np.clip((ys - 332) / 28, 0, 1) - 0.4 * (xs < 90)
    mat[ys, xs], dim[ys, xs] = PATH, 0
    lvl[ys, xs] = np.clip(np.floor(s), 0, 4)
    door.face[ys, xs] = 0
    cell[ys, xs, 0], cell[ys, xs, 1] = xs + (cu - u) * big, ys
    r = np.random.default_rng(72)
    # Grass in the joints where nobody treads.
    for x, y in ((14, 338), (40, 331), (112, 312), (232, 306), (246, 306), (318, 306), (326, 309), (60, 352), (604, 338), (570, 330), (622, 330), (474, 352), (208, 352), (336, 314)):
        tuft(x, y, int(r.integers(4, 7)), 5000 + x, 3)


# ---------------------------------------------------------------- the old house, 500 years older


def draw_step():
    """The same broad stone. Every foot in five hundred years has gone over its middle."""
    r = np.arange(W)
    for x in range(420, 531):
        sag = 2.4 * math.exp(-(((x - 462) / 30) ** 2))
        for y in range(299, 304):
            v = 4 if y == int(299 + sag) else 0 if y == 303 else 2 if y > 299 + sag else 1
            put(x, y, STONE, v, 0, -1 if v == 4 else 0, (x // 16 * 16, 301))
    left, right = 364, 566
    hollow = np.exp(-(((r - 462) / 36) ** 2))
    lip = np.round(313.6 + 6.6 * hollow + 0.7 * noise1(W, 11, 611)).astype(int)
    foot = np.round(323 + 1.3 * noise1(W, 8, 612)).astype(int)
    for x in range(left, right):
        a, b = x - left, right - 1 - x
        t = 303 + min(9, max(0, 9 - a, 9 - b))
        for y in range(t, lip[x]):
            n = door.STEPN[y, x]
            v = 3 + (n > 0.42) - (n < -0.45)
            # The bowl: its far side turns from the sky, its near side takes it.
            bowl = hollow[x] * math.sin((y - 303) / max(1, lip[x] - 303) * math.pi * 2)
            v -= round(1.5 * bowl)
            if 0.25 < hollow[x] < 0.75:
                v += -1 if x < 462 else 1
            if y == t:
                v = 1
            if y == lip[x] - 1:
                v = 5 if 372 < x < 560 else 4
            put(x, y, STONE, np.clip(v, 1, 5), 0, -1 if y > t else 0, (x // 9 * 9 + 4, y))
        for y in range(lip[x], foot[x] - (a < 4) - (b < 4)):
            n = door.STEPN[y + 30 if y + 30 < H else y, x]
            v = 2 + (n > 0.5) - (n < -0.3) - (y >= foot[x] - 2)
            put(x, y, STONE, max(0, v), 0, 0, (x // 9 * 9 + 4, y))
            dim[y, x] = 2
    for x, w in ((381, 3), (425, 6), (520, 7), (548, 3)):
        for i in range(w):
            put(x + i, lip[x + i] - 1, STONE, 2)
            put(x + i, lip[x + i], STONE, 1)
    # The old crack has run right through, and an iron cramp holds it.
    path = ((497, 303), (498, 305), (499, 307), (501, 308), (502, 310), (504, 312), (504, 314), (505, 316), (507, 318), (506, 320), (508, 322))
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        for t in np.linspace(0, 1, 4):
            x, y = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
            put(x, y, STONE, 0)
            put(x + 1, y, STONE, 1 if y % 3 else 4)
    for i in range(16):
        put(494 + i, 309, IRON, 5 if i in (0, 1, 14, 15) else 4, 0, -1)
        put(494 + i, 310, IRON, 1)
    for x in (494, 509):
        put(x, 310, IRON, 3)
        put(x, 311, IRON, 1)


def mend_roof():
    """Where the thatch failed they hung slates, each patch in its own time."""
    for pts, seed, tone in (
        ([(338, -1), (424, -1), (436, 18), (420, 19), (423, 37), (352, 38), (348, 19), (334, 18)], 91, 2.5),
        ([(534, 25), (602, 24), (604, 36), (622, 36), (624, 74), (518, 74), (518, 50), (531, 49)], 92, 2.1),
    ):
        m = polymask(pts)
        ys, xs = np.nonzero(m)
        s = city.tex_courses(xs * 1.0, ys * 1.0 + 0.02 * xs, seed, SLATE, 6.2, 11, tone)
        mat[ys, xs], lvl[ys, xs] = SLATE, np.clip(np.floor(s), 0, 4)
        door.face[ys, xs] = 0
        # A dark lip under and beside the patch, a pale top where the slates tuck in.
        for dy, dx, v in ((1, 0, 0), (2, 0, 0), (0, 1, 0), (0, -1, 1)):
            rim = np.roll(np.roll(m, dy, 0), dx, 1) & ~m & (mat == THATCH)
            lvl[rim] = v
        top = m & ~np.roll(m, 1, 0) & (YY > 1)
        lvl[top] = 1
    # Three slates have slipped.
    for x, y in ((372, 24), (561, 43), (600, 62)):
        for i in range(9):
            for j in range(5):
                if 0 <= y + j < H:
                    lvl[y + j, x + i] = 0 if j == 4 or i == 0 else 4 if j == 0 else 3
    # No loose reed hangs under the slates.
    ends = (YY > 74) & (XX > 517) & (XX < 626) & (mat == THATCH)
    mat[ends], lvl[ends] = COB, 1
    # Moss on the old reed.
    n = noise2(H, W, 5, 11, 94) + 0.4 * noise2(H, W, 2, 3, 95)
    moss = (mat == THATCH) & (n > 0.72) & (YY < 62)
    mat[moss] = door.GRASS
    lvl[moss] = np.clip(lvl[moss], 1, 3)


def mend_walls():
    # The hole by the corner post was bricked up.
    m = polymask(OLD_HOLE)
    ys, xs = np.nonzero(m)
    s = city.tex_courses(xs * 1.0, ys - 176.0, 96, TILE, 5, 10, 2.4)
    mat[ys, xs], lvl[ys, xs] = TILE, np.clip(np.floor(s), 0, 4)
    lvl[~m & (np.roll(m, -1, 1) | np.roll(m, 1, 0)) & (mat == COB)] = 4
    # Newer limewash over the high hole, its edge a little proud; and one coat flaking by the door.
    for pts, up in (([(640, 88), (622, 90), (617, 104), (619, 119), (630, 130), (640, 131)], 1), ([(566, 80), (585, 78), (600, 84), (596, 97), (574, 101), (562, 94)], -1)):
        m = polymask(pts) & (mat == COB)
        lvl[m] = np.clip(lvl[m] + up, 1, 5)
        lvl[~m & np.roll(m, 1, 0) & (mat == COB)] = 1
    # An iron strap where the lintel split.
    for x in range(468, 476):
        for y in range(91, 109):
            put(x, y, IRON, 4 if x == 468 else 0 if x == 475 else 2 + (y == 91))
    for y in (95, 104):
        put(471, y, IRON, 5)
        put(472, y + 1, IRON, 0)
    for i in range(30):
        put(476 + i, 100 + (i > 8) + (i > 19), WOOD, 0)
    # Cuts on the post, by the hundred: one for each winter somebody kept count.
    r = np.random.default_rng(97)
    y = 150
    while y < 246:
        for k in range(int(r.integers(4, 6))):
            for i in range(4 if k < 4 else 5):
                put(409 + i, y + k * 2, WOOD, 0 if i < 3 else 1)
            put(409, y + k * 2 - 1, WOOD, 4)
        y += int(r.integers(13, 19))
    # One plank of the door is new, and pale; an iron plate holds the foot of another.
    new = (XX >= 503) & (XX < 515) & (mat == WOOD) & (YY > 112) & (YY < 301)
    lvl[new] = np.clip(lvl[new] + 1, 0, 4)
    for x in range(480, 502):
        for y in range(278, 291):
            edge = x in (480, 501) or y in (278, 290)
            put(x, y, IRON, (4 if y == 278 or x == 480 else 0) if edge else 2 + (door.STEPN[y, x] > 0.4))
    for x, y in ((482, 280), (499, 280), (482, 288), (499, 288)):
        put(x, y, IRON, 5)


OLD_HOLE = door.HOLE_LOW


def draw_butt():
    """Where the wheel leaned, a rain butt under the eave."""
    cx, top, base = 595, 246, 316
    for y in range(top, base):
        t = (y - top) / (base - top)
        half = 21 + 5 * math.sin(math.pi * (0.12 + 0.8 * t))
        for x in range(int(cx - half), int(cx + half) + 1):
            u = (x + 0.5 - cx) / half
            if abs(u) > 1:
                continue
            a = math.asin(max(-1, min(1, u)))
            stave = (a + math.pi / 2) / math.pi * 9
            k = int(stave)
            v = 3.3 - 1.9 * max(0, u + 0.2) - 0.7 * (u < -0.9) + 0.7 * (city.hash2(k, 3, 5) - 0.5) + 0.5 * city.vn(x, y, 1.4, 15, 98)
            if stave - k < 0.13:
                v = 0
            fx = -1 if u < -0.7 else 1 if u > 0.84 else 0
            put(x, y, WOOD, v, fx, 0, (x, y))
            for hoop in (0.1, 0.3, 0.76, 0.93):
                hy = top + hoop * (base - top) + 2.2 * math.sqrt(1 - u * u)
                if 0 <= y - hy < 4:
                    put(x, y, IRON, (4 if u < -0.2 else 3 if u < 0.3 else 1) if y - hy < 1 else 0 if y - hy >= 3 else 2 - (u > 0.4), fx, 0)
    # The rim, and black water with a little of the sky in it.
    for y in range(-6, 7):
        for x in range(-25, 26):
            d = math.hypot(x / 23.5, y / 5.6)
            if d < 1:
                v = 4 if d > 0.86 and y < 4 else 5 if d > 0.86 else 0
                put(cx + x, top + y, WOOD if d > 0.86 else VOID, v if d > 0.86 else 1 + (y > 1 and x < -2) + (y > 2 and x < 4))
    # Its shade on the wall and the ground.
    m = (XX > cx + 20) & (XX < cx + 36) & (YY > top + 6 + (XX - cx - 20) * 0.5) & (YY < 314) & (mat == STONE)
    lvl[m] = np.maximum(0, lvl[m] - 1)
    e = np.hypot((XX - cx - 8) / 36, (YY - base) / 5) < 1
    lvl[e & (mat == PATH)] = np.maximum(0, lvl[e & (mat == PATH)] - 1)


def draw_house():
    door.HOLE_LOW = door.HOLE_HIGH = [(700, 0), (701, 0), (701, 1)]
    door.draw_wheel = lambda: None
    door.draw_step = draw_step
    keep = door.tuft
    door.tuft = lambda x, y, size, seed, tone=2: keep(x, y, size, seed, tone) if x > 548 or x < 340 else None
    door.draw_house()
    door.tuft = keep
    mend_roof()
    mend_walls()
    draw_butt()
    for x in (566, 571, 577, 616, 622, 628, 636):
        tuft(x, 318 + x % 3, 4 + x % 5, 6000 + x, 3)


# ---------------------------------------------------------------- light


def lamp_on_city():
    """The lamp just reaches the walls round the square."""
    lx, ly = door.LAMP
    bx = 0.35 * city.XX + 0.65 * city.cellx
    by = 0.35 * city.YY + 0.65 * city.celly
    d = np.hypot(bx - lx, (by - ly) * 1.15) * (1 + 0.07 * noise2(city.H, city.W, 9, 13, 801))
    L = np.zeros((city.H, city.W))
    for who, k in FACING.items():
        L = np.where((city.own == who) & ~np.isin(city.mat, city.ROOFS), k * np.exp(-np.maximum(0, d - 60) / 105), L)
    return np.where(L < 0.1, 0, L)


def city_picture(lamp, waves):
    """The city with or without the lamp, and with the windows of the first waves lit."""
    lit = lamp or waves > 0
    glass = city.mat == city.GLASS
    keep_mat, keep_lights = city.mat.copy(), list(city.lights)
    on = np.zeros_like(glass)
    for q in WINDOWS:
        if q["wave"] <= waves:
            x, y, w, h = q["box"]
            on[max(0, y - 9) : y + h + 9, max(0, x) : x + w] |= city.own[max(0, y - 9) : y + h + 9, max(0, x) : x + w] == q["own"]
    city.mat[glass & ~on] = city.PANE
    low = city.lvl.copy()
    city.lvl[glass & ~on] = np.where((XXC + YYC)[glass & ~on] % 7 < 2, 2, 1)
    city.lights[:] = [q for q in keep_lights if any(w["wave"] <= waves and w["own"] == q["own"] and abs(w["box"][0] + w["box"][2] / 2 - q["x"]) < 3 and abs(w["box"][1] + w["box"][3] / 2 - q["y"]) < 9 for w in WINDOWS)]
    city.lamp_light = lamp_on_city if lamp else (lambda: np.zeros((city.H, city.W)))
    out = city.render(lit)[:H]
    city.mat[:], city.lvl[:] = keep_mat, low
    city.lights[:] = keep_lights
    return out


XXC, YYC = city.XX, city.YY
WINDOWS = []


def sort_windows():
    """Which window wakes when: nearest the lamp first, but never by rule."""
    lx, ly = door.LAMP
    ranked = []
    for x, y, w, h, who in city.windows:
        if x + w < 1 or x > 334:
            continue
        far = math.hypot(x - lx, (y - ly) * 1.2) * (0.72 + 0.6 * float(city.hash2(x, y, 41)))
        ranked.append((far, [x, y, w, h], who))
    ranked.sort(key=lambda q: q[0])
    n = len(ranked)
    for k, (_, box, who) in enumerate(ranked):
        WINDOWS.append({"box": box, "own": who, "wave": 1 if k < n * 0.18 else 2 if k < n * 0.55 else 3})


def compose(house_pic, lamp, waves):
    out = door.img.copy()
    k = city.mat[:H] > 0
    out[k] = city_picture(lamp, waves)[k]
    k = mat > 0
    out[k] = house_pic[k]
    return out


# ---------------------------------------------------------------- the hand and the taper

CELL = (206, 124)  # one cell; its place in the picture when the flame meets the lamp
AT = (196, 280)
SIZE = 1.32  # the arm is nearer to us than the lamp
TIP = (386, 299)  # the taper's end in the picture; the flame stands on it
SKIN = ramp("1a1226 33203a 55334a 7f4a4a ab6b4c d08f5a ecb878 fbdca2")
# The sleeve of Aldreth's mended coat (paint_house_twelve.py), seen by night.
COAT = ramp("17121c 2b2128 4a362e 6b4b34 8c6239 ab7b48 cb9a60 ebc88c")
PATCH = ramp("12131f 1f2234 313650 48506a 626c80 838a92 aca99c d6cba4")
OLIVE = ramp("14160f 24271c 383a26 505230 6b6b3a 8a8648 aea35e d8c888")
LINING = ramp("17131f 2a2434 453a4a 675660 8d7a72 b59d80 d9c193 f3e2b4")


def draw_hand(frame, lit=False):
    """Arm, coat and hand as rounded shapes, lit by the taper from the upper right. lit: the lamp
    has taken too, and warms all of it from the same side."""
    w, h = CELL
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx, yy = xx + AT[0], yy + AT[1]
    turn = math.radians(-27)
    wrist = (321.0, 334.0)
    c, s = math.cos(turn), math.sin(turn)

    def world(p):
        return wrist[0] + SIZE * (p[0] * c - p[1] * s), wrist[1] + SIZE * (p[0] * s + p[1] * c)

    # Every pixel's own place along the arm (u) and across it (v).
    u = ((xx - wrist[0]) * c + (yy - wrist[1]) * s) / SIZE
    v = (-(xx - wrist[0]) * s + (yy - wrist[1]) * c) / SIZE
    top = np.full((h, w), -99.0)
    part = np.zeros((h, w), int)
    nx, ny = np.zeros((h, w)), np.zeros((h, w))

    def limb(a, b, ra, rb, za, zb, who, flat=1.0, stop=99):
        """A tapering round piece from a to b in the arm's own frame."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        ex, ey = u - a[0] - dx * t, v - a[1] - dy * t
        r_ = ra + (rb - ra) * t
        d = np.hypot(ex, ey)
        z = za + (zb - za) * t + flat * np.sqrt(np.maximum(0, r_ * r_ - d * d))
        m = (d < r_) & (z > top) & (u < stop - 0.018 * v * v)
        top[m], part[m] = z[m], who
        nx[m], ny[m] = (ex / r_)[m], (ey / r_)[m]

    for a, b, ra, rb, za, zb, who, flat in HAND:
        limb(a, b, ra, rb, za, zb, who, flat)
    # Sleeve: a wide soft tube, heavier below, then the turned cuff.
    limb((-100, 5), (-9, 1.2), 15.5, 10.6, 0, 0, 20, 0.9, 0)
    limb((-9, 1.0), (4, 0.4), 11.6, 11.8, 1.5, 1.5, 21, 0.9, 2.6)
    # Folds run round the arm, slack on the under side, gathered behind the cuff.
    sleeve = part == 20
    q = u + 0.055 * v * v * np.sign(v) * 0.6 + 0.35 * v
    fold = np.zeros((h, w))
    for at, wide, deep in ((-14, 3.0, 0.9), (-21, 3.6, 0.8), (-31, 5.0, 0.9), (-45, 4.4, 0.7), (-57, 6.0, 0.9), (-72, 5, 0.7), (-86, 6, 0.8)):
        k = (q - at) / wide
        reach = np.clip(0.55 + 0.05 * v * (1 if deep > 0.75 else -1), 0.1, 1)
        fold += deep * reach * k * np.exp(-k * k)
    nxu = nx + np.where(sleeve, fold * 1.3, 0)
    nz = np.sqrt(np.maximum(0.05, 1 - np.minimum(0.95, nxu**2 + ny**2)))
    px, py = nxu * c - ny * s, nxu * s + ny * c
    # The taper's flame, a little nearer to us than the hand; and the faint sky, up and left.
    fx, fy, fz = TIP[0] - xx, TIP[1] - 5 - yy, 26 - np.where(part > 0, top, 0)
    far = np.sqrt(fx**2 + fy**2 + fz**2)
    glow = np.maximum(0, (px * fx + py * fy + nz * fz) / far + 0.22)
    near = 1 / (1 + (far / 74) ** 2.6)
    sky = np.maximum(0, -0.35 * px - 0.75 * py + 0.45 * nz)
    val = 0.7 + 1.7 * sky + 7.4 * near * glow
    val += 0.55 * (part >= 20)  # the ochre cloth is paler than the night round it
    if lit:
        lx, ly, lz = AT[0] + 236 - xx, AT[1] - 34 - yy, 46 - np.where(part > 0, top, 0)
        off = np.sqrt(lx**2 + ly**2 + lz**2)
        val += 3.4 * np.maximum(0, (px * lx + py * ly + nz * lz) / off + 0.12) / (1 + (off / 190) ** 2.4)
    # Lines where one part passes before another, and round the dark side.
    line_ = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        other, oz = np.roll(part, (dy, dx), (0, 1)), np.roll(top, (dy, dx), (0, 1))
        line_ |= (part > 0) & (other != part) & (other > 0) & (oz > top + 0.25)
    rim = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        rim |= (part > 0) & (np.roll(part, (dy, dx), (0, 1)) == 0)
    val = np.where(line_, np.minimum(val * 0.5, 2.4), val)
    val = np.where(rim & (val < 4), val * 0.45, val)
    val = np.clip(val, 0, 7.4)
    # Mended cloth: two patches and a darned tear, each with its stitches.
    kind = np.where((part > 0) & (part < 20), 1, np.where(part == 20, 2, np.where(part == 21, np.where(u > 0.6 - 0.018 * v * v, 4, 2), 0)))
    stitch = np.zeros((h, w), bool)
    for u0, u1, v0, v1, lean in ((-33, -19, -7.5, 4.5, 0.12), (-72, -54, -3, 11, -0.1)):
        a, b = u + lean * v, v - lean * u - (lean * -(u0 + u1) / 2)
        inside = sleeve & (a > u0) & (a < u1) & (b > v0) & (b < v1)
        kind[inside] = 3 if u0 > -40 else 5
        edge = inside & ((a < u0 + 1.1) | (a > u1 - 1.1) | (b < v0 + 1.1) | (b > v1 - 1.1))
        val = np.where(edge, val - 0.9, val)
        outside = sleeve & ~inside & (a > u0 - 2.2) & (a < u1 + 2.2) & (b > v0 - 2.2) & (b < v1 + 2.2)
        run = np.where((a < u0) | (a > u1), b, a)
        stitch |= outside & (np.floor(run) % 3 == 0) & (np.abs(run - np.floor(run)) < 0.8)
    tear = sleeve & (np.abs(v - 4 - 0.35 * (u + 43)) < 0.7) & (u > -49) & (u < -38)
    val = np.where(tear, val * 0.4, val)
    stitch |= sleeve & (np.abs(v - 4 - 0.35 * (u + 43)) < 2.3) & (u > -49) & (u < -38) & (np.floor(u) % 3 == 0)
    val = np.where(stitch, val + 1.3, val)
    # The cuff: turned back to its lining, its edge frayed, a seam along it.
    cuff = part == 21
    val = np.where(cuff & (np.abs(u + 2.6 + 0.018 * v * v) < 0.5) & (np.floor(v) % 3 > 0), val - 1.3, val)
    val = np.where(cuff & (u > 0.6 - 0.018 * v * v), val + 0.8, val)
    step = np.clip(np.floor(val + 0.0), 0, 7).astype(int)
    step = clean(step, part > 0, 2)
    out = np.zeros((h, w, 4), np.uint8)
    for k, colours in ((1, SKIN), (2, COAT), (3, PATCH), (4, LINING), (5, OLIVE)):
        m = kind == k
        out[m, :3] = np.array(colours, np.uint8)[step[m]]
        out[m, 3] = 255
    im = Image.fromarray(out).copy()
    dot = im.load()

    def pix(x, y, colour):
        x, y = int(round(x)) - AT[0], int(round(y)) - AT[1]
        if 0 <= x < w and 0 <= y < h:
            dot[x, y] = (*rgb(colour), 255)

    # The taper runs from the pinch to its tip; the thumb lies over it, the finger behind.
    ax, ay = world((26.0, -0.8))
    n = 90
    for i in range(n + 1):
        t = i / n
        x, y = ax + (TIP[0] - ax) * t, ay + (TIP[1] - ay) * t
        X, Y = int(round(x)) - AT[0], int(round(y)) - AT[1]
        if 0 <= X < w and 0 <= Y < h and part[Y, X] in (1, 2):
            continue
        pix(x, y + 1, "7f5a48" if t < 0.45 else "a8784e" if t < 0.8 else "e0a860")
        pix(x, y, "c9a77a" if t < 0.45 else "ecca90" if t < 0.8 else "fff0c0")
    # Thumb nail and the creases of the knuckles.
    for (a, b), colour in NAIL:
        pix(*world((a, b)), colour)
    # The bent finger's knuckle is round, not a corner.
    for x, y in ((146, 27), (147, 27), (144, 28), (145, 28), (143, 29)):
        dot[x, y] = (0, 0, 0, 0)
    dot[145, 29] = dot[144, 30]
    # Flame: a leaf on a black wick, leaning a little as it is carried.
    bend = (1.2, -0.6)[frame]
    tall = (11, 12)[frame]
    fire = ramp("a85c26 d5832f f2ab45 ffcd68 ffe797 fff8d6")
    for j in range(tall):
        t = j / (tall - 1)
        half = 2.5 * math.sin(math.pi * min(1, 0.24 + 0.76 * t) ** 0.8) * (1 - 0.3 * t)
        for i in range(-4, 5):
            e = abs(i - bend * t * t)
            if e <= half + 0.7:
                k = 5 if e <= half - 1.2 and 0.1 < t < 0.65 else 4 if e <= half - 0.3 else 2 if t < 0.85 else 1
                pix(TIP[0] + i, TIP[1] - 1 - j, "%02x%02x%02x" % tuple(fire[k]))
    pix(TIP[0], TIP[1] - 1, "3d1a1c")
    pix(TIP[0], TIP[1] - 2, "a85c26")
    return im


#: from, to, radii, depth, which part, roundness. Parts 1 thumb, 3 first finger, 4 to 6 the others, 8 hand.
HAND = [
    ((-14, 0.5), (3, 0), 6.0, 6.2, 0, 0, 8, 0.8),
    ((3, 0), (12, 1.0), 6.6, 8.6, 0, 1, 8, 0.75),
    ((9, 2.5), (14, 4.0), 7.0, 6.6, 0.5, 1, 8, 0.7),
    ((13, -4.5), (22.5, -8.0), 3.6, 3.2, 1.0, 1.5, 3, 1),
    ((22.5, -8.0), (28.5, -3.6), 3.1, 2.7, 1.5, 1.5, 3, 1),
    ((28.5, -3.6), (29.0, 0.4), 2.6, 2.2, 1.5, 1.0, 3, 1),
    ((15, 1.0), (23.5, 2.2), 3.5, 3.3, 3.4, 4.2, 4, 1),
    ((23.5, 2.2), (22.0, 7.0), 3.1, 2.8, 4.2, 3.0, 4, 1),
    ((14, 6.0), (21.5, 7.8), 3.3, 3.1, 2.9, 3.6, 5, 1),
    ((21.5, 7.8), (18.5, 11.4), 2.9, 2.6, 3.6, 2.4, 5, 1),
    ((12, 9.0), (18.0, 11.4), 2.9, 2.6, 2.0, 2.6, 6, 1),
    ((18.0, 11.4), (13.5, 11.6), 2.5, 2.2, 2.6, 1.6, 6, 1),
    ((4.5, -2.0), (14.0, -3.2), 4.3, 3.5, 4.0, 6.4, 1, 1),
    ((14.0, -3.2), (24.5, -1.6), 3.2, 2.7, 6.4, 6.0, 1, 1),
]
NAIL = [((24.6, -3.0), "fbdca2"), ((25.6, -2.6), "fbdca2"), ((23.6, -3.0), "ecb878"), ((23.2, -1.8), "ab6b4c")]


# ----------------------------------------------------------------


def paint():
    door.draw_sky()
    city.img[:H] = door.img
    draw_city()
    city.shut_slivers()
    draw_square()
    draw_house()
    sort_windows()


def lamplight():
    door.PEBBLES, door.SHADED = [], []
    bands, cast = door.bands, door.cast

    def fewer():
        b, half = bands()
        b[(mat == SLATE) | (YY < 76)] = 0
        return b, half

    def no_wheel(b):
        # The wheel that threw a ring of shade on this wall is long gone.
        was = mat.copy()
        mat[(XX > 550) & (YY < 312)] = WOOD
        out = cast(b)
        mat[:] = was
        return out

    door.bands, door.cast = fewer, no_wheel
    return door.light()


def main():
    names = ("last-lamp.png", "last-lamp-lit.png", "last-lamp-windows.png", "last-lamp-hand.png", "last-lamp.json", "last-lamp-hand-lit.png")
    files = [OUT / f for f in names]
    if any(f.exists() for f in files) and "--force" not in sys.argv:
        sys.exit("The pictures exist and may have hand work in them. Use --force to paint over them.")
    paint()
    OUT.mkdir(parents=True, exist_ok=True)
    dark_house, lit_house = door.night(), lamplight()
    dark, lit = compose(dark_house, False, 0), compose(lit_house, True, 0)
    Image.fromarray(dark).save(files[0])
    Image.fromarray(lit).save(files[1])
    strip = Image.new("RGBA", (3 * W, H))
    for k in range(3):
        full = compose(lit_house, True, k + 1)
        alpha = (full != lit).any(2)[:, :, None] * 255
        strip.paste(Image.fromarray(np.dstack([full, alpha]).astype(np.uint8)), (k * W, 0))
    strip.save(files[2])
    hand = Image.new("RGBA", (2 * CELL[0], CELL[1]))
    for k in range(2):
        hand.paste(draw_hand(k), (k * CELL[0], 0))
    hand.save(files[3])
    warm = Image.new("RGBA", hand.size)
    for k in range(2):
        warm.paste(draw_hand(k, True), (k * CELL[0], 0))
    warm.save(files[5])
    data = {
        "size": [W, H],
        "lamp": {"file": "road-lamp.png", "at": [368, 233], "foot": [392, 312], "flame": list(door.LAMP)},
        "windows": {
            "file": names[2],
            "cell": [W, H],
            "at": [0, 0],
            "frames": 3,
            "note": "each cell holds the ones before it; lay over last-lamp-lit.png, not over the dark picture",
        },
        "hand": {
            "file": names[3],
            "cell": list(CELL),
            "frames": 2,
            "end": list(AT),
            "flame": [TIP[0], TIP[1] - 6],
            "slide_from": [AT[0] - 150, AT[1] + 84],
            "note": "over the lamp; move along the line from slide_from to end, the arm always leaves by the lower edge",
        },
        "hand_lit": {"file": names[5], "cell": list(CELL), "frames": 2, "note": "the same cells and places as hand; lay over it with the strength of the lit lamp"},
    }
    files[4].write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
