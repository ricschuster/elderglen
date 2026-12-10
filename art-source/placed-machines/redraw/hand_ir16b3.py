"""IR16b3 (note 115): tall machines batch 3, the mining machines, finished to the c14 key.

The owner approved the IR16a blockouts (shapes, ideas, heights). This pass finishes four of them
by hand to the IR15c7 finish and the c14 keg lessons: charcoal kiln (29 px), furnace (28),
geode crusher (29) and crystalarium (27), feet on row 31. Same method as hand_ir16b2.py: one
character per pixel in each GRID, each machine with its own KEY mapping a character to a (ramp,
step) of the home palette, '.' is index 0. Writes `art-source/placed-machines/tall/machine-<id>.png`
for the four and pastes only their cells into `art/placed/placed-machines-tall.png`.

    python3 art-source/placed-machines/redraw/hand_ir16b3.py [--review]

`--review` also renders `art-source/build/review/ir16b3-batch3.png`: the four at 8x beside the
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16b3-batch3.png")

# Each machine gets its own material so batch 3 reads apart at 1x (the IR16b2 lesson). All
# four keep the keg's `timber` 0 outline, the darkest value in each sprite.

# Charcoal kiln: warm fired clay on the `roof` ramp, a footing of grey fieldstone on `timber`,
# the mouth dark (`trim`) with small, bright embers on the warm ramps.
KILN_KEY = dict(b1.HONEY, **{
    "H": ("roof", 5),    # highlight clusters
    "K": ("roof", 4),    # base clay
    "k": ("roof", 3),    # shade, reflected light, coil seams
    "x": ("roof", 2),    # form shadow
    "X": ("roof", 1),    # the deepest clay, the underside
    "d": ("trim", 1),    # the dark mouth, the chimney's opening
    "D": ("trim", 3),    # the mouth's faint inner warmth
    "e": ("wall", 2),    # embers, dull
    "E": ("wall", 3),    # embers, glowing
    "Y": ("wall", 5),    # the hottest ember
    "S": ("timber", 4),  # footing stones, lit
    "s": ("timber", 3),  # footing stones, base
    "t": ("timber", 2),  # mortar, stones in shade
    "T": ("timber", 1),  # mortar in shade
})

# Furnace: warm grey fieldstone on the `wool` ramp, a small fire low in an arched mouth.
FURNACE_KEY = dict(b1.HONEY, **{
    "L": ("wool", 5),    # lit stone faces, highlight clusters
    "B": ("wool", 4),    # base stone
    "b": ("wool", 3),    # stone in shade, reflected light
    "w": ("wool", 2),    # mortar, form shadow
    "W": ("wool", 1),    # mortar in shade
    "d": ("trim", 1),    # the dark mouth
    "D": ("trim", 3),    # the mouth's warmth above the fire
    "e": ("wall", 2),    # coals
    "E": ("wall", 4),    # flame
    "Y": ("bloom", 2),   # the hottest point of the flame
})

# Geode crusher: dark iron on `stone` (base 2, shade 1) with a pale grindstone on `limewash`.
CRUSHER_KEY = dict(b1.HONEY, **{
    "R": ("stone", 4),   # rivets, iron highlight
    "I": ("stone", 3),   # lit iron
    "i": ("stone", 2),   # iron, base
    "j": ("stone", 1),   # iron in shade, the darkest iron
    "P": ("limewash", 5),  # grindstone, lit
    "p": ("limewash", 4),  # grindstone, base
    "q": ("limewash", 3),  # grindstone in shade, grit
    "Q": ("limewash", 2),  # the grindstone's deepest rim
    "G": ("wool", 5),    # a geode in the hopper, lit
    "g": ("wool", 3),    # the geode in shade
    "v": ("root", 4),    # a chip of amethyst in the output slot
})

# Crystalarium: clear glass on `glass`, a blue crystal on `azure` outlined in its darkest step,
# on a lit iron base.
CRYSTAL_KEY = dict(b1.HONEY, **{
    "G": ("glass", 3),   # glass highlight streak
    "g": ("glass", 2),   # glass, base
    "q": ("glass", 1),   # glass in shade
    "A": ("azure", 4),   # crystal, lit facet
    "a": ("azure", 3),   # crystal, base
    "s": ("azure", 2),   # crystal, shaded facet
    "S": ("azure", 1),   # crystal edge, its darkest step
    "R": ("stone", 4),   # iron highlight
    "I": ("stone", 3),   # lit iron
    "i": ("stone", 2),   # iron, base
    "j": ("stone", 1),   # iron in shade, the drum's base
    "n": ("timber", 1),  # the drum's underside
})

CHARCOAL_KILN = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "..........OOOO..",  # 3  the chimney, its opening dark
    "..........OddO..",  # 4
    "..........OKxO..",  # 5  lit left, shade right
    "......OOOOOKxO..",  # 6  a narrow crown
    "....OOHHKKOKxO..",  # 7  highlight cluster upper left
    "...OHHHKKKKKkxO.",  # 8  the chimney joins the dome
    "..OKHHKKKKKKkxO.",  # 9  the shoulders step out round on both sides
    ".OKHKKKKKKKkkxO.",  # 10
    ".OKKKKKKKKKkxxkO",  # 11 2 px form shadow and 1 px reflected light down the right
    "OKKKKKkkkkKkxxkO",  # 12 a clay coil seam as a shade step, arching with the dome
    "OKKkkKKKKKkkxxkO",  # 13 lower at the sides
    "OKKKKKKKKKkkxxkO",  # 14
    "OKKKKkOOOOkkxxkO",  # 15 the arched mouth
    "OKKKkOddddOkxxkO",  # 16 dark inside, not an orange block
    "OKKKkOdDDdOkxxkO",  # 17 a faint warmth
    "OKKKkOdDDdOkxxkO",  # 18
    "OKKkkOdeEdOkxxkO",  # 19 the embers: small, bright at the core
    "OKkkkOeEYeOkxxkO",  # 20
    "OkkkkOeDeEOkxxkO",  # 21
    "OkkkkOOOOOOkxxkO",  # 22 the mouth's sill
    "OkkkkkkkkkkxxxkO",  # 23 the lower dome in shade
    "OxxxxxxxxxxXXXxO",  # 24 the dome's underside, darker
    "OOOOOOOOOOOOOOOO",  # 25
    "OSSSStSSSSStSStO",  # 26 the stone footing: lit tops, joints as shade
    "OssssTsssssTstTO",  # 27
    "OttttttttttttTTO",  # 28 a mortar course
    "OSStSSSSStSSStTO",  # 29 the second course, joints staggered
    "OsTsssssTsssTtTO",  # 30
    "OOOOOOOOOOOOOOOO",  # 31
]

FURNACE = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "......OOOO......",  # 4  the chimney stub
    "......OLbO......",  # 5
    "......OBwO......",  # 6
    "...OOOOBwOOOO...",  # 7
    "..OLLBBwLLBBwO..",  # 8  fewer, larger stones: lit top left corner, base, shaded bottom row
    ".OBBBBbwBBBbwWO.",  # 9
    "OLLBwLLBBBwLbwbO",  # 10 2 px form shadow and 1 px reflected light down the right
    "OBBBwBBBBBwBwWbO",  # 11
    "ObbbwbbbbbwbwWbO",  # 12 courses meet shade on light, joints staggered
    "OLLBBBBwLLBBbwbO",  # 13
    "OBBBBBbwBBBBwWbO",  # 14
    "ObbbbbbwbbbbwWbO",  # 15
    "OLLBBwOOOOwLbwbO",  # 16 the arched mouth
    "OBBBwOddddOBwWbO",  # 17
    "ObbbOddddddOwWbO",  # 18 dark above the fire
    "OLLBOdDDDDdObwbO",  # 19
    "OBBbOdDDDDdOwWbO",  # 20
    "ObbbOddDDddOwWbO",  # 21
    "OLLBOdDDeDdObwbO",  # 22 the fire low and small, bright at its core
    "OBBbODeEYeDOwWbO",  # 23
    "ObbbOeEYEEeOwWbO",  # 24 the coals
    "OLLBOOOOOOOObwbO",  # 25 the hearth's sill
    "OBBwLLBBBBBBwWbO",  # 26 one long sill stone, lit
    "ObbwBBBBBBBbwWbO",  # 27
    "OLLBBBwLLBBBbwbO",  # 28
    "OBBBBBwBBBBbwWbO",  # 29
    "OwwwwwwwwwwwWWwO",  # 30 the underside, darker
    "OOOOOOOOOOOOOOOO",  # 31
]

GEODE_CRUSHER = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "..OOOOOOOOOOOO..",  # 3  the hopper seen from above,
    "..OjGgjjjjgjjO..",  # 4  geodes in its dark mouth
    "...ORIIIIIiijO..",  # 5  the cone, lit left
    "....OIIIIiijO...",  # 6
    ".....OIiijjO....",  # 7
    "OOOOOOOOOOOOOOOO",  # 8  the housing
    "ORRIIOjGjOIIIjjO",  # 9  a chute from the hopper, a geode dropping
    "OIiiiOjgjOiiijjO",  # 10 the right side face in shade
    "OiRiOOOOOOiiRjjO",  # 11 rivets; the grindstone's top
    "OiiiOPPppOiiijjO",  # 12 a heavy stone wheel, its face lit upper left
    "OiiOPPpppqOiijjO",  # 13
    "OiOPpppqppqOijjO",  # 14 dressed furrows as single shade pixels
    "OiOPppIjpqqQOIjO",  # 15 the iron hub; its axle's boss on the side face
    "OiOppqjjpqqQOjjO",  # 16
    "OiOpqppqpqqQOjjO",  # 17 the wheel's thick edge shows lower right
    "OiiOqpppqqQQOjjO",  # 18
    "OiiiOqqqqQQOijjO",  # 19
    "OiiiiOQQQQOiijjO",  # 20
    "OiRiiiOOOOiiRjjO",  # 21 rivets; the grindstone's bottom
    "OiiiiiiiiiiiijjO",  # 22
    "OiiiOOOOOOOOijjO",  # 23 the output slot
    "OiiiOjvjjjjOijjO",  # 24 a chip of amethyst inside
    "OiiiOIIIIIIOijjO",  # 25 the slot's lit lip
    "OiiiijjjjjjiijjO",  # 26 its shadow on the housing
    "OjjjjjjjjjjjjjjO",  # 27 the underside, darker
    "OOOOOOOOOOOOOOOO",  # 28
    "OIjO........OijO",  # 29 two short iron legs, lit outer faces
    "OIjO........OijO",  # 30
    "OOOO........OOOO",  # 31
]

CRYSTALARIUM = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "................",  # 4
    ".....OOOOOO.....",  # 5  the glass dome
    "...OOGGgggqOO...",  # 6
    "..OGGgggggggqO..",  # 7  a highlight streak down the upper left
    ".OGGgggggggqqgO.",  # 8  2 px form shadow and 1 px reflected light down the right
    ".OGGgggSSggqqgO.",  # 9  the crystal's point
    ".OGgggSAsSgqqgO.",  # 10 outlined in its darkest blue, not the timber line
    ".OGggSAAasSqqgO.",  # 11 a lit facet left, a shaded facet right
    ".OGggSAAasSqqgO.",  # 12
    ".OGggSAaasSqqgO.",  # 13
    ".OGggSAaasSqqgO.",  # 14
    ".OGggSaassSqqgO.",  # 15
    ".OggqSaassSqqgO.",  # 16
    ".OggqSaasSSqqgO.",  # 17
    ".OgqqSSSSSSqqqO.",  # 18 the glass darker at its foot
    "OOOOOOOOOOOOOOOO",  # 19 the iron base
    "OIRRIIIIIIIIiijO",  # 20 the collar under the dome, lit
    "OiiiiiiiiiiiijjO",  # 21
    "OjjjjjjjjjjjjjjO",  # 22 its shadow on a dark iron drum
    "OiIiRjjjRjjjRjiO",  # 23 a band of rivets; the drum lit left, round
    "OiIijjSAsSjjjjiO",  # 24 a small blue gem set in the front
    "OiIijjjSSjjjjjiO",  # 25
    "OiIiRjjjRjjjRjiO",  # 26 the lower rivets
    "OnnnnnnnnnnnnnnO",  # 27 the underside, darker
    "OOOOOOOOOOOOOOOO",  # 28
    "OijO........OjjO",  # 29 short round bun feet
    "OjjO........OjjO",  # 30
    ".OO..........OO.",  # 31
]

MACHINES = {
    "machine-charcoal-kiln": (CHARCOAL_KILN, KILN_KEY),
    "machine-furnace": (FURNACE, FURNACE_KEY),
    "machine-geode-crusher": (GEODE_CRUSHER, CRUSHER_KEY),
    "machine-crystalarium": (CRYSTALARIUM, CRYSTAL_KEY),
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
