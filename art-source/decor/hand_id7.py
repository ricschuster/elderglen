"""ID7 (note 115): decor finish batch 3, the eight chests, stills and paint layers.

ID7c (owner ruling 2026-12-10): upright boxes seen from above at an angle, the lid's top face
the upper part, the bands the full height, the lock in the middle of the front. Chest 20 tall and
14 wide, big chest 24 and 15 (a fuller rounded lid, small feet), open chest 24 and open big chest
28 (the same box, the lid raised up behind showing its inner face in shade, a dark inside); feet
on row 31 of a 16x32 cell. ID7e: the four stone chests have their own grids (a squared block,
cut slabs, rubble, a plinth on brass capped feet), so stone reads as stone when painted. This
pass finishes them by hand in the IR16b1 method: one character per pixel in each GRID, each KEY
maps a character to a (ramp, step) of the home palette, '.' is index 0.

Paint layers (owner ruling): players paint chests in 20 colours, the paint shows on the body only.
The body characters (`BODY`) are the lid and box surfaces, the open lid's inner face and the
back inner wall included;
everything else (outline, bands, lock, the dark inside) is trim. From the same grid, by character
class, each piece also gets:

- `<key>-paint.png`: the body in pale neutral greys (`PAINT`, one grey per body tone, so the
  still's light and shade survive the game's multiply tint), transparent elsewhere (RGBA).
- `<key>-trim.png`: the trim in its normal colours, transparent elsewhere (indexed, as the still).

Writes `art-source/decor/tall/<key>.png` and the two layers for the eight, and pastes only the
eight still cells into `art/placed/placed-decor-tall.png` (every other cell untouched).

ID7d to ID7f lid frames: for the chest and the big chest (wood and stone), six in-betweens from
the closed still to the open still (`LIDS`), each with its paint and trim layers, written as
`art-source/decor/tall/<key>-lid-<n>.png` (n 1 to 6, `<key>` the closed still's) plus `-paint`
and `-trim`. Not added to the sheet: that needs the sheet json and its test to grow, left to the
wiring package. In-between n plays `LID_MS[n - 1]`, the stills are held; closing plays them
backwards.

    python3 art-source/decor/hand_id7.py [--export] [--review]

`--export` (ID7g) writes `art/placed/placed-chest-frames.png` and `.json` (16x32 cells, 16 to a row, RGBA
because the paint layers are greys) and `src/content/chest-lid.json` (the in-between timing).

`--review` also renders `art-source/build/review/id7-chests.png`: the c14 keg, the player and the
eight at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite
on the game's ground shadow; then a 3x row of the wood chest and big chest painted in six colours
(paint multiplied by the colour, trim on top) beside the same six as a whole picture tint; then
a 3x row of the four open chests painted in the six colours; then a 3x row of the wood chest,
stone chest, big chest and big stone chest side by side in each of the six. It also renders
`art-source/build/review/id7-lid-frames.png` (every lid frame at 8x, one row per chest) and
`id7-lid.gif` (the four opening, held open, closing, held closed at real timing, beside the
player at 4x, and a row of the four painted blue, then the four painted white).
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "placed-machines", "redraw"))
import shapes_ir16w as w  # noqa: E402

dt, hk, px = h3.dt, h3.hk, h3.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id7-chests.png")
LID_GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "id7-lid.gif")
LID_PNG = os.path.join(dt.ROOT, "art-source", "build", "review", "id7-lid-frames.png")

# Body tones, light to dark. Paint takes these; every other character is trim.
BODY = "HLbsfgVmcp"
# The paint greys per body tone: lit near white, the form shadow a mid grey.
PAINT = {"H": 255, "L": 236, "b": 204, "s": 166, "f": 128, "g": 166, "V": 100,
         "m": 190, "c": 150, "p": 230}  # ID7e stone: slab seam, chip, pale fleck

# Trim shared by both materials: outline, dark iron bands, a brass lock, the dark inside.
TRIM = {
    "O": ("timber", 0),  # outline, the darkest value
    "Z": ("silver", 2),  # band, lit (ID7d: one step darker, dark iron as the reference)
    "A": ("silver", 1),  # band, base
    "K": ("silver", 0),  # band, in shade at the foot
    "Y": ("gold", 4),    # lock, the glint
    "y": ("gold", 3),    # lock, base brass
    "u": ("gold", 2),    # lock, shade
}

# A sturdy warm chest wood: `hair` 3 base, a red brown two steps below the keg's honey
# (`hair` 5), so it reads as a brown chest, not a barrel, and the brass lock pops.
WOOD = dict(TRIM, **{
    "H": ("amber", 3),   # highlight clusters
    "L": ("hair", 4),    # lit
    "b": ("hair", 3),    # base
    "s": ("hair", 2),    # shade
    "f": ("hair", 1),    # form shadow, the underside
    "g": ("hair", 2),    # a grain mark
    "V": ("hair", 1),    # the back inner wall, body: it takes the paint
    "B": ("trim", 1),    # the right inner wall, a step out of the void (trim)
    "X": ("trim", 0),    # the inside, a near black void (trim)
})

# ID7e: stone has its own grids and trim. Cool grey `wool` (the stone family): pale cut slabs on
# the lid, a darker rubble box, a dark plinth; brass corner caps and brass capped stubby feet,
# no iron bands. The seams, chips and flecks are body characters with their own paint greys, so
# the masonry survives every paint colour.
STONE = dict(TRIM, **{
    "H": ("wool", 5),    # highlight
    "L": ("wool", 4),    # the lit slabs
    "b": ("wool", 3),    # the rubble base, the slab's front
    "s": ("wool", 2),    # shade
    "f": ("wool", 1),    # form shadow, the plinth
    "g": ("wool", 3),
    "m": ("wool", 3),    # a slab seam (paint 190)
    "c": ("wool", 2),    # a chipped or dark speckled stone (paint 150)
    "p": ("wool", 4),    # a pale fleck (paint 230)
    "V": ("wool", 1),
    "B": ("wool", 0),
    "X": ("silver", 0),  # a cool near black void, not the wood's maroon
})

# 20 px, 14 wide: an upright box seen from above, the lid's top face the upper half,
# two iron bands the full height, the lock in the middle of the front, hung from the seam.
CHEST = [
    "...OOOOOOOOOO...",  # 12 the lid's far edge, rounded corners
    "..OZAHHLLLLZAO..",  # 13 the lid's top face, a highlight cluster top left
    ".OLZAHHLLLLZAsO.",  # 14
    ".OLZAHLLLLLZAsO.",  # 15
    ".OLZALLLLLLZAsO.",  # 16
    ".OLZALLLLLLZAsO.",  # 17
    ".OLZALLLLLbZAsO.",  # 18
    ".OLZALLLLbbZAsO.",  # 19
    ".ObZAbbbbbbZAsO.",  # 20
    ".ObAAbbbbbbAAfO.",  # 21 the lid's front
    ".OsAAssssssAAfO.",  # 22 curving under
    ".OOOOOOOOOOOOOO.",  # 23 the seam
    ".OsAAsYyyusAAfO.",  # 24 the box in the lid's shadow, the lock
    ".OLAAbyOOubAAfO.",  # 25 the keyhole
    ".OHAAbuuuubAAfO.",  # 26
    ".OHAAbbbbbbAAfO.",  # 27
    ".OLAAbbbggbAAfO.",  # 28 one grain mark
    ".OLAAbbbbbbAAfO.",  # 29
    ".OfKKffffffKKfO.",  # 30 the form shadow
    ".OOOOOOOOOOOOOO.",  # 31
]

# 24 px, 15 wide (one column right of centre): a fuller rounded lid, small feet.
BIG_CHEST = [
    ".....OOOOOOO....",  # 8 the fuller rounded lid's crown
    "...OOHHHLLLLOO..",  # 9
    "..OZAHHLLLLLZAO.",  # 10 the lid's top face, bands over it
    ".OLZAHLLLLLLZAsO",  # 11
    ".OLZALLLLLLLZAsO",  # 12
    ".OLZALLLLLLLZAsO",  # 13
    ".OLZALLLLLLLZAsO",  # 14
    ".OLZALLLLLLbZAsO",  # 15
    ".OLZALLLLLbbZAsO",  # 16
    ".ObZAbbbbbbbZAsO",  # 17
    ".ObAAbbbbbbbAAfO",  # 18 the lid's front
    ".OsAAsssssssAAfO",  # 19
    ".OOOOOOOOOOOOOOO",  # 20 the seam
    ".OsAAsYyyyusAAfO",  # 21 the lock
    ".OLAAbyyOyubAAfO",  # 22 the keyhole
    ".OHAAbuuOuubAAfO",  # 23
    ".OHAAbbbbbbbAAfO",  # 24
    ".OLAAbbbbbbbAAfO",  # 25
    ".OLAAbbbbggbAAfO",  # 26 one grain mark
    ".OLAAbbbbbbbAAfO",  # 27
    ".ObAAbbbbbbbAAfO",  # 28
    ".OfKKfffffffKKfO",  # 29 the form shadow
    ".OffOOOOOOOOOffO",  # 30 small feet at the corners
    "..OO.........OO.",  # 31
]

# 24 px: the chest's box with the lid raised up behind, a dark inside.
OPEN_CHEST = [
    "...OOOOOOOOOO...",  # 8 the raised lid's far edge
    "..OZAHHLLLLZAO..",  # 9 its rim, the band ends wrapping it
    ".OLbbbbbbbbbbsO.",  # 10 the lip's underside
    ".OLssssssssssfO.",  # 11 the lid's inner face, in shade, its lit left edge
    ".OLssssssssssfO.",  # 12
    ".OLssssssssssfO.",  # 13
    ".OLssssssssssfO.",  # 14
    ".OLffffffffffsO.",  # 15 darker toward the hinge
    ".ObffffffffffsO.",  # 16
    "..OAAffffffAAO..",  # 17 the hinge line, two iron hinges, the lid's corners cut in
    ".OLLLLLLLLLLLsO.",  # 18 the box's back rim, lit
    ".OLVVVVVVVVVVsO.",  # 19 the back inner wall, dark
    ".OLXXXXXXXXXBsO.",  # 20 the void, the right inner wall a step out of it
    ".OLXXXXXXXXXBsO.",  # 21
    ".OLXXXXXXXXXXsO.",  # 22
    ".OHZALLLLLLZAsO.",  # 23 the front rim's top edge, lit, the bands
    ".ObAAbYyyubAAfO.",  # 24 the box front as the closed chest's, the lock
    ".OLAAbyOOubAAfO.",  # 25
    ".OHAAbuuuubAAfO.",  # 26
    ".OHAAbbbbbbAAfO.",  # 27
    ".OLAAbbbggbAAfO.",  # 28
    ".OLAAbbbbbbAAfO.",  # 29
    ".OfKKffffffKKfO.",  # 30 the form shadow
    ".OOOOOOOOOOOOOO.",  # 31
]

# 28 px: the big chest's box with the dome raised up behind.
OPEN_BIG_CHEST = [
    ".....OOOOOOO....",  # 4 the raised dome's far edge
    "...OOHHLLLLLOO..",  # 5
    "..OZAHLLLLLLZAO.",  # 6 its rim, the band ends wrapping it
    ".OLbbbbbbbbbbbsO",  # 7 the lip's underside
    ".OLsssssssssssfO",  # 8 the lid's inner face, in shade
    ".OLsssssssssssfO",  # 9
    ".OLsssssssssssfO",  # 10
    ".OLsssssssssssfO",  # 11
    ".OLfffffffffffsO",  # 12 darker toward the hinge
    ".ObfffffffffffsO",  # 13
    "..OAAfffffffAAO.",  # 14 the hinge line
    ".OLLLLLLLLLLLLsO",  # 15 the box's back rim, lit
    ".OLVVVVVVVVVVVsO",  # 16 the back inner wall
    ".OLXXXXXXXXXXBsO",  # 17 the void, the right inner wall
    ".OLXXXXXXXXXXBsO",  # 18
    ".OLXXXXXXXXXXXsO",  # 19
    ".OHZALLLLLLLZAsO",  # 20 the front rim's top edge
    ".ObAAbYyyyubAAfO",  # 21 the box front as the closed big chest's, the lock
    ".OLAAbyyOyubAAfO",  # 22
    ".OHAAbuuOuubAAfO",  # 23
    ".OHAAbbbbbbbAAfO",  # 24
    ".OLAAbbbbbbbAAfO",  # 25
    ".OLAAbbbbggbAAfO",  # 26 the grain mark on the closed big chest's row (ID7d)
    ".OLAAbbbbbbbAAfO",  # 27
    ".ObAAbbbbbbbAAfO",  # 28
    ".OfKKfffffffKKfO",  # 29
    ".OffOOOOOOOOOffO",  # 30 small feet
    "..OO.........OO.",  # 31
]

# ID7e stone chest, 20 px, 14 wide: a squared block, flat top and square corners, straight
# sides. The lid is flat cut slabs with staggered seams and brass corner caps; the box is rough
# speckled rubble with the brass lock; a dark plinth at the foot on stubby brass capped feet.
STONE_CHEST = [
    ".OOOOOOOOOOOOOO.",  # 12 the flat top's far edge, square corners
    ".OYyHHLLLLLLyuO.",  # 13 brass corner caps
    ".OyHLLLLmLLLLuO.",  # 14 the far slabs, a seam
    ".OLLLLLLmLLLLsO.",  # 15
    ".OmmmmmmmmmmmsO.",  # 16 the seam across
    ".OLLLmLLLLLLLsO.",  # 17 the near slabs, the seam staggered
    ".OLLLmLLLLLcbsO.",  # 18 a chipped stone
    ".OLLLmLLLLbbbsO.",  # 19
    ".ObbbsbbbbbbbsO.",  # 20
    ".OyssssssssssuO.",  # 21 the slab's front, brass caps at the ends
    ".OffffffffffffO.",  # 22 under the slab
    ".OOOOOOOOOOOOOO.",  # 23 the seam
    ".OsscsYyyusscfO.",  # 24 the rubble box in the lid's shadow, the lock
    ".OLpbbyOOubcbfO.",  # 25 the keyhole
    ".OHbcbuuuubbpfO.",  # 26
    ".OLbbbpbbcbbbfO.",  # 27
    ".ObcbbbbpbbcbfO.",  # 28
    ".OffffffffffffO.",  # 29 the dark plinth
    ".OyuOOOOOOOOyuO.",  # 30 stubby feet, brass capped
    ".OOO........OOO.",  # 31
]

# 24 px, 15 wide: the big stone chest, the same block taller, a flat top (no dome).
BIG_STONE_CHEST = [
    ".OOOOOOOOOOOOOOO",  # 8 the flat top's far edge
    ".OYyHHLLLLLLLyuO",  # 9 brass corner caps
    ".OyHLLLLLmLLLLuO",  # 10 the far slabs
    ".OLLLLLLLmLLLLsO",  # 11
    ".OLLLLLLLmLLLLsO",  # 12
    ".OmmmmmmmmmmmmsO",  # 13 the seam across
    ".OLLLmLLLLLLLLsO",  # 14 the near slabs
    ".OLLLmLLLLLLcLsO",  # 15 a chipped stone
    ".OLLLmLLLLLLbbsO",  # 16
    ".ObbbsbbbbbbbbsO",  # 17
    ".OysssssssssssuO",  # 18 the slab's front, brass caps
    ".OfffffffffffffO",  # 19 under the slab
    ".OOOOOOOOOOOOOOO",  # 20 the seam
    ".OsscsYyyyuscsfO",  # 21 the lock
    ".OLpbbyyOyubcbfO",  # 22 the keyhole
    ".OHbcbuuOuubbpfO",  # 23
    ".OLbbbpbbbcbbbfO",  # 24 rubble
    ".ObcbbbbbpbbcbfO",  # 25
    ".OLbbpbcbbbbpbfO",  # 26
    ".ObbcbbbbpbcbbfO",  # 27
    ".OLbbbbcbbbbbpfO",  # 28
    ".OfffffffffffffO",  # 29 the dark plinth
    ".OyuOOOOOOOOOyuO",  # 30 stubby feet, brass capped
    ".OOO.........OOO",  # 31
]

# 24 px: the stone box with the slab raised up behind, its underside in shade with seams.
OPEN_STONE_CHEST = [
    ".OOOOOOOOOOOOOO.",  # 8 the raised slab's far edge
    ".OYyHHLLLLLLyuO.",  # 9 its rim, the brass caps
    ".OLbbbbbbbbbbsO.",  # 10 the lip
    ".OLssssfsssssfO.",  # 11 the underside in shade, a seam
    ".OLssssfsssssfO.",  # 12
    ".OLfffffffffffO.",  # 13 the seam across
    ".OLssfsssssssfO.",  # 14
    ".OLffffffffffsO.",  # 15 darker toward the hinge
    ".ObffffffffffsO.",  # 16
    ".OyuffffffffyuO.",  # 17 the hinge line, brass caps, square corners
    ".OLLLLLLLLLLLsO.",  # 18 the back rim
    ".OLVVVVVVVVVVsO.",  # 19 the back inner wall
    ".OLXXXXXXXXXBsO.",  # 20 the void
    ".OLXXXXXXXXXBsO.",  # 21
    ".OLXXXXXXXXXXsO.",  # 22
    ".OyHLLLLLLLLLuO.",  # 23 the front rim, lit, brass caps
    ".ObpbbYyyubcbfO.",  # 24 the box front lit, the lock
] + STONE_CHEST[13:]     # 25 to 31 as closed

# 28 px: the big stone box with the slab raised up behind.
OPEN_BIG_STONE_CHEST = [
    ".OOOOOOOOOOOOOOO",  # 4
    ".OYyHHLLLLLLLyuO",  # 5 the rim, brass caps
    ".OLbbbbbbbbbbbsO",  # 6 the lip
    ".OLsssssfsssssfO",  # 7 the underside in shade
    ".OLsssssfsssssfO",  # 8
    ".OLffffffffffffO",  # 9 the seam across
    ".OLssfssssssssfO",  # 10
    ".OLssfssssssssfO",  # 11
    ".OLfffffffffffsO",  # 12 darker toward the hinge
    ".ObfffffffffffsO",  # 13
    ".OyufffffffffyuO",  # 14 the hinge line
    ".OLLLLLLLLLLLLsO",  # 15 the back rim
    ".OLVVVVVVVVVVVsO",  # 16
    ".OLXXXXXXXXXXBsO",  # 17
    ".OLXXXXXXXXXXBsO",  # 18
    ".OLXXXXXXXXXXXsO",  # 19
    ".OyHLLLLLLLLLLuO",  # 20 the front rim
    ".ObpbbYyyyubcbfO",  # 21 the box front lit, the lock
] + BIG_STONE_CHEST[14:]  # 22 to 31 as closed

# ID7f lid opening frames (owner look on ID7e: one smooth swing, not two steps). Each in-between
# is built from the two stills' own rows by one plan shared by the four chests, so every measure
# moves one way only: the sprite top rises a row every other frame (never a dip), the lid's outer
# face (its lit top face, then the front band) shrinks, the inner face in shade grows from the
# hinge up, and the opening under the lid grows a row a frame (the front rim, then the void from
# the front, then the back wall, the back rim last). The edge-on moment is frame 6: the outer
# face is down to its lit front band, a rim strip over the shaded inner face. Swaps that change a
# row's kind are spread over the frames so nothing pops: the box's front row loses the lid's
# shadow in frame 3, the lid's lower edge turns into the hinge line in frame 4 (with the big
# chest's crown, which is drawn a little differently open).
# Per frame 0 to 7: the sprite top (small chests; the big ones 4 rows higher), the lid's outer
# face rows, the inner face rows and the opening rows.
SWING_TOP = [12, 11, 11, 10, 10, 9, 9, 8]
SWING_OPEN = [0, 1, 2, 3, 3, 4, 5, 6]
SWING_INNER = {"wood": [0, 1, 2, 3, 4, 5, 6, 7], "big stone": [0, 1, 2, 4, 5, 6, 7, 8]}
# (lit top face rows, front band rows kept) per in-between; the front band keeps its first rows.
SWING_OUTER = {"wood": [(6, 2), (4, 2), (3, 2), (2, 2), (1, 2), (0, 1)],
               "stone": [(5, 3), (4, 2), (3, 2), (2, 2), (1, 2), (0, 1)],
               "big stone": [(6, 3), (5, 2), (3, 2), (2, 2), (1, 2), (0, 1)]}
SHADE_FROM, HINGE_FROM = 3, 4  # the frame the box front is lit, the frame the hinge shows


def pick(rows, a):
    """`a` of the lit top face rows, evenly spaced, keeping the first and the last (one: the
    last, the face's darkest, as it turns from the light)."""
    if a <= 0:
        return []
    if a == 1:
        return [rows[-1]]
    return [rows[round(j * (len(rows) - 1) / (a - 1))] for j in range(a)]


def swing(closed, opened, head, lit, front, inner, fixed, outer_plan, big=False):
    """The six in-betweens from the stills. `head` rows of the lid's far edge (both stills), `lit`
    the closed top face (index range), `front` the closed front band rows in the order they are
    kept (the last dropped first), drawn in their own order, `inner` the open lip and inner
    face; the open still's rows after them are the hinge line, back rim, back wall, the void
    (three rows) and the front rim, then the box."""
    h = len(head)
    lit_rows = closed[lit[0]:lit[1]]
    edge = closed[max(front) + 1]                       # the lid's lower edge, the seam
    inner_rows = opened[h:h + inner]
    hinge, back = opened[h + inner], opened[h + inner + 1:h + inner + 6]   # back rim .. void
    rim = opened[h + inner + 6]
    c0, o0 = 32 - len(closed), 32 - len(opened)       # the stills' top rows
    shade_c, shade_o = closed[fixed - 1 - c0], opened[fixed - 1 - o0]
    box = closed[fixed - c0:]
    n_inner = SWING_INNER["big stone" if len(inner_rows) == 8 else "wood"]
    out = []
    for i in range(1, 7):
        a, t = outer_plan[i - 1]
        top = opened[:h] if big and i >= HINGE_FROM else head
        o = SWING_OPEN[i]
        opening = back[len(back) - (o - 1):] + [rim] if o > 1 else [rim]
        out.append(top + pick(lit_rows, a) + [closed[j] for j in sorted(front[:t])]
                   + inner_rows[len(inner_rows) - n_inner[i]:]
                   + [hinge if i >= HINGE_FROM else edge] + opening
                   + [shade_o if i >= SHADE_FROM else shade_c] + box)
    return out


CHEST_LID = swing(CHEST, OPEN_CHEST, CHEST[0:2], (2, 9), (9, 10), 7, 25, SWING_OUTER["wood"])
BIG_CHEST_LID = swing(BIG_CHEST, OPEN_BIG_CHEST, BIG_CHEST[0:3], (3, 10), (10, 11), 7, 22,
                      SWING_OUTER["wood"], big=True)
STONE_LID = swing(STONE_CHEST, OPEN_STONE_CHEST, STONE_CHEST[0:2], (2, 8), (9, 8, 10), 7, 25,
                  SWING_OUTER["stone"])
BIG_STONE_LID = swing(BIG_STONE_CHEST, OPEN_BIG_STONE_CHEST, BIG_STONE_CHEST[0:2], (2, 9),
                      (10, 9, 11), 8, 22, SWING_OUTER["big stone"])

# (closed key, open key, closed grid, in-betweens, open grid, the box's first fixed row)
LIDS = {
    "chest-chest": ("chest-open-chest", CHEST, CHEST_LID, OPEN_CHEST, 25),
    "chest-big-chest": ("chest-open-big-chest", BIG_CHEST, BIG_CHEST_LID, OPEN_BIG_CHEST, 22),
    "chest-stone-chest": ("chest-open-stone-chest", STONE_CHEST, STONE_LID, OPEN_STONE_CHEST,
                          25),
    "chest-big-stone-chest": ("chest-open-big-stone-chest", BIG_STONE_CHEST, BIG_STONE_LID,
                              OPEN_BIG_STONE_CHEST, 22),
}
# ID7f: six in-betweens eased in and out (longer first and last, shorter middle), the lid opens in
# 500 ms (ID7e: 510; GIF frames step in 10 ms); the stills held; closing plays them backwards.
LID_MS = [100, 80, 70, 70, 80, 100]

PIECES = {
    "chest-chest": (CHEST, WOOD),
    "chest-big-chest": (BIG_CHEST, WOOD),
    "chest-open-chest": (OPEN_CHEST, WOOD),
    "chest-open-big-chest": (OPEN_BIG_CHEST, WOOD),
    "chest-stone-chest": (STONE_CHEST, STONE),
    "chest-big-stone-chest": (BIG_STONE_CHEST, STONE),
    "chest-open-stone-chest": (OPEN_STONE_CHEST, STONE),
    "chest-open-big-stone-chest": (OPEN_BIG_STONE_CHEST, STONE),
}
HEIGHTS = {"chest-chest": 20, "chest-big-chest": 24, "chest-open-chest": 24,
           "chest-open-big-chest": 28}
PAINT_SAMPLES = [0xE05A5A, 0x58A0E8, 0x6CC860, 0xFFFFFF, 0x303038, 0xA07850]


def body_mask(rows):
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    return np.array([[ch in BODY for ch in row] for row in grid])


def layers(rows, still, key):
    """Paint (RGBA greys) and trim (indexed) from the same grid, by character class."""
    grey = dict(PAINT, g=PAINT["b"] if key["g"] == key["b"] else PAINT["g"])
    body = body_mask(rows)
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    paint = np.zeros((dt.H, dt.W, 4), np.uint8)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in BODY:
                paint[y, x] = (grey[ch],) * 3 + (255,)
    trim = np.where(body, 0, still).astype(np.uint8)
    p, t, s = paint[..., 3] > 0, trim > 0, still > 0
    assert not (p & t).any(), "paint and trim overlap"
    assert ((p | t) == s).all(), "paint and trim do not cover the still exactly"
    assert (trim[t] == still[t]).all(), "trim differs from the still"
    return paint, trim


def tinted(rgba, colour):
    """The game's multiply tint (Phaser setTint) on an RGBA sprite."""
    c = np.array([(colour >> 16) & 255, (colour >> 8) & 255, colour & 255], np.float32) / 255
    out = rgba.astype(np.float32)
    out[..., :3] *= c
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "RGBA")


def review(built, lay):
    pal = px.variant_palette("home")
    rgba = {n: px.to_rgba(a, pal) for n, a in built.items()}
    keg = Image.fromarray(px.to_rgba(np.array(Image.open(hk.PNG)), pal), "RGBA")
    ims = [keg, hk.player()] + [Image.fromarray(rgba[n], "RGBA") for n in built]
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    painted, whole = [keg, hk.player()], [keg, hk.player()]
    for n in ("chest-chest", "chest-big-chest"):
        paint, trim = lay[n]
        for c in PAINT_SAMPLES:
            im = tinted(paint, c)
            im.alpha_composite(Image.fromarray(px.to_rgba(trim, pal), "RGBA"))
            painted.append(im)
            whole.append(tinted(rgba[n], c))
    opened = [keg, hk.player()]
    for n in ("chest-open-chest", "chest-open-big-chest", "chest-open-stone-chest",
              "chest-open-big-stone-chest"):
        paint, trim = lay[n]
        for c in PAINT_SAMPLES:
            im = tinted(paint, c)
            im.alpha_composite(Image.fromarray(px.to_rgba(trim, pal), "RGBA"))
            opened.append(im)
    pair = [keg, hk.player()]
    for c in PAINT_SAMPLES:
        for n in ("chest-chest", "chest-stone-chest", "chest-big-chest", "chest-big-stone-chest"):
            pair.append(paint_trim(lay[n], c, pal))
    rows = [[h3.scene(ims, 8, light, "grass", 32)],
            [h3.scene(ims, 3, light, "grass", 12)],
            [h3.scene(ims, 1, grass, "grass", 6), h3.scene(ims, 1, floor, "dirt", 6)],
            [h3.scene(painted, 3, light, "grass", 12), h3.scene(whole, 3, light, "grass", 12)],
            [h3.scene(opened, 3, light, "grass", 12)],
            [h3.scene(pair, 3, light, "grass", 12)]]
    pad = 16
    w = max(sum(p.width + pad for p in r) + pad for r in rows)
    h = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def lid_frames(n, built, key):
    """The closed still, the in-betweens and the open still, with their paint and trim layers.
    Asserts frame 0 and the last are the stills exactly and the box below the seam never moves."""
    opened, closed_g, mids, open_g, fixed = LIDS[n]
    grids = [closed_g] + mids + [open_g]
    fr = [h3.build(g, key) for g in grids]
    assert (fr[0] == built[n]).all() and (fr[-1] == built[opened]).all(), n
    tops = [dt.H - len(g) for g in grids]
    # ID7f: one smooth swing: the top only rises, a row at most, and no row held over 3 frames.
    assert tops == [t - SWING_TOP[0] + tops[0] for t in SWING_TOP], (n, tops)
    assert all(0 <= a - b <= 1 for a, b in zip(tops, tops[1:])), (n, tops)
    assert all(len({tops[i], tops[i + 1], tops[i + 2]}) > 1 for i in range(len(tops) - 2)), tops
    for name, col in swing_measures(n, grids).items():
        d = [b - a for a, b in zip(col, col[1:])]
        assert all(x >= 0 for x in d) or all(x <= 0 for x in d), (n, name, col)
        assert max(abs(x) for x in d) <= 2, (n, name, col)
    assert all((a != b).any() for a, b in zip(fr, fr[1:])), (n, "two frames the same")
    for i, a in enumerate(fr):
        assert (a[fixed:] == fr[0][fixed:]).all(), (n, i, "the box moved")
        r = a[fixed - 1]
        assert (r == fr[0][fixed - 1]).all() or (r == fr[-1][fixed - 1]).all(), (n, i)
    return fr, [layers(g, a, key) for g, a in zip(grids, fr)], tops


def swing_measures(n, grids):
    """Per frame, classified by the stills' own rows above the box: the sprite top, the lid's
    outer face rows (the closed lid's), the inner face rows (the open lid's), the opening rows
    (the front rim, void, back wall and back rim) and the dark rows among them."""
    opened, closed_g, _, open_g, fixed = LIDS[n]
    c0, o0 = 32 - len(closed_g), 32 - len(open_g)
    h = 3 if n == "chest-big-chest" else 2
    k = fixed - 8 - o0 - h                       # the open lid's lip and inner face rows
    outer = set(closed_g[h:fixed - 2 - c0])
    inner = set(open_g[h:h + k])
    opening = set(open_g[h + k + 1:fixed - 1 - o0])
    assert not (outer & inner or outer & opening or inner & opening), n
    m = {"top": [], "outer": [], "inner": [], "opening": [], "dark": []}
    for g in grids:
        lid = g[:len(g) - (32 - fixed) - 1]
        m["top"].append(32 - len(g))
        m["outer"].append(sum(r in outer for r in lid))
        m["inner"].append(sum(r in inner for r in lid))
        m["opening"].append(sum(r in opening for r in lid))
        m["dark"].append(sum(r in opening and ("X" in r or "V" in r) for r in lid))
    return m


def lid_sequence():
    """(frame index, ms): closed held, opening, open held, closing (the same frames backwards)."""
    k = len(CHEST_LID) + 1
    mids = list(range(1, k))
    return ([(0, 800)] + [(i, LID_MS[i - 1]) for i in mids] + [(k, 800)]
            + [(i, LID_MS[i - 1]) for i in reversed(mids)])


def paint_trim(lay, colour, pal):
    paint, trim = lay
    im = tinted(paint, colour)
    im.alpha_composite(Image.fromarray(px.to_rgba(trim, pal), "RGBA"))
    return im


def lid_review(lids, lid_lay):
    pal = px.variant_palette("home")
    k, gap = 8, 16
    light = (224, 218, 200, 255)
    per = max(len(f) for f in lids.values())
    out = Image.new("RGBA", (gap + per * (dt.W * k + gap), gap + len(lids) * (dt.H * k + gap)),
                    (60, 60, 60, 255))
    for r, fr in enumerate(lids.values()):
        for i, a in enumerate(fr):
            x, y = gap + i * (dt.W * k + gap), gap + r * (dt.H * k + gap)
            out.paste(Image.new("RGBA", (dt.W * k, dt.H * k), light), (x, y))
            im = Image.fromarray(px.to_rgba(a, pal), "RGBA")
            out.alpha_composite(im.resize((dt.W * k, dt.H * k), Image.NEAREST), (x, y))
    out.save(LID_PNG)
    # The GIF: the four at 4x beside the player, then the wood chest and big chest painted.
    k = 4
    rows = [[(n, None) for n in lids],
            [(n, c) for c in (0x58A0E8, 0xFFFFFF) for n in lids]]
    frames, durs = [], []
    for i, ms in lid_sequence():
        strips = []
        for row in rows:
            ims = [hk.player()]
            for n, c in row:
                a = lids[n][i]
                ims.append(Image.fromarray(px.to_rgba(a, pal), "RGBA") if c is None
                           else paint_trim(lid_lay[n][i], c, pal))
            strips.append(h3.scene(ims, k, light, "grass", 8 * k))
        im = Image.new("RGBA", (max(s.width for s in strips), sum(s.height for s in strips)),
                       light)
        y = 0
        for st in strips:
            im.alpha_composite(st, (0, y))
            y += st.height
        w.add_frame(frames, durs, im, ms)
    w.save_gif(frames, durs, LID_GIF)


CHEST_SHEET = os.path.join(dt.ROOT, "art", "placed", "placed-chest-frames")
CHEST_LID_JSON = os.path.join(dt.ROOT, "src", "content", "chest-lid.json")


def export(built, lay, lids, lid_lay):
    """ID7g: the lid frames and the paint and trim layers of the four closed chests, one sheet."""
    pal = px.variant_palette("home")
    cells, names = [], []

    def add(name, paint, trim):
        cells.append(px.to_rgba(trim, pal))
        names.append(f"{name}-trim")
        cells.append(paint)
        names.append(f"{name}-paint")

    for n in LIDS:
        cid = n.replace("chest-", "", 1)
        opened = LIDS[n][0]
        for i in range(1, len(lids[n]) - 1):
            cells.append(px.to_rgba(lids[n][i], pal))
            names.append(f"chest-lid-{cid}-{i}")
            add(f"chest-lid-{cid}-{i}", *lid_lay[n][i])
        add(n, *lay[n])
        add(opened, *lay[opened])
    cols = 16
    rows = -(-len(cells) // cols)
    sheet = np.zeros((rows * dt.H, cols * dt.W, 4), np.uint8)
    for k, c in enumerate(cells):
        x, y = (k % cols) * dt.W, (k // cols) * dt.H
        sheet[y:y + dt.H, x:x + dt.W] = c
    Image.fromarray(sheet, "RGBA").save(CHEST_SHEET + ".png", optimize=False)
    with open(CHEST_SHEET + ".json", "w") as f:
        json.dump({"cell": [dt.W, dt.H], "names": names}, f, indent=2)
        f.write("\n")
    with open(CHEST_LID_JSON, "w") as f:
        json.dump({"ms": LID_MS}, f)
        f.write("\n")
    print("exported", len(names), "chest cells")


def main():
    built, lay = {}, {}
    for n, (g, k) in PIECES.items():
        assert len(g) == HEIGHTS[n.replace("stone-", "")], n
        built[n] = h3.build(g, k)
        lay[n] = layers(g, built[n], k)
    for n, a in built.items():
        px.write_indexed(a, os.path.join(h3.TALL, n + ".png"))
        Image.fromarray(lay[n][0], "RGBA").save(os.path.join(h3.TALL, n + "-paint.png"))
        px.write_indexed(lay[n][1], os.path.join(h3.TALL, n + "-trim.png"))
    h3.paste(built)
    print("wrote and pasted", len(built), "chests with paint and trim layers")
    lids, lid_lay = {}, {}
    for n in LIDS:
        key = PIECES[n][1]
        lids[n], lid_lay[n], tops = lid_frames(n, built, key)
        for name, col in swing_measures(n, [LIDS[n][1]] + LIDS[n][2] + [LIDS[n][3]]).items():
            print(f"  {n:22} {name:8}", " ".join(f"{v:2}" for v in col))
        for i in range(1, len(lids[n]) - 1):
            base = os.path.join(h3.TALL, f"{n}-lid-{i}")
            px.write_indexed(lids[n][i], base + ".png")
            Image.fromarray(lid_lay[n][i][0], "RGBA").save(base + "-paint.png")
            px.write_indexed(lid_lay[n][i][1], base + "-trim.png")
    print("wrote", sum(len(f) - 2 for f in lids.values()), "lid frames with paint and trim")
    if "--export" in sys.argv:
        export(built, lay, lids, lid_lay)
    if "--review" in sys.argv:
        lid_review(lids, lid_lay)
        print("review", LID_PNG)
        print("review", LID_GIF)
        review(built, lay)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()
