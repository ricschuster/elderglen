# Style target version 10 (note 117, "Next" item 2): version 9's scene (a copy of
# make_target_v9.py, which stays as the record of version 9) with field boundaries in the
# direction (P6, P7): a drystone wall takes over most of the fence's row (the fence keeps
# two posts and runs into the wall's end), and a laid hawthorn hedgerow runs along the top
# right behind the old tree. Pieces: objects/drystone-wall*.png and hedgerow*.png (seeded
# once by objects/legacy/boundary-seed.py). The cottage round (note 117 "Next" item 1) swaps
# version 8's wooden house for the new cottage, objects/cottage.png (thatch on limewashed
# cob, seeded once by objects/legacy/cottage-seed.py). The landmark oak round (note 117 "Next"
# item 3) swaps the common tree on the right for a very old oak, objects/oak-landmark.png
# (seeded once by objects/legacy/oak-seed.py), its crown over the hedgerow's end. The arch round
# (note 117 "Next" item 3) stands a broken gateway arch, objects/arch.png (seeded once by
# objects/legacy/arch-seed.py), over the diagonal path where it leaves the farm for the pond,
# its fallen block (arch-block.png) in the grass beside it. The grass round (note 117 "Next"
# item 4) needs no change here: the grass swatch's shape pass (tufts, seeded once by
# terrain/legacy/grass-tuft-seed.py) comes in through the pieces, and the wildflower clumps
# (stamps/flowers-*.png) through px dualgrid's decor layer (rules `decor`); this builder only
# adds the v10-grass-* review crops. The growable oak round (note 117 "Next" item 3) stands
# the growable oak's grown stage, objects/oak.png (seeded once by
# objects/legacy/oak-grown-seed.py), in the open grass between the arch and the pond, with
# v10-tree-oak-* review crops. The growable beech round (note 117 "Next" item 3) stands the
# growable beech's grown stage, objects/beech.png (seeded once by objects/legacy/beech-seed.py),
# in the grass at the bottom between the beds and the path, with v10-tree-beech-* review
# crops. The growable ash round (note 117 "Next" item 3) does not place the ash's grown stage,
# objects/ash.png (seeded once by objects/legacy/ash-seed.py), in the scene (it is full);
# instead target-v10-trees-4x.png lines up the trees, feet on one line on the home grass: the
# old common tree, the growable oak, beech and ash, and the landmark oak, each labelled, and
# the review crop v10-tree-ash-8x.png shows the ash alone. The growable birch round adds the
# birch's grown stage, objects/birch.png (seeded once by objects/legacy/birch-seed.py), to the
# lineup between the ash and the landmark oak, and the review crop v10-tree-birch-8x.png; it
# is not in the scene either. Version 9's notes follow.
#
# Style target version 9 (note 117, the art direction): version 8's scene and pictures (a copy
# of make_target_v8.py, which stays as the record of version 8) in the home valley's pastoral
# palette, the `home` variant of the shared palette (same indices, the land ramps recoloured,
# palette/make_palette.py VARIANTS), plus the first object of the new direction, a standing
# stone with a cup and ring mark. Version 8's notes follow.
#
# Version 8 (note 99, "Version 8 plan"): the same 20 by 12 tile farm corner as
# version 7 (make_target.py), built from the real pictures instead of drawn in code. The
# ground is a map of ground letters painted by the dual grid painter (px dualgrid, rules in
# terrain/dualgrid-rules.json: tone zones, the shade lip, diagonal.strip); the objects are
# the indexed PNGs in objects/, placed at version 7's spots and sorted by their feet; cast
# shadows step the ground under them down its own ramp (rule 6, the lip table). Every pixel
# is a palette index (palette/elderglen.gpl).
#
# Run from anywhere: python3 art-source/style-target/make_target_v10.py
# Writes target-v10-1x.png (indexed, the home palette embedded), target-v10-4x.png,
# target-v10-closeups.png, target-v9-v10-4x.png and target-v10-trees-4x.png beside this
# script, and review crops
# (v10-*, 4x and 8x) to the git ignored art-source/build/review/.
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(A, "tools"))
import px  # noqa: E402

T = 16
OBJ = os.path.join(A, "objects")
TER = os.path.join(A, "terrain")
REVIEW = os.path.join(A, "build", "review")
HOME = px.variant_palette("home")

# ---------------------------------------------------------------- ground map
# Letters as in dualgrid-rules.json: g grass, e field earth, p path, t tilled soil, w wet
# tilled soil, ~ water. Version 7's MAP, cell for cell: the house block (cols 0 to 6, rows 0
# to 3) stands on grass; the plaza (cols 2 to 8, rows 4 and 5) is field earth; a path cell
# links it to the beds (5, 6) and a one tile 45 degree path runs from the plaza corner
# (9, 6) to the dock (14, 9); the beds (cols 1 to 6, rows 7 to 10) sit in a ring of field
# earth with a watered patch; the pond fills the bottom right, the dock cells are water.
MAP = [
    "gggggggggggggggggggg",
    "gggggggggggggggggggg",
    "gggggggggggggggggggg",
    "gggggggggggggggggggg",
    "ggeeeeeeeggggggggggg",
    "ggeeeeeeeggggggggggg",
    "gggggpgggpgggggggggg",
    "etttttteggpggggggggg",
    "ettttttegggpgg~~~~~~",
    "ettttwweggggpp~~~~~~",
    "ettttwweggggg~~~~~~~",
    "eeeeeeeegggg~~~~~~~~",
]
GW, GH = 20, 12
assert len(MAP) == GH and all(len(r) == GW for r in MAP), [len(r) for r in MAP]
PW, PH = GW * T, GH * T

RULES = px.load_rules()


def sheet(name):
    return px.sheet_cells(*px.read_sheet(os.path.join(TER, name)))


sheets = {
    "earth": sheet("earth-spring.png"),
    "path": sheet("path-spring.png"),
    "tilled": sheet("tilled-spring.png"),
    "wet": sheet("tilled-spring.png"),
    "water": sheet("water-spring.png"),
    "grass": sheet("grass-spring.png"),
}
shades = {"grass": sheet("grass-shade-spring.png")}
ground, warns = px.dualgrid(MAP, sheets, RULES, RULES["order"], shades, map_id="target-v8")  # v8's seed
for w in warns:
    print("warning:", w)

# ---------------------------------------------------------------- cast shadows (rule 6)
# One step down each ground's own ramp, by the lip table (field earth to S4, path track to
# Y0), plus water one step down; two steps in the middle, one at a dithered rim.
spec = dict(RULES["lip"]["step_down"])
spec["water"] = {"shift": -1}
DOWN = px.step_lut(spec)
yy, xx = np.mgrid[0:PH, 0:PW]
shade_steps = np.zeros((PH, PW), np.int8)


def shadow(cx, cy, rx, ry, steps=2):
    """An ellipse of cast shadow; overlapping shadows keep the deeper step, not the sum."""
    e = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
    mid = e < 0.55
    rim = (e < 1) & ~mid & ((xx + yy) % 2 == 0)
    np.maximum(shade_steps, np.where(mid, steps, np.where(rim, steps - 1, 0)).astype(np.int8),
               out=shade_steps)


def band(x0, x1, y0, y1, steps):
    np.maximum(shade_steps, np.where((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1),
                                     steps, 0).astype(np.int8), out=shade_steps)


# ---------------------------------------------------------------- objects


def load(name):
    return px.read_indexed(os.path.join(OBJ, name + ".png"))


def feet_row(spr):
    return int(np.nonzero(spr.any(axis=1))[0].max())


flat = []  # (sprite, x, y): lie on the ground, drawn first in this order
items = []  # (feet y, tie, sprite, x, y): standing things, sorted by feet


def stand(name_or_spr, x0, y0, tie=0):
    spr = load(name_or_spr) if isinstance(name_or_spr, str) else name_or_spr
    items.append((y0 + feet_row(spr), tie, spr, x0, y0))


def at_anchor(name, tx, ty, ax, ay, dx=0):
    """Bottom centre anchor (ax, ay) of the picture on tile (tx, ty)'s bottom centre."""
    stand(name, tx * T + 8 - ax + dx, (ty + 1) * T - 1 - ay)


# Cottage (version 10, 118 by 70, anchor bottom centre (59, 69)): top left at (0, 0), the
# wall's foot on row 65 (row 4's top, where the house's deck front was), the door over col
# 4 and its doorstep on the plaza. A shade band along the foot, deeper under the eave side.
HX, HY = 0, 0
stand("cottage", HX, HY)
band(HX + 5, HX + 113, 66, 68, 2)
band(HX + 6, HX + 114, 68, 70, 1)

# Tree (60 by 92), version 9's trunk foot on (17, 5): replaced in the landmark oak round by
# the landmark oak (below), on the same spot.

# Landmark oak (96 by 88, anchor bottom centre of the trunk base (48, 87)): the trunk's base
# on (280, 90), the common tree's spot, the crown's right end running off the edge by 8 px
# and its left end over the drystone wall's end; the hedgerow runs behind it. A broad soft
# pool under the crown, deeper near the trunk.
OAK_AX, OAK_AY = 280, 90
OKX, OKY = OAK_AX - 48, OAK_AY - 87
stand("oak-landmark", OKX, OKY)
shadow(OAK_AX + 6, OAK_AY - 1, 44, 8, 1)
shadow(OAK_AX + 4, OAK_AY, 22, 5)

# Growable oak, grown stage (growable oak round, 48 by 72, anchor bottom centre of the trunk
# base (24, 71)): an ordinary field tree in the open grass between the arch and the pond, its
# trunk base on cell (13, 8) (GOX, GOY), its crown under the drystone wall and clear of the
# landmark oak's. A soft pool under the crown, deeper by the trunk.
GOX, GOY = 213, 137
stand("oak", GOX - 24, GOY - 71)
shadow(GOX + 4, GOY, 20, 4.5, 1)
shadow(GOX + 2, GOY, 9, 2.5)

# Growable beech, grown stage (growable beech round, 48 by 80, anchor bottom centre of the
# trunk base (24, 79)): a field tree in the open grass at the bottom, between the beds and
# the path to the pond, its trunk base on the scene's bottom row in cell (8, 11) (GBX, GBY);
# its crown's top stands just under the arch's left foot, clear of the oaks and the beds. The
# rock on (7, 10) moved to (1, 5), the tall grass on (8, 11) to (10, 11) and the one on (9, 8)
# dropped, out from under it. A narrow soft pool under the tall crown.
GBX, GBY = 133, 191
stand("beech", GBX - 24, GBY - 79)
shadow(GBX + 4, GBY, 16, 3.5, 1)
shadow(GBX + 2, GBY, 7, 2)

# Bin (7, 3), barrel (2, 4), pots (3, 4), stump (12, 1), mushrooms (18, 3).
at_anchor("bin", 7, 3, 8, 17, dx=6)  # dx 6: clear of the cottage eave
shadow(7 * T + 10, 4 * T - 1, 8, 2.5)
at_anchor("barrel", 2, 4, 7, 19)
shadow(2 * T + 10, 5 * T - 1, 7, 2)
at_anchor("pot-rose", 3, 4, 5, 13, dx=-6)  # shifted left, clear of the steps
at_anchor("pot-gold", 3, 4, 5, 13, dx=3)
shadow(3 * T + 10, 5 * T - 1, 9, 1.8)
at_anchor("stump", 12, 1, 9, 13)
shadow(12 * T + 10, 2 * T - 1, 9, 2.5)
at_anchor("mushrooms", 18, 5, 6, 8, dx=-1)  # landmark oak round: from (18, 3), now among the roots
shadow(18 * T + 9, 6 * T - 1, 5, 1.5, 1)

# Standing stone (version 9, note 117): on (10, 1), above the fence, foot on the tile's bottom.
at_anchor("standing-stone", 10, 1, 8, 31)
shadow(10 * T + 12, 2 * T - 2, 8, 2.5)

# Rocks (15, 5) and (1, 5), bush (19, 5).
at_anchor("rock", 15, 5, 9, 13)
shadow(15 * T + 10, 6 * T - 2, 9, 3)
at_anchor("rock", 1, 5, 9, 13)  # growable beech round: from (7, 10), under the beech's crown
shadow(1 * T + 10, 6 * T - 2, 9, 3)
at_anchor("bush", 19, 5, 10, 16)
shadow(19 * T + 10, 6 * T - 1, 11, 3.5)

# Fence (version 10): posts on cols 9 and 10 of row 3 only, feet on the bottom row; the
# last rail runs from post 10 into the drystone wall's left end (the wall sorts in front).
posts = [load("fence-post"), load("fence-post-v2")]
rail = load("fence-rail")
for c in range(9, 11):
    x0, y0 = c * T, 4 * T - 24
    shadow(x0 + 10, 4 * T - 1, 4, 1.6)
    shadow(x0 + 16, 4 * T - 3, 7, 1.2, 1)
    stand(rail, x0 + 8, y0, tie=0)
    stand(posts[(c * 7 // 3) % 2], x0, y0, tie=1)

# Drystone wall (version 10): 16 by 24 pieces on cols 11 to 14 of row 3, the foot on the
# tile's bottom row (anchor bottom centre (8, 23), as the fence): the left end, two middle
# pieces, the right end. A one row shade band at the foot, a second row dithered.
WALL = ["drystone-wall-end-l", "drystone-wall", "drystone-wall-v2", "drystone-wall-end-r"]
for i, name in enumerate(WALL):
    c = 11 + i
    at_anchor(name, c, 3, 8, 23)
lo, hi = 11 * T + 3, 14 * T + 13
band(lo + 1, hi + 1, 4 * T, 4 * T + 1, 2)
band(lo + 2, hi + 2, 4 * T + 1, 4 * T + 2, 1)

# Hedgerow (version 10): 16 by 32 pieces on cols 13 to 19 of row 1 (anchor bottom centre
# (8, 31)), the left end beside the stump, running off the right edge behind the tree. A
# shade band under its foot, deeper in the middle.
# Landmark oak round: the hedge now stops at col 15 with its right end, running into the
# oak's crown (a hedgerow oak), so the crown's top stands against the grass, not the hedge
# (the same leaf ramp, it merged).
HEDGE = ["hedgerow-end-l", "hedgerow", "hedgerow-end-r"]
for i, name in enumerate(HEDGE):
    at_anchor(name, 13 + i, 1, 8, 31)
band(13 * T + 3, 15 * T + 13, 2 * T, 2 * T + 2, 2)
band(13 * T + 4, 15 * T + 12, 2 * T + 2, 2 * T + 3, 1)

# Gateway arch (arch round, 40 by 48, anchor bottom centre (20, 47)): one sprite sorted by
# its feet, the opening over the diagonal path at cell (10, 7), where the path leaves the farm
# for the pond. The fallen block (12 by 8, a flat prop) lies in the grass right of it.
ARCH_X, ARCH_Y = 144, 127 - 47
stand("arch", ARCH_X, ARCH_Y)
shadow(ARCH_X + 7, 127, 7, 1.8)
shadow(ARCH_X + 35, 127, 7, 1.8)
flat.append((load("arch-block"), ARCH_X + 46, 121))
shadow(ARCH_X + 52, 128, 6, 1.5, 1)

# Villagers: front at (7, 4) and side (facing right, toward her) at (5, 4), as version 7.
stand("villager", 7 * T, 4 * T)
shadow(7 * T + 9, 6 * T - 1, 6, 2)
stand("villager-side", 5 * T, 4 * T + 2)
shadow(5 * T + 9, 6 * T + 1, 5, 2)

# Tall grass on version 7's ten tiles, tile aligned.
# Version 10: (19, 1) dropped (under the hedgerow).
# Growable oak round: (12, 5) dropped (under the oak's crown).
# Growable beech round: (8, 11) moved to (10, 11), off the beech's trunk; (9, 8) dropped (it
# muddled the beech crown's right edge).
for gx, gy in [(11, 2), (14, 4), (16, 6), (10, 9), (10, 11), (2, 6), (17, 4)]:
    stand("tall-grass", gx * T, gy * T)

# Crops on the beds: stage by row as version 7 (rows 7 to 10, stages 0 to 3), two gaps.
# Two beds side by side (crops fix): the kale on cols 1 to 3, the root crop (beet) on
# cols 4 to 6, its last two rows on the watered patch. Stage 0 on a watered cell takes the
# `-wet` picture (crops leftovers: the sown ridge is soil, recoloured like the bed).
kale = [load(f"crop-{s}") for s in range(4)]
beet = [load(f"root-{s}") for s in range(4)]
sown_wet = {"crop": load("crop-0-wet"), "root": load("root-0-wet")}
for cx in range(1, 7):
    kind = "crop" if cx <= 3 else "root"
    crops = kale if kind == "crop" else beet
    for st, ry in [(0, 7), (1, 8), (2, 9), (3, 10)]:
        if (cx, ry) in [(3, 8), (6, 9)]:
            continue
        x0, y0 = cx * T, (ry + 1) * T - 24
        if st:
            shadow(x0 + 9, y0 + 21, 3 + st, 1.3, 1)
        spr = sown_wet[kind] if st == 0 and MAP[ry][cx] == "w" else crops[st]
        stand(spr, x0, y0)

# Reeds on the pond's bank (near version 7's (13, 7) and (18, 7), plus one on the left
# shore): each clump's base sits on the first water row under its centre column, found from
# the water's free outline (px field_mask, the same as the ground painter draws).
POND = px.field_mask(MAP, "water", RULES["field"]["water"], RULES["letters"], "target-v8")
# Growable oak round: the first clump moved from 14 * T + 2 to 15 * T + 4, off the oak's trunk.
for rx, ty in [(15 * T + 4, 7), (18 * T + 6, 7), (12 * T + 1, 9)]:
    col = POND[ty * T:, rx + 7]
    wy = ty * T + int(np.argmax(col))
    stand("reeds", rx, wy - 20)  # the tuft's bottom row one pixel into the water

# Flat: twigs (centre on the tile centre) and the dock (top left 4 pixels left of cell
# (14, 9), so its deck covers the bank outline and meets the path's end).
twig = load("twig")
for wx, wy in [(15, 2), (8, 7), (17, 6)]:  # (14, 2) in v7; one tile right, off the fence post tops
    flat.append((twig, wx * T + 8 - 6, wy * T + 8 - 3))
dock = load("dock")
DOCK_X = 14 * T - 4
flat.append((dock, DOCK_X, 9 * T))
band(DOCK_X + 2, DOCK_X + 2 * T + 2, 9 * T + 16, 9 * T + 20, 1)  # under the deck, on the water

# ---------------------------------------------------------------- compose


def blit(img, spr, x0, y0):
    h, w = spr.shape
    ys, xs = slice(max(0, y0), min(PH, y0 + h)), slice(max(0, x0), min(PW, x0 + w))
    part = spr[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    region = img[ys, xs]
    region[part > 0] = part[part > 0]


def build():
    img = ground.copy()
    for _ in range(int(shade_steps.max())):
        m = shade_steps > _
        img[m] = DOWN[img[m]]
    for spr, x0, y0 in flat:
        blit(img, spr, x0, y0)
    for _, _, spr, x0, y0 in sorted(items, key=lambda i: (i[0], i[1])):
        blit(img, spr, x0, y0)
    return img


scene = build()
one = Image.fromarray(scene.astype(np.uint8), "P")
one.putpalette([v for c in HOME for v in c] + [0] * (768 - 3 * len(HOME)))
one.save(os.path.join(HERE, "target-v10-1x.png"), transparency=0)
v10 = Image.fromarray(px.to_rgba(scene, HOME)).convert("RGB")
v10.resize((PW * 4, PH * 4), Image.NEAREST).save(os.path.join(HERE, "target-v10-4x.png"))

# ---------------------------------------------------------------- close ups (as version 7)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
BG, TXT, pad, Zc = (236, 224, 196), (40, 30, 40), 20, 6
boxes = [("villagers", (5 * T - 2, 4 * T - 2, 8 * T + 2, 6 * T + 4)),
         ("oak", (OKX, 0, PW, OAK_AY + 3)),
         ("rock", (15 * T - 2, 5 * T + 2, 16 * T + 4, 6 * T + 2)),
         ("bin", (7 * T - 2, 3 * T - 1, 8 * T + 2, 4 * T + 1)),
         ("crops", (8, 6 * T + 8, 8 * T, 11 * T + 8)),
         ("wall", (10 * T, 2 * T, 15 * T, 4 * T + 3)),
         ("hedge", (12 * T, 0, 17 * T, 2 * T + 3)),
         ("cottage", (0, 0, 118, 72)),
         ("arch", (ARCH_X - 6, ARCH_Y - 2, ARCH_X + 62, 128 + 4)),
         ("oak (grown)", (GOX - 28, GOY - 74, GOX + 28, GOY + 4)),
         ("beech", (GBX - 28, GBY - 82, GBX + 28, PH))]
wsum = sum((b[2] - b[0]) * Zc for _, b in boxes) + pad * (len(boxes) + 1)
hmax = max((b[3] - b[1]) * Zc for _, b in boxes)
cu = Image.new("RGB", (wsum, hmax + 40 + pad * 2), BG)
d = ImageDraw.Draw(cu)
d.text((pad, pad), "v10", font=font, fill=TXT)
x = pad
for name, b in boxes:
    part = v10.crop(b)
    cu.paste(part.resize((part.width * Zc, part.height * Zc), Image.NEAREST), (x, pad + 34))
    d.text((x + 30, pad + 4), name, font=small, fill=TXT)
    x += part.width * Zc + pad
cu.save(os.path.join(HERE, "target-v10-closeups.png"))

# ---------------------------------------------------------------- v9 beside v10 (4x)
prev_path = os.path.join(HERE, "target-v9-4x.png")  # version 9, the previous target
prev = Image.open(prev_path).convert("RGB")
v104 = v10.resize((PW * 4, PH * 4), Image.NEAREST)
sbs = Image.new("RGB", (PW * 8 + pad * 3, PH * 4 + 40 + pad), BG)
d = ImageDraw.Draw(sbs)
d.text((pad, 8), "v9 (fence, home palette)", font=font, fill=TXT)
d.text((pad * 2 + PW * 4, 8), "v10 (cottage, wall, hedgerow, oaks, arch, grass)", font=font, fill=TXT)
sbs.paste(prev, (pad, 40))
sbs.paste(v104, (pad * 2 + PW * 4, 40))
sbs.save(os.path.join(HERE, "target-v9-v10-4x.png"))

# ---------------------------------------------------------------- review crops (git ignored)
os.makedirs(REVIEW, exist_ok=True)
regions = {  # 1x boxes, written at 4x side by side (v9 left, v10 right)
    "boundaries": (8 * T, 0, 20 * T, 5 * T),
    "tree": (14 * T, 0, 20 * T, 7 * T),
}
regions_cottage = {"cottage": (0, 0, 9 * T, 6 * T)}  # written as v10-cottage-*
prev1 = prev.resize((PW, PH), Image.NEAREST)
for name, b in regions.items():
    a8, a9 = prev1.crop(b), v10.crop(b)
    w, h = a8.width * 4, a8.height * 4
    out = Image.new("RGB", (w * 2 + 12, h), (40, 36, 44))
    out.paste(a8.resize((w, h), Image.NEAREST), (0, 0))
    out.paste(a9.resize((w, h), Image.NEAREST), (w + 12, 0))
    out.save(os.path.join(REVIEW, f"v10-scene-{name}-v9-vs-v10-4x.png"))
for name, b in regions_cottage.items():
    a8, a9 = prev1.crop(b), v10.crop(b)
    w, h = a8.width * 4, a8.height * 4
    out = Image.new("RGB", (w * 2 + 12, h), (40, 36, 44))
    out.paste(a8.resize((w, h), Image.NEAREST), (0, 0))
    out.paste(a9.resize((w, h), Image.NEAREST), (w + 12, 0))
    out.save(os.path.join(REVIEW, f"v10-{name}-v9-vs-v10-4x.png"))
cot = Image.fromarray(px.to_rgba(load("cottage"), HOME))  # the cottage alone, 8x
cot.resize((cot.width * 8, cot.height * 8), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-cottage-8x.png"))
part = v10.crop((0, 0, 9 * T, 6 * T))  # in the scene, 8x
part.resize((part.width * 8, part.height * 8), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-cottage-scene-8x.png"))
for name, b in {"wall": boxes[5][1], "hedge": boxes[6][1]}.items():
    part = v10.crop(b)
    part.resize((part.width * 8, part.height * 8), Image.NEAREST).save(
        os.path.join(REVIEW, f"v10-scene-{name}-8x.png"))
# Wall and hedgerow shape pass: a run of each (end, mid, v2, mid, v2, end) on the home grass
# at 8x, to check the seams join in any order, and the boundaries in the scene at 4x.
RUN = ["end-l", "", "v2", "", "v2", "end-r"]
for kind in ("drystone-wall", "hedgerow"):
    run = np.concatenate([load(kind + ("-" + p if p else "")) for p in RUN], axis=1)
    g = np.full((run.shape[0] + 8, run.shape[1] + 8), px.INDEX_OF[("meadow", 3)], np.uint8)
    g[4:-4, 4:-4][run > 0] = run[run > 0]
    a = Image.fromarray(px.to_rgba(g, HOME)).convert("RGB")
    a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(
        os.path.join(REVIEW, f"v10-shape-boundaries-{kind}-run-8x.png"))
part = v10.crop(regions["boundaries"])
part.resize((part.width * 4, part.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-shape-boundaries-scene-4x.png"))
# The landmark oak: alone at 8x, in the scene at 4x, beside the common tree at 4x (both on
# the home grass tone, feet on one line).
oak = load("oak-landmark")
GR = px.INDEX_OF[("meadow", 3)]


def on_grass(spr, pad_=4):
    g = np.full((spr.shape[0] + pad_ * 2, spr.shape[1] + pad_ * 2), GR, np.uint8)
    g[pad_:-pad_, pad_:-pad_][spr > 0] = spr[spr > 0]
    return Image.fromarray(px.to_rgba(g, HOME)).convert("RGB")


a = on_grass(oak)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-oak-8x.png"))
part = v10.crop((12 * T, 0, PW, 7 * T))
part.resize((part.width * 4, part.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-oak-scene-4x.png"))
tree = load("tree")
hh = max(oak.shape[0], tree.shape[0])
pair = np.zeros((hh, oak.shape[1] + tree.shape[1] + 12), np.uint8)
pair[hh - tree.shape[0]:, :tree.shape[1]] = tree
pair[hh - oak.shape[0]:, tree.shape[1] + 12:] = oak
b = on_grass(pair)
b.resize((b.width * 4, b.height * 4), Image.NEAREST).save(os.path.join(REVIEW, "v10-oak-vs-tree-4x.png"))
# The arch: alone at 8x (with its block), in the scene at 4x, and the villager under it at
# 8x (two frames: her feet a row behind the arch's feet, drawn first, and a row in front,
# drawn after: the span covers her head only when she is behind it).
arch, blk = load("arch"), load("arch-block")
pair = np.zeros((48, 40 + 4 + 12), np.uint8)
pair[:, :40] = arch
pair[40:, 44:][blk > 0] = blk[blk > 0]
a = on_grass(pair)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-arch-8x.png"))
part = v10.crop((ARCH_X - 32, ARCH_Y - 16, ARCH_X + 80, 128 + 32))
part.resize((part.width * 4, part.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-arch-scene-4x.png"))
vil = load("villager")
frames = []
for behind in (True, False):
    g = np.zeros((64, 48), np.uint8)
    vy = 8 + 47 - 31 + (-4 if behind else 6)  # her feet 4 rows behind, or 6 in front
    layers = [(vil, 12, vy), (arch, 4, 8)] if behind else [(arch, 4, 8), (vil, 12, vy)]
    for spr, x0, y0 in layers:
        h, w = spr.shape
        sub = g[y0:y0 + h, x0:x0 + w]
        sub[spr[:sub.shape[0]] > 0] = spr[:sub.shape[0]][spr[:sub.shape[0]] > 0]
    frames.append(np.asarray(on_grass(g)))
both = Image.fromarray(np.concatenate([frames[0], np.full((frames[0].shape[0], 2, 3), 40, np.uint8),
                                       frames[1]], axis=1))
both.resize((both.width * 8, both.height * 8), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-arch-villager-8x.png"))
# The grass round: open grass at 8x and the field at 4x, v9 left, v10 right.
for name, b, z in (("open-8x", (11 * T, 5 * T, 15 * T, 8 * T), 8),
                   ("field-4x", (8 * T, 0, 20 * T, 9 * T), 4)):
    a8, a9 = prev1.crop(b), v10.crop(b)
    w, h = a8.width * z, a8.height * z
    out = Image.new("RGB", (w * 2 + 12, h), (40, 36, 44))
    out.paste(a8.resize((w, h), Image.NEAREST), (0, 0))
    out.paste(a9.resize((w, h), Image.NEAREST), (w + 12, 0))
    out.save(os.path.join(REVIEW, f"v10-grass-{name}-v9-vs-v10.png"))
# The growable oak (grown stage): alone at 8x, in the scene at 4x, and at 4x beside the
# landmark oak and the old common tree (feet on one line, on the home grass tone).
go = load("oak")
a = on_grass(go)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-oak-8x.png"))
part = v10.crop((GOX - 56, GOY - 84, GOX + 56, GOY + 12))
part.resize((part.width * 4, part.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-tree-oak-scene-4x.png"))
trio = [tree, go, oak]
hh = max(s_.shape[0] for s_ in trio)
g = np.zeros((hh, sum(s_.shape[1] for s_ in trio) + 24), np.uint8)
x = 0
for s_ in trio:
    g[hh - s_.shape[0]:, x:x + s_.shape[1]] = s_
    x += s_.shape[1] + 12
b = on_grass(g)
b.resize((b.width * 4, b.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-tree-oak-vs-landmark-tree-4x.png"))
# The growable beech (grown stage): alone at 8x, in the scene at 4x, and at 4x beside the
# growable oak and the landmark oak (feet on one line, on the home grass tone).
gb = load("beech")
a = on_grass(gb)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-beech-8x.png"))
part = v10.crop((GBX - 60, GBY - 100, GBX + 60, PH))
part.resize((part.width * 4, part.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-tree-beech-scene-4x.png"))
trio = [gb, go, oak]
hh = max(s_.shape[0] for s_ in trio)
g = np.zeros((hh, sum(s_.shape[1] for s_ in trio) + 24), np.uint8)
x = 0
for s_ in trio:
    g[hh - s_.shape[0]:, x:x + s_.shape[1]] = s_
    x += s_.shape[1] + 12
b = on_grass(g)
b.resize((b.width * 4, b.height * 4), Image.NEAREST).save(
    os.path.join(REVIEW, "v10-tree-beech-vs-oaks-4x.png"))
# The growable ash (grown stage): alone at 8x (not in the scene, which is full).
ga = load("ash")
a = on_grass(ga)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-ash-8x.png"))
# The growable birch (grown stage): alone at 8x (not in the scene, which is full).
gbi = load("birch")
a = on_grass(gbi)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-birch-8x.png"))
# The Scots pine and the yew (grown stages, note 118): alone at 8x (not in the scene).
gpi = load("pine")
a = on_grass(gpi)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-pine-8x.png"))
gyw = load("yew")
a = on_grass(gyw)
a.resize((a.width * 8, a.height * 8), Image.NEAREST).save(os.path.join(REVIEW, "v10-tree-yew-8x.png"))
# The tree lineup (4x): the old common tree, ring 1's four working trees (oak, birch, Scots
# pine, yew; note 118), the ring 2 beech and ash, and the landmark oak, feet on one line on
# the home grass tone, each labelled under its feet.
lineup = [("common tree (v8)", tree), ("oak", go), ("birch", gbi), ("Scots pine", gpi),
          ("yew", gyw), ("beech (ring 2)", gb), ("ash (ring 2)", ga), ("landmark oak", oak)]
gap, Z4 = 16, 4
hh = max(s_.shape[0] for _, s_ in lineup)
g = np.zeros((hh, sum(s_.shape[1] for _, s_ in lineup) + gap * (len(lineup) - 1)), np.uint8)
x, mids = 0, []
for _, s_ in lineup:
    g[hh - s_.shape[0]:, x:x + s_.shape[1]] = s_
    mids.append(x + 8 + s_.shape[1] // 2)  # its centre at 1x, past on_grass's 8 px pad
    x += s_.shape[1] + gap
b = on_grass(g, 8)
b = b.resize((b.width * Z4, b.height * Z4), Image.NEAREST)
lu = Image.new("RGB", (b.width, b.height + 36), BG)
lu.paste(b, (0, 0))
d = ImageDraw.Draw(lu)
for (name, _), m in zip(lineup, mids):
    tw = d.textlength(name, font=small)
    d.text((m * Z4 - tw / 2, b.height + 8), name, font=small, fill=TXT)
lu.save(os.path.join(HERE, "target-v10-trees-4x.png"))
print("wrote target-v10-1x.png, target-v10-4x.png, target-v10-closeups.png, target-v9-v10-4x.png,",
      "target-v10-trees-4x.png;",
      "review crops in build/review/")
