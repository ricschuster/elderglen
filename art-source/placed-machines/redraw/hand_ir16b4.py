"""IR16b4 (note 115): tall machines batch 4, the farm crafts, finished to the c14 key.

The owner approved the IR16a blockouts (shapes, ideas, heights). This pass finishes the last four
by hand to the IR15c7 finish and the c14 keg lessons: loom (26 px), dehydrator (30), recycler
(22) and preserves jar (26), feet on row 31. Same method as hand_ir16b3.py: one character per
pixel in each GRID, each machine with its own KEY mapping a character to a (ramp, step) of the
home palette, '.' is index 0. Writes `art-source/placed-machines/tall/machine-<id>.png` for the
four and pastes only their cells into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_ir16b4.py [--review]

`--review` also renders `art-source/build/review/ir16b4-batch4.png`: the four at 8x beside the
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16b4-batch4.png")

# Each machine gets its own material so batch 4 reads apart at 1x (the IR16b2 lesson), and
# apart from the woods already used (honey, chestnut, barn red, dark walnut, the cask's red).
# All four keep the keg's `timber` 0 outline, the darkest value in each sprite.

# Loom: a pale oak frame on the `siding` ramp, red cloth on `cloth`, pale warp on `linen`.
LOOM_KEY = dict(b1.HONEY, **{
    "W": ("siding", 6),  # highlight clusters, lit beam tops
    "B": ("siding", 5),  # base oak
    "b": ("siding", 4),  # shade
    "x": ("siding", 3),  # form shadow, inner leg faces
    "L": ("linen", 3),   # warp threads, lit
    "d": ("siding", 3),  # the gaps between the warp threads, a mid shade
    "l": ("linen", 2),   # warp in the beam's shadow
    "R": ("cloth", 4),   # the cloth, lit
    "r": ("cloth", 3),   # the cloth, base
    "p": ("cloth", 2),   # the cloth in shade
    "P": ("cloth", 1),   # the cloth's deepest fold
})

# Dehydrator: a weathered grey-brown cabinet on the `timber` ramp, real louvres, dried fruit
# glimpsed through the slats.
DRY_KEY = dict(b1.HONEY, **{
    "W": ("timber", 4),  # highlight, lit slat edges
    "B": ("timber", 3),  # base weathered wood
    "b": ("timber", 2),  # shade, slat faces
    "x": ("timber", 1),  # louvre gaps, form shadow, underside
    "F": ("wall", 4),    # dried apricot slices, lit
    "f": ("wall", 3),    # dried apricot slices
    "G": ("gold", 4),    # apple rings, lit
    "g": ("gold", 3),    # apple rings
    "e": ("wall", 2),    # apricot slices in shade
    "y": ("gold", 2),    # apple rings in shade
    "r": ("fruit", 3),   # a red slice
    "q": ("fruit", 2),   # the red slice in shade
})

# Recycler: the approved sage paint, an iron lever, a dark mouth.
RECYCLE_KEY = dict(b1.HONEY, **{
    "H": ("sage", 4),    # lit top edge, highlight cluster, the lip
    "S": ("sage", 3),    # base paint
    "s": ("sage", 2),    # shade
    "z": ("sage", 1),    # form shadow, underside
    "d": ("trim", 1),    # the dark mouth
    "G": ("amber", 3),   # an amber bottle poking out, lit
    "g": ("amber", 2),   # the bottle in shade
    "q": ("amber", 1),   # the bottle's neck in shadow
    "L": ("linen", 3),   # a paper corner poking out
    "l": ("linen", 2),   # the paper in shade
})

# Preserves jar: clear glass, round fruit in golden syrup, a red cloth lid tied with string, on a
# light pine crate on the `dirt` ramp.
JAR_KEY = dict(b1.HONEY, **{
    "G": ("glass", 3),   # glass highlight streak
    "g": ("glass", 2),   # glass, base
    "q": ("glass", 1),   # glass in shade
    "F": ("fruit", 4),   # fruit, lit upper left
    "f": ("fruit", 3),   # fruit, base
    "r": ("fruit", 2),   # fruit in shade
    "y": ("gold", 2),    # golden syrup between the fruit
    "Y": ("gold", 3),    # the syrup lit on the left
    "R": ("cloth", 4),   # the lid cloth, lit
    "C": ("cloth", 3),   # the lid cloth, base
    "p": ("cloth", 2),   # cloth folds in shade
    "L": ("linen", 3),   # the string, lit
    "l": ("linen", 2),   # the string in shade
    "n": ("linen", 1),   # the knot
    "P": ("dirt", 4),    # pine, lit
    "B": ("dirt", 2),    # pine, base
    "m": ("thatch", 5),  # pine, mid shade, plank seams
    "b": ("dirt", 1),    # pine in shade
    "X": ("dirt", 0),    # the crate's underside
})

BLANK = "................"

LOOM = [BLANK] * 6 + [
    ".OOOOOOOOOOOOOO.",  # 6  the top beam, rounded ends
    "OWWWBBBBBBBBBBbO",  # 7  lit top, highlight cluster upper left
    "ObbbLlLlLlLlbbxO",  # 8  the warp wound over the beam
    "OWbOldldldldObxO",  # 9  the warp in the beam's shadow, the gaps a mid shade
    "OWbOLdLdLdldObxO",  # 10 pale threads over the loom's shadow, thread, gap, thread
    "OBbOLdLdLdldObxO",  # 11
    "OBbOLdLdLdldObxO",  # 12
    "OBbO3HHH4443ObxO",  # 13 the honey shuttle lying in the shed, pointed ends
    "OBbOLdLdLdldObxO",  # 14
    "OBbOOOOOOOOOObxO",  # 15
    "OBbOWWBBBBBbObxO",  # 16 the beater bar, lit
    "OBbOpPpPpPpPObxO",  # 17 the fell: the newest weft in the beater's shadow
    "OBbORRrrrrrpObxO",  # 18 the woven red cloth, lit upper left
    "OBbORrrrrrrpObxO",  # 19
    "OBbOLLLLLLllObxO",  # 20 a pale woven stripe
    "OBbORrrrrrrpObxO",  # 21
    "OBbOrrrrrrppObxO",  # 22
    "OWBBRRrrrrrpBbbO",  # 23 the cloth beam, cloth wound on it
    "ObbbpppppppPbbxO",  # 24 its underside, darker
    "OOOOOOOOOOOOOOOO",  # 25
    "OBxO........OxbO",  # 26 legs: lit outer faces, darker inner faces
    "OBxO........OxbO",  # 27
    "OBxO........OxbO",  # 28
    "OBxO........OxbO",  # 29
    "OBxO........OxbO",  # 30
    "OOOO........OOOO",  # 31
]

DEHYDRATOR = [BLANK] * 2 + [
    "...OOOOOOOOOO...",  # 2  the vented cap, a low hip
    "..OWWWBBBBBbxO..",  # 3  lit top left, shading to the right
    ".OWBOBBOBbObxxO.",  # 4  three vent slots
    "OWWBBBBBBBBbbxxO",  # 5  the eave's front edge, lit on the left
    "OOxxxxxxxxxxxxOO",  # 6  the eave's underside, its shadow on the body
    ".OWxWWWWWWWBxbO.",  # 7  the door's top rail, lit, dark gaps round the door
    ".OWxxbbbbbbbxbO.",  # 8  louvres: each slat a lit top edge over a darker face
    ".OWkaWWWWWWBxbO.",  # 9  the upper iron hinge strap
    ".OBkxbbbbbbbxbO.",  # 10 each face darker at the hinge end, tipping down
    ".OBxWWWWWWWBxbO.",  # 11
    ".OBxxbbbbbbbxbO.",  # 12
    ".OBxWWWWWWckxbO.",  # 13 the iron knob on the right
    ".OBxxbbbbbbbkbO.",  # 14
    ".OBkaWWWWWWBxbO.",  # 15 the lower hinge strap
    ".OBkxbbbbbbbxbO.",  # 16
    ".OBxBBBBBBBbxbO.",  # 17 the door's bottom rail
    ".OBxFfxGgxrfxbO.",  # 18 a tray pulled out under the door, fruit slices lit on top
    ".OBxfexgyxqrxbO.",  # 19 the slices' shaded fronts, dark gaps between them
    ".OWWWWWWWWWWBbO.",  # 20 the tray's lit front lip
    ".OxxxxxxxxxxxbO.",  # 21 its shadow
    ".OBbbbbbbbbbbxO.",  # 22
    ".OWBBBBBBBBBbxO.",  # 23 the base rail, lit
    ".OxxxxxxxxxxxxO.",  # 24 the underside, darker
    ".OOOOOOOOOOOOOO.",  # 25
    "..OBxO....OxbO..",  # 26 short legs
    "..OBxO....OxbO..",  # 27
    "..OBxO....OxbO..",  # 28
    "..OBxO....OxbO..",  # 29
    "..OBxO....OxbO..",  # 30
    "..OOOO....OOOO..",  # 31
]

RECYCLER = [BLANK] * 10 + [
    "...........OO...",  # 10 the lever's ball knob
    "..........OcaO..",  # 11
    "..........OakO..",  # 12
    "...........OaO..",  # 13 the lever rod up the right
    ".OOOOOOOOOOOaOO.",  # 14
    ".OHHHHHHHSScakO.",  # 15 lit top edge, the lever's iron collar
    ".OHSSSSSSSSSszO.",  # 16 highlight cluster; the right side in shade
    ".OSzzzzzzzzzszO.",  # 17 the hood's shadow over the mouth, no framed screen
    ".OSdddddddddszO.",  # 18 the mouth, dark and deep
    ".OSdddGdddddszO.",  # 19 an amber bottle sliding out, its neck first
    ".OSddGgdLLldszO.",  # 20 a paper sheet spilling over
    ".OHHGgHHLLlHszO.",  # 21 the chute lip, lit, the scraps hanging over it
    ".OzkqzzzzLlzszO.",  # 22 the lip's shadow on the box
    ".OSSSSSSSSlSszO.",  # 23 the paper's corner hanging down
    ".OSSSSSSSSSSszO.",  # 24
    ".OSSSSSSSSSSszO.",  # 25
    ".OzzzzzzzzzzzzO.",  # 26 the underside, darker
    ".OOOOOOOOOOOOOO.",  # 27
    "..OSzO....OszO..",  # 28 short legs
    "..OSzO....OszO..",  # 29
    "..OSzO....OszO..",  # 30
    "..OOOO....OOOO..",  # 31
]

PRESERVES_JAR = [BLANK] * 6 + [
    "....OOOOOOOO....",  # 6  the red cloth lid, puffed
    "...ORRRCCCCpO...",  # 7  lit upper left
    "...OLLLLLLlnO...",  # 8  the string tied round the neck, its knot right
    "..OCCpCCpCCppO..",  # 9  the cloth skirt in folds
    ".OOOOOOOOOOOOOO.",  # 10
    ".OGGggggggggqgO.",  # 11 headspace: clear glass
    ".OGYFFfyyyyyqgO.",  # 12 fewer, larger fruit: three round fruit lit upper left, golden syrup
    ".OGFFffyyFFyqgO.",  # 13
    ".OGffrryFFffqgO.",  # 14
    ".OGYrryyffrFqgO.",  # 15
    ".OGyyyyyyrryqgO.",  # 16
    ".OGYyFFfyyyyqgO.",  # 17 the third fruit, lower and staggered
    ".OGyFFffryyyqgO.",  # 18
    ".OgyyrrryyyyqgO.",  # 19 the glass darker at its foot
    ".OgyyyyyyyyyqqO.",  # 20
    "..OggggggggqqO..",  # 21 the jar's base
    "OOOOOOOOOOOOOOOO",  # 22 the pine crate
    "OPPBBBBBBBBBBBmO",  # 23 lit top edge
    "OBmmmmmmmmmmmmbO",  # 24 shadow under its edge
    "OPBBBBBBBBBBBmbO",  # 25 plank one
    "ObmmmmmmmmmmmmbO",  # 26 a plank seam as a shade step
    "OBBBBBBBBBBBBmbO",  # 27 plank two
    "ObbbbbbbbbbbbbXO",  # 28 the underside, darker
    "OOOOOOOOOOOOOOOO",  # 29
    "OBbO........ObXO",  # 30 short corner legs
    "OOOO........OOOO",  # 31
]

MACHINES = {
    "machine-loom": (LOOM, LOOM_KEY),
    "machine-dehydrator": (DEHYDRATOR, DRY_KEY),
    "machine-recycler": (RECYCLER, RECYCLE_KEY),
    "machine-preserves-jar": (PRESERVES_JAR, JAR_KEY),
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
