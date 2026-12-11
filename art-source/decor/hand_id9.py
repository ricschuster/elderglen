"""ID9 (note 115): decor finish batch 5, the bird house, the two doghouses and the two cat trees.

The owner approved the ID1 shapes, ideas and heights: bird house 43 in a 16x48 cell (the tall
post), doghouse 26 and cat tree 31 in a 32x32 cell (both 28 wide, a 2x2 footprint); feet on the
bottom row. The dark doghouse and dark cat tree are the same grids in other materials: one GRID,
two KEYs. This pass finishes the five by hand to the IR15c7 style key and the ID3 to ID8 lessons,
in the IR16b1 method: one character per pixel in each GRID, each KEY maps a character to a
(ramp, step) of the home palette, '.' is index 0. Stills only.

Writes `art-source/decor/tall/<name>.png` for the five and pastes only their cells into
`art/placed/placed-decor-bird.png` and `art/placed/placed-decor-wide.png` (json unchanged).

    python3 art-source/decor/hand_id9.py [--review]

`--review` also renders `art-source/build/review/id9-batch5.png`: the c14 keg, the player and the
five at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite on
the game's ground shadow.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

dt, hk, px, rs = h3.dt, h3.hk, h3.px, h3.rs
PLACED = os.path.join(dt.ROOT, "art", "placed")
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id9-batch5.png")

OUT = {"O": ("timber", 0), "B": ("timber", 1)}  # outline; dark holes and doors

# The keg's honey wood (h5.WOOD's steps) and its dark variant on the grey brown `bark`.
HONEY = {"H": ("amber", 4), "4": ("hair", 5), "m": ("amber", 3), "3": ("amber", 2),
         "2": ("amber", 1)}
GREY_WOOD = {"H": ("bark", 5), "4": ("bark", 4), "m": ("bark", 3), "3": ("bark", 2),
             "2": ("bark", 1)}
# Clay tiles on the machines' tile ramp (`fruit`, draw_machines.TILE; ID9b: `roof` read pink),
# and the slate of the dark doghouse (`shingle`).
CLAY = {"T": ("fruit", 4), "K": ("fruit", 3), "k": ("fruit", 2), "x": ("fruit", 1),
        "z": ("fruit", 0)}
SLATE = {"T": ("shingle", 5), "K": ("shingle", 4), "k": ("shingle", 3), "x": ("shingle", 2),
         "z": ("shingle", 1)}
# Carpet: cream, and the dark variant's grey `wool` (the ID1 steps).
CREAM = {"C": ("cream", 4), "c": ("cream", 3), "e": ("cream", 2), "f": ("cream", 1)}
GREY_CARPET = {"C": ("wool", 4), "c": ("wool", 3), "e": ("wool", 2), "f": ("wool", 1)}
# ID9b: a sisal rope wrap on the cat tree posts, the same beige on both.
ROPE = {"S": ("thatch", 6), "s": ("thatch", 5), "u": ("thatch", 4)}
TOY = {"P": ("cloth", 5), "R": ("cloth", 4), "r": ("cloth", 3), "o": ("cloth", 2)}
# The bird house post: the cask's dark wood.
POST = {"E": ("hair", 5), "D": ("hair", 4), "d": ("hair", 3), "b": ("hair", 2), "n": ("hair", 1)}

BIRD = {**OUT, **CLAY, **HONEY, **POST}
DOG = {**OUT, **CLAY, **HONEY}
DARK_DOG = {**OUT, **SLATE, **GREY_WOOD}
CAT = {**OUT, **CREAM, **HONEY, **TOY, **ROPE}
DARK_CAT = {**OUT, **GREY_CARPET, **GREY_WOOD, **TOY, **ROPE}

BIRD_HOUSE = [  # 43 px in 16x48: a clay tile gable over a honey box, a round hole, a tall post
    ".......OO.......",  # 0 the ridge
    "......OTkO......",  # 1 lit slope left, shaded right
    ".....OTKkxO.....",  # 2
    "....OTKKkkxO....",  # 3
    "...OkkxkkxzxO...",  # 4 a course's lower edge, staggered joints
    "..OTKKTKkkkxxO..",  # 5
    ".OKKTKKkkxkxxxO.",  # 6 the eave flares out
    ".OkxkkxkxxzxzzO.",  # 7 the tile ends
    ".OOOOOOOOOOOOOO.",  # 8
    "...O33333322O...",  # 9 the eave's shadow on the box
    "...OH43H43m3O...",  # 10 three vertical boards (lit edge, mid, seam), the right in shade
    "...OH42OO2m3O...",  # 11 the round hole: dark corners round it off (ID9b)
    "...OH4OOOOm3O...",  # 12
    "...OH4OOOBm3O...",  # 13 the inner wall lit low right
    "...OH42OB2m3O...",  # 14
    "..OHHHHHHHH4mO..",  # 15 a lit sill under the hole, a pixel proud each side (ID9b)
    "...O23333322O...",  # 16 its shadow on the boards
    "...Om32m3232O...",  # 17 the boards' foot in shade
    "...OOOOOOOOOO...",  # 18
    "......OdnO......",  # 19 the post in the box's shadow
    "......ODbO......",  # 20
    "......OEbO......",  # 21 highlight clusters, lit left
    "......OEdO......",  # 22
    "......ODbO......",  # 23
    "......ODbO......",  # 24
    "......ODdO......",  # 25 grain
    "......ODbO......",  # 26
    "......OdnO......",  # 27 a knot
    "......ODbO......",  # 28
    "......OEbO......",  # 29
    "......ODbO......",  # 30
    "......ODbO......",  # 31
    "......ODdO......",  # 32
    "......ODbO......",  # 33
    "......OdbO......",  # 34
    "......ODbO......",  # 35
    "......ODbO......",  # 36
    "......OdbO......",  # 37
    "......OdnO......",  # 38 darker at the foot
    "......OdnO......",  # 39
    ".....OOdbOO.....",  # 40 the foot
    "....OEDDdbnO....",  # 41
    "....OOOOOOOO....",  # 42
]

DOGHOUSE = [  # 26 px, 28 wide: a clay (or slate) tile roof, side gable, plank walls, an arched door
    "......OOOOOOOOOOOOOOOOOOOO......",  # 0
    "......OTTTKTTKTTKTKKkKkxxO......",  # 1 the ridge cap
    ".....OTTTkTTKkKKKkKKKkkkxxO.....",  # 2 course 1, joints every 4
    ".....OkkkxkkkxkkkxkkxxxxzzO.....",  # 3 its lower edge
    "....OTKkTTTkKKKkKKKkKKkkxxxO....",  # 4 course 2, joints staggered
    "....OkkxkkkxkkkxkkkxkkxxzzzO....",  # 5
    "...OTKKkKKKkKKKkKKKkKkkkkxxxO...",  # 6 course 3
    "...OkkkxkkkxkkkxkkkxkkxxxzzzO...",  # 7
    "..OKKkKKKkKKKkKKKkKKkkkkkxxxxO..",  # 8 course 4
    "..OkxxxkxxxkxxxkxxxkxxxzzzzzzO..",  # 9 the tile ends at the eave
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOO..",  # 10
    "....O3333333333333333333222O....",  # 11 the eave's shadow on the wall
    "....OH4mHHH4H44444m4444m232O....",  # 12 plank 1, lit left; corner posts
    "....OH4m4444444444m444mm232O....",  # 13
    "....O44m333333HHHH333332232O....",  # 14 a seam; the door frame's lit head (ID9b)
    "....OH4mHmHH4HOOOOH4444m232O....",  # 15 plank 2, the arch's top inside its frame
    "....OH4m4m44HOOOOOOH44mm232O....",  # 16 the opening dark through, the outline merged
    "....O44m333HOOOOOOOOH332232O....",  # 17 a seam; lit jambs either side
    "....OH4mHH4HOOOOOOOOH4mm232O....",  # 18 plank 3
    "....OH4m444HOOOOOOOOH4mm232O....",  # 19
    "....O44m333HOOOOOOBOH332232O....",  # 20 a seam; the floor inside lit low right
    "....OH4mmH4HOOOOOBBOH44m232O....",  # 21 plank 4
    "....OH4mm44HOOOOBBBOH4mm232O....",  # 22
    "....O44m333HOOOBBBBOH332232O....",  # 23 a seam
    "....O322322HOmmmmmmOH222222O....",  # 24 the foot board in shade, a lit threshold
    "....OOOOOOOOOOOOOOOOOOOOOOOO....",  # 25
]

CAT_TREE = [  # 31 px, 28 wide: two thick carpet pads on posts, a toy, a cubby, a board
    "...OOOOOOOOOOOO.................",  # 0 rounded corners: soft carpet
    "..OCCcCCCcCCCCcO................",  # 1 the top pad, lit top, nap specks
    "..OCeCccCcecCceO................",  # 2 its face, light and dark nap (ID9b)
    "..OecefeecefeefO................",  # 3 its underside edge
    "...OOOOOOOOOOOO.................",  # 4
    "....O..O32O.....................",  # 5 the string; the post in the pad's shadow
    "....O..OH3O.....................",  # 6
    "....O..O43O.....................",  # 7
    "....O..O4mO.....................",  # 8
    "...OOO.O43O......OOOOOOOOOOOO...",  # 9 the toy
    "..OPRrOOSsO.....OCCcCCCCcCCccO..",  # 10 a sisal rope wrap (ID9b); the lower pad
    "..ORroOOsuO.....OCceCcCecCeeeO..",  # 11
    "...OOO.OSsO.....OefeeceefeeefO..",  # 12
    ".......OsuO......OOOOOOOOOOOO...",  # 13
    ".......OSsO..........O32O.......",  # 14
    ".......OsuO..........OH3O.......",  # 15
    ".......O4mO..........O43O.......",  # 16
    ".......O43O..........O43O.......",  # 17
    "..OOOOOOOOOOOOO......OSsO.......",  # 18 the cubby; the lower post's rope
    "..OCCCCcCCCCCcO......OsuO.......",  # 19 its lit top
    "..OcCccecccecfO......OSsO.......",  # 20 the front face, nap specks, shaded right
    "..OcCceOOOeceeO......OsuO.......",  # 21 the round hole
    "..OCccOOOOOceeO......OSsO.......",  # 22
    "..OcceOOOOBceeO......OsuO.......",  # 23 the inner wall lit low right
    "..OcCcOBBffceeO......O43O.......",  # 24 the carpet floor inside, lit
    "..OccceOffeceeO......O43O.......",  # 25
    "..OeeeeCCCeeefO......O32O.......",  # 26 the lit lip under the hole
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOO..",  # 27 the board
    "..OHH4H44444m44444444444m4m33O..",  # 28 its lit top, joints
    "..Om3333333333333333333322222O..",  # 29 its face
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOO..",  # 30
]

PIECES = {  # name: (grid, key, cell, sheet)
    "farmdecor-bird-house": (BIRD_HOUSE, BIRD, (16, 48), "placed-decor-bird"),
    "farmdecor-doghouse": (DOGHOUSE, DOG, (32, 32), "placed-decor-wide"),
    "farmdecor-dark-doghouse": (DOGHOUSE, DARK_DOG, (32, 32), "placed-decor-wide"),
    "farmdecor-cat-tree": (CAT_TREE, CAT, (32, 32), "placed-decor-wide"),
    "farmdecor-dark-cat-tree": (CAT_TREE, DARK_CAT, (32, 32), "placed-decor-wide"),
}


def build(rows, key, cell):
    """The grid, bottom aligned in its cell (feet on the bottom row)."""
    w, h = cell
    assert len(rows) <= h, len(rows)
    grid = ["." * w] * (h - len(rows)) + rows
    a = np.zeros((h, w), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == w, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


def paste(built):
    """Write only these cells into their sheets, in place, on the home palette."""
    pal = px.variant_palette("home")
    for sheet in sorted({p[3] for p in PIECES.values()}):
        png = os.path.join(PLACED, sheet + ".png")
        with open(os.path.join(PLACED, sheet + ".json")) as f:
            meta = json.load(f)
        cw, ch = meta["cell"]
        im = np.array(Image.open(png).convert("RGBA"))
        cols = im.shape[1] // cw
        for n, a in built.items():
            if PIECES[n][3] != sheet:
                continue
            k = meta["names"].index(n)
            x, y = (k % cols) * cw, (k // cols) * ch
            im[y:y + ch, x:x + cw] = px.to_rgba(a, pal)
        Image.fromarray(im, "RGBA").save(png, optimize=False)


def scene(ims, k, bg, tint, gap):
    """h3.scene for cells of any size: feet on one ground row, each on the game's ground shadow
    (the player, second, gets the figure shadow; the rest propShadow for their width)."""
    big = [im.resize((im.width * k, im.height * k), Image.NEAREST) for im in ims]
    out = Image.new("RGBA", (sum(b.width + gap for b in big) + gap, 50 * k + gap), bg)
    ground = out.height - 2 * k - gap // 2
    x = gap
    for i, (im, b) in enumerate(zip(ims, big)):
        size = rs.figure_size() if i == 1 else rs.prop_size(min(im.width, 28))
        rs.under(out, x + b.width // 2, ground, size, tint, k)
        out.alpha_composite(b, (x, ground - b.height))
        x += b.width + gap
    return out


def review(built):
    """The ID8 layout: keg, player and the five at 8x and 3x on a light floor, then 1x."""
    pal = px.variant_palette("home")
    keg = Image.fromarray(px.to_rgba(np.array(Image.open(hk.PNG)), pal), "RGBA")
    ims = [keg, hk.player()] + [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    rows = [[scene(ims, 8, light, "grass", 32)],
            [scene(ims, 3, light, "grass", 12)],
            [scene(ims, 1, grass, "grass", 6), scene(ims, 1, floor, "dirt", 6)]]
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


def main():
    built = {n: build(g, k, c) for n, (g, k, c, _s) in PIECES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(h3.TALL, n + ".png"))
    paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)


if __name__ == "__main__":
    main()
