"""IR16b2 (note 115): tall machines batch 2, finished to the c14 key.

The owner approved the IR16a blockouts (shapes, ideas, heights). This pass finishes four of them
by hand to the IR15c7 finish and the c14 keg lessons: cheese press (29 px), mayonnaise machine
(27), seed maker (22) and oil maker (22), feet on row 31. Same method as hand_ir16b1.py: one
character per pixel in each GRID, KEY maps a character to a (ramp, step) of the home palette, '.'
is index 0. Writes `art-source/placed-machines/tall/machine-<id>.png` for the four and pastes only
their cells into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_ir16b2.py [--review]

`--review` also renders `art-source/build/review/ir16b2-batch2.png`: the four at 8x beside the
c14 keg, then the keg, the player and the four at 3x and 1x on grass and on a wood floor, every
sprite on the game's ground shadow.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402
import hand_ir16b1 as b1  # noqa: E402
import hand_keg_c14 as hk  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16b2-batch2.png")

# The keg's honey wood and neutral iron for all four, plus the goods each one shows.
KEY = dict(b1.HONEY, **{
    "i": ("stone", 4),   # iron highlight, knobs
    "W": ("cream", 4),   # mayonnaise, lit; the cheese's glint
    "C": ("cream", 3),   # mayonnaise, base
    "e": ("cream", 2),   # cream in shade
    "G": ("glass", 3),   # glass glint
    "g": ("glass", 2),   # glass
    "q": ("glass", 1),   # glass in shade
    "Y": ("gold", 4),    # oil and cheese lit, light seeds
    "y": ("gold", 3),    # oil, cheese rind, seeds
    "z": ("gold", 2),    # oil and rind in shade
    "Z": ("gold", 1),    # the deepest
    "#": ("wall", 2),    # dark seeds
})

# IR16b2 fixes: one wood or paint per machine so batch 2 is not one honey block. The cheese
# press keeps the keg's honey; the others change only the wood characters of KEY.
# Mayonnaise machine: chestnut, one step darker than the honey, so the cream window shows.
MAYO_KEY = dict(KEY, **{
    "2": ("amber", 1),
    "3": ("hair", 3),
    "m": ("amber", 2),
    "4": ("hair", 4),
    "H": ("hair", 5),
})
# Seed maker: a box painted barn red on the `cloth` ramp, the gold seeds and tin funnel on it.
SEED_KEY = dict(KEY, **{
    "2": ("cloth", 0),
    "3": ("cloth", 1),
    "m": ("cloth", 2),
    "4": ("cloth", 3),
    "H": ("cloth", 4),
})
# Oil maker: dark walnut on the `post` ramp, so the gold flask and the iron read on it.
OIL_KEY = dict(KEY, **{
    "2": ("post", 0),
    "3": ("post", 1),
    "m": ("post", 2),
    "4": ("post", 3),
    "H": ("siding", 5),
})

CHEESE_PRESS = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "....OOOOOOOO....",  # 3  the T handle, rounded ends
    "...OiccccaakO...",  # 4  lit iron, a highlight at the left end
    "....OOOcaOOO....",  # 5
    "......OcaO......",  # 6  the screw: thread as alternating lit and dark rows
    "......OakO......",  # 7
    ".OOOOOOcaOOOOOO.",  # 8  the crossbeam
    "O4HHH44ca44mm23O",  # 9  its lit top, highlight cluster one
    "O4mmmmmakmmm323O",  # 10 its front face, a mid tone, not a dark band
    "O4mOOOOcaOOOO23O",  # 11 two round posts: lit left face, form shadow and reflected light right
    "O4mO..OakO..O23O",  # 12 open between the posts
    "O4mO..OcaO..O23O",  # 13
    "O4mOOOOOOOOOO23O",  # 14 the press plate
    "O4mOHH4444m3O23O",  # 15 lit top
    "O4mOm3333322O23O",  # 16 darker underside
    "O4mOOOOOOOOOO23O",  # 17
    "O4mOOYYYYYyOO23O",  # 18 a yellow cheese wheel, its corners the dark back, not wood
    "O4mOYWYYYYyzO23O",  # 19 the top face, a cream glint upper left
    "O4mOzyyyyyyzO23O",  # 20 the rind's top edge
    "O4mOyyyyyzzZO23O",  # 21 the rind, shade to the right
    "O4mOOzzzzzZOO23O",  # 22 the bottom curve
    "O4mOOOOOOOOOO23O",  # 23
    "O4HHH444444m223O",  # 24 the base box, lit top edge, highlight cluster two
    "O4HH4m44443m223O",  # 25 plank seams as shade steps at cols 5 and 10
    "O4444m44443m223O",  # 26 2 px form shadow and 1 px reflected light down the right
    "O4444m44443m223O",  # 27
    "O332m332222m223O",  # 28 the underside, darker at the corners
    "O4m2OOOOOOOO2m3O",  # 29 the keg's corner legs, short
    "O4m2O......O2m3O",  # 30
    "OOOOO......OOOOO",  # 31
]

MAYONNAISE_MACHINE = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    "......OOOO......",  # 5  the plunger knob
    ".....OicakO.....",  # 6
    "......OOOO......",  # 7
    "......OcaO......",  # 8  the plunger rod
    "......OcaO......",  # 9
    "...OOOOcaOOOO...",  # 10 the lid
    "..OHHH4ca4m23O..",  # 11 lit, highlight cluster one
    "..O44mmmmm223O..",  # 12 the lid's lip
    "..Om3333mm222O..",  # 13 the body in the lid's shadow
    "..O4mcccaaa23O..",  # 14 hoop one: a 6 px middle,
    "..Occ44m4m3aaO..",  # 15 then 2 a row lower at the sides
    ".O4H4OOOOm3223O.",  # 16 the shoulder; the round window's top
    ".OHHOGWWCO3223O.",  # 17 one glass glint over the cream; highlight cluster two on the body
    ".OHHOWWWCO3223O.",  # 18 the cream, white and lit upper left
    ".O44OWWCCO3223O.",  # 19
    ".O44OCCCeO3223O.",  # 20 one tan pixel of shade lower right
    ".O44mOOOOm3223O.",  # 21 the window's bottom, corners left as wood so it reads round
    ".O44m4444m3223O.",  # 22 stave seams as shade steps at cols 4 and 9
    ".O44m4444m3223O.",  # 23 2 px form shadow and 1 px reflected light down the right
    ".O44m4444m3223O.",  # 24
    ".O44mcccaaa223O.",  # 25 hoop two: 6, 2, 1 down to the outline
    ".O4cc4444m3aa3O.",  # 26
    ".Oc4m4444m322aO.",  # 27
    ".O32m3m3322223O.",  # 28 the underside, darker
    ".OO42OOOOOO23OO.",  # 29 the bottom edge between two short legs
    "..O42O....O23O..",  # 30 lit outer faces, darker inner faces
    "..OOOO....OOOO..",  # 31
]

SEED_MAKER = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    "................",  # 5
    "................",  # 6
    "................",  # 7
    "................",  # 8
    "................",  # 9
    "...OOOOOOOOOO...",  # 10 the tin funnel seen from above
    "...OckYy#YkaO...",  # 11 its mouth: seeds in the dark inside, the rim lit left
    "....OicccakO....",  # 12 the cone, a highlight at its upper left
    ".....OcaakO.....",  # 13 the neck
    ".OOOOOOOOOOOOOO.",  # 14 the box
    ".O4HHH44444m23O.",  # 15 lit top edge, highlight cluster
    ".O4HHm4444mm23O.",  # 16 a board seam as a shade step at col 5
    ".O444m4444mm23O.",  # 17
    ".O444m4444mm23O.",  # 18
    ".O44m2222222m3O.",  # 19 the tray slot, a shade row, not a framed edge
    ".O442Yy#Yy#223O.",  # 20 the seeds, mixed light and dark, the tray's sides in shade
    ".O44HHHH44m323O.",  # 21 the tray's lit lip
    ".O443333333323O.",  # 22 the lip's shadow on the box
    ".O444m4444mm23O.",  # 23
    ".O444m4444mm23O.",  # 24
    ".O444m4444mm23O.",  # 25
    ".O32m332222m23O.",  # 26 the underside, darker
    ".OO42OOOOOO23OO.",  # 27 the bottom edge between two short legs
    "..O42O....O23O..",  # 28 lit outer faces, darker inner faces
    "..O42O....O23O..",  # 29
    "..O42O....O23O..",  # 30
    "..OOOO....OOOO..",  # 31
]

OIL_MAKER = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    "................",  # 5
    "................",  # 6
    "................",  # 7
    "................",  # 8
    "................",  # 9
    "...OOO..........",  # 10 the flask's cork
    "...OmO..........",  # 11
    "..OGgqO.........",  # 12 the glass shoulder, above the oil
    ".OGYyyzO.OOOOOO.",  # 13 the oil, a glint and a lit cluster upper left; the iron funnel
    ".OGyyyzO.OckkaO.",  # 14 widths 1, 3, 5, 5, 5, 3, so the flask reads round
    ".OyyyzZO..OcaO..",  # 15 the oil darkening lower right
    "..OyzZO...OakO..",  # 16 the flask's bottom curve; the funnel stem into the box
    "OOOOOOOOOOOOOOOO",  # 17 the press box
    "O4HHH444444m223O",  # 18 lit top edge, highlight cluster
    "O4HH4m44443m223O",  # 19 board seams as shade steps at cols 5 and 10
    "O4444m44443m223O",  # 20
    "O4444m4aa43m223O",  # 21 a nozzle, not the keg's T tap: a small iron fitting,
    "O4444m4km43m223O",  # 22 one dark pixel of nozzle, shade beside it
    "O4444m4Y443m223O",  # 23 a bead of gold oil under it
    "O4444m44443m223O",  # 24 2 px form shadow and 1 px reflected light down the right
    "OcccccccccccaaaO",  # 25 an iron strap round the press, lit left, darker right
    "O3333m33333m223O",  # 26 its shadow on the wood, not a second iron row
    "O4m44m4m443m223O",  # 27 the lower box a little darker
    "O332m332222m223O",  # 28 the underside, darker at the corners
    "O4m2OOOOOOOO2m3O",  # 29 the keg's corner legs, short
    "O4m2O......O2m3O",  # 30
    "OOOOO......OOOOO",  # 31
]

MACHINES = {
    "machine-cheese-press": (CHEESE_PRESS, KEY),
    "machine-mayonnaise-machine": (MAYONNAISE_MACHINE, MAYO_KEY),
    "machine-seed-maker": (SEED_MAKER, SEED_KEY),
    "machine-oil-maker": (OIL_MAKER, OIL_KEY),
}


def review(built):
    pal = px.variant_palette("home")
    keg = np.array(Image.open(hk.PNG))
    items = [keg] + list(built.values())
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    pad = 16
    strip = Image.new("RGBA", (len(items) * (16 * 8 + pad) + pad, 32 * 8 + 2 * pad), light)
    for i, a in enumerate(items):
        strip.alpha_composite(hk.big(a, 8, pal), (pad + i * (16 * 8 + pad), pad))
    rows = [[strip],
            [b1.scene(items, pal, 3, grass, "grass"), b1.scene(items, pal, 3, floor, "dirt")],
            [b1.scene(items, pal, 1, grass, "grass"), b1.scene(items, pal, 1, floor, "dirt")]]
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
    built = {n: b1.build(g, k) for n, (g, k) in MACHINES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(dt.OUT, n + ".png"))
    dt.paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()
