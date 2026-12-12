#!/usr/bin/env python3
"""apple-winter-seed: the apple's own bare winter tree (note 115, package FT7, 2026-12-11).

Owner rulings 2026-12-11d: each fruit tree gets its own winter tree, built from its own
finished trunk and limbs, bare branches forking up from the limb ends to fill its own crown
outline (the leafy apple's round 78 px silhouette, so the tree keeps its size between
seasons). Fully bare: no leaves, no dead leaves, no snow, no fruit.

Writes plants/apple-winter.png (48 by 80, anchor (24, 79), one tile base) and its gust
layers plants/apple-winter-wood.png (trunk, limbs, every branch but the outer twigs) and
plants/apple-winter-mass.png (the outer one pixel twigs, as a leaf 4 mask, as the oak's).

Method:
- The source is plants/apple.png (FT1b to FT1f, the finished tree; apple-wood.png predates
  the FT1b trunk redraw). Its bark pixels from row 51 down (trunk, knot, root toes) are kept
  exactly; its non bark pixels are the crown outline the branches fill.
- Four main limbs make the vase, drawn as curves 5 then 4 px wide with a closed bark 0
  outline: the two visible limbs carried on (the low left limb rising out left, the right
  limb through its glimpse at (34, 41)), and two inner limbs, one from the crotch and one
  off the right limb.
- From each limb end, and from two side buds, bare_tree.Bare forks branches 3, 2, then 1 px
  wide towards the sky; the last level runs on to the crown outline.
- Bark stays on the apple's own `bark` ramp: home-winter leaves bark unchanged
  (make_palette.py), so it grades as the summer trunk does (the oak's pink `paint` ramp is
  not needed here). A 3 px branch is bark 4, 3, 1 across (lit upper left), 2 px bark 3, 1,
  a 1 px twig bark 2.

Deterministic (fixed seed).

FROZEN (2026-12-11, FT7b): plants/apple-winter.png and its -wood and -mass layers are now the
source. The shape pass redrew the crown above row 51 by hand (four bold limbs forking into
outlined branches, short tips only at the rim), so this script no longer makes them. It
refuses to write into plants/ at all; to try a change, give another folder:
    python3 art-source/plants/apple-winter-seed.py --out /tmp/apple-test
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(A, "objects"))
from bare_tree import Bare, px  # noqa: E402

OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else HERE
if os.path.abspath(OUT) == HERE:
    sys.exit("frozen: plants/apple-winter.png has hand edits (FT7b); give --out <another dir>")
os.makedirs(OUT, exist_ok=True)

B = px.NAMES.index("bark 0")
L = px.NAMES.index("leaf 0")
KEEP_FROM = 51  # trunk rows kept exactly from apple.png

full = px.read_indexed(os.path.join(HERE, "apple.png"))
H, W = full.shape
is_bark = (full >= B) & (full <= B + 6)
trunk = is_bark.copy()
trunk[:40, :] = False  # bark specks inside the crown are not trunk
crown = (full > 0) & ~trunk
kept = trunk.copy()
kept[:KEEP_FROM, :] = False

# --- main limbs: quadratic curves (p0, control, p1, width at p0, width at p1) ---------------
LIMBS = [
    ((14.0, 48.0), (9.5, 44.0), (8.5, 37.0), 4.6, 3.8),     # A: the low left limb, out left
    ((22.0, 51.0), (20.5, 45.0), (18.5, 38.0), 4.4, 3.6),   # C: from the crotch, up left
    ((31.0, 46.0), (29.5, 41.0), (27.5, 35.0), 4.0, 3.4),   # D: off the right limb, up
    ((30.5, 48.0), (35.0, 43.0), (37.0, 37.0), 4.8, 3.8),   # B: the right limb, out right
]
limb = np.zeros((H, W), bool)
yy, xx = np.mgrid[0:H, 0:W]


def bez(p0, c, p1, t):
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(c) + t ** 2 * np.array(p1)


for p0, c, p1, w0, w1 in LIMBS:
    for t in np.linspace(0, 1, 120):
        x, y = bez(p0, c, p1, t)
        r = (w0 + (w1 - w0) * t) / 2
        limb |= (xx - x) ** 2 + (yy - y) ** 2 <= r * r
# the kept limb stubs below the crown (rows 40 to 50) belong to the limbs now
limb |= trunk & ~kept

# --- branches -------------------------------------------------------------------------------


class Twigs(Bare):
    """Bare's branching, recording width and lit step per pixel instead of paint."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.step = np.zeros((self.H, self.W), int)
        self.final = np.zeros((self.H, self.W), bool)  # a last level (outer) twig

    def put(self, x, y, step, level, width, slope):
        if not (0 <= x < self.W and 0 <= y < self.H) or self.keep[y, x]:
            return
        if self.pic[y, x]:
            if self.width[y, x] > width:
                return
            if self.width[y, x] == width and self.step[y, x] >= step:
                return
        self.pic[y, x] = 1
        self.step[y, x] = step
        self.level[y, x] = level
        self.width[y, x] = width
        self.slope[y, x] = slope
        self.final[y, x] = level >= self.last


scratch = np.zeros((H, W), np.uint8)
SEED = int(os.environ.get("SEED", 11))
tree = Twigs(scratch, crown, kept | limb, SEED)
# Starts: the limb ends and two side buds, (x, y, angle with -90 straight up, width,
# length to the first fork, last level).
STARTS = [
    (8.5, 37.0, -122, 3, 12.0, 3),
    (18.5, 38.0, -100, 3, 12.0, 3),
    (27.5, 35.0, -80, 3, 12.0, 3),
    (37.0, 37.0, -58, 3, 12.0, 3),
    (10.0, 42.0, -160, 2, 8.0, 2),   # a low bud out left from limb A
    (35.5, 42.0, -20, 2, 8.0, 2),    # a low bud out right from limb B
]
for x, y, a, w, n, last in STARTS:
    tree.branch((x, y), a, w, 0, n, last, spread=(22, 34), lift=0.08, three=0.2, shrink=0.82)
tree.tidy()
twig = scratch > 0

# --- paint ----------------------------------------------------------------------------------
solid = kept | limb | twig
pic = np.zeros((H, W), np.uint8)
pic[kept] = full[kept]


def at(m, x, y):
    return 0 <= x < W and 0 <= y < H and m[y, x]


edge = np.zeros((H, W), bool)
for y in range(H):
    for x in range(W):
        if limb[y, x] and not kept[y, x]:
            edge[y, x] = not all(at(solid, x + dx, y + dy)
                                 for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)])
for y in range(H):
    for x in range(W):
        if kept[y, x] or not solid[y, x]:
            continue
        if limb[y, x]:
            if edge[y, x]:
                s = 0
            elif at(edge, x - 1, y) or at(edge, x, y - 1):
                s = 4  # lit upper left
            elif at(edge, x + 1, y) or at(edge, x, y + 1):
                s = 2
            else:
                s = 3
        else:
            w, st = tree.width[y, x], tree.step[y, x]
            if w >= 3:
                s = {4: 4, 3: 3, 2: 1}[st]
            elif w == 2:
                s = 3 if st == 4 else 1
            else:
                s = 2
        pic[y, x] = B + s
# kept trunk pixels whose outline now meets a limb above take the limb's body tone
for y in range(KEEP_FROM, KEEP_FROM + 2):
    for x in range(W):
        if kept[y, x] and full[y, x] == B and at(limb & ~edge, x, y - 1):
            pic[y, x] = B + 3

bends = twig & tree.final & (tree.width == 1)
for name, img in (("apple-winter", pic),
                  ("apple-winter-wood", np.where(bends, 0, pic)),
                  ("apple-winter-mass", np.where(bends, L + 4, 0))):
    px.write_indexed(img.astype(np.uint8), os.path.join(OUT, f"{name}.png"))
print(f"apple-winter: {int(solid.sum())} tree pixels, {int(twig.sum())} branch, "
      f"{int(bends.sum())} bending, rows {np.where(solid.any(1))[0][[0, -1]].tolist()}")
