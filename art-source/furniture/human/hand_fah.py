"""FAh (note 130): the hand draw round on the human country furniture set.

The same method as the Brimmer, dwarf, wizard and elf hand rounds (`../brimmer/hand_fbh.py`,
whose `Pic`, ops and orphan sweep are reused, through `../wizard/hand_fwh.py`, whose `ink` and
`rect` ops are reused): every texture mark is placed one by one from a hand written list and
judged at 8x, in place of the seed's procedural texture (the plain lifted table and desk tops,
the wool rug's even weave dashes and fringe, the rag rug's braid on a three pixel stride, the
reed mat's diagonal flecks, the quilt's stride patterns, the hearth's repeating brick courses).
Shapes, silhouettes and palette ramps are kept from the FAr reviewer pass pictures as committed
(`FAR`, read with `git show`), so a rerun gives the same result. The PNGs are the source again
afterwards; this script keeps the method in the repo.

    python3 art-source/furniture/human/hand_fah.py [NAME ...] [--view] [--review]

Ops besides FBh's (`on`, `flat`, `line`, `m`, `p`, `dash`, `dashv`) and FWh's (`ink`, `rect`),
coordinates in picture pixels:

- `row Y X0 RAMP STEPS`: one hand drawn row from column X0, each digit a step on RAMP (`.`
  leaves the pixel, `#` is outline);
- `seq Y X0 X1 RAMP STEPS`: the pixels of RAMP on row Y between X0 and X1, left to right, take
  the hand written steps in turn (a braid's strands, a fringe's tassels); `vseq X Y0 Y1 ...`
  the same down a column;
- `fillr X0 Y0 X1 Y1 STEP`: inside the box, pixels of the `on` ramps set to STEP on their own
  ramp (clears a plain top before the grain goes on by hand);
- `soft X0 Y0 X1 Y1 RAMP STEP`: inside the box, outline pixels set to RAMP STEP (the pillows'
  dark cells made a soft sheet shadow).

After the list, FBh's orphan sweep. Turned flat pieces follow turn 0 exactly: `rag-rug-1` is
the transpose of `rag-rug-0`, `reed-mat-1` and `wool-rug-1` the transpose of turn 0 mirrored as
the FAb pictures were. A `-lit` picture takes its unlit list and keeps every pixel where the lit
picture differed from the unlit one (the glow).

`--view` writes 8x crops to `FAH_VIEW` (default `art-source/build/review/fah-crops`).
`--review` writes `art-source/build/review/fah-room.png` (the cottage room unlit and lit, every
piece and turn on the floor with a human and a Brimmer, the ground shadow under each standing
sprite) and `fah-before-after.png` (3x, FAr above FAh, the changed pictures).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "wizard"))
import hand_fa2 as fa2  # noqa: E402
import hand_far as far  # noqa: E402
import hand_fwh as fwh  # noqa: E402  (puts the Brimmer folder on the path)
import hand_fbh as fbh  # noqa: E402
from hand_fa2 import px  # noqa: E402

FAR = "53823a78"  # the commit holding the FAr reviewer pass pictures
REVIEW_DIR = far.REVIEW_DIR
VIEW = os.environ.get("FAH_VIEW", os.path.join(REVIEW_DIR, "fah-crops"))
O = fbh.OUTLINE


def far_pic(name):
    old, far.FAB = far.FAB, FAR
    try:
        return far.fab(name)
    finally:
        far.FAB = old


class Pic(fwh.Pic):
    def put(self, x, y, r, ch):
        if ch == ".":
            return
        if ch == "#":
            self.a[y, x] = O
        else:
            self.set(x, y, r, int(ch))

    def op_row(self, y, x0, r, steps):
        for dx, ch in enumerate(steps):
            self.put(int(x0) + dx, int(y), r, ch)

    def op_seq(self, y, x0, x1, r, steps):
        cells = [x for x in range(int(x0), int(x1) + 1) if self.rs(x, int(y))[0] == r]
        for x, ch in zip(cells, steps):
            self.put(x, int(y), r, ch)

    def op_vseq(self, x, y0, y1, r, steps):
        cells = [y for y in range(int(y0), int(y1) + 1) if self.rs(int(x), y)[0] == r]
        for y, ch in zip(cells, steps):
            self.put(int(x), y, r, ch)

    def op_fillr(self, x0, y0, x1, y1, step):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                r = self.rs(x, y)[0]
                if r in self.ramps:
                    self.set(x, y, r, int(step))

    def op_soft(self, x0, y0, x1, y1, r, step):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                if self.a[y, x] == O:
                    self.set(x, y, r, int(step))


# ---------------------------------------------------------------- tables and desks
# the farmhouse table, planks running across: cleared to scrubbed pale oak, the far lip lit,
# one seam between planks with the next plank's edge catching the light, a butt joint per
# plank at uneven places, long grain lines bending round two knots
TABLE_0 = """
on siding
fillr 1 9 30 33 5
row 9 1 siding 666666666666666666655
ink siding 6 1,10 1,14
ink siding 3 1,15 30,15
ink siding 3 1,22 30,22
ink siding 4 11,22 14,22
ink siding 3 1,29 30,29
ink siding 4 24,23 24,28
ink siding 4 2,11 4,11 7,12
ink siding 4 10,12 13,11 17,11
ink siding 4 21,13 27,13 29,12
ink siding 4 22,10 26,10
ink siding 4 10,18 15,18 18,19 23,19 28,19
ink siding 4 2,20 6,20
ink siding 4 12,20 16,21 20,21
ink siding 4 2,25 9,25 12,26 13,26
ink siding 4 19,26 22,26
ink siding 4 26,25 29,25
ink siding 4 3,27 7,27
ink siding 4 2,32 7,32 9,31 11,31
ink siding 4 15,32 22,32 25,31 29,31
p 6 13 siding 3
p 7 13 siding 3
p 5 13 siding 4
p 8 13 siding 4
p 6 14 siding 4
p 16 27 siding 3
p 17 27 siding 3
p 15 27 siding 4
p 18 27 siding 4
p 16 28 siding 4
p 15 26 siding 6
"""

# turn 1, planks running top to bottom: the same seams, butt joints, grain and knots
TABLE_1 = """
on siding
fillr 1 9 30 33 5
row 8 2 siding 66666636666663666666636666
ink siding 6 1,9 1,33
ink siding 3 8,9 8,33
ink siding 3 15,9 15,33
ink siding 4 15,20 15,22
ink siding 3 23,9 23,33
ink siding 6 9,9 9,26
ink siding 6 16,9 16,17
ink siding 6 24,9 24,30
ink siding 4 30,9 30,33
ink siding 4 9,12 14,12
ink siding 4 4,9 4,14 5,17
ink siding 4 3,23 3,28 4,32
ink siding 4 6,25 6,30
ink siding 4 12,14 12,20 11,22
ink siding 4 13,27 13,32
ink siding 4 18,10 18,15 19,19 19,25
ink siding 4 21,29 21,33
ink siding 4 26,19 26,24 27,28
ink siding 4 28,10 28,13
p 11 24 siding 3
p 11 25 siding 3
p 11 23 siding 4
p 11 26 siding 4
p 12 24 siding 4
p 27 10 siding 3
p 27 11 siding 3
p 26 10 siding 4
p 28 11 siding 4
p 26 9 siding 6
"""

# the desk top, planks across, grain kept off the paper and the ink pot; the paper's cast
# shadow laid on the top below and right of it, its right and bottom edges a step darker
DESK_0 = """
on siding
fillr 1 7 30 16 5
row 7 1 siding 6666666666666666666
ink siding 3 1,12 4,12
ink siding 3 16,12 30,12
row 13 16 siding 66666
ink siding 6 26,13 30,13
ink siding 4 1,10 3,10
ink siding 4 16,9 18,9
ink siding 4 26,9 30,9
ink siding 4 2,14 4,14
ink siding 4 17,14 23,14 26,15 30,15
ink siding 4 22,11 24,11
ink siding 3 28,7 28,11
p 29 8 siding 6
ink siding 3 16,8 16,16
ink siding 3 6,16 12,16
p 13 16 siding 4
on cream
ink cream 2 14,9 14,13
ink cream 2 6,14 11,14
"""

DESK_1 = """
on siding
fillr 1 4 12 34 5
ink siding 6 2,5 2,34
ink siding 3 8,4 8,34
ink siding 6 9,13 9,28
ink siding 4 4,26 4,30 5,33
ink siding 4 6,29 6,33
ink siding 4 11,14 11,15
ink siding 4 12,26 12,28
ink siding 4 4,6 4,8
ink siding 4 3,13 3,15
ink siding 3 9,29 12,29
p 10 30 siding 6
p 11 32 siding 3
p 12 32 siding 4
p 11 33 siding 4
ink siding 3 3,26 9,26
ink siding 4 11,16 11,25
on cream
ink cream 2 9,17 9,23
ink cream 2 3,24 7,24
"""

# ---------------------------------------------------------------- beds
# the pillows' dark cells made a soft sheet shadow; the quilt's stride hem replaced by a band
# of four patches (seams stitched by hand at uneven steps) and a few quilting stitches
HEM = [
    "444443" "1" "333332" "1" "44443" "1" "2221",
    "433332" "1" "322221" "1" "43332" "1" "2211",
    "433332" "0" "322221" "1" "43322" "0" "2211",
    "432232" "1" "322121" "1" "43332" "1" "2111",
    "433332" "0" "322221" "1" "43332" "0" "2111",
    "322221" "1" "211111" "1" "32221" "1" "1110",
    "211211" "0" "111011" "0" "21121" "0" "1100",
]

BED_0 = """
soft 4 16 27 19 cream 1
soft 4 20 27 20 cream 0
on fruit
""" + "".join(f"row {38 + i} 4 fruit {r}\n" for i, r in enumerate(HEM)) + """
p 18 26 fruit 1
p 21 26 fruit 1
p 23 27 fruit 1
p 26 26 fruit 1
p 6 32 fruit 1
p 9 32 fruit 1
p 13 31 fruit 1
p 21 31 fruit 1
p 24 31 fruit 1
p 8 26 fruit 3
p 19 29 fruit 3
on siding
ink siding 2 5,10 7,10
ink siding 3 19,11 21,11
"""

BED_1 = """
soft 1 16 27 20 cream 1
soft 1 21 27 21 cream 0
on fruit
""" + "".join(f"row {36 + i} 1 fruit {r[0] * 3 + r}\n"
              for i, r in enumerate(HEM[:4] + HEM[5:])) + """
p 18 27 fruit 1
p 21 27 fruit 1
p 23 28 fruit 1
p 26 27 fruit 1
p 6 33 fruit 1
p 9 33 fruit 1
p 13 32 fruit 1
p 21 32 fruit 1
p 24 32 fruit 1
p 8 27 fruit 3
p 19 30 fruit 3
row 12 1 siding 443333332333334443333333233322
row 13 1 siding 232222222122222322222212222211
row 14 1 siding 111111110111111111111101111111
row 45 1 siding 333333333233334333333333333222
row 46 1 siding 111111111111011111111111111111
"""

# ---------------------------------------------------------------- seats
# rush seats: the front rail's even twist replaced by strands at uneven steps, a few strands
# lit or dipped by hand in the concentric weave
RUSH_0 = """
row 24 4 thatch 44343443
p 6 20 thatch 5
p 9 19 thatch 5
p 7 22 thatch 2
"""
RUSH_1 = """
row 24 3 thatch 344343
p 4 20 thatch 5
p 6 21 thatch 2
"""
RUSH_2 = """
row 21 5 thatch 4434334
row 15 5 thatch 656543
row 16 5 thatch 434332
"""
OAK_0 = """
on siding
line -1 3,10 5,10
line 1 10,8 11,8
m knot-s 4 7
"""
OAK_1 = """
on siding
line -1 3,22 5,22
line 1 11,6 11,9
"""
OAK_2 = """
on siding
line -1 3,13 5,13
line 1 10,14 11,14
"""
STOOL = """
on siding
line -1 4,22 7,22
line 1 9,20 11,20
m knot-s 5 19
"""

# ---------------------------------------------------------------- flat pieces
# the reed mat: four strips of basket weave, the seed's diagonal flecks taken off and a few
# lit and dark reeds placed by hand
MAT_ROWS = [
    "5555455" "3" "6666676" "3" "5555555" "3" "667666",
    "6666666" "3" "5545555" "3" "6666666" "3" "555555",
    "5755555" "3" "6666666" "3" "5555455" "3" "666666",
    "6666766" "3" "5555555" "3" "6676666" "3" "555545",
    "5555555" "3" "6466666" "3" "5555575" "3" "666666",
    "6666666" "3" "5555755" "3" "6666666" "3" "545555",
    "5545555" "3" "6666666" "3" "5755555" "3" "666676",
    "6666666" "3" "5555555" "3" "6666646" "3" "555555",
    "5555575" "3" "6676666" "3" "5555555" "3" "646666",
    "6646666" "3" "5555555" "3" "6666666" "3" "555575",
    "5555555" "3" "6666666" "3" "5545555" "3" "666666",
    "6666676" "3" "5575555" "3" "6666666" "3" "555555",
]
MAT = "".join(f"row {2 + i} 1 thatch {r}\n" for i, r in enumerate(MAT_ROWS))

# the rag rug: each ring's braid laid strand by strand, a strand two to four pixels at
# uneven steps, the two rows of a ring out of step
RAG = """
seq 1 0 47 paint 43243324243243324324243
seq 2 0 47 paint 33224324432432243244324
seq 3 0 47 wool 432443243324432443243324
seq 4 0 47 wool 443243243324432432443243
seq 5 0 47 gold 2122112122121121221211
seq 6 0 47 gold 1121221121211212112122
seq 7 9 38 sage 321321332132113213321321
seq 8 9 38 sage 213221321132132213213213
seq 9 11 36 fruit 322132131321322131322132
seq 10 11 36 fruit 113213221321312132213211
seq 11 13 34 cream 331323213132132313213231
seq 12 13 34 cream 232132321321332132132321
seq 13 14 33 shoal 112313212312132113121
seq 14 14 33 shoal 332121321231213213231
seq 15 15 32 paint 443543354354435543544
seq 16 15 32 paint 345534534453453345345
seq 17 14 33 shoal 231213321213122131232
seq 18 14 33 shoal 121332121323121312112
seq 19 13 34 cream 312321323123312312323
seq 20 13 34 cream 213312131232131231321
seq 21 11 36 fruit 231312231223131231223113
seq 22 11 36 fruit 123132113212312231321232
seq 23 9 38 sage 312312133122312331212313
seq 24 9 38 sage 231231213312231123132312
seq 25 0 47 gold 1212211212112122112121
seq 26 0 47 gold 2112121221212112121212
seq 27 0 47 wool 342334243342433242342334
seq 28 0 47 wool 243342433423342433243423
seq 29 0 47 paint 42433242342432342243242
seq 30 0 47 paint 32443243324423424324432
"""

# the wool rug: the field's even weave dashes cleared and laid again by hand at uneven
# places, the border dots and the fringe tassels placed one by one
WOOL = """
on fruit
flat 8 4 55 43 2 1
dash -1 4 9-10 15-16 22-23 30-31 36-37 44-45 51-52
dash -1 6 12-13 26-27 40-41 49-50
dash -1 8 8-9 17-18 33-34 46-47 53-54
dash -1 10 11-12 19-20 28-29 38-39 47-48
dash -1 12 9-10 24-25 34-35 52-53
dash -1 14 13-14 27-28 42-43 49-50
dash -1 16 8-9 16-17 45-46 53-54
dash -1 18 11-12 19-20 41-42 50-51
dash -1 20 9-10 15-16 47-48 52-53
dash -1 22 12-13 18-19 44-45 50-51
dash -1 24 9-10 16-17 46-47 53-54
dash -1 26 11-12 18-19 44-45 50-51
dash -1 28 8-9 14-15 48-49 53-54
dash -1 30 11-12 20-21 42-43 49-50
dash -1 32 9-10 17-18 28-29 37-38 46-47 52-53
dash -1 34 12-13 24-25 32-33 40-41 50-51
dash -1 36 8-9 18-19 27-28 35-36 44-45 53-54
dash -1 38 11-12 21-22 30-31 41-42 48-49
dash -1 40 9-10 17-18 25-26 33-34 52-53
dash -1 42 13-14 22-23 31-32 39-40 46-47 51-52
seq 1 4 59 azure 21222212222122221222222122212222122222122221222212222212
seq 46 4 59 azure 22221222212222221222122222122221222212222122222122212222
vseq 0 0 47 cream 4344343432434443433434344
vseq 1 0 47 cream 3233232332223323232233233223232332322323323223232
vseq 2 0 47 cream 3233322332323322332332232
vseq 61 0 47 cream 3233232233223232333223232
vseq 62 0 47 cream 2323322323223233223232232332232232322332323223232
vseq 63 0 47 cream 3343343343433434434334343
"""

# ---------------------------------------------------------------- case pieces
CHEST = """
on siding
line 1 9,11 13,11
line -1 8,12 14,12 17,13 22,13
line -1 9,14 12,14
line -1 8,19 12,19
line -1 16,23 22,23 24,24
line -1 7,25 14,25 18,26 23,26
line -1 28,24 29,25
line 1 16,18 19,18
m knot 10 27
"""
WARDROBE = """
on thatch
line -1 9,16 9,20 10,23
line -1 11,29 11,33 10,37
line -1 22,16 22,19 23,23
line -1 21,30 21,34 22,37
m knot-s 8 32
m knot-s 23 20
line -1 5,6 12,6
line -1 18,8 24,8
line -1 6,44 13,44
line 1 20,44 24,44
"""
SHELF_TOP = """
on siding
line -1 8,6 15,6
line 1 3,7 7,7
line -1 20,5 26,5
line -1 18,7 21,7
"""
BOOKSHELF = SHELF_TOP + """
line -1 6,34 9,34
line -1 22,21 25,21
"""

# the hearth: the brick jambs and the slab laid course by course, each brick its own tone,
# the head joints at uneven places, the right jamb a step away from the light
HEARTH_L = ["55443", "54332", "43322", "11111", "54315", "43214", "33213", "11111",
            "51544", "41433", "31322", "11111", "54431", "44321", "33221", "11111",
            "55443", "54332"]
HEARTH_R = ["44143", "43132", "32121", "11111", "54433", "43322", "32211", "11111",
            "41443", "31332", "21221", "11111", "44313", "43212", "32211", "11111",
            "44314", "43213"]
SLAB = [
    "5555554" "1" "55554555554" "1" "5555554443",
    "5444443" "1" "54443444434" "1" "5444444332",
    "4343333" "1" "43333333322" "1" "4333233322",
    "2222222" "0" "22222222222" "0" "2222222211",
    "1111111" "0" "11111111111" "0" "1111111111",
]
HEARTH = "".join(f"row {23 + i} 1 wool {a}\nrow {23 + i} 26 wool {b}\n"
                 for i, (a, b) in enumerate(zip(HEARTH_L, HEARTH_R)))
HEARTH += "".join(f"row {42 + i} 1 wool {r}\n" for i, r in enumerate(SLAB))

POT = """
on crop
ink crop 4 10,22 10,24
p 11 27 crop 4
"""

LISTS = {
    "farmhouse-table-0": TABLE_0,
    "farmhouse-table-1": TABLE_1,
    "writing-desk-0": DESK_0,
    "writing-desk-1": DESK_1,
    "oak-bed-0": BED_0,
    "oak-bed-1": BED_1,
    "rush-chair-0": RUSH_0,
    "rush-chair-1": RUSH_1,
    "rush-chair-2": RUSH_2,
    "oak-chair-0": OAK_0,
    "oak-chair-1": OAK_1,
    "oak-chair-2": OAK_2,
    "wooden-stool-0": STOOL,
    "reed-mat-0": MAT,
    "reed-mat-1": None,
    "rag-rug-0": RAG,
    "rag-rug-1": None,
    "wool-rug-0": WOOL,
    "wool-rug-1": None,
    "clothes-chest-0": CHEST,
    "pine-wardrobe-0": WARDROBE,
    "oak-shelf-0": SHELF_TOP,
    "bookshelf-0": BOOKSHELF,
    "cottage-hearth-0": HEARTH,
    "cottage-hearth-0-lit": HEARTH,
    "pottery-plant-0": POT,
}
TURNED = {"reed-mat-1": ("reed-mat-0", lambda a: a.T[:, ::-1]),
          "rag-rug-1": ("rag-rug-0", lambda a: a.T),
          "wool-rug-1": ("wool-rug-0", lambda a: a.T[:, ::-1])}


def draw(name):
    if LISTS[name] is None:
        src, turn = TURNED[name]
        return turn(draw(src)).copy()
    pic = Pic(far_pic(name))
    pic.run(LISTS[name])
    if name.endswith("-lit"):
        lit, unlit = far_pic(name), far_pic(name[:-4])
        pic.a[lit != unlit] = lit[lit != unlit]
    return pic.a


def review(built):
    unlit, lit = fa2.room(built, False), fa2.room(built, True)
    names = [n for n in far.NAMES if not n.endswith("-lit")]
    half = (len(names) + 1) // 2
    rows = [[far.big(unlit, 3), far.big(lit, 3)]]
    for part in (names[:half], names[half:]):
        rows.append([far.big(far.floor_strip(built, part, 540), 3)])
    pad = 12
    W = max(sum(p.width + pad for p in r) + pad for r in rows)
    H = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(REVIEW_DIR, exist_ok=True)
    out.save(os.path.join(REVIEW_DIR, "fah-room.png"))
    names = [n for n in LISTS if not n.endswith("-lit")]
    before = {n: far_pic(n) for n in names}
    half = (len(names) + 1) // 2
    parts = (names[:half], names[half:])
    wid = max(sum(before[n].shape[1] + 4 for n in p) for p in parts) + 50
    ba = Image.new("RGBA", (wid * 3 + 24, 76 * 12 + 60), (50, 46, 44, 255))
    y = 12
    for p in parts:
        for src in (before, built):
            ba.alpha_composite(far.big(far.floor_strip(src, p, wid), 3), (12, y))
            y += 76 * 3 + 12
    ba.save(os.path.join(REVIEW_DIR, "fah-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fah-room.png"), "and fah-before-after.png")


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(LISTS)
    built = {}
    for n in names:
        a = draw(n)
        path = os.path.join(HERE, n + ".png")
        old = px.read_indexed(path)
        assert old.shape == a.shape, (n, old.shape, a.shape)
        px.write_indexed(a.astype(old.dtype), path)
        built[n] = a
    print("wrote", len(built))
    if "--view" in sys.argv:
        far.VIEW = VIEW
        far.view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in far.NAMES})


if __name__ == "__main__":
    main()
