"""stable-seed: the stable (note 137, F3ta, ruling 7), an open fronted oak post shelter.

Writes objects/stable.png and objects/stable-winter.png (64 by 72) and objects/stable-spec.json.
An open fronted shelter in the cottage family (ruling 1): a thatched lean-to roof in the barns'
thatch ramp, rising to the back (seen from the front: a block cut top roll at the back, the
plane, the coop's rounded lip along the low front eave), carried on an oak front beam and two
oak corner posts on stone pads, with knee braces. Inside, dim under the roof: a limewashed back
wall between oak studs on a fieldstone plinth (the plinth runs along the back and the sides),
a slatted oak hay rack full of hay on the back wall, an oak water trough in the back right
corner, straw bedding on the floor. The Brimmer carpenter's hand: the carved front beam (a
notched drop pattern along its foot, curled beak ends past the posts) and a hat peg with a hat
on the back wall. Light from the upper left, as the cottage.
Winter sibling: snow as shape on the thatch above a bare band at the eave, the top roll, the
lip, the beam's ends, the post pads, the plinth ledge where the light falls in and the trough's
rim; the thatch keeps its colour (ruling 3).

Ruling 7: the horse stands inside, on the front row. The front is open between the corner posts
(the open bay x 6 to 57, rows 37 to 71), the eave beam's underside is 35 px above the ground, so a
horse (about 32 long, 24 to 28 tall) stands under it with room; nothing stands in the front row
between the posts. The horse tile is (1, 1) (x 16 to 31 of the bottom 16 rows), the game's
FOOTPRINTS.stable.doorX.

Footprint 4 by 2 tiles: the bottom 32 rows (40 to 71) are 64 wide; the roof rises above them to
row 0, 72 px above the ground. Anchor bottom centre (32, 71). No overhang past 64 px.

The seed of the shape pass (F3tb). Run from art-source/:
    python3 objects/stable-seed.py
Structure pass only: masses, ramps, materials, silhouette. Once F3tb has run, set FROZEN = True:
the PNGs are then the source and this script refuses to write over them unless --force.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = False
NAMES = ("stable",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

W, H = 64, 72


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


# ---------------------------------------------------------------- geometry
TOP = 0                 # the roof's back top (the top roll's first row)
ROLL = 6                # the top roll's last row
LIP0, LIP1 = 26, 31     # the front eave lip
BEAM0, BEAM1 = 32, 36   # the carved front beam
OPEN0 = 37              # the open bay's first row (under the beam)
GROUND = 71             # the ground row (anchor)
PL, PR = 2, 58          # the corner posts' left columns (4 wide: 2 to 5, 58 to 61)
BX0, BX1 = 6, 57        # the open bay's columns
WALL0, WALL1 = 41, 47   # the limewashed back wall
PLINTH0, PLINTH1 = 48, 53   # the back plinth (ledge row 48)
FLOOR0 = 54             # the straw floor's first row
RACK = (13, 35, 41, 46)     # the hay rack x0, x1, y0, y1
PEG = (39, 42)          # the hat peg
TROUGH = (44, 55, 50, 57)   # the trough x0, x1, rim row, foot row
HORSE_TILE = (1, 1)


def side_in(y):
    """How far the roof's side sits in at row y: 3 at the back top, 0 at the eave, rounded."""
    if y < TOP + 3:
        return 3 + (TOP + 3 - y)
    t = (y - TOP - 3) / (LIP0 - TOP - 3)
    return int(round(3 * (1 - min(1.0, t)) ** 1.5))


def build():
    img = np.zeros((H, W), np.uint8)

    # ------------------------------------------------------------ the roof: plane
    for y in range(TOP, LIP1 + 1):
        for x in range(W):
            # the sides lean in toward the back top, the top corners rounded
            ins = side_in(y)
            if x < ins or x > W - 1 - ins:
                continue
            t = (y - ROLL) / (LIP0 - ROLL)
            v = 5.2 - 2.4 * max(0.0, t)
            if x < ins + 7:
                v += 0.7
            if x > W - ins - 9:
                v -= 1.3
            img[y, x] = c("thatch", int(round(v)))
    # straw courses: short streaks down the slope (the shape pass places the real ones)
    for sx in range(4, W - 3, 6):
        for y in range(ROLL + 2, LIP0):
            if (y + sx) % 9 < 5:
                img[y, sx] = c("thatch", px.STEP_OF[img[y, sx]] - 1)
    # the top roll: a block cut band at the high back edge with a hazel ligger and spar pegs
    for y in range(TOP, ROLL + 1):
        for x in range(W):
            if img[y, x]:
                img[y, x] = c("thatch", (6 if y < ROLL - 2 else 5) - (1 if x > W - 9 else 0))
    for x in range(3, W - 3):
        img[3, x] = c("bark", 3 if x % 3 else 2)
    for x in range(5, W - 4, 6):
        img[2, x] = c("bark", 4)
    for x in range(1, W - 1):
        if x % 6 in (2, 3) and img[ROLL + 1, x]:
            img[ROLL + 1, x] = c("thatch", 2)
    # the verges: a rounded straw edge down each side (lit left, shaded right)
    for y in range(TOP + 3, LIP0):
        ins = side_in(y)
        img[y, ins] = c("thatch", 3)
        img[y, ins + 1] = c("thatch", 5)
        img[y, W - 2 - ins] = c("thatch", 2)
        img[y, W - 1 - ins] = c("thatch", 1)
    # moss low on the shaded side
    for (mx, my) in ((55, 22), (56, 23), (54, 23), (8, 20)):
        img[my, mx] = c("leaf", 2 if mx > 30 else 3)
    # the eave lip: a thick rounded edge of cut straw, lit on top (the coop's verge lip)
    for x in range(W):
        sh = -1 if x > W - 12 else (1 if x < 8 else 0)
        for d, s in ((0, 0), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)):
            img[LIP1 - d, x] = c("thatch", s + (sh if d > 0 else 0))
        if (x * 7) % 5 == 1:
            img[LIP1 - 2, x] = c("thatch", 2 + sh)
    img[LIP1, 0] = img[LIP1, W - 1] = 0

    # ------------------------------------------------------------ inside: the dim bay
    # the shadow under the roof
    for y in range(OPEN0, WALL0):
        for x in range(BX0, BX1 + 1):
            img[y, x] = c("void", 0) if y < OPEN0 + 2 else c("siding", 0)
    for x in range(BX0 + 4, BX1, 8):                  # rafter feet in the dark
        img[OPEN0 + 2, x] = c("siding", 1)
        img[OPEN0 + 3, x] = c("siding", 1)
    # the back wall: limewash in shade, oak studs and a wall plate
    for y in range(WALL0, WALL1 + 1):
        for x in range(BX0, BX1 + 1):
            v = 2 if x < 30 else 1
            if y == WALL0:
                v -= 1
            img[y, x] = c("limewash", v)
    for x in range(BX0, BX1 + 1):
        img[WALL0 - 1, x] = c("siding", 2)
    for sx in (BX0 + 2, 37, BX1 - 2):
        for y in range(WALL0, WALL1 + 1):
            img[y, sx] = c("siding", 2)
            img[y, sx + 1] = c("siding", 1)
    # the back plinth: fieldstone, a ledge where the light falls on it
    for y in range(PLINTH0, PLINTH1 + 1):
        for x in range(BX0, BX1 + 1):
            course = (y - PLINTH0 - 1) // 2
            joint = (x + course * 3) % 6 == 0 or (y - PLINTH0) % 2 == 0
            v = 0 if joint else 1
            if y == PLINTH0:
                v = 3 if x < 30 else 2
            img[y, x] = c("stone", v)
    # the straw floor: dark at the back, lit toward the open front
    for y in range(FLOOR0, GROUND + 1):
        for x in range(BX0, BX1 + 1):
            t = (y - FLOOR0) / (GROUND - FLOOR0)
            v = 0.6 + 2.4 * t - 0.6 * (x > 40)
            if (x * 5 + y * 3) % 13 == 0:
                v -= 1
            img[y, x] = c("thatch", int(round(v)))
    for x in range(BX0, BX1 + 1):                     # the threshold edge: trodden earth
        img[GROUND, x] = c("dirt", 2 if x % 5 else 1)

    # ------------------------------------------------------------ the hay rack and hay
    x0, x1, y0, y1 = RACK
    for x in range(x0 + 1, x1):                       # hay heaped in the rack and above it
        top = y0 - 2 - (1 if (x * 3) % 5 == 0 else 0) - (1 if x0 + 4 < x < x1 - 4 else 0)
        for y in range(top, y1):
            img[y, x] = c("thatch", 4 if y < y0 else 2)
            if y < y0 and (x + y) % 3 == 0:
                img[y, x] = c("thatch", 5)
    for x in range(x0, x1 + 1):                       # rails
        img[y0, x] = c("siding", 4)
        img[y1, x] = c("siding", 2)
    for x in range(x0, x1 + 1, 3):                    # slats
        for y in range(y0 + 1, y1):
            img[y, x] = c("siding", 3)
    for y in range(y0, y1 + 2):                       # end posts
        img[y, x0] = c("siding", 4)
        img[y, x1] = c("siding", 2)
    for x in (16, 22, 29, 33):                        # wisps dropped on the floor below
        img[FLOOR0 + 1 + x % 3, x] = c("thatch", 4)

    # ------------------------------------------------------------ the hat peg and hat
    pxx, pyy = PEG
    mb.hat(Canvas(img), pxx + 2, pyy + 6, 7, ("cloth", 1), ("cloth", 2), "round", ("linen", 2))
    img[pyy, pxx:pxx + 3] = c("siding", 3)
    img[pyy - 1, pxx:pxx + 2] = c("siding", 5)

    # ------------------------------------------------------------ the trough: oak, ledged
    x0, x1, ry, fy = TROUGH
    for y in range(ry, fy + 1):
        for x in range(x0, x1 + 1):
            if y == ry:
                s = 4
            elif y <= ry + 1:
                img[y, x] = c("water", 4 if x < x0 + 5 else 3) if x0 < x < x1 else c("siding", 3)
                continue
            elif y == fy:
                s = 1
            else:
                s = 3 if x < x0 + 4 else 2
            img[y, x] = c("siding", s)
        img[y, x0] = c("siding", 0)
        img[y, x1] = c("siding", 0)
    img[ry + 4, x0 + 1:x1] = c("siding", 1)            # the iron band
    img[ry + 1, x0 + 2] = c("water", 6)                # a glint
    for x in range(x0, x1 + 1):                        # its shadow on the straw
        img[fy + 1, x] = c("thatch", 0)

    # ------------------------------------------------------------ the side walls' thickness
    for y in range(OPEN0, GROUND + 1):
        for x in (BX0, BX1):
            if y >= PLINTH0:
                img[y, x] = c("stone", 1 if x == BX0 else 2)
            elif y >= WALL0:
                img[y, x] = c("siding", 1)

    # ------------------------------------------------------------ the oak frame
    def oak_v(x0, x1, y0, y1):
        for y in range(y0, y1 + 1):
            img[y, x0] = c("siding", 5)
            for x in range(x0 + 1, x1):
                img[y, x] = c("siding", 3 if (y // 5 + x) % 4 else 2)
            img[y, x1] = c("siding", 1)

    def brace(x0, y0, n, d):
        for k in range(n):
            x, y = x0 + d * k, y0 + k
            img[y, x] = c("siding", 3)
            img[y, x - d] = c("siding", 4 if d > 0 else 2)
            img[y + 1, x] = c("siding", 1)

    oak_v(PL, PL + 3, BEAM1, GROUND - 4)
    oak_v(PR, PR + 3, BEAM1, GROUND - 4)
    brace(PL + 4, OPEN0, 5, 1)                         # knee braces at the top
    brace(PR - 1, OPEN0, 5, -1)
    # stone pads under the posts
    for (x0, x1) in ((PL - 1, PL + 4), (PR - 1, PR + 4)):
        for y in range(GROUND - 3, GROUND + 1):
            for x in range(x0, x1 + 1):
                s = 4 if y == GROUND - 3 else 3 if x < x0 + 3 else 2
                img[y, x] = c("stone", s)
    # the carved front beam: notched drops along the foot, curled beak ends past the posts
    for x in range(W):
        img[BEAM0, x] = c("siding", 5)
        for y in range(BEAM0 + 1, BEAM1):
            img[y, x] = c("siding", 3 if x % 9 != 4 else 2)
        img[BEAM1, x] = c("siding", 1)
    for x in range(PL + 4, PR):
        if x % 4 == 0:
            img[BEAM1 + 1, x] = c("siding", 2)         # the carved drops
        if x % 4 == 2:
            img[BEAM1, x] = c("siding", 0)             # notches between them
    for x in (0, W - 1):                                # the beak ends: rounded, cut under
        img[BEAM1, x] = 0
        img[BEAM1 - 1, x] = c("siding", 1)
    img[BEAM0 + 2, 1] = c("siding", 6)                 # a carved curl in each end
    img[BEAM0 + 2, W - 2] = c("siding", 4)
    for x in (PL + 1, PL + 2, PR + 1, PR + 2):          # the carpenter's peg heads
        img[BEAM0 + 2, x] = c("siding", 6)

    # ------------------------------------------------------------ outline (not across the open floor)
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        if y == GROUND and BX0 <= x <= BX1:
            continue
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    for x in range(W):                                  # dark line under the lip
        img[LIP1, x] = c("thatch", 0) if img[LIP1, x] else 0
    return img


class Canvas:
    """An adapter so mock_buildings' hat() can draw into the array."""

    def __init__(self, img):
        self.a = img

    def put(self, x, y, r, s):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = c(r, s)


def snow(a):
    """Snow as shape: a blanket on the thatch plane above a bare band at the eave (lawn 7 lit,
    5 on the shaded right), the top roll, the lip's top, the beam's beak ends, the post pads, a
    drift on the plinth ledge where the light falls in, and the trough's rim ends."""
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if a[y, x] else None
    for y in range(TOP, LIP0 - 5 + 1):
        for x in range(W):
            if ramp(x, y) not in ("thatch", "bark", "leaf") or px.STEP_OF[a[y, x]] == 0:
                continue
            if y > LIP0 - 6 - (2 if (x // 5) % 3 == 0 else 0):
                continue
            ins = side_in(y)
            if x <= ins + 1 or x >= W - 2 - ins:
                continue                                  # the verges keep a thatch rim
            out[y, x] = c("lawn", 5 if x > W - 10 else 7)
    for x in range(W):
        if out[ROLL + 1, x] and px.RAMP_OF[out[ROLL + 1, x]] == "lawn":
            out[ROLL + 1, x] = c("lawn", 5)               # the roll's skirt reads under snow
        if 1 < x < W - 2:
            out[LIP0, x] = c("lawn", 7 if x < W - 12 else 5)
            if x % 5 == 2:
                out[LIP0 + 1, x] = c("lawn", 5)
    for x in (0, 1, W - 2, W - 1):                        # the beam's beak ends
        out[BEAM0, x] = c("lawn", 7 if x < 32 else 5)
    for (x0, x1) in ((PL - 1, PL + 4), (PR - 1, PR + 4)):  # the post pads
        for x in range(x0, x1 + 1):
            out[GROUND - 3, x] = c("lawn", 7)
    for x in range(BX0 + 1, BX0 + 7):                     # a drift on the ledge, blown in
        out[PLINTH0, x] = c("lawn", 5)
    x0, x1, ry, _ = TROUGH                                # the trough's rim, ice on the water
    for x in range(x0 + 1, x1):
        out[ry, x] = c("lawn", 6 if x < x0 + 4 or x > x1 - 3 else 5)
        out[ry + 1, x] = c("water", 6 if x < x0 + 5 else 5)
    return out


a = build()
px.write_indexed(a, os.path.join(HERE, "stable.png"))
px.write_indexed(snow(a), os.path.join(HERE, "stable-winter.png"))
spec = {
    "comment": "Stable (note 137, F3ta, ruling 7), objects/stable.png and stable-winter.png. An open "
    "fronted oak post shelter under a thatched lean-to roof rising to the back, on a fieldstone "
    "plinth along the back and sides; a hay rack, a hat peg and a trough inside. One state, no "
    "door. All numbers in the picture's pixels. The bottom 32 rows (40 to 71) are the 4 by 2 tile "
    "footprint, 64 wide; the roof rises above it to row 0, 72 px above the ground. Anchor bottom "
    "centre. No overhang past the footprint's width. The open bay (between the corner posts, "
    "under the beam) is open to the ground: the horse stands inside on horseTile, the front row's "
    "2nd tile (x 16 to 31 of rows 56 to 71), the game's FOOTPRINTS.stable.doorX. Blocking: today "
    "all 8 footprint tiles block; at F6 the horse's waiting spot moves from in front of the stable "
    "to horseTile and that tile stops blocking (the back row, the corner tiles with the posts and "
    "the trough's tile stay solid). The eave beam's underside is 35 px above the ground.",
    "width": W,
    "height": H,
    "anchor": {"x": W // 2, "y": GROUND},
    "solid": {"x": 0, "y": H - 32, "w": W, "h": 32},
    "footprint": {"w": 4, "h": 2},
    "horseTile": {"x": HORSE_TILE[0], "y": HORSE_TILE[1]},
    "openBay": {"x": BX0, "y": OPEN0, "w": BX1 - BX0 + 1, "h": GROUND - OPEN0 + 1},
    "beamUnderside": BEAM1,
}
with open(os.path.join(HERE, "stable-spec.json"), "w") as f:
    json.dump(spec, f, indent=2)
print("wrote stable, stable-winter and stable-spec.json", a.shape)
