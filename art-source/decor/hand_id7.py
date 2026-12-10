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

ID7d and ID7e lid frames: for the chest and the big chest (wood and stone), six in-betweens from
the closed still to the open still (`LIDS`), each with its paint and trim layers, written as
`art-source/decor/tall/<key>-lid-<n>.png` (n 1 to 6, `<key>` the closed still's) plus `-paint`
and `-trim`. Not added to the sheet: that needs the sheet json and its test to grow, left to the
wiring package. Each in-between plays `LID_MS`, the stills are held; closing plays them backwards.

    python3 art-source/decor/hand_id7.py [--review]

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

# ID7d lid opening frames: the in-betweens from the closed still (frame 0) to the open still
# (the last frame). The lid lifts at the front (a dark slit grows over the box's lit front rim),
# its top face shortens as it tilts back, then it passes upright and shows its inner face in
# shade, one row short of the open still. The box below the seam never moves: its rows are the
# closed still's (the row under the seam keeps the lid's shadow while the lid is low). Each
# frame is a whole grid, feet on row 31; the tails are the stills' own rows.
CHEST_LID = [
    [   # 1, 21 px: the front lifts, a one row slit
        "...OOOOOOOOOO...",  # 11 the lid's far edge, one row up
        "..OZAHHLLLLZAO..",  # 12
        ".OLZAHHLLLLZAsO.",  # 13 the top face, one row shorter
        ".OLZAHLLLLLZAsO.",  # 14
        ".OLZALLLLLLZAsO.",  # 15
        ".OLZALLLLLbZAsO.",  # 16
        ".OLZALLLLbbZAsO.",  # 17
        ".ObZAbbbbbbZAsO.",  # 18
        ".ObAAbbbbbbAAfO.",  # 19 the lid's front
        ".OsAAssssssAAfO.",  # 20
        ".OOOOOOOOOOOOOO.",  # 21 the lid's lower edge
        ".OLXXXXXXXXXXsO.",  # 22 the slit, the dark inside
        ".OHZALLLLLLZAsO.",  # 23 the box's front rim, lit, as the open still
    ] + CHEST[12:],          # 24 to 31, the box as closed
    [   # 2, 22 px: tilted back, the top face short, the inside showing
        "...OOOOOOOOOO...",  # 10
        "..OZAHHLLLLZAO..",  # 11
        ".OLZAHLLLLLZAsO.",  # 12 the top face, four rows
        ".OLZALLLLLbZAsO.",  # 13
        ".OLZALLLLbbZAsO.",  # 14
        ".ObZAbbbbbbZAsO.",  # 15
        ".OsAAssssssAAfO.",  # 16 the lid's front, one row
        ".OOOOOOOOOOOOOO.",  # 17 the lid's lower edge, at the hinge line's height
        ".OLVVVVVVVVVVsO.",  # 18 the back inner wall under the lid
        ".OLXXXXXXXXXBsO.",  # 19 the void, the right inner wall
        ".OLXXXXXXXXXBsO.",  # 20
        ".OLXXXXXXXXXXsO.",  # 21
        ".OLXXXXXXXXXXsO.",  # 22
    ] + OPEN_CHEST[15:],     # 23 to 31 as the open still
    [   # 3 (ID7e), 21 px: nearly upright, the top face two rows, the apron facing up
        "...OOOOOOOOOO...",  # 11
        "..OZAHHLLLLZAO..",  # 12
        ".OLZALLLLbbZAsO.",  # 13 the top face, two rows
        ".ObZAbbbbbbZAsO.",  # 14
        ".OsAAssssssAAfO.",  # 15 the lid's front
        ".OOOOOOOOOOOOOO.",  # 16 the lid's lower edge
    ] + OPEN_CHEST[9:],      # 17 to 31 as the open still (hinge, back rim)
    [   # 4 (ID7e), 19 px: edge-on, the lid swings through pointing at the viewer: only its
        # lit rim and the apron, no face, the box's back rim showing
        "...OOOOOOOOOO...",  # 13
        "..OZAHHLLLLZAO..",  # 14 the rim
        ".OsAAssssssAAfO.",  # 15 the apron
        ".OOOOOOOOOOOOOO.",  # 16
    ] + OPEN_CHEST[9:],      # 17 to 31
    # 5 (ID7e), 21 px: past upright, the inner face one row; 11 to 31
    OPEN_CHEST[0:4] + OPEN_CHEST[7:],
    [   # 6, 23 px: past upright, the inner face showing, one row short of open
        "...OOOOOOOOOO...",  # 9
        "..OZAHHLLLLZAO..",  # 10 the rim, the band ends wrapping it
        ".OLbbbbbbbbbbsO.",  # 11 the lip's underside
        ".OLssssssssssfO.",  # 12 the inner face, three rows (open: four)
        ".OLssssssssssfO.",  # 13
        ".OLssssssssssfO.",  # 14
    ] + OPEN_CHEST[7:],      # 15 to 31 as the open still
]

BIG_CHEST_LID = [
    [   # 1, 25 px
        ".....OOOOOOO....",  # 7
        "...OOHHHLLLLOO..",  # 8
        "..OZAHHLLLLLZAO.",  # 9
        ".OLZAHLLLLLLZAsO",  # 10 the top face, one row shorter
        ".OLZALLLLLLLZAsO",  # 11
        ".OLZALLLLLLLZAsO",  # 12
        ".OLZALLLLLLbZAsO",  # 13
        ".OLZALLLLLbbZAsO",  # 14
        ".ObZAbbbbbbbZAsO",  # 15
        ".ObAAbbbbbbbAAfO",  # 16 the lid's front
        ".OsAAsssssssAAfO",  # 17
        ".OOOOOOOOOOOOOOO",  # 18 the lid's lower edge
        ".OLXXXXXXXXXXXsO",  # 19 the slit
        ".OHZALLLLLLLZAsO",  # 20 the front rim
    ] + BIG_CHEST[13:],      # 21 to 31, the box as closed
    [   # 2, 26 px
        ".....OOOOOOO....",  # 6
        "...OOHHHLLLLOO..",  # 7
        "..OZAHHLLLLLZAO.",  # 8
        ".OLZAHLLLLLLZAsO",  # 9 the top face, four rows
        ".OLZALLLLLLbZAsO",  # 10
        ".OLZALLLLLbbZAsO",  # 11
        ".ObZAbbbbbbbZAsO",  # 12
        ".OsAAsssssssAAfO",  # 13 the lid's front, one row
        ".OOOOOOOOOOOOOOO",  # 14 the lid's lower edge
        ".OLVVVVVVVVVVVsO",  # 15 the back inner wall
        ".OLXXXXXXXXXXBsO",  # 16 the void
        ".OLXXXXXXXXXXBsO",  # 17
        ".OLXXXXXXXXXXXsO",  # 18
        ".OLXXXXXXXXXXXsO",  # 19
    ] + OPEN_BIG_CHEST[16:],  # 20 to 31 as the open still
    [   # 3 (ID7e), 25 px: nearly upright, the top face two rows
        ".....OOOOOOO....",  # 7
        "...OOHHHLLLLOO..",  # 8
        "..OZAHHLLLLLZAO.",  # 9
        ".OLZALLLLLbbZAsO",  # 10 the top face, two rows
        ".ObZAbbbbbbbZAsO",  # 11
        ".OsAAsssssssAAfO",  # 12 the lid's front
        ".OOOOOOOOOOOOOOO",  # 13 the lid's lower edge
    ] + OPEN_BIG_CHEST[10:],  # 14 to 31 as the open still
    [   # 4 (ID7e), 23 px: edge-on, the dome's crown and rim over the apron
        ".....OOOOOOO....",  # 9
        "...OOHHHLLLLOO..",  # 10
        "..OZAHHLLLLLZAO.",  # 11 the rim
        ".OsAAsssssssAAfO",  # 12 the apron
        ".OOOOOOOOOOOOOOO",  # 13
    ] + OPEN_BIG_CHEST[10:],  # 14 to 31
    # 5 (ID7e), 25 px: past upright, the inner face one row; 7 to 31
    OPEN_BIG_CHEST[0:5] + OPEN_BIG_CHEST[8:],
    [   # 6, 27 px
        ".....OOOOOOO....",  # 5
        "...OOHHLLLLLOO..",  # 6
        "..OZAHLLLLLLZAO.",  # 7 the rim
        ".OLbbbbbbbbbbbsO",  # 8 the lip's underside
        ".OLsssssssssssfO",  # 9 the inner face, three rows (open: four)
        ".OLsssssssssssfO",  # 10
        ".OLsssssssssssfO",  # 11
    ] + OPEN_BIG_CHEST[8:],  # 12 to 31 as the open still
]

# ID7e stone lid frames, on the stone grids: the flat slab lifts, tilts, passes edge-on and
# shows its shaded underside. Closed rows by index (row - 12, big row - 8), open (row - 8, big
# row - 4).
EDGE = ".OOOOOOOOOOOOOO."
BIG_EDGE = ".OOOOOOOOOOOOOOO"
STONE_LID = [
    # 1, 21 px: the front lifts, the near slab one row shorter, a one row slit
    [STONE_CHEST[i] for i in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10)]
    + [EDGE, ".OLXXXXXXXXXXsO.", OPEN_STONE_CHEST[15]] + STONE_CHEST[12:],
    # 2, 22 px: tilted back, the slabs short, the back wall and the void under it
    [STONE_CHEST[i] for i in (0, 1, 2, 4, 6, 8, 9)]
    + [EDGE, ".OLVVVVVVVVVVsO.",
       ".OLXXXXXXXXXBsO.", ".OLXXXXXXXXXBsO.", ".OLXXXXXXXXXXsO.", ".OLXXXXXXXXXXsO."]
    + OPEN_STONE_CHEST[15:],
    # 3, 21 px: nearly upright, the slab two rows and its front
    [STONE_CHEST[i] for i in (0, 1, 7, 8, 9)] + [EDGE] + OPEN_STONE_CHEST[9:],
    # 4, 19 px: edge-on, the rim with its caps and the slab's front only
    [STONE_CHEST[i] for i in (0, 1, 9)] + [EDGE] + OPEN_STONE_CHEST[9:],
    # 5, 21 px: past upright, the underside one row
    OPEN_STONE_CHEST[0:4] + OPEN_STONE_CHEST[7:],
    # 6, 23 px: the underside three rows (open: five)
    OPEN_STONE_CHEST[0:4] + [OPEN_STONE_CHEST[i] for i in (5, 6)] + OPEN_STONE_CHEST[7:],
]

BIG_STONE_LID = [
    # 1, 25 px
    [BIG_STONE_CHEST[i] for i in (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11)]
    + [BIG_EDGE, ".OLXXXXXXXXXXXsO", OPEN_BIG_STONE_CHEST[16]] + BIG_STONE_CHEST[13:],
    # 2, 26 px
    [BIG_STONE_CHEST[i] for i in (0, 1, 2, 5, 8, 9, 10, 11)]
    + [BIG_EDGE, ".OLVVVVVVVVVVVsO", ".OLXXXXXXXXXXBsO", ".OLXXXXXXXXXXBsO",
       ".OLXXXXXXXXXXXsO", ".OLXXXXXXXXXXXsO"] + OPEN_BIG_STONE_CHEST[16:],
    # 3, 25 px
    [BIG_STONE_CHEST[i] for i in (0, 1, 8, 9, 10, 11)] + [BIG_EDGE] + OPEN_BIG_STONE_CHEST[10:],
    # 4, 22 px: edge-on
    [BIG_STONE_CHEST[i] for i in (0, 1, 10)] + [BIG_EDGE] + OPEN_BIG_STONE_CHEST[10:],
    # 5, 25 px
    OPEN_BIG_STONE_CHEST[0:4] + [OPEN_BIG_STONE_CHEST[6]] + OPEN_BIG_STONE_CHEST[8:],
    # 6, 27 px
    OPEN_BIG_STONE_CHEST[0:4] + [OPEN_BIG_STONE_CHEST[i] for i in (5, 6, 7)]
    + OPEN_BIG_STONE_CHEST[8:],
]

# (closed key, open key, closed grid, in-betweens, open grid, the box's first fixed row)
LIDS = {
    "chest-chest": ("chest-open-chest", CHEST, CHEST_LID, OPEN_CHEST, 25),
    "chest-big-chest": ("chest-open-big-chest", BIG_CHEST, BIG_CHEST_LID, OPEN_BIG_CHEST, 22),
    "chest-stone-chest": ("chest-open-stone-chest", STONE_CHEST, STONE_LID, OPEN_STONE_CHEST,
                          25),
    "chest-big-stone-chest": ("chest-open-big-stone-chest", BIG_STONE_CHEST, BIG_STONE_LID,
                              OPEN_BIG_STONE_CHEST, 22),
}
# ID7e: six in-betweens of 85 ms, the lid opens in 510 ms; the stills held; closing plays them
# backwards.
LID_MS = 85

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
    # ID7e: the lid swings, so its top dips at the edge-on frame; steps stay small.
    assert all(abs(a - b) <= 3 for a, b in zip(tops, tops[1:])), (n, tops)
    assert all((a != b).any() for a, b in zip(fr, fr[1:])), (n, "two frames the same")
    for i, a in enumerate(fr):
        assert (a[fixed:] == fr[0][fixed:]).all(), (n, i, "the box moved")
        r = a[fixed - 1]
        assert (r == fr[0][fixed - 1]).all() or (r == fr[-1][fixed - 1]).all(), (n, i)
    return fr, [layers(g, a, key) for g, a in zip(grids, fr)], tops


def lid_sequence():
    """(frame index, ms): closed held, opening, open held, closing (the same frames backwards)."""
    k = len(CHEST_LID) + 1
    mids = list(range(1, k))
    return ([(0, 800)] + [(i, LID_MS) for i in mids] + [(k, 800)]
            + [(i, LID_MS) for i in reversed(mids)])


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
        print(n, "tops", tops)
        for i in range(1, len(lids[n]) - 1):
            base = os.path.join(h3.TALL, f"{n}-lid-{i}")
            px.write_indexed(lids[n][i], base + ".png")
            Image.fromarray(lid_lay[n][i][0], "RGBA").save(base + "-paint.png")
            px.write_indexed(lid_lay[n][i][1], base + "-trim.png")
    print("wrote", sum(len(f) - 2 for f in lids.values()), "lid frames with paint and trim")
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
