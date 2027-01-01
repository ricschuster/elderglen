"""N2a (note 142): the farm building set, the inside of the barn and the coop.

The same building as its outside (`objects/barn.png`, `objects/coop.png`): limewashed cob on a
fieldstone footing, a heavy oak frame with braces, a cobbled floor under loose straw. A structure
pass from a seed: shapes, values and materials. The shape pass is `hand_farm.py` (N2b); the pieces
in `SHAPED` are its PNGs now.

    python3 art-source/interiors/farm/seed.py --force

Reused from the human cottage set, never redrawn here: the wall tops seen from above (`cap-*`,
`corner-*`, `notch-*`, `stub-top`, `face-end-*`), the rim rule and `void`.

What the pieces are (anchors: bottom left of the cell they stand on):

- `face-*` (16x48): the top wall strips. `plain-0`, `plain-1`, `post`, `brace-left` and
  `brace-right` (the columns left and right of a post, carrying its brace up to the plate),
  `window` (a small barred window over head height, clear of a trough), `patch`.
- `cobble-a` to `cobble-e` (48x48): the floor in 3 by 3 tile blocks. Join rule: every block
  shares the same stones within `BAND` px of its edge, in the plain stone colour, and wraps, so
  any block joins any other on every side; only the inner stones differ. `main` checks it.
- `straw-0` to `straw-2` (32x32), `straw-few` (16x16), `straw-bed` (48x32, the stall):
  loose straw, overlays on the floor.
- `doorway` (16x16): the exit cell, cobbles in shade, then the human set's sill and dark.
- `trough-left`, `-mid`, `-right` (16x32), each also `-hay`: the feeding bench, one tile a
  `bench-*` marker, one feeding place a tile. `trough-low-*`: the coop's, hen height.
- `hopper` (16x48): the hay hopper a silo adds, a grey chute down the back wall (note 23).
- `hay-store` (32x48): a slatted oak crib of loose hay.
- `partition-mid`, `partition-end`, `partition-post` (16x32): the oak boarding of the barn's
  stall (row 9), its end post, and the lone post at the stall's front (4, 11).
- `nest-boxes`, `perch` (32x32): the coop's own, against the back wall.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def _human():
    # by path: this file is also called seed.py
    p = os.path.join(HERE, "..", "human", "seed.py")
    spec = importlib.util.spec_from_file_location("human_seed", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


human = _human()
px, I, L, H, K, D = human.px, human.I, human.L, human.H, human.K, human.D
O, O1, VOID, TS = human.O, human.O1, human.VOID, human.TS

FROZEN = False

# Redrawn by hand in `hand_farm.py` (N2b): the seed never writes over these, even with `--force`.
SHAPED = (
    {"face-" + f for f in ("plain-0", "plain-1", "post", "brace-left", "brace-right", "window", "patch")}
    | {"cobble-" + c for c in "abcde"}
    | {"straw-0", "straw-1", "straw-2", "straw-few", "straw-bed", "doorway", "hopper", "hay-store"}
    | {f"trough-{low}{p}-hay" for low in ("", "low-") for p in ("left", "mid", "right")}
    | {"trough-mid-hay-b", "trough-low-mid-hay-b", "nest-boxes", "perch"}
    | {"partition-mid", "partition-end", "partition-post"}
    | {"window-night", "incubator", "incubator-egg", "lantern", "heater"}
)


def T(s):
    return I("thatch", s)  # straw and hay


def empty(h, w):
    return np.zeros((h, w), np.uint8)


# ---------------------------------------------------------------- the top wall strips

FACES = ["plain-0", "plain-1", "post", "brace-left", "brace-right", "window", "patch"]
FOOT = 38  # the fieldstone footing starts here

# Footing stones, x ranges per course; both courses wrap over the strip's edge.
COURSES = {0: [[(2, 8), (10, 17)], [(5, 13), (15, 20)]],
           1: [[(3, 11), (13, 18)], [(1, 6), (8, 16)]]}


def footing(a, v):
    a[FOOT:47] = K(1)
    for row, (y0, y1) in enumerate(((39, 41), (43, 45))):
        for n, (x0, x1) in enumerate(COURSES[v][row]):
            for x in range(x0, x1):
                a[y0:y1 + 1, x % 16] = K(2) if (n + row) % 2 else K(3)
                a[y0, x % 16] = K(3) if (n + row) % 2 else K(4)
                a[y1, x % 16] = K(2)
    a[FOOT] = L(3)
    a[46] = K(1)
    a[47] = O1


def face(kind):
    v = {"plain-1": 1, "brace-right": 1, "window": 1}.get(kind, 0)
    rng = np.random.default_rng(FACES.index(kind) + 60)
    a = np.full((48, 16), L(5), np.uint8)
    # soft trowel marks, short and level as on the outside walls
    for _ in range(5):
        x, y, n = int(rng.integers(0, 16)), int(rng.integers(17, 35)), int(rng.integers(3, 6))
        for d in range(n):
            a[y, (x + d) % 16] = L(4)
        a[y + 1, (x + 1) % 16] = L(4)
    footing(a, v)
    # the tie beam: heavier than the cottage's plate
    a[0:7] = L(4)
    a[6] = O
    a[7] = H(5)
    a[8:11] = H(4)
    a[11:13] = H(3)
    a[13] = O
    a[14] = L(3)
    a[15] = L(4)
    for _ in range(2):
        x, y = int(rng.integers(0, 12)), int(rng.integers(8, 12))
        a[y, x:x + 4] = H(3) if y < 11 else H(2)
    if kind == "post":
        for x in list(range(4)) + list(range(12, 16)):  # the braces' feet run into the post
            d = x + 1 if x < 4 else 16 - x
            for dy, c in enumerate((O, H(5), H(4), H(4), H(3), O, L(3))):
                a[29 + d + dy, x] = c
        a[13:46, 4:12] = O
        a[13:46, 5] = H(5)
        a[13:46, 6:9] = H(4)
        a[13:46, 9:11] = H(3)
        a[13, 5:11] = H(2)
        a[14:29, 12] = L(3)
        for y, x, n in ((18, 7, 6), (27, 8, 5), (35, 6, 4)):
            a[y:y + n, x] = H(3)
        a[10, 7] = O  # the peg
        a[46, 4:12] = O
    elif kind in ("brace-left", "brace-right"):
        for x in range(16):  # rises from the post (y 30) to the beam
            d = 15 - x if kind == "brace-left" else x
            y = 29 - d
            for dy, c in enumerate((O, H(5), H(4), H(4), H(3), O, L(3))):
                if y + dy > 13:
                    a[y + dy, x] = c
    elif kind == "window":
        a[16:30, 2:14] = O
        a[17:29, 3:13] = H(4)
        a[17, 3:13] = H(5)
        a[19:27, 4:12] = O
        a[20:26, 5:11] = I("glass", 2)
        for k in range(3):
            a[20 + k, 7 - k] = I("glass", 3)
        a[20:26, 8] = H(3)
        a[23, 5:11] = H(3)
        a[28:30, 1:15] = H(5)
        a[29, 1:15] = H(3)
        a[30, 1:15] = O
        a[31, 2:15] = L(3)
    elif kind == "patch":
        flake = ["...###...", ".##DDD#..", "#DddsddD#", "#dsddd##.", ".##d##...", "...#....."]
        for dy, row in enumerate(flake):
            for dx, ch in enumerate(row):
                if ch != ".":
                    a[27 + dy, 4 + dx] = {"#": L(3), "D": D(1), "d": D(2), "s": T(5)}[ch]
        for x, y in ((11, 16), (11, 17), (10, 18), (10, 19), (11, 20), (10, 21), (10, 22)):
            a[y, x] = L(3)
    return a


# ---------------------------------------------------------------- the cobbled floor

B = 48
BAND = 11
STONE, JOINT, GAP = I("timber", 3), I("wool", 3), I("bark", 4)
INNER = [STONE] * 9 + [I("cream", 2)] * 2 + [I("bark", 5)] * 2


def _relax(pts, fixed, rng, gap):
    """Dart throwing on the wrapped block, stones a little wider than tall."""
    out = list(fixed)
    for _ in range(6000):
        p = pts(rng)
        if p is None:
            continue
        ok = True
        for q in out:
            dx = abs(p[0] - q[0])
            dy = abs(p[1] - q[1])
            dx, dy = min(dx, B - dx), min(dy, B - dy)
            if (dx * 0.85) ** 2 + (dy * 1.1) ** 2 < gap * gap:
                ok = False
                break
        if ok:
            out.append(p)
    return out


def _edge(p):
    return min(p[0], p[1], B - p[0], B - p[1]) < BAND


def _border():
    def pick(rng):
        p = (rng.uniform(0, B), rng.uniform(0, B))
        return p if _edge(p) else None
    return _relax(pick, [], np.random.default_rng(142), 6.4)


def cobble(v):
    rng = np.random.default_rng(900 + v)
    border = _border()

    def pick(r):
        p = (r.uniform(BAND, B - BAND), r.uniform(BAND, B - BAND))
        return None if _edge(p) else p
    pts = _relax(pick, border, rng, 6.4)
    cols = [STONE] * len(border) + [INNER[int(rng.integers(len(INNER)))]
                                    for _ in pts[len(border):]]
    a = np.full((B, B), JOINT, np.uint8)
    owner = np.full((B, B), -1)
    for y in range(B):
        for x in range(B):
            ds = []
            for n, (qx, qy) in enumerate(pts):
                dx, dy = abs(x + .5 - qx), abs(y + .5 - qy)
                dx, dy = min(dx, B - dx), min(dy, B - dy)
                ds.append((((dx * 0.85) ** 2 + (dy * 1.1) ** 2) ** 0.5, n))
            ds.sort()
            if ds[1][0] - ds[0][0] > 0.95 and ds[0][0] < 4.9:
                owner[y, x] = ds[0][1]
                a[y, x] = cols[ds[0][1]]
            elif ds[2][0] - ds[0][0] < 2.3 or ds[0][0] >= 4.4:
                a[y, x] = GAP  # earth shows only where three stones meet
    # a worn lit crown on a few inner stones: one short stroke, near the body in value
    for n in range(len(border), len(pts)):
        if rng.random() < 0.3:
            x, y = int(pts[n][0]) - 1, int(pts[n][1]) - 2
            for d in range(3):
                if owner[y, x + d] == n:
                    a[y, x + d] = I("timber", 4) if d == 1 else I("stone", 3)
    return a


COBBLES = ["cobble-" + c for c in "abcde"]


def check_join(tiles):
    """Every block's outer 4 px are the same, so any seam looks like the block's own wrap."""
    m = np.ones((B, B), bool)
    m[4:-4, 4:-4] = False
    for n in COBBLES[1:]:
        if not np.array_equal(tiles[n][m], tiles[COBBLES[0]][m]):
            sys.exit(f"{n} breaks the join rule")


# ---------------------------------------------------------------- straw


def stalk(a, x, y, dx, dy, n, c, mask=None):
    for k in range(n):
        xx, yy = int(round(x + dx * k)), int(round(y + dy * k))
        if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1] and (mask is None or mask[yy, xx]):
            a[yy, xx] = c


DIRS = [(1, 0), (1, .5), (1, -.5), (1, 1), (1, -1), (.5, 1), (.5, -1), (1, .25), (1, -.25)]


def stalks(a, rng, n, spot, cols, lo=4, hi=8, under=True, mask=None):
    for _ in range(n):
        x, y = spot(rng)
        dx, dy = DIRS[int(rng.integers(len(DIRS)))]
        k, c = int(rng.integers(lo, hi)), cols[int(rng.integers(len(cols)))]
        if under:
            stalk(a, x, y + 1, dx, dy, k, T(4), mask)
        stalk(a, x, y, dx, dy, k, c, mask)


def straw(w, h, n, seed_n, square=False):
    """Loose straw: stalks thick in the middle, single ones at the ragged edge."""
    rng = np.random.default_rng(seed_n)
    a = empty(h, w)

    def spot(r):
        if square:
            return r.uniform(0, w - 5), r.uniform(1, h - 3)
        t, q = r.uniform(0, 6.283), r.uniform(0, 1) ** 0.7
        return (w / 2 - 3 + np.cos(t) * q * (w / 2 - 4), h / 2 + np.sin(t) * q * (h / 2 - 4))
    stalks(a, rng, n, spot, [T(5), T(6), T(6), T(6), T(7)])
    return a


def heap(a, mask, seed_n):
    """Fill a mask with packed hay: a mid body, dark gaps low, lit stalks high."""
    rng = np.random.default_rng(seed_n)
    ys, xs = np.nonzero(mask)
    a[mask] = T(4)
    y0, y1 = ys.min(), ys.max()
    for _ in range(len(ys) // 5):
        k = int(rng.integers(len(ys)))
        t = (ys[k] - y0) / max(1, y1 - y0)
        c = T(3) if rng.random() < t * 0.6 else T(6) if rng.random() < 0.55 - t * 0.3 else T(5)
        dx, dy = DIRS[int(rng.integers(len(DIRS)))]
        stalk(a, xs[k] - 2, ys[k], dx, dy, int(rng.integers(3, 6)), c, mask)


# ---------------------------------------------------------------- oak pieces


def trough(part, hay, low):
    """The manger, 16x32: a back board, the open bed, a lit lip, a boarded front on feet."""
    a = empty(32, 16)
    top = 18 if low else 15
    lip = top + (6 if low else 7)
    a[top] = O
    a[top + 1] = H(5)
    a[top + 2] = H(3)
    a[top + 3:lip] = H(1)
    a[top + 3] = O
    a[lip] = O
    a[lip + 1] = H(6)
    a[lip + 2] = H(5)
    a[lip + 3] = O
    a[lip + 4:29] = H(4)
    mid = (lip + 4 + 29) // 2
    a[mid] = H(2)
    a[28] = H(3)
    a[29] = O
    a[mid - 2, 3:9] = H(3)
    if not low:
        a[mid + 2, 8:13] = H(3)
    a[30:32] = 0
    if hay:
        m = np.zeros((32, 16), bool)
        for x in range(16):
            m[top - 1 + (1 if x % 7 in (0, 4) else 0):lip + 1, x] = True
        heap(a, m, 7 + ["left", "mid", "right"].index(part))
        for x in (4, 11):  # wisps over the lip
            a[lip + 1:lip + 3, x] = T(5)
    a[top + 3:lip, 15] = H(3)  # the bar between two feeding places
    ends = {"left": (0, 1, 2, 3), "right": (15, 14, 13, 12)}.get(part)
    if ends:
        o, l, m2, i = ends
        a[top - 2:32, [o, l, m2, i]] = np.array([O, H(5), H(4), O])
        a[top - 2, [o, l, m2, i]] = O
        a[31, [o, l, m2, i]] = O
    else:
        a[30:32, 7:10] = [O, H(2), O]
    return a


def hopper():
    a = empty(48, 16)
    S = lambda s: I("silver", s)  # noqa: E731
    a[13:28, 4:12] = O  # the chute from the beam
    a[13:27, 5] = S(4)
    a[13:27, 6:9] = S(3)
    a[13:27, 9:11] = S(2)
    a[19, 5:11] = S(1)
    a[27:46, 1:15] = O  # the oak box
    a[28, 2:14] = H(6)
    a[29:45, 2:14] = H(4)
    a[29:45, 13] = H(3)
    a[33:41, 3:13] = O
    m = np.zeros((48, 16), bool)
    m[35:41, 4:12] = True
    a[34, 4:12] = H(1)
    heap(a, m, 31)
    a[41, 3:13] = H(6)
    a[42, 3:13] = O
    a[44, 2:14] = H(3)
    a[46:48, 2:4] = O
    a[46:48, 12:14] = O
    return a


def hay_store():
    a = empty(48, 32)
    m = np.zeros((48, 32), bool)
    crest = [30, 24, 20, 17, 15, 14, 12, 11, 11, 10, 9, 9, 8, 8, 9, 8, 9, 9, 10, 10, 11, 12, 13,
             13, 15, 16, 18, 20, 22, 25, 29, 32]
    for x, y in enumerate(crest):
        m[y:46, x] = True
    m[:, 0] = m[:, 31] = False
    heap(a, m, 77)
    for x in range(1, 31):  # the heap's edge
        y = int(np.nonzero(m[:, x])[0][0])
        a[y, x] = T(2) if x < 5 or x > 25 else T(3)
    for y in (31, 38):  # two rails, hay between
        a[y - 1, 1:31] = O
        a[y, 1:31] = H(6)
        a[y + 1:y + 3, 1:31] = H(4)
        a[y + 3, 1:31] = O
    a[45, 1:31] = O
    for x0 in (0, 14, 28):
        a[26:48, x0:x0 + 4] = [O, H(5), H(4), O]
        a[26, x0:x0 + 4] = O
        a[47, x0:x0 + 4] = O
    a[42:45, 1:31][a[42:45, 1:31] == T(6)] = T(4)
    return a


def partition(part):
    a = empty(32, 16)
    if part != "post":
        a[7] = O
        a[8] = H(6)
        a[9] = H(5)
        a[10] = O
        a[11:30] = H(3)
        for x in (3, 9, 15):
            a[11:30, x] = H(1)
            a[11:30, (x + 1) % 16] = H(4)
        a[11] = H(2)
        a[23] = H(4)
        a[24] = O
        a[14:19, 6] = H(2)
        a[25:29, 12] = H(2)
        a[30:32] = O
    if part != "mid":
        x0 = 8 if part == "end" else 4
        a[2:32, x0:x0 + 8] = O
        a[3:6, x0 + 1:x0 + 7] = H(5)  # the post's sawn top
        a[4, x0 + 2:x0 + 6] = H(6)
        a[6, x0 + 1:x0 + 7] = O
        a[7:31, x0 + 1] = H(5)
        a[7:31, x0 + 2:x0 + 5] = H(4)
        a[7:31, x0 + 5:x0 + 7] = H(3)
        a[12:18, x0 + 3] = H(3)
        a[22:27, x0 + 4] = H(3)
    return a


def nest_boxes():
    a = empty(32, 32)
    a[2:30, 0:32] = O
    a[3:5, 1:31] = H(5)
    a[3, 1:31] = H(6)
    a[5, 1:31] = H(3)
    a[6:29, 1:31] = H(4)
    for y0 in (7, 18):
        for x0 in (2, 17):
            a[y0:y0 + 10, x0:x0 + 13] = O
            a[y0 + 1:y0 + 8, x0 + 1:x0 + 12] = H(1)
            m = np.zeros((32, 32), bool)
            m[y0 + 5:y0 + 8, x0 + 1:x0 + 12] = True
            m[y0 + 4, x0 + 3:x0 + 9] = True
            heap(a, m, y0 + x0)
            a[y0 + 8, x0:x0 + 13] = H(6)
            a[y0 + 9, x0:x0 + 13] = H(3)
    a[29] = O
    a[30:32, 1:4] = O
    a[30:32, 28:31] = O
    return a


def perch():
    a = empty(32, 32)
    for x0 in (4, 24):  # the leaning rails
        a[2:32, x0:x0 + 4] = [O, H(4), H(3), O]
        a[2, x0:x0 + 4] = O
        a[31, x0:x0 + 4] = O
    for y in (6, 14, 22):  # round poles
        a[y - 1, 1:31] = O
        a[y, 1:31] = H(6)
        a[y + 1, 1:31] = H(4)
        a[y + 2, 1:31] = O
        a[y:y + 2, 0] = O
        a[y:y + 2, 31] = O
        a[y, 1] = a[y, 30] = H(5)
    return a


def doorway(floor):
    a = human.px.read_indexed(os.path.join(HERE, "..", "human", "doorway.png")).copy()
    top = floor[:5, :16].copy()
    shade = {STONE: I("wool", 2), JOINT: I("timber", 2), GAP: I("timber", 2)}
    a[:5] = np.vectorize(lambda c: shade.get(c, I("wool", 2)))(top)
    return a


def build():
    t = {"face-" + f: face(f) for f in FACES}
    for v, n in enumerate(COBBLES):
        t[n] = cobble(v)
    check_join(t)
    t["doorway"] = doorway(t["cobble-a"])
    t["straw-0"], t["straw-1"] = straw(32, 32, 85, 5), straw(32, 32, 62, 6)
    t["straw-2"] = straw(32, 32, 40, 8)
    t["straw-few"] = straw(16, 16, 7, 4)
    t["straw-bed"] = straw(48, 32, 170, 12, square=True)
    for low in ("", "low-"):
        for p in ("left", "mid", "right"):
            for hay in ("", "-hay"):
                t[f"trough-{low}{p}{hay}"] = trough(p, bool(hay), bool(low))
    t["hopper"], t["hay-store"] = hopper(), hay_store()
    for p in ("mid", "end", "post"):
        t["partition-" + p] = partition(p)
    t["nest-boxes"], t["perch"] = nest_boxes(), perch()
    return t


SHEET_ROWS = [
    ["face-" + f for f in FACES] + ["hopper", "hay-store"],
    COBBLES,
    ["straw-0", "straw-1", "straw-2", "straw-few", "straw-bed", "doorway"],
    [f"trough-{p}{h}" for h in ("", "-hay") for p in ("left", "mid", "right")]
    + [f"trough-low-{p}{h}" for h in ("", "-hay") for p in ("left", "mid", "right")]
    + ["trough-mid-hay-b", "trough-low-mid-hay-b"],
    ["partition-mid", "partition-end", "partition-post", "nest-boxes", "perch"],
    ["window-night", "incubator", "incubator-egg", "lantern", "heater"],
]


def sheet(tiles, gap=2):
    keep, human.SHEET_ROWS = human.SHEET_ROWS, SHEET_ROWS
    try:
        return human.sheet(tiles, gap)
    finally:
        human.SHEET_ROWS = keep


def load():
    """The set as drawn: every PNG in this folder, by name."""
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for r in SHEET_ROWS for n in r}


def main():
    if "--sheet" in sys.argv:  # the set sheet from the PNGs, not from the seed
        px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
        print("wrote set-sheet.png from the PNGs")
        return
    if "--force" not in sys.argv:
        if FROZEN:
            sys.exit("seed.py is frozen: the PNGs are the source (--force reseeds)")
        if os.path.exists(os.path.join(HERE, "set-sheet.png")):
            sys.exit("the PNGs exist: use --force to write over them, --sheet for the sheet")
    todo = {n: a for n, a in build().items() if n not in SHAPED}
    for n, a in todo.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(todo)} pieces and set-sheet.png to {os.path.relpath(HERE, ROOT)} "
          f"({len(SHAPED)} shape passed pieces kept)")


if __name__ == "__main__":
    main()
