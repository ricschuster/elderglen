# Cottage tier overlays seed (note 125 step 6, package A3): the pictures the cottage ladder
# lays over the tall and the low house. Separate transparent PNGs in objects/, each with a
# -winter version, same ramps and methods as objects/legacy/cottage-low-seed.py (the chimney's
# fieldstone and cap, the thatch flashing roll; snow as lawn 7 and 5). Light from the upper left.
#   cottage-chimney2.png   11 by 29, tiers.secondChimney and low.tiers.secondChimney
#   cottage-windowbox.png  19 by 6,  tiers.windowBox and low.tiers.windowBox
#   cottage-hatch.png      16 by 10, tiers.cellarHatch
#   cottage-plinth.png     152 by 7, tiers.plinth (gap at 65 to 87 for the doorstep)
# The spec's `overlays` block (objects/cottage2-spec.json) names them. Structure pass only; a
# shape pass follows. Run once from the repo root:
#   python3 art-source/objects/legacy/cottage-tiers-seed.py
# It refuses to write over objects/cottage-chimney2.png (the PNGs are the source once the shape
# pass edits them) unless --force.
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
A = os.path.dirname(OBJ)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

I = px.INDEX_OF
FORCE = "--force" in sys.argv
rng = random.Random(1262)


def c(ramp, s):
    top = max(k for (r, k) in I if r == ramp)
    return I[(ramp, int(min(top, max(0, s))))]


def blank(w, h):
    return np.zeros((h, w), np.uint8)


def stone_field(img, x0, y0, x1, y1, courses, gap=None):
    """Fieldstone in the rect x0..x1, y0..y1 (inclusive): `courses` row heights top to bottom,
    irregular stones, lit top edge, shaded right and bottom edges, dark mortar between."""
    y = y0
    for hgt in courses:
        x = x0 - rng.randint(0, 2)
        while x <= x1:
            n = rng.randint(4, 9)
            base = rng.choice((2, 3, 3, 3, 4))
            for yy in range(y, min(y1 + 1, y + hgt)):
                for xx in range(max(x0, x), min(x1, x + n - 1) + 1):
                    if gap and gap[0] <= xx <= gap[1]:
                        continue
                    s = base
                    if yy == y:
                        s += 1
                    elif yy == y + hgt - 1:
                        s -= 2
                    if xx == x + n - 1 or xx == min(x1, x + n - 1):
                        s -= 1
                    elif xx == max(x0, x):
                        s += 0
                    img[yy, xx] = c("stone", s)
            for yy in range(y, min(y1 + 1, y + hgt)):       # mortar line to the right
                xx = x + n
                if x0 <= xx <= x1 and not (gap and gap[0] <= xx <= gap[1]):
                    img[yy, xx] = c("stone", 1)
            for xx, yy in ((x, y), (x + n - 1, y)):          # knock the stone's top corners
                if x0 <= xx <= x1 and y0 <= yy <= y1 and n > 5 and rng.random() < 0.6:
                    img[yy, xx] = c("stone", 1)
            x += n + 1
        y += hgt
    return img


def outline(img):
    """Dark outline (ramp step 0) on every opaque pixel that touches clear space."""
    op = img > 0
    pad = np.pad(op, 1)
    edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        img[y, x] = c(px.RAMP_OF[img[y, x]], 0)
    return img


# ------------------------------------------------------------ the second chimney, 11 by 29
def chimney2():
    w, h = 11, 29
    img = blank(w, h)
    # body: fieldstone from row 3 to 24, courses 3 to 4 high
    stone_field(img, 0, 3, w - 1, 24, [4, 3, 4, 3, 4, 4])
    img[3:25, 0] = c("stone", 0)
    img[3:25, w - 1] = c("stone", 0)
    for y in range(3, 25):                         # lit left, shaded right (as the first one)
        for x in (1, 2):
            if px.STEP_OF[img[y, x]] < 4:
                img[y, x] = c("stone", px.STEP_OF[img[y, x]] + 1)
        for x in (w - 3, w - 2):
            img[y, x] = c("stone", min(px.STEP_OF[img[y, x]], 3) - 1)
    # cap slab (the whole width), lit top, dark underside, a dark flue
    img[0:2, :] = c("stone", 3)
    img[0, :] = c("stone", 0)
    img[1, 1:w - 1] = c("stone", 4)
    img[2, :] = c("stone", 1)
    img[0, 3:8] = c("stone", 0)
    img[1, 3:8] = c("stone", 0)
    # flashing roll of straw where it enters the thatch, then a short dark seat
    for x in range(w):
        t = min(x, w - 1 - x)
        y = 25 + (0 if t >= 2 else 1)
        img[y, x] = c("thatch", 6 if x < w - 4 else 4)
        img[y + 1, x] = c("thatch", 4 if x < w - 4 else 3)
        img[y + 2, x] = c("thatch", 1)
        if y + 3 < h:
            img[y + 3, x] = c("thatch", 0)
    img[27:29, :] = np.where(img[27:29, :] > 0, img[27:29, :], c("thatch", 1))
    img[28, :] = c("thatch", 0)
    img[25:, 0] = np.where(img[25:, 0] > 0, c("thatch", 2), 0)
    return img


def chimney2_winter(a):
    out = a.copy()
    out[0:2, :] = np.where(a[0:2, :] > 0, c("lawn", 7), 0)
    out[0, 3:8] = c("lawn", 7)
    out[1, 3:8] = c("lawn", 5)
    out[2, :] = c("lawn", 5)
    out[2, 0], out[2, 10] = c("stone", 0), c("stone", 0)
    for x in (1, 2, 4, 8):                          # snow in the stone joints
        out[3, x] = c("lawn", 5)
    for x in range(0, 11, 2):                        # a ragged snow lip on the flashing
        out[25, x] = c("lawn", 7 if x < 6 else 5)
    return out


# ------------------------------------------------------------ the window box, 19 by 6
def windowbox():
    w, h = 19, 6
    img = blank(w, h)
    for x in range(w):                               # leaves above the rim, flowers in them
        for y, p in ((1, 0.75), (0, 0.4)):
            if rng.random() < p:
                img[y, x] = c("leaf", 4 if x < 9 else 3)
    for x in range(1, w - 1, 3):
        y = rng.choice((0, 0, 1))
        img[y, x] = c("fruit", 3) if (x // 3) % 3 == 0 else (c("bloom", 2) if (x // 3) % 3 == 1 else c("cloth", 4))
        img[y, x + 1] = c("leaf", 5) if y == 1 and x + 1 < w - 1 else img[y, x + 1]
    img[2, :] = c("timber", 4)                       # rim, lit
    img[2, 1:w - 1] = np.where(np.arange(1, w - 1) % 4 == 0, c("soil", 3), c("timber", 4))
    for y, s in ((3, 3), (4, 2)):                    # planks, seams every 6, shaded right
        for x in range(w):
            img[y, x] = c("timber", s - (1 if x >= w - 4 else 0))
        for x in range(5, w - 1, 6):
            img[y, x] = c("timber", 1)
    img[5, :] = c("timber", 0)
    img[2:, 0] = c("timber", 0)
    img[2:, w - 1] = c("timber", 0)
    return img


def windowbox_winter(a):
    out = blank(*a.shape[::-1])
    out[2:, :] = a[2:, :]
    for x in range(1, 18):                           # soil gone, a snow line in the box
        out[2, x] = c("lawn", 7 if x % 5 else 5)
    for x in (2, 7, 8, 13, 14):
        out[1, x] = c("lawn", 7)
    out[1, 8] = c("lawn", 5)
    return out


# ------------------------------------------------------------ the cellar hatch, 16 by 10
def hatch():
    w, h = 16, 10
    img = blank(w, h)
    # slanted door: a trapezoid, narrow and high at the top, wide at the wall foot
    for y in range(0, 8):
        l, r = 3 - (y * 2) // 7, 12 + (y * 2) // 7
        for x in range(l, r + 1):
            s = 4 if y == 0 else 3
            if (x - l) % 4 == 3 and y > 0:
                s = 1                                # board seams
            elif x >= r - 2:
                s -= 1
            elif x <= l + 1:
                s += 0
            img[y, x] = c("timber", s)
        img[y, l] = c("timber", 0)
        img[y, r] = c("timber", 0)
    img[0, 3:13] = c("timber", 0)
    img[1, 4:12] = c("timber", 4)
    img[4, 4:12] = np.where(img[4, 4:12] > 0, c("timber", 2), 0)   # a batten across
    # stone cheeks and a stone sill
    for y in range(2, 8):
        for x in range(0, 16):
            if img[y, x] == 0 and (x < 3 - (y * 2) // 7 or x > 12 + (y * 2) // 7):
                if x < 3 and y > 2 - (x // 2) or x > 12 and y > 2 - ((15 - x) // 2):
                    img[y, x] = c("stone", 3 if x < 8 else 2)
    for y, s in ((8, 4), (9, 2)):
        for x in range(w):
            img[y, x] = c("stone", s - (1 if x > 12 else 0) + (1 if x % 5 == 0 and y == 8 else 0))
    for x in (4, 9, 13):
        img[8, x] = c("stone", 1)
    img[9, :] = c("stone", 0)
    img[7, 4:12] = c("timber", 0)                    # shadow line over the sill
    # iron ring and hasp
    img[2:4, 8] = c("silver", 1)
    img[4:7, 7:10] = c("silver", 3)
    img[5, 8] = c("silver", 0)
    img[4, 7] = c("silver", 5)
    img[3, 8] = c("silver", 2)
    outline_cells = (img[:, :] > 0)
    del outline_cells
    return img


def hatch_winter(a):
    out = a.copy()
    out[0, 3:13] = c("lawn", 7)
    out[1, 4:12] = np.where((np.arange(4, 12) % 3) != 0, c("lawn", 7), c("lawn", 5))
    out[2, 4:12] = np.where(rng.random() < 0, 0, out[2, 4:12])
    for x in (4, 5, 10, 11):
        out[2, x] = c("lawn", 5)
    out[7, 0:3], out[7, 13:16] = c("lawn", 5), c("lawn", 5)
    return out


# ------------------------------------------------------------ the plinth, 152 by 7
GAP = (65, 87)


def plinth():
    w, h = 152, 7
    img = blank(w, h)
    stone_field(img, 0, 1, w - 1, 5, [3, 3], gap=GAP)
    img[0, :] = c("stone", 4)                        # lit lip along the top
    img[0, GAP[0]:GAP[1] + 1] = 0
    for x in range(w):
        if img[0, x]:
            img[0, x] = c("stone", 4 if x % 7 else 3)
    img[6, :] = c("stone", 0)                        # dark foot
    img[6, GAP[0]:GAP[1] + 1] = 0
    for y in range(h):                               # a dark end where it meets the doorstep
        for x in (GAP[0] - 1, GAP[1] + 1):
            if img[y, x]:
                img[y, x] = c("stone", 1 if y else 3)
    img[:, 0] = np.where(img[:, 0] > 0, c("stone", 1), 0)
    img[:, w - 1] = np.where(img[:, w - 1] > 0, c("stone", 0), 0)
    return img


def plinth_winter(a):
    out = a.copy()
    srng = np.random.default_rng(1263)
    x = 0
    while x < 152:
        run = int(srng.integers(4, 12))
        if srng.random() < 0.6:
            for xx in range(x, min(152, x + run)):
                if a[0, xx]:
                    out[0, xx] = c("lawn", 7)
                    if srng.random() < 0.3 and a[1, xx]:
                        out[1, xx] = c("lawn", 5)
        x += run + int(srng.integers(2, 6))
    return out


# ------------------------------------------------------------ write
if os.path.exists(os.path.join(OBJ, "cottage-chimney2.png")) and not FORCE:
    sys.exit("objects/cottage-chimney2.png exists; it is the source now (use --force to reseed)")
chim = outline(chimney2())
chim_w = outline(chimney2_winter(chim.copy()))
box = windowbox()
hat = outline(hatch())
pl = outline(plinth())
# the outline must not close the plinth's flat ends against the wall: keep top and bottom runs
pl = plinth()
for name, spring, winter in (
    ("cottage-chimney2", chim, chim_w),
    ("cottage-windowbox", box, windowbox_winter(box)),
    ("cottage-hatch", hat, hatch_winter(hat)),
    ("cottage-plinth", pl, plinth_winter(pl)),
):
    px.write_indexed(spring, os.path.join(OBJ, name + ".png"))
    px.write_indexed(winter, os.path.join(OBJ, name + "-winter.png"))
    print("wrote", name, spring.shape[::-1])
