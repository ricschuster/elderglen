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
    "f": ("wall", 3),    # dried fruit seen through a gap
})

# Recycler: the approved sage paint, an iron lever, a dark mouth.
RECYCLE_KEY = dict(b1.HONEY, **{
    "H": ("sage", 4),    # lit top edge, highlight cluster, the lip
    "S": ("sage", 3),    # base paint
    "s": ("sage", 2),    # shade
    "z": ("sage", 1),    # form shadow, underside
    "d": ("trim", 1),    # the dark mouth
    "D": ("trim", 3),    # scraps faintly seen in the mouth
})

# Preserves jar: clear glass, round fruit in dark syrup, a red cloth lid tied with string, on a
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
    "ObbbLbLbLbLbbbxO",  # 8  the warp wound over the beam
    "OWbOLOLOLOLOObxO",  # 9
    "OWbOl.l.l.l.ObxO",  # 10 the warp in the beam's shadow, open between the threads
    "OBbOL.L.L.l.ObxO",  # 11
    "OBbOL.L.L.l.ObxO",  # 12
    "OBbOL.L.L.l.ObxO",  # 13
    "OBbOL.L.L.l.ObxO",  # 14
    "OBbOL.L.L.l.ObxO",  # 15
    "OBbOOOOOOOOOObxO",  # 16
    "OBbOWWBBBBBbObxO",  # 17 the beater bar
    "OBbOOOOOOOOOObxO",  # 18
    "OBbOrrrrrrppObxO",  # 19 the woven red cloth
    "OBbORRRrrrrpObxO",  # 20
    "OBbORrrrrrppObxO",  # 21
    "OBbOOOOOOOOOObxO",  # 22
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
    "...OOOOOOOOOO...",  # 2  the vented cap
    "..OWWWBBBBBBbO..",  # 3  lit top, highlight cluster
    ".OWBxBBxBBxBbxO.",  # 4  three vent slots
    "OOOOOOOOOOOOOOOO",  # 5  the eave
    ".ObbbbbbbbbbbxO.",  # 6  shadow under the eave
    ".OWxBBBBBBBxbxO.",  # 7  the door's top rail; door gaps as shade, not a frame
    ".OWxWWBBBBBxbxO.",  # 8  louvre one: lit slat edge
    ".OBabbbbbbbxbxO.",  # 9  the slat face, an iron hinge
    ".OBxxfxxxxxxbxO.",  # 10 the gap, dried fruit glimpsed inside
    ".OBxWBBBBBBxbxO.",  # 11 louvre two
    ".OBxbbbbbbbxbxO.",  # 12
    ".OBxxxxxxfxxbxO.",  # 13
    ".OBxBBBBBBBxbxO.",  # 14 louvre three
    ".OBxbbbbbbcxbxO.",  # 15 the iron knob
    ".OBxxxxxxxaxbxO.",  # 16
    ".OBxBBBBBBBxbxO.",  # 17 louvre four
    ".OBabbbbbbbxbxO.",  # 18 the lower hinge
    ".OBxxxfxxxxxbxO.",  # 19
    ".OBxBBBBBBbxbxO.",  # 20 the bottom rail
    ".OBxBBBBBbbxbxO.",  # 21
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
    ".OSOOOOOOOOOszO.",  # 17 the wide mouth
    ".OSOdddddddOszO.",  # 18 dark inside
    ".OSOddDDdddOszO.",  # 19 a scrap faintly seen
    ".OSOOOOOOOOOszO.",  # 20
    ".OSHHHHHHHHSszO.",  # 21 the mouth's lit lip
    ".OSssssssssSszO.",  # 22 its shadow on the box
    ".OSSSSSSSSSSszO.",  # 23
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
    ".OGYFfyyFfyyqgO.",  # 12 round red fruit lit upper left, golden syrup between
    ".OGFffrFffryqgO.",  # 13
    ".OGffrrffrryqgO.",  # 14
    ".OGYrryyrryyqgO.",  # 15
    ".OGfryFfyyFfqgO.",  # 16 the next layer, staggered
    ".OGrrFffrFffqgO.",  # 17
    ".OGyyffrrffrqgO.",  # 18
    ".OgyyyrryyrrqgO.",  # 19 the glass darker at its foot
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
