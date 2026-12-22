"""N7a (note 142): the farm cave from the inside, drawn from hand coordinates.

    python3 art-source/interiors/cave/hand_cave.py [NAME ...]

A dry hollow in warm brown rock, not the mine's grey: roots of the trees above come through the ceiling, daylight lies in
from the way out. The map keeps one row of wall at the back, so the rock rises two rows over the map's edge
(`cave-shell-over`, `over` in `interior-rooms.json`). The row the map blocks along the back is a natural ledge, bare for
the fruit bats and carrying the six boxes and the dehydrator for the mushrooms. Light from the upper left.

    shell         cave-shell 176x128, cave-shell-over 176x32, cave-shell-day 176x128 (only the day at the way out,
                  laid over the shell while it is light: `drawRoomLight` in `farm-draw.ts`)
    standing      cave-lantern 16x32 (on a root)
    by the choice bat-roost, bat-roost-b 32x24 (asleep on a root), mushroom-box, mushroom-box-b 16x24 (`farm-draw.ts`)
"""
import importlib.util
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("htent_n7c", os.path.join(HERE, "..", "tent", "hand_tent.py"))
ht = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ht)
px, I, O, R, OB, new = ht.px, ht.I, ht.O, ht.R, ht.OB, ht.new
SD, CR, GD, SI, LW, WO = ht.SD, ht.CR, ht.GD, ht.SI, ht.LW, ht.WO
VOID = I("void", 0)
BK = (I("bark", 3), I("bark", 4), I("bark", 5), I("bark", 6))
RK = (I("post", 0), I("post", 1), I("post", 2), I("bark", 4), I("bark", 5))  # the rock, dark to lit
FLOOR, TROD, PALE, DAY, DIM = I("bark", 4), SD(4), I("bark", 5), I("bark", 6), CR(1)
W, OVER, H = 176, 32, 128
FULL = OVER + H


def top(x):
    """The ceiling's edge: a low vault, uneven."""
    d = abs(x - 86) / 80
    return 7 + 17 * d ** 2.6 + 1.6 * np.sin(x / 9.0) + 1.1 * np.sin(x / 4.1 + 1)


def poly(pts):
    im = Image.new("L", (W, FULL), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1)
    return np.asarray(im).astype(bool)


def rock(a, mask, x, y, pts, t):
    """One boulder: its corners from (x, y), lit along the upper left, in shade on the lower right, dark round it."""
    m = poly([(x + px_, y + py) for px_, py in pts])
    grow = m.copy()
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        grow |= np.roll(m, (dy, dx), (0, 1))
    a[grow & mask] = RK[0]
    a[m & mask] = RK[t]
    up = m & ~np.roll(m, (1, 0), (0, 1)) | m & ~np.roll(m, (0, 1), (0, 1))
    lit = m & (up | (np.roll(up, (1, 1), (0, 1)) & (np.indices(m.shape)[0] % 7 < 5)))
    low = m & (~np.roll(m, (-1, 0), (0, 1)) | ~np.roll(m, (-2, 0), (0, 1)) | ~np.roll(m, (0, -1), (0, 1)))
    a[lit & mask] = RK[min(t + 1, 4)]
    a[low & ~up & mask] = RK[t - 1]


# five shapes of broken rock, corners by hand; sizes about 24 by 16
S = [[(4, 0), (17, 1), (24, 6), (22, 13), (12, 16), (2, 13), (0, 6)], [(6, 1), (15, 0), (21, 3), (26, 10), (19, 15), (5, 15), (0, 9)],
     [(2, 3), (11, 0), (19, 2), (20, 11), (14, 17), (4, 15), (0, 9)], [(5, 0), (20, 2), (28, 8), (24, 14), (9, 15), (1, 11)],
     [(3, 1), (12, 1), (16, 7), (15, 15), (6, 18), (0, 12)]]
# the back wall, from the ceiling down: shape, x, y, tone
WALL = [(3, 10, 24, 1), (0, 34, 16, 1), (1, 57, 8, 2), (3, 80, 5, 1), (0, 107, 8, 1), (2, 130, 14, 2), (4, 150, 21, 1),
        (2, 13, 37, 2), (1, 31, 31, 2), (0, 56, 22, 3), (4, 79, 19, 2), (3, 94, 21, 2), (1, 121, 27, 1), (0, 143, 36, 2),
        (0, 28, 45, 1), (3, 50, 38, 2), (2, 77, 37, 3), (1, 97, 36, 2), (4, 122, 41, 2)]
# the rim round the floor: shape, x, y, tone
RIM = [(4, 3, 50, 2), (2, 0, 66, 1), (4, 4, 82, 2), (1, -8, 97, 2), (4, 3, 112, 1), (0, -6, 128, 2), (4, 157, 52, 1), (2, 160, 68, 2),
       (4, 158, 85, 1), (0, 159, 100, 2), (4, 158, 115, 2), (1, 152, 131, 1), (0, 14, 143, 1), (3, 36, 144, 2), (1, 59, 145, 1), (0, 96, 144, 2),
       (3, 118, 145, 1), (1, 141, 143, 2)]


def root(a, pts, w):
    """A root through its hand set points, thinning to the tip: lit on its left, dark on its right."""
    p = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        n = max(abs(xb - xa), abs(yb - ya))
        p += [(xa + (xb - xa) * i / n, ya + (yb - ya) * i / n) for i in range(n)]
    n = len(p)
    spans = [(int(round(x)), int(round(y)), max(1, int(round(w * (1 - i / n) + .5)))) for i, (x, y) in enumerate(p)]
    for x, y, k in spans:
        a[y, max(x - 1, 0):x + k + 1] = RK[0]
    for x, y, k in spans:
        a[y, x:x + k] = SD(4)
        a[y, x] = SD(5)
        if k > 2:
            a[y, x + k - 1] = SD(3)
    x, y, _ = spans[-1]
    a[y + 1, x] = RK[0]


# the ground feet have worn: from the way out, forking to the ledge and to its right end. y, left, right, each by hand
TRACK = [(159, 81, 94), (146, 80, 95), (140, 79, 97), (133, 75, 96), (127, 76, 99), (120, 72, 103), (114, 73, 104), (108, 67, 111),
         (102, 68, 121), (97, 63, 126), (92, 64, 137), (87, 58, 141), (82, 45, 150), (77, 41, 154), (72, 46, 156), (69, 60, 151)]
ISLE = [(99, 107, 109), (95, 100, 118), (91, 102, 124), (87, 98, 131), (83, 108, 136), (80, 117, 129)]  # untrodden, between the two ways
# the day at the way out: its soft edge and its core
SOFT = [(159, 80, 95), (146, 79, 96), (140, 75, 98), (134, 71, 99), (128, 67, 97), (123, 68, 92), (120, 74, 88)]
CORE = [(159, 81, 94), (146, 81, 93), (140, 79, 94), (134, 77, 92), (130, 79, 88)]
RAG = (0, 2, 1, -1, 0, 3, 1, -2, 0, 1, 4, 2, 0, -1, 2, 0, -2, 1, 3, 0, 1, -1, 0, 2, -1)  # how far an edge strays, two or three rows at a time


def ragged(pts, k):
    """The area between two hand set edges, its rim broken into short steps."""
    m = np.zeros((FULL, W), bool)
    lo, hi = pts[-1][0], pts[0][0]
    ys = [p[0] for p in pts[::-1]]
    y, i = lo, k
    while y <= hi:
        n = 2 + (i * 5 + k) % 2
        for yy in range(y, min(y + n, hi + 1)):
            xa, xb = (int(round(np.interp(yy, ys, [p[c] for p in pts[::-1]]))) for c in (1, 2))
            calm = yy > 144
            m[yy, xa - (0 if calm else RAG[i % 25]):xb + 1 + (0 if calm else RAG[(i * 3 + 7) % 25])] = True
        y, i = y + n, i + 1
    return m


def shell(day=False):
    a = new(W, FULL)
    a[:] = VOID
    yy, xx = np.mgrid[:FULL, :W]
    tops = np.array([top(x) for x in range(W)])
    wob = lambda t, k: 1.4 * np.sin(t / 7.0 + k) + 1.0 * np.sin(t / 3.3 + 2 * k)  # noqa: E731
    # the floor: the map's squares with uneven edges, never more than 3 px off
    floor = (xx >= 15 + wob(yy, 1)) & (xx <= 160 + wob(yy, 4)) & (yy >= 64) & (yy <= 144 + wob(xx, 2))
    floor &= ((xx - 88) / 77.0) ** 8 + ((yy - 100) / 47.0) ** 8 <= 1.15
    floor |= ((xx >= 16) & (xx < 32) & (yy >= 49) & (yy < 70)) | ((xx >= 128) & (xx < 144) & (yy >= 49) & (yy < 70))
    out = (xx >= 80 + wob(yy, 3) * .5) & (xx < 96 + wob(yy, 5) * .5) & (yy >= 140)
    floor |= out
    face = (xx >= 12) & (xx < 164) & (yy >= tops[None, :]) & (yy < 64) & ~floor
    room = floor | face
    rim = ht_near(room, 8.5) & ~room & (yy > tops[None, :] + 9)
    crown = ht_near(face, 4) & ~room & ~rim
    # ---- rock
    a[rim | face] = RK[0]
    for s, x, y, t in RIM:
        rock(a, rim, x, y, S[s], t)
    for s, x, y, t in WALL:
        rock(a, face, x, y, S[s], t)
    a[crown] = RK[0]
    a[crown & (yy < tops[None, :] - 1.5) & (yy > tops[None, :] - 3.2)] = RK[1]
    a[crown & (yy < tops[None, :] - 2.4) & (xx < 92)] = RK[2]
    a[ht_near(room | rim | crown, 1.2) & ~(room | rim | crown)] = O
    # ---- the ledge along the back
    for x0, x1 in ((32, 127), (144, 159)):
        for x in range(x0, x1 + 1):
            e = min(x - x0, x1 - x)
            back = 50 + (e < 3) + (e < 1) + (np.sin(x / 5.3) > .6)
            lip = 60 + int(round(.9 * np.sin(x / 6.1) + .7 * np.sin(x / 2.7))) - (e < 2)
            a[back:67, x] = RK[0]
            a[back + 1:lip, x] = BK[1]
            a[lip, x] = BK[2]
            a[lip + 1:66 - (e < 1), x] = RK[2]
            a[64:66 - (e < 1), x] = RK[1]
        a[52:59, x0] = BK[2]
    for x, y, n in ((36, 54, 9), (54, 56, 12), (78, 53, 8), (92, 56, 13), (113, 54, 9), (147, 55, 7)):  # worn paler in the middle
        a[y, x:x + n] = BK[2]
        a[y + 1, x + 2:x + n + 2] = BK[2]
    for x, n in ((45, 4), (63, 6), (81, 3), (99, 5), (117, 4), (152, 3)):  # cracks in its front, each running off to a side
        a[61:64, x] = RK[1]
        a[63, x:x + n] = RK[1]
        a[64, x + n - 1] = RK[0]
    # ---- the dry floor
    a[floor] = FLOOR
    a[floor & ragged(TRACK, 3) & ~ragged(ISLE, 11)] = TROD
    for x, y, n in ((58, 78, 9), (66, 79, 7), (112, 79, 8), (121, 88, 7), (58, 95, 8), (70, 108, 9), (98, 111, 10), (84, 119, 8), (86, 134, 7),
                    (130, 81, 6)):  # where most feet go
        a[y, x:x + n] = PALE
        a[y + 1, x + 2:x + n + 2] = PALE
    if day:
        a[floor & ragged(SOFT, 6)] = PALE
        a[floor & ragged(CORE, 15)] = DAY
    for x, y, n in ((27, 80, 6), (48, 74, 5), (66, 92, 6), (31, 104, 5), (56, 116, 6), (36, 131, 5), (112, 76, 6), (139, 86, 6),
                    (122, 104, 5), (146, 112, 6), (118, 128, 6), (138, 134, 4), (99, 90, 5), (74, 81, 4)):  # scuffs, short and flat
        a[y, x:x + n] = DIM
        a[y + 1, x + 2:x + n - 1] = DIM
    for x, y, w in ((20, 100, 7), (150, 98, 6), (23, 124, 6), (148, 126, 8), (133, 73, 5), (44, 136, 7), (29, 128, 4)):  # pebbles by the walls
        a[y, x + 1:x + w - 1] = BK[3]
        a[y + 1, x:x + w] = BK[2]
        a[y + 2, x:x + w] = CR(1)
        a[y + 3, x + 1:x + w + 1] = RK[2]
    shade = floor & ht_near(~floor, 2.6) & (yy < 150)
    low = {FLOOR: RK[2], TROD: FLOOR, PALE: FLOOR, DAY: PALE, DIM: RK[2]}
    a[shade] = np.vectorize(lambda v: low.get(v, v), otypes=[np.uint8])(a[shade])
    a[158:, 80:96] = np.where(out[158:, 80:96], LW(5) if day else PALE, a[158:, 80:96])
    # ---- the roots
    root(a, ((52, 10), (54, 20), (50, 28), (52, 37), (49, 44)), 3)
    root(a, ((54, 21), (60, 27), (61, 34)), 2)
    root(a, ((82, 7), (86, 14), (92, 17), (97, 16)), 3)  # the one the lantern hangs on
    root(a, ((97, 16), (103, 20), (104, 29), (107, 36)), 2)
    root(a, ((134, 15), (131, 24), (135, 32), (133, 42)), 3)
    root(a, ((133, 28), (127, 33), (126, 38)), 1)
    root(a, ((24, 22), (22, 30), (25, 38)), 2)
    for pts in (((14, 88), (19, 91), (25, 90), (30, 93)), ((161, 78), (155, 80), (150, 79))):  # and two along the ground
        root(a, pts, 2)
    return a


def ht_near(mask, r):
    out = mask.copy()
    n = int(r) + 1
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy <= r * r:
                sh = np.zeros_like(mask)
                sh[max(0, dy):FULL + min(0, dy), max(0, dx):W + min(0, dx)] = mask[max(0, -dy):FULL + min(0, -dy), max(0, -dx):W + min(0, -dx)]
                out |= sh
    return out


def pic(a, x, y, art, key):
    for j, r in enumerate(art):
        for i, c in enumerate(r):
            if c != ".":
                a[y + j, x + i] = key[c]


WOOD = {"O": O, "h": SD(7), "l": SD(6), "m": SD(5), "d": SD(4), "k": SD(3), "e": I("post", 1), "f": I("post", 2), "r": CR(3), "w": CR(4),
        "n": CR(2)}


def mushroom_box(pins=("eefeewre", "ewreenfe", "ennfeeee", "feeeeefe")):
    """A shallow oak box of dark mould on two bearers, the first pin heads showing. A ready mushroom stands on it."""
    a = new(16, 24)
    pic(a, 1, 8, ["OOOOOOOOOOOOOO",
                  "OllllllllllmmO",
                  "OlOOOOOOOOOOdO",
                  "OlO" + pins[0] + "OdO",
                  "OlO" + pins[1] + "OdO",
                  "OlO" + pins[2] + "OdO",
                  "OlO" + pins[3] + "OdO",
                  "OllllmllllmmdO",
                  "OmmmmmmmmmddkO",
                  "OddkkddddddkkO",
                  "OOOOOOOOOOOOOO"], {**WOOD, "l": SD(5), "m": SD(4), "d": SD(3), "k": SD(2)})
    # split logs under it, so it stands off the damp stone
    a[19, 2:5] = a[19, 11:14] = SD(3)
    a[20, 2:5] = a[20, 11:14] = O
    return a


FUR = {"O": O, "a": WO(3), "b": WO(2), "c": WO(1), "d": WO(0), "f": SD(3), "g": SD(4), "n": SD(2), "e": WO(2)}
# asleep head down, the wings folded round the body, their long fingers showing: feet, wings, furry head, big ears
ASLEEP = ["...O..O...", "...O..O...", "..ObOOcO..", "..OabccO..", "..OabccO..", ".OaabcccO.", ".OabOcccO.", ".OabOccdO.", "OaabOccddO",
          "OabbOcOcdO", "OabObOOcdO", "OabOffOcdO", "OaOffffOdO", ".OOgfffOO.", ".OggffffO.", ".OOOffOOO.", ".OgffffnO.", ".OeOnnOeO.",
          ".OeOOOOeO.", "..O....O.."]
# one with its face tucked in, only the ears out
TUCKED = ["..O..O..", "..O..O..", ".ObOOcO.", ".OabccO.", ".OabccO.", "OaabcccO", "OabOcccO", "OabOccdO", "OabObcdO", "OabbOcdO", "OaabOcdO",
          "OabbOddO", ".OabOdO.", ".OOffOO.", ".OeOOeO.", ".OO..OO."]
YOUNG = ["..O.O..", ".ObOcO.", ".OabcO.", "OabOccO", "OabOcdO", "OaOOOdO", ".OgffO.", ".OOfOO.", ".OgfnO.", ".OeOeO.", "..O.O.."]


def roost(root, bats):
    """Fruit bats asleep on a root under the ceiling. `root` is its top row at each fourth pixel."""
    a = new(32, 24)
    for x in range(1, 31):
        y = root[x // 4]
        thin = x < 4 or x > 27  # its ends run back into the rock
        a[y, x] = SD(4) if thin or x in (9, 10, 11, 19, 20, 24) else SD(5)
        a[y + 1, x] = RK[0] if thin else SD(3)
        if not thin:
            a[y + 2, x] = RK[0]
    for art, x, y, flip in bats:
        pic(a, x, y, [r[::-1] for r in art] if flip else art, {**FUR, "a": WO(2), "c": WO(2), "d": WO(1)} if flip else FUR)
    return a


def bat_roost():
    return roost((1, 1, 0, 0, 1, 1, 2, 2), [(ASLEEP, 1, 2, False), (YOUNG, 12, 1, False), (TUCKED, 22, 3, True)])


def bat_roost_b():
    return roost((2, 1, 1, 0, 0, 0, 1, 1), [(TUCKED, 2, 2, False), (ASLEEP, 18, 1, True)])


def cave_lantern():
    """A tin lantern on a loop of cord, hung over a root."""
    a = new(16, 32)
    for y in range(0, 12):
        a[y, 7] = SD(6) if y % 3 else SD(4)
        a[y, 8] = RK[0]
    key = {"O": O, "a": SI(4), "b": SI(3), "c": SI(2), "y": GD(3), "w": LW(6), "g": GD(2)}
    pic(a, 2, 11, ["...OOOOO...", "..OaabbcO..", ".OaabbbccO.", "OOOOOOOOOOO", ".OygywygyO.", ".OywwwwyyO.", ".OywwwwygO.", ".OyywwyygO.",
                   ".OgyyyyggO.", "OOOOOOOOOOO", ".ObbbbccO..", "..OOOOOO..."], key)
    a[11 + 10, 3:12] = [O, SI(3), SI(3), SI(3), SI(3), SI(2), SI(2), SI(2), O]
    return a


_whole = {}


def whole(day=False):
    if day not in _whole:
        _whole[day] = shell(day)
    return _whole[day]


def day():
    """Only what the day changes on the shell, clear elsewhere."""
    lit = whole(True)
    return np.where(lit != whole(), lit, 0)[OVER:]


PIECES = {"cave-lantern": cave_lantern, "mushroom-box": mushroom_box,
          "mushroom-box-b": lambda: mushroom_box(("eeefeeee", "feeewree", "eefennef", "eeeeefee")), "bat-roost": bat_roost, "bat-roost-b": bat_roost_b}
SHELL = {"cave-shell": lambda: whole()[OVER:], "cave-shell-over": lambda: whole()[:OVER], "cave-shell-day": day}
NAMES = [*SHELL, *PIECES]


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES:
        px.write_indexed({**SHELL, **PIECES}[n]().astype(np.uint8), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")
