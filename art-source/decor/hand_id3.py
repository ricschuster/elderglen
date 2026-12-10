"""ID3 (note 115): decor finish batch 1, the fire pieces, finished to the c14 keg key.

The owner approved the ID1 shapes, ideas and heights: torch 11, campfire 12 (low and wide), wood
brazier 24 (a deeper bowl, an iron hoop, on a post), stone brazier 24; feet on row 31 of a 16x32
cell. This pass finishes the four by hand to the IR15c7 style key and the c14 lessons, in the
IR16b1 method: one character per pixel in each GRID, each piece's KEY maps a character to a
(ramp, step) of the home palette, '.' is index 0. The fire has real flame shapes (tongues, a
bright core low in the middle, warm outer tones) and is a static still.

Writes `art-source/decor/tall/light-<name>.png` for the four and pastes only their cells into
`art/placed/placed-decor-tall.png` (every other cell untouched).

    python3 art-source/decor/hand_id3.py [--review]

`--review` also renders `art-source/build/review/id3-batch1.png`: the c14 keg, the player and the
four at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite on
the game's ground shadow.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "placed-machines", "redraw"))
import draw_machines_tall as dt  # noqa: E402
import hand_keg_c14 as hk  # noqa: E402
import review_shadow as rs  # noqa: E402

px = dt.px
TALL = os.path.join(HERE, "tall")
SHEET = os.path.join(dt.ROOT, "art", "placed", "placed-decor-tall.png")
SHEET_JSON = os.path.join(dt.ROOT, "art", "placed", "placed-decor-tall.json")
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id3-batch1.png")

# Shared by all four: the outline, the keg's honey wood and neutral iron, and the fire. The fire
# has no timber outline: its outer edge is its own deepest warm step, red at the tongue tips.
BASE = {
    "O": ("timber", 0),  # outline, the darkest value
    "2": ("amber", 1),   # wood form shadow, inner faces
    "3": ("amber", 2),   # wood shade, reflected light
    "m": ("amber", 3),   # wood mid shade, seams
    "4": ("hair", 5),    # base honey
    "H": ("amber", 4),   # wood highlight clusters
    "k": ("stone", 1),   # darkest iron
    "a": ("stone", 2),   # iron, the hoop line
    "c": ("stone", 3),   # iron, the lit part of a hoop
    "R": ("cloth", 3),   # flame edge, the red tips
    "#": ("wall", 3),    # flame, outer orange
    "&": ("wall", 4),    # flame, warm
    "%": ("wall", 5),    # flame, bright
    "Y": ("bloom", 2),   # flame, the hot inner body
    "@": ("gold", 4),    # flame, the white hot core (a few pixels)
    "e": ("wall", 2),    # embers, fire light on dark wood
    "d": ("trim", 2),    # charred wood
    "D": ("hair", 4),    # dark log wood, lit
    "t": ("hair", 3),    # dark log wood
    "u": ("hair", 2),    # dark log wood in shade
}

# Grey fieldstone on `wool`, the furnace's stone, so stone never reads as the iron.
STONE = dict(BASE, **{
    "L": ("wool", 5),    # lit stone, highlight clusters
    "B": ("wool", 4),    # base stone
    "b": ("wool", 3),    # stone in shade, reflected light
    "w": ("wool", 2),    # form shadow, joints
    "W": ("wool", 1),    # the darkest stone, the underside
})

TORCH = [  # 11 px: a short stick, an iron cup and a flame
    "........R.......",  # 21 the main tongue's red tip, leaning right
    ".......#&#......",  # 22
    ".....#.&%#......",  # 23 a short lick on the left, no red
    ".....#&Y%#......",  # 24
    ".....#@Y%&......",  # 25 the core off centre, low and left, where the flame leaves the cup
    ".....OcaakO.....",  # 26 the iron cup: one lit pixel, the stone 2 line, dark iron right
    "......OakO......",  # 27 the cup tapers onto the stick
    "......O43O......",  # 28 the stick: lit left, shade right
    "......O43O......",  # 29
    "......O32O......",  # 30 a little darker to the foot
    "......OOOO......",  # 31
]

CAMPFIRE = [  # 12 px, 16 wide: two logs with cut ends, a fire between, a low ring of stones
    ".........R......",  # 20 the main tongue leans right, red at its tip only
    "........R#......",  # 21
    "......#.#&#.....",  # 22 a short lick on the left
    "......#&#%&#.OO.",  # 23 the right log's cut end, higher
    ".OO.OO#%&Y%#OH4O",  # 24 end grain lit top left, ringed in outline
    "OH4ODe#Y@Y%#O43O",  # 25 the left log's cut end, lower; fire light on its body
    "O43Otu&@YY%edOO.",  # 26 the core low and left of centre
    ".OOOdeeddOOOddd.",  # 27 embers between the stones; stones with rounded tops
    "OLBbOOOOOLBbOOO.",  # 28 stones of different heights and widths
    "OBBbOLBbOBBbObwO",  # 29 each lit top left, darker to the right
    "ObbwObbwObbwOwwO",  # 30
    "OOOOOOOOOOOOOOOO",  # 31
]

# The wood brazier's fire: a main tongue leaning right, a shorter lick each side at different
# heights, red only on the two taller tips, the core low and left of centre.
FIRE_WOOD = [
    ".........R......",  # 8
    "........R#......",  # 9
    "....R...#&#.....",  # 10
    "....#&.#%&&#....",  # 11 the right side one smooth slope
    "...#&%#&Y%%&#...",  # 12
]

# The stone brazier's fire: the same family, the main tongue left of centre, a taller lick right.
FIRE_STONE = [
    "........R.......",  # 8
    ".......#&R......",  # 9
    "......#&%#..R...",  # 10
    ".....#&%Y#.#&...",  # 11
    "...#.#%YY%&&%#..",  # 12
]

# The wood brazier: the cask's dark, fire darkened wood, so the bowl stands apart from the fire.
DARK = dict(BASE, **{
    "2": ("amber", 0),   # form shadow, the underside
    "3": ("hair", 2),    # shade, reflected light
    "m": ("amber", 1),   # mid shade, seams
    "4": ("hair", 3),    # base
    "H": ("hair", 4),    # highlight clusters
})

WOOD_BRAZIER = FIRE_WOOD + [  # 24 px: a deep wooden bowl of fire with an iron hoop, on a post
    "..OO#%Y%YY%&#OO.",  # 13 the back rim's ends, the fire rising from the mouth
    ".OHd#Y@@Y%%#d3O.",  # 14 the rim's top, the dark inside at each end, the core left
    ".O4HH44444mm32O.",  # 15 the rim band, lit, a highlight cluster
    ".O44mccccaa323O.",  # 16 the hoop: a flat 6 px middle,
    ".Occm4444m3aa3O.",  # 17 the ends 2 and then 1 lower at the sides
    ".Oc4m4H44m322aO.",  # 18 highlight cluster two; 2 px form shadow, 1 px reflected light
    "..O4m444m3223O..",  # 19 the bowl curves in
    "...O333333222O..",  # 20 the underside, darker
    "....OOOOOOOOO...",  # 21
    ".....O3222O.....",  # 22 the post in the bowl's shadow
    ".....O4m32O.....",  # 23 a squared post: the lit face, the shaded face
    ".....O4m32O.....",  # 24
    ".....O4m32O.....",  # 25
    ".....O4m32O.....",  # 26
    ".....O4m32O.....",  # 27
    "....OO4m32OO....",  # 28 the round foot, seen a little from above
    "...O4HH4m3223O..",  # 29 lit top left
    "...Om33333222O..",  # 30
    "...OOOOOOOOOOO..",  # 31
]

STONE_BRAZIER = FIRE_STONE + [  # 24 px: a deep fieldstone fire bowl, a short thick pedestal, a wide foot
    ".OOO#&%YY%&#OOO.",  # 13 the back rim's ends, the fire rising from the mouth
    "OLBd#Y@YY%%#dbwO",  # 14 the lip's top, the dark inside at each end, the core left
    "OLLBBBBBBBBBbbwO",  # 15 the lip's lit top edge
    "OBBBBBBBBBBbbwwO",  # 16 the lip's face, in front of the bowl
    "OwbbbbbbbbbbwwwO",  # 17 the shadow under the lip
    "OBLLBBBBBBBbbwbO",  # 18 the deep bowl, straight sided, a highlight cluster
    "OBLBBBbbBBBbbwbO",  # 19 a faint seam between fieldstones (one shade step)
    "OBBBBBBBBbbbbwbO",  # 20 2 px form shadow, 1 px reflected light
    ".OBBBbbBBbbbwbO.",  # 21 the bowl curves in, a second seam
    "..ObbbbbbbbwwO..",  # 22
    "...OwwwwwwwWO...",  # 23 the underside, darker
    "....OwwwwwWO....",  # 24 the pedestal, 8 wide, in the bowl's shadow at its top
    "....OLBBbbwO....",  # 25 short and thick
    "...OOLBBbbwOO...",  # 26 the foot steps out
    "..OLLBBBBBbbwO..",  # 27 the foot's lit top
    ".OLBBBBbbBBbbwO.",  # 28 a wide base, 14 px, narrower than the bowl
    ".OBBBBBBBBbbwwO.",  # 29
    ".ObbbbbbbbbwwwO.",  # 30 the base's shaded foot row
    ".OOOOOOOOOOOOOO.",  # 31
]

PIECES = {
    "light-torch": (TORCH, BASE),
    "light-campfire": (CAMPFIRE, STONE),
    "light-wood-brazier": (WOOD_BRAZIER, DARK),
    "light-stone-brazier": (STONE_BRAZIER, STONE),
}


def build(rows, key):
    """The grid, bottom aligned in a 16x32 cell (feet on row 31)."""
    assert len(rows) <= dt.H, len(rows)
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    a = np.zeros((dt.H, dt.W), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == dt.W, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


def paste(built):
    """Write only these cells into placed-decor-tall.png, in place, on the home palette."""
    with open(SHEET_JSON) as f:
        meta = json.load(f)
    cw, ch = meta["cell"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // cw
    for n, a in built.items():
        k = meta["names"].index(n)
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet[y:y + ch, x:x + cw] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


def scene(ims, k, bg, tint, gap):
    """RGBA sprites at scale k, feet on one ground row, each on the game's ground shadow (the
    player, second, gets the figure shadow)."""
    big = [im.resize((im.width * k, im.height * k), Image.NEAREST) for im in ims]
    out = Image.new("RGBA", (sum(b.width + gap for b in big) + gap, 38 * k + gap), bg)
    ground = out.height - 2 * k - gap // 2
    x = gap
    for i, b in enumerate(big):
        size = rs.figure_size() if i == 1 else rs.prop_size(16)
        rs.under(out, x + b.width // 2, ground, size, tint, k)
        out.alpha_composite(b, (x, ground - b.height))
        x += b.width + gap
    return out


def review(built):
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
    built = {n: build(g, k) for n, (g, k) in PIECES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(TALL, n + ".png"))
    paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()
