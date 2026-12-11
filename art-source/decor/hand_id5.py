"""ID5 (note 115): decor finish batch 2, the two lamp posts, the lightning rod and the gourd lantern.

The owner approved the ID1 shapes, ideas and heights: wood lamp post 32, iron lamp post 32,
lightning rod 30, gourd lantern 14 (16 wide); feet on row 31 of a 16x32 cell. This pass finishes
the four by hand to the IR15c7 style key and the ID3 lessons, in the IR16b1 method: one character
per pixel in each GRID, each piece's KEY maps a character to a (ramp, step) of the home palette,
'.' is index 0. Glowing glass and the gourd's face are light, not solids: no timber outline, their
edge is their own deepest warm step, a small `gold` 4 core. The flame and face pixels keep
characters of their own so a later package can animate a flicker on top of these stills:
lantern glass `f g h`, lantern flame `Y @`, gourd face `y Y @`.

Writes `art-source/decor/tall/light-<name>.png` for the four and pastes only their cells into
`art/placed/placed-decor-tall.png` (every other cell untouched).

    python3 art-source/decor/hand_id5.py [--review]

`--review` also renders `art-source/build/review/id5-batch2.png`: the c14 keg, the player and the
four at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite on
the game's ground shadow.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

dt, hk, px = h3.dt, h3.hk, h3.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id5-batch2.png")

# The light, shared by both lamp posts: glass glow (edge, body, bright) and the flame inside.
LIGHT = {
    "O": ("timber", 0),  # outline, the darkest value
    "f": ("wall", 2),    # glass, the glow's deepest warm step (its edge; ID8g: a step down)
    "g": ("wall", 3),    # glass, warm (ID8g: a step down, so the flame shows against it)
    "h": ("wall", 4),    # glass, the halo round the flame (ID8g: a step down)
    "%": ("wall", 5),    # flame, its bright edge and tip (ID8g)
    "Y": ("bloom", 2),   # flame body
    "@": ("gold", 4),    # flame, the white hot core
    "v": ("cream", 3),   # the candle stub, lit (ID8g)
    "V": ("cream", 2),   # the candle stub in shade (ID8g)
}

# The keg's honey wood (as the torch stick).
WOOD = dict(LIGHT, **{
    "2": ("amber", 1),   # form shadow, the underside
    "3": ("amber", 2),   # shade, reflected light
    "m": ("amber", 3),   # mid shade
    "4": ("hair", 5),    # base honey
    "H": ("amber", 4),   # highlight clusters
})

# Dark iron on `silver`: blue grey, sharp glints, so it never reads as the warm `wool` stone.
IRON = dict(LIGHT, **{
    "k": ("silver", 1),  # iron in shade
    "a": ("silver", 2),  # iron base
    "c": ("silver", 3),  # lit iron
    "C": ("silver", 4),  # a glint
})

# The rod: grey green glass balls on `sage` (ID5b: on `silver` they read as the iron lamp's
# metal or as stone), an iron spike and rod on `silver`, a stand in the cask's dark wood.
ROD = {
    "O": ("timber", 0),
    "N": ("sage", 1),    # glass, form shadow
    "n": ("sage", 2),    # glass, shade, reflected light
    "M": ("sage", 3),    # glass base, grey green
    "L": ("sage", 4),    # glass, lit
    "k": ("silver", 1),  # iron in shade
    "r": ("silver", 2),  # iron rod
    "R": ("silver", 4),  # iron rod, lit
    "S": ("silver", 5),  # the spike's lit edge
    "W": ("cream", 4),   # the glass glint, one hard pixel
    "E": ("hair", 5),    # stand, lit edge
    "D": ("hair", 4),    # stand base
    "d": ("hair", 3),    # stand shade
    "b": ("hair", 2),    # stand form shadow
}

# The gourd: a deep `wall` rind, a green stem, a face of light (edge `wall` 5, body, gold core).
GOURD = {
    "O": ("timber", 0),
    "G": ("wall", 3),    # lit rind (ID5b: one step down so the glowing face stands out)
    "g": ("wall", 2),    # base rind, a deep burnt orange
    "q": ("wall", 1),    # shade, rib grooves
    "Q": ("wall", 0),    # form shadow, the underside
    "S": ("crop", 4),    # stem, lit
    "s": ("crop", 2),    # stem
    "e": ("wall", 3),    # face, the mouth's inside, behind the flame (ID8g)
    "y": ("wall", 5),    # face, the glow's deepest warm step (its edge)
    "Y": ("bloom", 2),   # face, glow (in the mouth: the flame)
    "@": ("gold", 4),    # face, the core
}

WOOD_LAMP = [  # 32 px: a box lantern with thick wooden corner posts under a low hipped cap
    ".......OO.......",  # 0 a knob on the cap
    "......OH3O......",  # 1
    "....OOOOOOOO....",  # 2
    "...OHH444m32O...",  # 3 the cap's upper slope, lit top left
    "..O4444mmm322O..",  # 4 the eave's face, overhanging
    "..OOOOOOOOOOOO..",  # 5 the eave's dark underside
    "...OHOfghfO3O...",  # 6 corner posts: lit left, shaded right
    "...O4Ogh%hO3O...",  # 7 ID8g: a candle flame, its tip leaning right, a halo round it
    "...O4Og%YhO3O...",  # 8
    "...O4Oh@YhO2O...",  # 9 the core low and left
    "...O4OfvVfO2O...",  # 10 the candle stub
    "...OOOOOOOOOO...",  # 11
    "...OH444m332O...",  # 12 the tray under the lantern
    "....OOOOOOOO....",  # 13
    "......O32O......",  # 14 the post in the tray's shadow
    "......OH3O......",  # 15 a highlight cluster
    "......OH3O......",  # 16
    "......O43O......",  # 17
    "......O43O......",  # 18
    "......O4mO......",  # 19 a grain mark
    "......O43O......",  # 20
    "......O43O......",  # 21
    "......O43O......",  # 22
    "......O43O......",  # 23
    "......O4mO......",  # 24
    "......O43O......",  # 25
    "......O43O......",  # 26
    "......O32O......",  # 27 darker to the foot
    ".....OO43OO.....",  # 28 the foot, seen a little from above
    "....OH44m32O....",  # 29 its lit top
    "....O43m322O....",  # 30 its face
    "....OOOOOOOO....",  # 31
]

IRON_LAMP = [  # 32 px: a tapered lantern in a thin iron frame under a pointed cap
    ".......OO.......",  # 0
    "......OcaO......",  # 1 the pointed cap
    ".....OcaakO.....",  # 2
    "....OCcaakkO....",  # 3 a glint top left
    "..OcaaaaaakkkO..",  # 4 the brim
    "...OOOOOOOOOO...",  # 5
    "...OafgghgfkO...",  # 6 wide glass at the top, a 1 px frame
    "...Oagh%hgfkO...",  # 7 ID8g: a candle flame, its tip leaning left, a halo round it
    "...Oagh%YhfkO...",  # 8
    "....OahY@hkO....",  # 9 the lantern tapers, the core low and right
    ".....OavVkO.....",  # 10 the candle stub in the socket
    ".....OcaakO.....",  # 11 the socket collar
    "......OakO......",  # 12 the post in the collar's shadow
    "......OckO......",  # 13 a hard glint, iron not stone
    "......OckO......",  # 14
    "......OakO......",  # 15
    "......OakO......",  # 16
    "......OakO......",  # 17
    "......OakO......",  # 18
    "......OakO......",  # 19
    "......OakO......",  # 20
    "......OakO......",  # 21
    "......OakO......",  # 22
    "......OakO......",  # 23
    ".....OCcakO.....",  # 24 a collar
    "......OakO......",  # 25
    "......OckO......",  # 26
    "......OakO......",  # 27
    ".....OCcakO.....",  # 28 a collar on the stepped foot
    "....OCcaakkO....",  # 29
    "...OcaaaakkkO...",  # 30
    "...OOOOOOOOOO...",  # 31
]

LIGHTNING_ROD = [  # 30 px: an iron spike and rod, three sage glass balls, a wooden stand
    ".......OO.......",  # 2 the spike, iron
    "......OSrO......",  # 3
    "......ORrO......",  # 4
    "......OOOO......",  # 5 the small ball
    ".....OLWMnO.....",  # 6 one hard white glint: glass
    ".....OMMnNO.....",  # 7
    ".....OMnNnO.....",  # 8 reflected light low right
    "......OOOO......",  # 9
    "......ORrO......",  # 10 the iron rod
    "......OOOO......",  # 11 the middle ball
    ".....OMLMnO.....",  # 12
    "....OLWLMnNO....",  # 13 the glint top left, a lit halo round it
    "....OMLMMnNO....",  # 14
    "....OMMnNMnO....",  # 15 a light crescent low right: glass, not a pea
    ".....OnNMnO.....",  # 16
    "......OOOO......",  # 17
    "......ORrO......",  # 18 the rod
    ".....OOOOOO.....",  # 19 the big ball
    "....OMLLMMnO....",  # 20
    "...OLLWLMMnNO...",  # 21 the glint, a small lit halo
    "...OMMLMMnNNO...",  # 22
    "...OMMMnNNMnO...",  # 23 the form shadow, light gathered low right, the rim
    "....OMnNNMnO....",  # 24 the crescent continues: glass, not a pea
    ".....OOOOOO.....",  # 25
    "......OrkO......",  # 26 the rod in the ball's shadow
    "..OOOOOOOOOOOO..",  # 27 the stand: a stout block, wider than the big ball
    "..OEEEEDDDDdbO..",  # 28 its lit top, seen a little from above
    "..ODDbDDDDddbO..",  # 29 its face, a grain mark
    "..ODdOOOOOODbO..",  # 30 two thick legs, the underside between them
    "..OOOO....OOOO..",  # 31
]

GOURD_LANTERN = [  # 14 px, 16 wide: a squat ribbed gourd, our own happy face, a curled stem
    "......OOOO......",  # 18 the stem rises left of centre and hooks over to the right
    ".....OSsssO.....",  # 19
    "..OOOOSsOsOOOO..",  # 20 the hook's tip drops past the hole
    ".OGGGqSsgqsgqqO.",  # 21 a hollow round the stem, the tendril curls onto the rind
    "OGGGGqgggggsgqqO",  # 22 rib grooves near the stem
    "OGGGqggggggggqqO",  # 23
    "OGGyYyggggyYyqqO",  # 24 the eyes: arches, a happy squint (not triangles)
    "OGGYgYggggYgYqqO",  # 25
    "OGggggggggggggqO",  # 26 the lit side ends above the middle
    "OggyeeeyYyeeyqqO",  # 27 ID8g: an open smile, a candle flame seen inside it
    "OgggyeyYYyeyqqqO",  # 28
    "Oqgqggy@@ygqqqQO",  # 29 the core low in the middle, rib grooves darker to the right
    ".OgqgggggggqqQO.",  # 30 the underside
    "..OOOOOOOOOOOO..",  # 31 closed under the corners
]

PIECES = {
    "light-wood-lamp-post": (WOOD_LAMP, WOOD),
    "light-iron-lamp-post": (IRON_LAMP, IRON),
    "light-lightning-rod": (LIGHTNING_ROD, ROD),
    "light-gourd-lantern": (GOURD_LANTERN, GOURD),
}


def review(built):
    """The id3 layout: keg, player and the four at 8x and 3x on a light floor, then 1x."""
    pal = px.variant_palette("home")
    keg = Image.fromarray(px.to_rgba(np.array(Image.open(hk.PNG)), pal), "RGBA")
    ims = [keg, hk.player()] + [Image.fromarray(px.to_rgba(a, pal), "RGBA") for a in built.values()]
    grass, floor, light = (120, 140, 70, 255), (110, 80, 55, 255), (224, 218, 200, 255)
    rows = [[h3.scene(ims, 8, light, "grass", 32)],
            [h3.scene(ims, 3, light, "grass", 12)],
            [h3.scene(ims, 1, grass, "grass", 6), h3.scene(ims, 1, floor, "dirt", 6)]]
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
    built = {n: h3.build(g, k) for n, (g, k) in PIECES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(h3.TALL, n + ".png"))
    h3.paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        review(built)
        print("review", REVIEW)
        for n, a in built.items():
            print(n, hk.bbox_bands(a))


if __name__ == "__main__":
    main()
