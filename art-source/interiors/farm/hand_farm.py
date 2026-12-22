"""N2b (note 142): the shape pass on the barn and coop set, marks placed by hand.

    python3 art-source/interiors/farm/hand_farm.py

Redraws the wall strips' tie beam, braces, posts and fieldstone footing, the cobble blocks and the
doorway, the straw, the hay in the troughs and the hay store, the hay hopper and the partition, from
hand coordinates (sprite rows and lists of stones and stalks; no scatter, no random numbers). Plaster,
window, patch, the empty troughs and the hay store's frame come from the N2a PNGs, read from that
commit, so a rerun gives the same result. Sizes and names are N2a's. The PNGs are the source once
this has run; the names are in `SHAPED` of `seed.py`.
"""
import importlib.util
import io
import os
import subprocess

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("farm_seed", os.path.join(HERE, "seed.py"))
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)
px, I, H, K, L, O, O1, ROOT = seed.px, seed.I, seed.H, seed.K, seed.L, seed.O, seed.O1, seed.ROOT
T = seed.T

N2A = "3e20c524"


def old(name):
    """The N2a picture, as committed."""
    blob = subprocess.run(["git", "-C", ROOT, "show", f"{N2A}:art-source/interiors/farm/{name}.png"],
                          check=True, capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(blob)), np.uint8)


def sprite(a, x, y, rows, key):
    """Each string a row from (x, y); '.' leaves the pixel, a key char sets it."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != "." and 0 <= y + j < a.shape[0] and 0 <= x + i < a.shape[1]:
                a[y + j, x + i] = key[ch]


# ---------------------------------------------------------------- the wall strips

# Rows 39 to 46: fieldstone. c lit top, b body, a foot, '.' the dark bed. Columns 0 to 2 and 13
# to 15 are the same in both, so any strip joins any other; one stone runs over the edge.
FOOTING = [
    ["cc..cccc...ccccc",
     "bbb.bbbbbc.bbbbb",
     "aa..abbbbb.aaaaa",
     "...c..aaa...caa.",
     ".cccc.....ccc...",
     ".bbbbb.ccbbbbbb.",
     ".aaaa..aa.aaaa..",
     "................"],
    ["cc..cc.ccccc.ccc",
     "bbb.bbc.bbbbcbbb",
     "aa..bbbc.aaa.aaa",
     "...aaaaa..ccc.a.",
     ".cc.....ccbbbb..",
     ".bbccccc.bbbbbb.",
     ".aabbbbb..aaaa..",
     "................"],
]


def footing(a, v):
    a[38] = L(3)
    a[39:47] = K(1)
    sprite(a, 0, 39, FOOTING[v], {"c": K(4), "b": K(3), "a": K(2)})
    a[47] = O1


# The beam's lower edge by column (0 is row 13), level at both ends so that strips join.
SAG = [[0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0],
       [0] * 16]
def beam(a, v):
    a[0:7] = L(4)
    a[6] = O
    a[7] = H(5)
    a[8:11] = H(4)
    a[11:13] = H(3)
    a[13] = O
    a[14] = L(3)
    a[15] = L(4)
    for x, s in enumerate(SAG[v]):
        if s == 1:
            a[13, x], a[14, x] = H(3), O
    key = {"d": H(3), "l": H(5), "k": H(2)}
    marks = [[(2, 8, ["dd..", ".ddl"]), (9, 10, [".dd", "dll"]), (12, 7, ["dd"])],
             [(3, 9, ["d..", "dd.", ".ll"]), (10, 8, ["kkd", ".ll"]), (6, 11, ["dkkd"])]][v]
    for x, y, rows in marks:
        sprite(a, x, y, rows, key)


# A brace from (x, its top row) outward; the swell lifts its top by a pixel on some columns.
SWELL = [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0]
BRACE = (O, H(5), H(4), H(4), H(3), O, L(3))


def brace(a, x, top, swell):
    column = ([O, H(5), H(5)] + list(BRACE[2:])) if swell else list(BRACE)
    y0 = top - (1 if swell else 0)
    for dy, c in enumerate(column):
        if y0 + dy > 14:
            a[y0 + dy, x] = c


def post(a):
    for x in list(range(4)) + list(range(12, 16)):  # the braces' feet run into the post
        d = x + 1 if x < 4 else 16 - x
        brace(a, x, 29 + d, False)
    # the hewn post: its two edges wander by a pixel
    left = [4] * 7 + [3] * 8 + [4] * 11 + [5] * 4 + [4] * 3
    right = [11] * 3 + [12] * 6 + [11] * 14 + [12] * 7 + [11] * 3
    for n, (x0, x1) in enumerate(zip(left, right)):
        y = 13 + n
        a[y, x0:x1 + 1] = H(4)
        a[y, x0], a[y, x1] = O, O
        a[y, x0 + 1] = H(5)
        a[y, x1 - 2:x1] = H(3)
        a[y, x1 + 1] = L(3)
    a[13, 5:11] = H(2)
    a[45, 4:12] = O
    sprite(a, 6, 19, ["d.", "d.", "dl", ".l"], {"d": H(3), "l": H(5)})
    sprite(a, 7, 30, ["k", "k", "k", "d", "d"], {"k": H(2), "d": H(3)})  # a drying check
    sprite(a, 6, 39, ["dd.", ".ll"], {"d": H(3), "l": H(5)})
    sprite(a, 6, 15, ["ko", "o."], {"k": H(6), "o": O})  # the pegs through the joint
    sprite(a, 7, 9, ["ko", "oo"], {"k": H(5), "o": O})


def face(kind):
    v = {"plain-1": 1, "brace-right": 1, "window": 1}.get(kind, 0)
    if kind in ("post", "brace-left", "brace-right"):
        a = old("face-plain-%d" % v).copy()
    else:
        a = old("face-" + kind).copy()
    footing(a, v)
    beam(a, v)
    if kind == "post":
        post(a)
    elif kind in ("brace-left", "brace-right"):
        for x in range(16):
            d = 15 - x if kind == "brace-left" else x
            brace(a, x, 29 - d, SWELL[d])
        x = 10 if kind == "brace-left" else 4
        sprite(a, x, 26, ["ko", "oo"], {"k": H(6), "o": O})
    return a


# ---------------------------------------------------------------- the cobbled floor

B = 48
STONE, JOINT, GAP = I("bark", 5), I("wool", 3), I("bark", 4)
TAN, GREY, CROWN = I("thatch", 5), I("timber", 3), I("bark", 6)
COL = {"s": STONE, "t": TAN, "g": GREY}

# (x, y, rx, ry, colour) on the wrapped block. The ring every block shares.
RING = [
    (3, 3, 4.6, 3.8, "s"), (11, 2, 3.4, 3.0, "s"), (18, 3, 4.4, 3.6, "s"), (26, 1, 3.6, 3.2, "s"),
    (33, 3, 4.8, 3.6, "s"), (42, 2, 4.2, 3.4, "s"), (9, 8, 3.2, 2.8, "s"), (25, 7, 3.0, 2.8, "s"),
    (40, 8, 3.6, 3.2, "s"), (47, 9, 3.0, 2.8, "s"), (15, 9, 3.6, 3.0, "s"), (32, 9, 3.4, 3.0, "s"),
    (3, 12, 4.4, 3.6, "s"), (44, 16, 4.6, 3.8, "s"), (5, 20, 3.4, 3.0, "s"), (1, 27, 4.2, 4.0, "s"),
    (8, 26, 3.0, 2.8, "s"), (41, 24, 3.2, 3.0, "s"), (46, 30, 3.8, 3.4, "s"), (6, 33, 4.6, 3.6, "s"),
    (40, 33, 4.2, 3.6, "s"), (46, 39, 3.4, 3.0, "s"), (3, 41, 3.8, 3.4, "s"), (10, 40, 3.6, 3.2, "s"),
    (17, 44, 4.6, 3.6, "s"), (18, 38, 3.0, 2.8, "s"), (25, 40, 4.4, 3.4, "s"), (32, 44, 3.4, 3.2, "s"),
    (33, 38, 3.2, 2.8, "s"), (40, 43, 4.4, 3.6, "s"), (10, 46, 3.2, 3.0, "s"), (25, 46, 3.4, 2.8, "s"),
]

# The inner stones of each block: different sizes, one or two off-colour stones in other places.
INNER = [
    [(13, 16, 4.6, 3.8, "s"), (22, 13, 3.6, 3.0, "s"), (30, 15, 4.4, 3.4, "s"), (37, 14, 3.0, 2.8, "s"),
     (20, 21, 3.2, 3.0, "t"), (27, 22, 4.8, 3.8, "s"), (36, 21, 3.6, 3.2, "s"), (13, 24, 3.4, 3.0, "s"),
     (20, 28, 4.4, 3.6, "s"), (34, 29, 4.2, 3.4, "s"), (13, 32, 3.6, 3.0, "s"), (27, 32, 3.4, 3.0, "s"),
     (21, 34, 2.8, 2.6, "s"), (37, 37, 2.6, 2.4, "s")],
    [(12, 17, 3.4, 3.0, "s"), (20, 15, 4.6, 3.6, "s"), (29, 13, 3.2, 2.8, "s"), (36, 17, 4.2, 3.6, "s"),
     (27, 20, 3.4, 3.0, "s"), (15, 24, 4.6, 3.6, "s"), (23, 24, 3.0, 2.8, "s"), (33, 25, 4.6, 3.6, "s"),
     (13, 31, 3.0, 2.8, "s"), (21, 31, 4.2, 3.4, "s"), (29, 33, 4.4, 3.4, "g"), (36, 32, 2.8, 2.6, "s"),
     (13, 37, 2.8, 2.6, "s")],
    [(14, 14, 3.4, 3.0, "s"), (23, 14, 4.2, 3.4, "s"), (33, 16, 5.0, 4.0, "s"), (16, 21, 4.4, 3.6, "s"),
     (25, 21, 3.4, 3.0, "s"), (38, 23, 2.8, 2.6, "s"), (12, 29, 4.0, 3.2, "s"), (21, 29, 3.6, 3.2, "s"),
     (30, 27, 4.2, 3.4, "s"), (36, 31, 3.2, 3.0, "t"), (17, 34, 3.4, 2.8, "s"), (26, 34, 4.6, 3.4, "s"),
     (38, 39, 2.6, 2.4, "s")],
    [(13, 15, 3.8, 3.2, "t"), (21, 17, 3.4, 3.2, "s"), (29, 15, 4.8, 3.8, "s"), (37, 19, 3.6, 3.2, "s"),
     (13, 23, 3.2, 3.0, "s"), (21, 25, 5.0, 4.0, "s"), (31, 23, 3.4, 3.0, "s"), (36, 28, 4.0, 3.4, "s"),
     (13, 31, 3.8, 3.2, "s"), (28, 30, 3.6, 3.0, "s"), (22, 34, 3.4, 2.8, "s"), (33, 33, 3.0, 2.8, "s")],
    [(12, 16, 3.6, 3.2, "s"), (20, 13, 3.4, 2.8, "s"), (28, 16, 4.2, 3.6, "s"), (37, 13, 3.4, 3.0, "s"),
     (18, 21, 4.6, 3.6, "s"), (35, 22, 4.6, 3.6, "g"), (27, 25, 3.8, 3.4, "s"), (13, 28, 3.6, 3.2, "s"),
     (21, 30, 3.4, 3.0, "s"), (33, 31, 4.0, 3.2, "s"), (15, 35, 3.2, 2.8, "s"), (27, 35, 3.8, 3.0, "s")],
]
# Ring stones a block may tint (away from the outer 4 px), and inner stones with a worn lit crown.
RING_TAN = [(9, 8), (8, 26), (33, 38), (40, 33), (18, 38)]
CROWNS = [[0, 5, 9], [1, 7, 12], [2, 6, 11], [2, 5, 8], [2, 4, 9]]


def cobble(v):
    stones = RING + INNER[v]
    a = np.full((B, B), GAP, np.uint8)
    owner = np.full((B, B), -1)
    for y in range(B):
        for x in range(B):
            ds = []
            for n, (qx, qy, rx, ry, _) in enumerate(stones):
                dx, dy = abs(x - qx), abs(y - qy)
                dx, dy = min(dx, B - dx), min(dy, B - dy)
                ds.append((((dx / rx) ** 2 + (dy / ry) ** 2) ** 0.5, n))
            ds.sort()
            d, n = ds[0]
            r = min(stones[n][3], stones[ds[1][1]][3])
            if d > 1.3:
                continue
            if (ds[1][0] - d) * r < 0.8:
                a[y, x] = JOINT
            else:
                owner[y, x] = n
                a[y, x] = COL[stones[n][4]]
    for n, (qx, qy, *_rest) in enumerate(RING):
        if (qx, qy) == RING_TAN[v]:
            m = owner == n
            m[:4], m[-4:], m[:, :4], m[:, -4:] = False, False, False, False
            a[m] = TAN
    for k in CROWNS[v]:
        qx, qy = INNER[v][k][:2]
        for dx in (-2, -1, 0):
            if owner[qy - 2, qx + dx] == len(RING) + k:
                a[qy - 2, qx + dx] = CROWN
    return a


def doorway(floor):
    a = old("doorway").copy()
    shade = {STONE: I("timber", 2), JOINT: I("wool", 2), GAP: I("wool", 2), TAN: I("thatch", 4)}
    a[:5] = np.vectorize(lambda c: shade.get(c, I("timber", 2)))(floor[:5, :16])
    return a


# ---------------------------------------------------------------- straw

# A stalk: (x, y, shape, tone). Shapes are nearly flat, so a pile lies rather than bristles.
SHAPES = {
    "a": ["xxxxxx"], "b": ["xxxx"], "c": ["xxx"],
    "d": ["...xxx", "xxx..."], "e": ["xxx...", "...xxx"],
    "f": ["....xx", "..xx..", "xx...."], "g": ["xx....", "..xx..", "....xx"],
    "h": ["..xx", "xx.."], "i": ["xx..", "..xx"],
}
TONE = {"H": 7, "l": 6, "m": 5, "d": 4}


def stalks(a, items, ox=0, oy=0):
    under = []
    for x, y, s, t in items:
        for j, row in enumerate(SHAPES[s]):
            for i, ch in enumerate(row):
                if ch == "x":
                    a[y + oy + j, x + ox + i] = T(TONE[t])
                    under.append((y + oy + j + 1, x + ox + i))
    for y, x in under:  # a thin shade on the floor under the pile
        if y < a.shape[0] and a[y, x] == 0:
            a[y, x] = T(4)


PILE_A = [
    (8, 8, "d", "m"), (17, 6, "g", "m"), (5, 11, "f", "m"), (12, 10, "a", "l"), (20, 11, "e", "m"),
    (3, 16, "h", "d"), (9, 13, "g", "l"), (15, 13, "d", "m"), (22, 13, "f", "m"), (7, 16, "a", "m"),
    (13, 15, "f", "H"), (19, 16, "e", "l"), (24, 18, "i", "d"), (5, 19, "e", "m"), (11, 18, "d", "l"),
    (17, 18, "g", "m"), (8, 21, "f", "m"), (15, 21, "a", "l"), (21, 20, "d", "m"), (13, 24, "i", "d"),
    (20, 23, "h", "d"), (10, 10, "i", "m"), (19, 8, "c", "l"), (24, 14, "h", "m"),
]
PILE_B = [
    (11, 9, "g", "m"), (18, 10, "d", "m"), (7, 14, "f", "l"), (14, 12, "e", "l"), (21, 14, "g", "m"),
    (4, 18, "i", "d"), (9, 17, "a", "m"), (15, 16, "f", "H"), (20, 18, "d", "m"), (7, 21, "e", "m"),
    (13, 20, "d", "l"), (19, 21, "g", "m"), (25, 12, "h", "d"), (11, 23, "d", "m"), (17, 24, "h", "d"),
    (11, 14, "i", "m"), (23, 17, "b", "l"),
]
# thinner: what is left of a pile, the floor showing through
PILE_C = [
    (9, 10, "f", "l"), (18, 9, "i", "d"), (14, 13, "d", "m"), (4, 15, "h", "d"), (21, 15, "g", "m"),
    (8, 18, "e", "m"), (15, 18, "f", "l"), (24, 21, "c", "d"), (12, 23, "a", "m"), (20, 23, "h", "d"),
]
FEW = [(1, 3, "h", "d"), (7, 4, "f", "l"), (2, 8, "e", "m"), (9, 9, "a", "m"), (6, 12, "c", "d"),
       (11, 6, "c", "d")]


def straw(w, h, *groups):
    a = seed.empty(h, w)
    for items, ox, oy in groups:
        stalks(a, items, ox, oy)
    return a


def straws():
    return {
        "straw-0": straw(32, 32, (PILE_A, 0, 0)),
        "straw-1": straw(32, 32, (PILE_B, 0, 0)),
        "straw-2": straw(32, 32, (PILE_C, 0, 0)),
        "straw-few": straw(16, 16, (FEW, 0, 0)),
        "straw-bed": straw(48, 32, (PILE_A, -2, -5), (PILE_B, 17, -7), (PILE_A, 18, 3),
                           (PILE_B, -2, 5), (PILE_C, 8, 1), (PILE_C, 15, -4)),
    }


# ---------------------------------------------------------------- packed hay

HAY = {"H": T(7), "l": T(6), "m": T(5), "d": T(4), "s": T(3)}
# the bed of a trough: two rows of clumps, each lit on top and shaded at its foot
BED = [
    ["..l....l....l..l",
     ".lHl.llHl..lHll.",
     "lmmHlmmmlHlmmmHl",
     "mmlmmmdmmmmmlmmm",
     "mlmmmdmmmlmdmmlm",
     "sdmmdssdmmdsdmds",
     "lHsslHlmdsllHslH",
     "mmlmmmmmlmmmmlmm",
     "ddsdddsddddsddds"],
    ["....l....l....l.",
     "lHl..lHl.llHl.ll",
     "mmmHlmmlHmmmmHlm",
     "mlmmmmdmmmlmmmmm",
     "mmmdmlmmmdmmmlmd",
     "dsdmdssmdsmddssd",
     "slHlsllHslHlsllH",
     "lmmmmlmmmmmmlmmm",
     "sddddsddddsddddd"],
]
# two clumps of loose hay, ragged on top, a few stalks showing inside
CLUMPS = [[".l..l.....", ".lHllHl.l.", "lmmmlmmHll", "mmlmmmlmmm", "mlmmmdmmlm", ".sdsmsdds."],
          ["...l...l..", "l.lHl.lH..", ".lmmmHmmHl", "mmmlmmmlmm", "dmlmmdmlmd", ".dsdssmds."]]


def trough(part, low):
    empty = old(f"trough-{'low-' if low else ''}{part}")
    a = empty.copy()
    top, lip = (18, 24) if low else (15, 22)
    rows = BED[1 if part == "mid" else 0]
    if low:
        rows = rows[:3] + rows[4:]
    sprite(a, 0, top - 1, rows, HAY)
    for x, n in ((4, 3), (10, 2)):  # a few stalks over the lip
        a[lip + 1:lip + n, x] = T(5)
        a[lip + n, x] = T(3)
    ends = {"left": slice(0, 4), "right": slice(12, 16)}.get(part)
    if ends:
        a[:, ends] = empty[:, ends]
    return a


def hopper():
    a = seed.empty(48, 16)
    wood = {"o": O, "L": H(6), "l": H(5), "m": H(4), "d": H(3), "g": H(2),
            "i": I("silver", 1), "j": I("silver", 3)}
    # a boarded chute from the beam, a dull iron strap, its mouth flared open
    sprite(a, 3, 13, [".olmmgllmdo.",
                      ".olmmglmmdo.",
                      ".olmdglmmdo.",
                      ".olmmglmddo.",
                      ".ojjjjjiiio.",
                      ".oiiiiiiiio.",
                      ".olmmglmmdo.",
                      ".olmmgldmdo.",
                      ".olmdglmmdo.",
                      "olmmmmmmmmdo",
                      "oLLlllllllmo",
                      "oggggggggggo"], wood)
    # the hay dropping out of the mouth and heaped in the box
    sprite(a, 3, 24, ["..slHlmls...",
                      "...dmHld.s..",
                      "..s.lmm.....",
                      "....dHls....",
                      "..llmmHHl...",
                      ".lHHmmmlmml.",
                      "lHmmdmlHmmmd",
                      "mmddsmmmmdds"], HAY)
    sprite(a, 0, 32, [".oooooooooooooo.",
                      ".oLLLLLLLLLLllo.",
                      ".oddddddddddddo.",
                      ".olmmmmmmmmmmdo.",
                      ".olmmddmmmmmmdo.",
                      ".olmmmmmmmmmmdo.",
                      ".oggggggggggggo.",
                      ".olmmmmmmmmmmdo.",
                      ".olmmmmmmddmmdo.",
                      ".olmmmmmmmmmmdo.",
                      ".oijjiiiiiiiiio.",
                      ".olmmmmmmmmmmdo.",
                      ".oddddddddddddo.",
                      ".oooooooooooooo.",
                      "..oo........oo..",
                      "..oo........oo.."], wood)
    return a


def hay_store():
    a = seed.empty(48, 32)
    crest = [30, 24, 20, 17, 15, 14, 12, 11, 11, 10, 9, 9, 8, 8, 9, 8, 9, 9, 10, 10, 11, 12, 13,
             13, 15, 16, 18, 20, 22, 25, 29, 32]
    mask = np.zeros((48, 32), bool)
    for x in range(1, 31):
        mask[crest[x]:46, x] = True
    heap = np.full((48, 32), T(4), np.uint8)
    # clumps back to front, row by row
    for n, (x, y) in enumerate([(11, 8), (5, 13), (17, 13), (0, 19), (11, 18), (22, 19), (5, 24),
                                (17, 24), (-1, 29), (11, 29), (23, 30), (5, 34), (18, 35),
                                (0, 40), (12, 40), (24, 40)]):
        sprite(heap, x, y, CLUMPS[n % 2], HAY)
    a[mask] = heap[mask]
    for x in range(1, 31):
        a[crest[x], x] = T(3)
    frame = old("hay-store")
    for y0, y1 in ((30, 35), (37, 42), (45, 46)):  # the rails
        a[y0:y1, 1:31] = frame[y0:y1, 1:31]
    for x0 in (0, 14, 28):  # the slats
        a[26:48, x0:x0 + 4] = frame[26:48, x0:x0 + 4]
    a[37:39, 6:9] = [[H(5), H(5), H(5)], [H(3), H(3), H(4)]]
    a[31:33, 21:24] = [[H(5), H(5), H(6)], [H(4), H(3), H(3)]]
    return a


# ---------------------------------------------------------------- the stall boarding


def partition(part):
    a = seed.empty(32, 16)
    if part != "post":
        a[7] = O
        a[8] = H(6)
        a[9] = H(5)
        a[10] = O
        a[11:30] = H(4)
        for x0, w in ((0, 5), (5, 6), (11, 5)):  # three boards of uneven width
            a[11:30, x0] = H(5)
            a[11:30, x0 + w - 1] = H(2)
        a[11] = H(3)
        a[23] = H(5)
        a[24] = O
        a[25] = H(3)
        sprite(a, 2, 14, ["d.", "d.", "dl"], {"d": H(3), "l": H(5)})
        sprite(a, 7, 17, ["d", "d", "d", "d"], {"d": H(3)})
        sprite(a, 13, 13, ["kk", "kd"], {"k": H(2), "d": H(3)})
        for x in (2, 8, 13):
            a[21, x] = H(2)  # pegs into the lower rail
            a[20, x] = H(6)
        a[30:32] = O
    if part != "mid":
        x0 = 8 if part == "end" else 4
        a[2:32, x0:x0 + 8] = O
        sprite(a, x0 + 1, 3, ["llLLll", "lLLdLl", "mllllm", "oooooo"],
               {"L": H(6), "l": H(5), "m": H(4), "d": H(4), "o": O})
        a[7:31, x0 + 1] = H(5)
        a[7:31, x0 + 2:x0 + 5] = H(4)
        a[7:31, x0 + 5:x0 + 7] = H(3)
        a[2, x0] = a[2, x0 + 7] = 0
        a[13:19, x0 + 7] = 0  # hewn: a flat cut out of one side
        a[13:19, x0 + 6] = O
        sprite(a, x0 + 2, 11, ["d.", "dd", ".l"], {"d": H(3), "l": H(5)})
        sprite(a, x0 + 3, 21, ["k", "k", "k", "d"], {"k": H(2), "d": H(3)})
        sprite(a, x0 + 3, 8, ["ko", "oo"], {"k": H(6), "o": O})
    return a


def build():
    t = {"face-" + f: face(f) for f in seed.FACES}
    for v, n in enumerate(seed.COBBLES):
        t[n] = cobble(v)
    seed.check_join(t)
    t["doorway"] = doorway(t["cobble-a"])
    t.update(straws())
    for low in (False, True):
        for p in ("left", "mid", "right"):
            t[f"trough-{'low-' if low else ''}{p}-hay"] = trough(p, low)
    t["hopper"], t["hay-store"] = hopper(), hay_store()
    for p in ("mid", "end", "post"):
        t["partition-" + p] = partition(p)
    return t


def main():
    tiles = build()
    assert set(tiles) == seed.SHAPED, set(tiles) ^ seed.SHAPED
    for n, a in tiles.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(seed.sheet(seed.load()), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(tiles)} shaped pieces and set-sheet.png")


if __name__ == "__main__":
    main()
