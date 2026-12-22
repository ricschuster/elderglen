"""N6b (note 142): Marl's tent from the inside, drawn from hand coordinates.

    python3 art-source/interiors/tent/hand_tent.py [NAME ...]

Oiled canvas on a dry stone footing, as the approved outside (`objects/quarry-tent.png`): cream canvas, shear poles
crossed and lashed at the ridge, wobbling seams, a stitched patch, fieldstones with dark gaps. The whole shell and its
earth floor are one picture, so the peak and the slanting back can run across the map's square steps and nothing
repeats (`shell` in `interior-rooms.json`). Light from the upper left.

    shell         tent-shell 192x208 (the map's size)
    on the wall   tent-lantern 16x32 (from the ridge) and flap-candle 16x24 (by the way out), lit by day too
    standing      bed-marl 32x40, tool-crate 16x32, chisel-stand 16x32, named-stones 32x40, tent-stove 16x64
                  (its pipe through the canvas), tent-crocks 16x32, tent-table 32x32
    flat          rug-marl 32x32
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hmaren_n6b", os.path.join(HERE, "..", "dwarf", "hand_maren.py"))
hn = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hn)
hf, hm, px, I, O, R, OB, new, egg, rows, disc = (hn.hf, hn.hm, hn.px, hn.I, hn.O, hn.R, hn.OB, hn.new, hn.egg, hn.rows,
                                                 hn.disc)
K, SI, AM, GD, SD, CL, CR, WO, LW, SG = hn.K, hn.SI, hn.AM, hn.GD, hn.SD, hn.CL, hn.CR, hn.WO, hn.LW, hn.SG
timber, put, lump = hn.timber, hn.put, hn.lump
VOID = I("void", 0)
EARTH, PALE, DIM = CR(1), I("bark", 4), I("timber", 2)
W, H = 192, 208
# the plan's floor (`src/content/maps/quarry-tent.json`), in cells: x0, y0, x1, y1
FLOOR = [(4, 3, 7, 3), (3, 4, 8, 4), (2, 5, 9, 5), (1, 6, 10, 8), (5, 9, 6, 10), (5, 11, 5, 11)]


def top(x):
    """The gable's edge: the peak over the middle, a little sag in each slope."""
    d = abs(x - 95.5)
    return 10 + .53 * d + 2.2 * np.sin(np.pi * min(d, 80) / 80)


def foot(x):
    """Where the back wall meets the floor: straight behind the shelf, slanting forward to both sides."""
    d = abs(x - 95.5)
    return 48 + max(0, d - 32)


# ---------------------------------------------------------------- tent-shell 192x208
def near(mask, r):
    """Pixels within `r` of the mask."""
    out = mask.copy()
    n = int(r) + 1
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy <= r * r:
                sh = np.zeros_like(mask)
                sh[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = \
                    mask[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
                out |= sh
    return out


def field(a, x0, y0, w, h, tone):
    """One fieldstone of the footing: a rounded lump with a lit top left and a dark gap round it."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if not (0 <= y < H and 0 <= x < W) or not a.mask[y, x]:
                continue
            corner = (x in (x0, x0 + w - 1)) and (y in (y0, y0 + h - 1))
            if corner:
                continue
            c = K(tone)
            if y == y0 or (x == x0 and y < y0 + h - 2):
                c = K(min(tone + 1, 4))
            elif y == y0 + h - 1 or x == x0 + w - 1:
                c = K(tone - 1)
            a.pic[y, x] = c


class Wall:
    """A picture and the pixels its stones may use."""

    def __init__(self, pic, mask):
        self.pic, self.mask = pic, mask


# widths of the footing's stones, read on along the wall
STONES = [9, 6, 11, 7, 8, 12, 6, 9, 7, 10, 8, 6, 11, 9, 7]
TONES = [3, 2, 3, 3, 2, 3, 2, 3, 3, 3, 2, 3, 3, 2, 3]
SEAMS = [(24, 3), (47, -2), (69, 2), (122, -2), (146, 3), (169, -2)]


# where he walks, every four rows (y, left, right): in at the door, past the rug to the bed, and up to the shelf and the stove
PATH = [(60, 78, 104), (64, 74, 116), (68, 72, 126), (72, 74, 130), (76, 78, 134), (80, 82, 142), (84, 84, 142), (88, 82, 136),
        (92, 76, 130), (96, 66, 126), (100, 56, 124), (104, 50, 126), (108, 50, 134), (112, 52, 140), (116, 56, 142), (120, 60, 140),
        (124, 66, 134), (128, 70, 126), (132, 74, 122), (136, 78, 118), (140, 80, 114), (144, 83, 112), (148, 85, 110),
        (152, 86, 109), (156, 85, 108), (160, 85, 108), (164, 84, 106), (168, 83, 104), (172, 82, 98)]
PATH_EDGE = [0, 1, 2, 1, 0, 1, 1]  # how far each three rows of it draw in


def tent_shell():
    a = new(W, H)
    a[:] = VOID
    yy, xx = np.mgrid[:H, :W]
    tops = np.array([top(x) for x in range(W)])
    feet = np.array([foot(x) for x in range(W)])
    floor = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in FLOOR:
        floor[y0 * 16:(y1 + 1) * 16, x0 * 16:(x1 + 1) * 16] = True
    side = (xx >= 16) & (xx < 176)
    floor |= side & (yy >= feet[None, :]) & (yy < 100)
    face = side & (yy >= tops[None, :]) & (yy < feet[None, :])
    room = floor | face
    ring = near(floor, 6) & ~room & (yy >= 92)
    cloth = near(room | ring, 4) & ~room & ~ring
    edge = near(room | ring | cloth, 1.5) & ~room & ~ring & ~cloth
    a[edge] = O
    # ---- the hem outside the footing: cloth turned over the wall, lit on the left and along the far edge
    a[cloth] = CR(3)
    a[cloth & near(ring | room, 1.5)] = CR(1)
    a[cloth & near(edge, 1) & ((xx < 96) | (yy < 90))] = CR(4)
    a[cloth & (xx > 96) & (yy > 92) & near(edge, 1)] = CR(2)
    # ---- the footing round the sides and the front, stone by stone
    a[ring] = K(1)
    w = Wall(a, ring)
    for x0, col in ((10, 0), (176, 1)):  # left and right walls
        y, k = 93, 3 * col
        while y < 150:
            h = STONES[k % 15] - 2
            field(w, x0, y, 6, h, TONES[k % 15])
            y, k = y + h + 1, k + 1
    for x0, x1, k in ((10, 80, 2), (112, 182, 8)):  # the front, either side of the way out
        x = x0
        while x < x1:
            n = min(STONES[k % 15], x1 - x)
            field(w, x, 144, n, 6, TONES[k % 15])
            x, k = x + n + 1, k + 1
    for x0, y1, k in ((74, 200, 5), (112, 180, 11), (96, 200, 4)):  # and along the way out
        y = 151 if x0 != 96 else 176
        while y < y1:
            h = STONES[k % 15] - 2
            field(w, x0, y, 6, h, TONES[k % 15])
            y, k = y + h + 1, k + 1
    field(w, 80, 192, 7, 6, 3)
    field(w, 88, 192, 8, 6, 2)
    field(w, 97, 176, 7, 6, 3)
    field(w, 105, 176, 7, 6, 2)
    # ---- the back: canvas with the day behind it, in broad steps, brightest high and left of the middle
    for x in range(16, 176):
        for y in range(int(np.ceil(tops[x])), int(feet[x])):
            wob = 1.6 * np.sin(x / 7.0) + 1.1 * np.sin(y / 5.0 + x / 13.0)
            glow = np.hypot((x - 84) / 1.75, y - 26) + wob
            c = CR(4) if glow < 17 else CR(3) if glow < 37 else CR(2)
            a[y, x] = c
    for sx, lean in SEAMS:  # the seams run from the ridge down, wobbling, a lit thread on their left
        for y in range(int(top(sx)) + 2, int(foot(sx))):
            x = int(round(sx + lean * np.sin((y - 10) / 14.0)))
            if tops[x] < y < feet[x]:
                a[y, x] = CR(1) if a[y, x] == CR(2) else CR(2)
                if y % 5 == 2:
                    a[y, x] = CR(3) if a[y, x] == CR(2) else CR(2)
    # drape folds hanging from the poles, long and few
    for x0, y0, n, lean in ((37, 48, 26, -.32), (57, 34, 17, -.3), (76, 16, 15, -.35), (115, 18, 14, .35), (133, 33, 18, .3),
                            (155, 47, 24, .32)):
        for j in range(n):
            x, y = int(round(x0 + lean * j)), y0 + j
            if tops[x] + 3 < y < feet[x]:
                a[y, x] = CR(2) if a[y, x] != CR(2) else CR(1)
                if 2 < j < n - 5:
                    a[y, x + 1] = a[y, x]
    # a stitched patch on the right, clear of the crocks and the stove's pipe
    x, y = 163, 59
    R(a, x, y, x + 9, y + 11, CR(1))
    R(a, x + 1, y + 1, x + 8, y + 10, CR(3))
    a[y + 1, x + 1:x + 7] = CR(4)
    for i in (2, 6):
        a[y - 1, x + i] = a[y + 12, x + i] = a[y + i + 1, x - 1] = a[y + i + 1, x + 10] = CR(1)
    # ---- the footing at the back: two courses following the slant
    band = face & (yy >= feet[None, :] - 9)
    a[band] = K(1)
    for v0, k, x in ((0, 0, 16), (5, 6, 13)):  # each stone leans with the wall: v counts up from the floor
        while x < 176:
            n = STONES[k % 15]
            for u in range(max(16, x), min(176, x + n)):
                for v in range(v0, v0 + 4):
                    c = TONES[k % 15] - (v == v0) + (v == v0 + 3 or u == x) * (v > v0)
                    if not (u in (x, x + n - 1) and v == v0 + 3):
                        a[int(feet[u]) - 2 - v, u] = K(min(c, 4))
            x, k = x + n + 1, k + 1
    hem = face & (yy >= feet[None, :] - 11) & (yy < feet[None, :] - 9)  # the rolled edge of the cloth on it
    a[hem] = CR(1)
    a[face & (yy == np.floor(feet)[None, :] - 12)] = CR(4)
    a[face & (yy >= feet[None, :] - 1)] = O
    # ---- the poles along the gable, crossed and lashed at the ridge
    for x in range(16, 176):
        y = int(round(top(x)))
        lit = x < 96
        a[y, x] = SD(3) if lit else SD(2)
        if 16 <= x < 176:
            for j, c in enumerate((5, 5, 4, 3) if lit else (4, 4, 3, 2)):
                a[y + 1 + j, x] = SD(c)
            a[y + 5, x] = O
    for x, n in ((30, 4), (62, 3), (128, 4), (158, 3)):  # ropes that tie the cloth to the poles
        y = int(round(top(x)))
        R(a, x, y, x + 1, y + 5, CR(3))
        a[y + 5, x:x + 2] = CR(1)
        a[y + 6:y + 6 + n, x] = CR(1)
    for sgn, tone in ((1, 4), (-1, 5)):  # the pole tips, crossed over the ridge as they are outside
        for i in range(12):
            x, y = 95 + sgn * (i - 1), 10 - int(round(.72 * (i - 1)))
            R(a, x - 1, y - 1, x + 1, y + 4, O)
        for i in range(11):
            x, y = 95 + sgn * (i - 1), 10 - int(round(.72 * (i - 1)))
            a[y:y + 2, x], a[y + 2, x] = SD(tone), SD(tone - 2)
    OB(a, 91, 8, 100, 15, CR, 2)  # the lashing
    for y in (9, 11, 13):
        a[y, 92:100] = CR(3)
        a[y, 92:95] = CR(4)
    # ---- the floor: trodden earth, paler where he walks, flat stones let in here and there
    a[floor] = EARTH
    for (y, l0, r0), (_, l1, r1) in zip(PATH, PATH[1:]):
        for q in range(4):
            k = PATH_EDGE[(y + q) // 3 % 7]
            a[y + q, l0 + (l1 - l0) * q // 4 + k:r0 + (r1 - r0) * q // 4 - PATH_EDGE[(y + q + 7) // 3 % 7]] = PALE
    a[~floor & (a == PALE) & (yy >= 60)] = K(1)
    for x, y, n in ((40, 92, 5), (74, 72, 6), (118, 68, 4), (150, 100, 5), (66, 140, 6), (126, 139, 5), (164, 137, 5),
                    (22, 104, 4), (99, 90, 5), (60, 100, 5)):  # scuffs, short and flat
        a[y, x:x + n] = DIM
        a[y + 1, x + 1:x + n - 2] = DIM
    for x, y, n, h, t in ((78, 150, 16, 8, 3), (97, 156, 14, 9, 2), (80, 163, 15, 9, 2), (98, 169, 13, 6, 3),
                          (124, 127, 13, 7, 2), (40, 134, 12, 6, 2)):
        if x + n > 96 and y > 176:
            continue
        R(a, x + 1, y, x + n - 2, y + h - 1, K(t))
        R(a, x, y + 1, x + n - 1, y + h - 2, K(t))
        a[y, x + 2:x + n - 2] = K(t + 1)
        a[y + 1:y + h - 2, x] = K(t + 1)
        a[y + h - 1, x + 1:x + n - 1] = K(1)
        a[y + 2:y + h - 1, x + n - 1] = K(1)
    shade = floor & near(~floor, 2.5)
    step = {EARTH: DIM, PALE: EARTH, K(2): K(1), K(3): K(2), K(4): K(3), DIM: SD(2)}
    a[shade] = np.vectorize(lambda v: step.get(v, v))(a[shade])
    # the threshold, a dressed stone as outside
    R(a, 80, 177, 95, 191, K(3))
    a[176, 80:96] = O
    a[177, 80:96] = LW(5)
    a[177:191, 80] = K(4)
    a[190:192, 80:96] = K(2)
    for x, y, n in ((85, 183, 6), (83, 184, 9)):
        a[y, x:x + n] = K(2)
    # ---- the flaps rolled back at the way out, a cord round each
    for x, lit in ((69, 1), (113, 0)):
        spans = [(x + 1, x + 8), *[(x, x + 9)] * 7, *[(x + 1, x + 8)] * 3, *[(x, x + 9)] * 9, *[(x + 1, x + 8)] * 3,
                 *[(x, x + 9)] * 4, (x + 1, x + 8)]
        rows(a, 146, spans, CR, 3 if lit else 2)
        for y0, y1, dx in ((149, 153, 4), (158, 164, 3), (160, 165, 6), (171, 173, 5)):  # long soft folds
            a[y0:y1 + 1, x + dx] = CR(2) if lit else CR(1)
        for y in (155, 167):  # the cords
            R(a, x + 2, y, x + 7, y, SD(4))
            a[y, x + 2:x + 4] = SD(6)
            a[y + 1, x + 2:x + 8] = CR(1)
    return a


# ---------------------------------------------------------------- bed-marl 32x40
def bed_marl():
    """A low bed of dressed blocks, a straw sack and a heavy rust blanket on it, his cap on the bedpost stone."""
    a = new(32, 40)
    OB(a, 0, 2, 31, 11, K, 3)  # the head stone
    a[3, 1:31] = LW(5)
    a[4:11, 11] = a[4:11, 22] = K(1)
    OB(a, 0, 11, 31, 38, K, 2)
    R(a, 3, 10, 28, 33, O)
    R(a, 4, 11, 27, 17, SD(6))  # the straw sack
    a[11, 4:28] = SD(4)
    for x in (4, 26):
        a[13:17, x:x + 2] = SD(5)
    rows(a, 9, [(8, 23), (7, 24), (6, 25), (6, 25), (6, 25), (6, 25), (7, 24)], WO, 4)
    a[10, 9:20] = CR(4)
    a[13, 9:23] = WO(3)
    R(a, 4, 18, 27, 32, AM(1))
    R(a, 4, 17, 27, 19, WO(5))  # the fleece side turned back
    a[17, 4:26] = CR(4)
    a[19, 4:28] = WO(3)
    a[20, 4:28] = AM(0)
    a[21:33, 4:6] = AM(2)
    a[21:33, 26:28] = AM(0)
    for y in (24, 29):  # a woven band: square blocks, as a stone course
        R(a, 6, y, 25, y + 2, AM(2))
        for x in ((9, 14, 19, 24) if y == 24 else (7, 12, 17, 22)):
            a[y:y + 3, x] = AM(0)
    blocks = [(2, 9), (11, 20), (22, 29)]
    R(a, 0, 33, 31, 38, O)
    for x0, x1 in blocks:
        R(a, x0 - 1, 34, x1, 37, K(3))
        a[34, x0 - 1:x1 + 1] = K(4)
        a[37, x0 - 1:x1 + 1] = K(2)
    R(a, 1, 39, 30, 39, O)
    return a


# ---------------------------------------------------------------- tool-crate 16x32
def tool_crate():
    """A low slatted crate, seen into from above: his mallet and iron square lie in it. All of it keeps below the foot of
    the bed that stands right behind."""
    a = new(16, 32)
    OB(a, 0, 16, 15, 31, SD, 4)
    R(a, 1, 17, 14, 23, SD(0))  # the inside
    a[17, 1:15] = SD(3)
    a[18, 1:6] = a[18:20, 1] = SI(4)  # the square, its short arm down
    R(a, 1, 21, 6, 21, SD(6))  # the mallet: haft to the left, a heavy head
    R(a, 1, 22, 6, 22, SD(4))
    R(a, 6, 17, 14, 23, O)
    R(a, 7, 18, 14, 22, SD(4))
    a[18, 7:15] = SD(6)
    a[19:23, 7] = SD(5)
    a[22, 8:15] = SD(3)
    a[24, 0:16] = O  # the front, two slats
    for y in (25, 28):
        a[y, 1:15], a[y + 1, 1:15] = SD(6), SD(5)
    a[27, 1:15] = O
    a[30, 1:15] = SD(4)
    for x in (2, 12):
        a[25:31, x], a[25:31, x + 1] = SD(5), SD(3)
        a[26, x] = a[29, x] = SI(4)
    return a


# ---------------------------------------------------------------- chisel-stand 16x32
def chisel_stand():
    """A block he is dressing, half of it still rough, and his chisels standing irons up in a rail on top, each its own width."""
    a = new(16, 32)
    for x, y, n, head in ((0, 3, 2, 0), (4, 1, 1, 1), (7, 4, 2, 2), (11, 2, 3, 0)):  # irons up: flat, point, claw, broad
        R(a, x, y, x + n + 1, 9, O)
        R(a, x + 1, y + 1, x + n, 9, SI(3))
        a[y + 1:10, x + 1] = SI(5)
        if head == 1:
            a[y, x:x + n + 2] = 0
            a[y, x + 1] = O
        if head == 2:
            a[y + 1, x + 2] = O
        R(a, x, 9, x + n + 1, 12, O)
        R(a, x + 1, 9, x + n, 11, SD(5))
    OB(a, 0, 12, 15, 15, SD, 4)
    a[13, 1:15] = SD(6)
    OB(a, 0, 16, 15, 31, K, 3)
    R(a, 1, 17, 14, 18, LW(5))
    a[17:31, 1] = K(4)
    # the undressed half: a broken line down the block and chisel strokes beside it
    for y, x in enumerate((10, 9, 9, 8, 9, 10, 10, 9, 8, 8, 9, 10), 19):
        a[y, x:15] = K(2)
        a[y, x] = K(1)
    R(a, 11, 21, 13, 23, K(3))
    a[21, 11:13] = K(4)
    R(a, 11, 26, 14, 28, K(1))
    for y in (21, 24, 27):
        a[y, 3:6] = K(2)
        a[y + 1, 4:7] = K(2)
    a[30, 1:15] = K(1)
    return a


# ---------------------------------------------------------------- named-stones 32x40
def tag(a, x, y):
    """A small parchment tag with a stroke of writing."""
    R(a, x, y, x + 4, y + 2, CR(4))
    a[y + 1, x + 1:x + 4] = CR(1)
    a[y + 2, x:x + 5] = CR(2)


def crystal(a, x, y, pic):
    hf.hb.hs.sprite(a, x, y, pic, {"O": O, "N": SI(3), "P": SI(5), "Q": LW(6)})


def named_stones():
    """Six stones he has named, no two alike, each over its tag: a blue one, a banded egg, a white crystal; a green
    river pebble, a red cube, and a black one with a gold vein."""
    a = new(32, 40)
    OB(a, 0, 13, 31, 39, SD, 3)
    R(a, 1, 14, 30, 38, SD(1))
    AZ = hf.ramp("azure", 4)
    MO = hf.ramp("moss", 4)
    # the upper board
    egg(a, 6, 11, 4.4, 4.4, AZ, 2)
    a[9, 4:6] = AZ(4)
    egg(a, 16, 9.5, 4.2, 5.8, SD, 6)
    for y, c in ((7, AM(1)), (10, AM(2)), (11, AM(1)), (13, SD(4))):
        a[y, 13:20] = c
    crystal(a, 21, 3, ["...OO....", "..OQPO...", "..OQPOO..", ".OQQPOPO.", ".OQPPOPO.", "OQPQPNPNO", "OQPQPNPNO", "OQPQPNPNO",
                       "OQPPPNPNO", "OQPPNNNNO", ".OOOOOOO."])
    # the lower board
    y0 = 27
    egg(a, 6, y0 - 2, 4.4, 3.4, MO, 2)
    a[y0 - 4, 4:7] = MO(4)
    R(a, 12, y0 - 8, 20, y0 + 1, O)
    R(a, 13, y0 - 7, 19, y0 - 5, CL(4))
    R(a, 13, y0 - 4, 17, y0, CL(3))
    R(a, 18, y0 - 5, 19, y0, CL(1))
    a[y0 - 7, 13:17] = CL(5)
    egg(a, 26, y0 - 3, 4.4, 4.6, SI, 1)
    for x, y in ((24, y0 - 6), (25, y0 - 5), (25, y0 - 4), (26, y0 - 3), (27, y0 - 2), (27, y0 - 1)):
        a[y, x:x + 2] = GD(3)
    for y in (15, 28):  # the boards, their front edges, a tag under each stone
        R(a, 0, y, 31, y + 4, O)
        R(a, 1, y + 1, 30, y + 3, SD(4))
        a[y + 1, 1:31] = SD(6)
        for x in (4, 14, 24):
            tag(a, x, y + 2)
    for x in (0, 28):
        timber(a, x, 32, x + 3, 39, 4)
    R(a, 4, 35, 27, 38, SD(0))
    OB(a, 6, 34, 14, 39, K, 2)  # two not named yet, on the ground
    OB(a, 17, 35, 25, 39, K, 3)
    return a


# ---------------------------------------------------------------- tent-stove 16x64
def tent_stove():
    """A squat iron stove on three stones; its pipe goes up and out through a leather collar in the canvas."""
    a = new(16, 64)
    hf.draw(a, 2, 25, ["..OOOOOOOO..", ".O43333332O.", "O4333333332O", "O4333333332O", "O4333333332O", "O3333333322O",
                       ".O32222222O.", "..OOOOOOOO.."])
    R(a, 5, 27, 10, 42, O)
    a[28:43, 6], a[28:43, 7], a[28:43, 8], a[28:43, 9] = SI(4), SI(3), SI(2), SI(1)
    for y in (37,):  # the joint
        R(a, 4, y, 11, y + 2, O)
        a[y + 1, 5:11] = SI(3)
        a[y + 1, 5:7] = SI(5)
    OB(a, 0, 42, 15, 46, SI, 3)
    a[43, 1:15] = SI(5)
    OB(a, 1, 46, 14, 59, SI, 2)
    a[47:59, 2] = SI(3)
    a[47:59, 13] = SI(1)
    R(a, 4, 48, 11, 56, O)
    R(a, 5, 49, 10, 55, AM(1))
    hf.draw(a, 5, 49, ["A.B..A", "BABC.B", "BCCDBB", "CDDECC", "DEEEDC", "EEZEED", "AAAAAA"])
    a[52, 12] = GD(3)
    for x0, x1 in ((0, 5), (10, 15)):
        OB(a, x0, 58, x1, 63, K, 3)
    R(a, 6, 60, 9, 60, O)
    return a


# ---------------------------------------------------------------- tent-crocks 16x32
def tent_crocks():
    """What he cooks from: two stone crocks on a crate, three billets of wood in it."""
    a = new(16, 32)
    egg(a, 5, 11, 4.6, 5, WO, 4)
    R(a, 1, 5, 8, 7, O)
    R(a, 2, 6, 7, 6, SD(5))
    R(a, 2, 11, 7, 12, AM(1))
    egg(a, 12, 13, 3.4, 3.6, K, 3)
    R(a, 9, 8, 15, 10, O)
    R(a, 10, 9, 14, 9, CR(3))
    OB(a, 0, 15, 15, 31, SD, 4)
    a[16, 1:15] = SD(6)
    R(a, 2, 19, 13, 29, O)
    for x, y in ((2, 24), (8, 24), (5, 19)):  # small billets, end on
        lump(a, x, y, [(1, 4), (0, 5), (0, 5), (0, 5), (0, 5), (1, 4)], SD, 5)
        a[y + 2:y + 4, x + 2] = a[y + 3, x + 3] = SD(3)
    return a


# ---------------------------------------------------------------- tent-table 32x32
def tent_table():
    """A slab on two blocks: a stone he is lettering, its chisel, a bowl and a mug."""
    a = new(32, 32)
    for x in (2, 21):
        OB(a, x, 22, x + 8, 31, K, 2)
        a[23, x + 1:x + 8] = K(3)
    R(a, 11, 24, 20, 29, O)
    OB(a, 0, 7, 31, 24, K, 3)
    R(a, 1, 8, 30, 8, LW(5))
    a[8:20, 1] = LW(5)
    a[19, 1:31] = O
    R(a, 1, 20, 30, 23, K(2))
    a[20, 1:31] = K(4)
    a[13, 21:27] = a[16, 4:8] = K(2)
    # the small stone, three cut marks on it
    OB(a, 10, 4, 20, 15, LW, 4)
    a[5, 11:20] = LW(6)
    a[14, 11:20] = LW(3)
    for x, y, n in ((12, 7, 5), (15, 7, 5), (18, 7, 5)):
        a[y:y + n, x] = K(1)
    a[8, 13] = a[10, 16] = K(1)
    # the chisel
    R(a, 11, 16, 21, 18, O)
    a[17, 12:16] = SD(6)
    a[17, 16:21] = SI(4)
    # the bowl and the mug
    hf.draw(a, 1, 9, [".OOOOOO.", "OCBBBBAO", "O765554O", ".O6543O.", "..OOOO.."])
    hf.draw(a, 23, 5, [".OOOO..", "O7665OO", "O654OO5O", "O654OO5O", "O6543OO.", ".OOOO..."])
    return a


# ---------------------------------------------------------------- rug-marl 32x32 (flat)
def rug_marl():
    """A thick rust felt with grey ends, quilted by hand: cream running stitch lays out a dressed wall on it, and one block
    is filled in lighter. Thread on cloth, not joints between stones."""
    a = new(32, 32)
    R(a, 1, 0, 30, 31, AM(0))
    R(a, 2, 1, 29, 30, AM(1))
    for y0, y1 in ((1, 3), (28, 30)):  # the grey ends, turned over and sewn
        R(a, 2, y0, 29, y1, WO(4))
        a[y0, 2:30] = WO(5)
        a[y1, 2:30] = WO(3)
    R(a, 2, 4, 29, 27, AM(1))
    a[4, 2:30] = a[4:28, 2] = AM(2)  # the pile catches the light
    R(a, 8, 13, 18, 18, AM(2))  # the one block, let in, of a lighter wool
    a[13, 8:19] = AM(3)
    for y in (12, 19):  # the courses: long stitches with short gaps
        for x in range(5, 28, 4):
            a[y, x:x + 3] = CR(3)
    for x, y0 in ((13, 6), (23, 6), (7, 13), (19, 13), (12, 20), (22, 20)):  # the joints, two stitches each
        a[y0:y0 + 2, x] = a[y0 + 3:y0 + 5, x] = CR(3)
    for x in (2, 6, 10, 14, 18, 22, 26, 29):  # tufts at both ends
        a[0, x] = a[31, x] = WO(4)
    return a


# ---------------------------------------------------------------- tent-lantern 16x32
def tent_lantern():
    """The quarry's brass lantern on a rope from the ridge."""
    a = new(16, 32)
    for y in range(10, 15):
        a[y, 8] = CR(3) if y % 2 else CR(1)
        a[y, 7] = a[y, 9] = O
    lamp = hm.beam_lantern()[6:17]
    for y, x in zip(*lamp.nonzero()):
        a[14 + y, x] = lamp[y, x]
    return a


# ---------------------------------------------------------------- flap-candle 16x24
def flap_candle():
    """A candle in a small iron cage, hung from a peg in the rolled flap by the way out."""
    a = new(16, 24)
    put(a, 3, 2, ["OOOO......", "O65OOOO...", "O43aeecO..", "OOOOOOcO..", ".....OcO..", "....OOOOO.", "...OOdcbOO", "...OeZqZcO", "...OdZYZbO",
                  "...OdZXZbO", "...OdqppbO", "...OdqpobO", "...OOOOOOO", "....OdcbO.", ".....OOO.."])
    return a


PIECES = {"named-stones": named_stones, "chisel-stand": chisel_stand, "tool-crate": tool_crate, "bed-marl": bed_marl,
          "tent-stove": tent_stove, "tent-crocks": tent_crocks, "tent-table": tent_table, "rug-marl": rug_marl,
          "tent-lantern": tent_lantern, "flap-candle": flap_candle, "tent-shell": tent_shell}
NAMES = list(PIECES)


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES}


def main():
    for n in sys.argv[1:] or NAMES:
        px.write_indexed(PIECES[n](), os.path.join(HERE, n + ".png"))
        print("wrote", n + ".png")


if __name__ == "__main__":
    main()
