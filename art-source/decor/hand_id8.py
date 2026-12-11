"""ID8 (note 115): decor finish batch 4, the gravestone, the hay bale and the two lanterns.

The owner approved the ID1 shapes, ideas and heights: gravestone 25, ornamental hay bale 22,
keepsake lantern 20, hollow lantern 20 (both lanterns our own takes); feet on row 31 of a 16x32
cell. This pass finishes the four by hand to the IR15c7 style key and the ID3 to ID7 lessons, in
the IR16b1 method: one character per pixel in each GRID, each piece's KEY maps a character to a
(ramp, step) of the home palette, '.' is index 0. The lantern light is not a solid: no timber
outline, its edge is its own deepest warm step, a small `gold` 4 core. The light pixels keep
characters of their own so a later package can animate a flicker on top of these stills:
keepsake paper `f g h`, keepsake glow `Y @`; hollow lantern cut outs `y Y @`.

Writes `art-source/decor/tall/<name>.png` for the four and pastes only their cells into
`art/placed/placed-decor-tall.png` (every other cell untouched).

    python3 art-source/decor/hand_id8.py [--review]

`--review` also renders `art-source/build/review/id8-batch4.png`: the c14 keg, the player and the
four at 8x on a light floor, then at 3x, then at 1x on grass and on a wood floor, every sprite on
the game's ground shadow.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402
import hand_id5 as h5  # noqa: E402

dt, hk, px = h3.dt, h3.hk, h3.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id8-batch4.png")

# The gravestone: one pale slab of the stone chest's cool grey `wool`, a darker plinth.
GRAVE = {
    "O": ("timber", 0),  # outline
    "H": ("wool", 5),    # the lit top edge and left edge, the engraving's lit lower lip
    "L": ("wool", 4),    # the slab face, base
    "b": ("wool", 3),    # the face in shade, low right
    "s": ("wool", 2),    # the right side face
    "f": ("wool", 1),    # the side face's form shadow
    "e": ("wool", 2),    # an engraved groove
    "P": ("wool", 3),    # plinth, lit top
    "p": ("wool", 2),    # plinth face
    "q": ("wool", 1),    # plinth, shaded end
    "G": ("meadow", 4),  # moss, lit
    "g": ("meadow", 3),  # moss
}

# The hay bale: `gold` straw (the ID1 golden straw), bands of the cask's dark wood, a board of the
# keg's honey wood.
HAY = {
    "O": ("timber", 0),
    "W": ("gold", 4),    # straw highlight strands, the cut tips
    "T": ("gold", 3),    # lit straw
    "t": ("gold", 2),    # straw base
    "u": ("gold", 1),    # straw shade, the crease between bundles
    "v": ("gold", 0),    # the deepest straw, at the foot
    "D": ("hair", 4),    # band, lit
    "d": ("hair", 3),    # band
    "b": ("hair", 2),    # band in shade
    "H": ("amber", 4),   # board highlight
    "4": ("hair", 5),    # board, honey base
    "m": ("amber", 3),   # board mid shade
    "3": ("amber", 2),   # board face
    "2": ("amber", 1),   # board form shadow
}

# The keepsake lantern: the lamp post's honey wood crook (h5.WOOD) and its light characters, a
# paper lantern lit from inside with red `cloth` caps.
KEEPSAKE = dict(h5.WOOD, **{
    "f": ("wall", 4),    # paper edge (ID8c: a step up from the lamp glass, so it reads lit)
    "r": ("wall", 3),    # paper ribs (ID8g)
    "g": ("wall", 4),    # paper (ID8g: its own key; one step under the halo)
    "h": ("wall", 5),    # paper, the halo round the flame (ID8g)
    "C": ("cloth", 4),   # cap, lit
    "R": ("cloth", 3),   # cap
    "c": ("cloth", 2),   # cap in shade
})

# The hollow lantern: a grey brown `bark` log, a lid and foot of the cask's dark wood, a dark
# iron bail; the cut outs are light (edge `wall` 5, body `bloom` 2, a `gold` 4 core, as the gourd).
HOLLOW = {
    "O": ("timber", 0),
    "H": ("bark", 5),    # bark, lit
    "h": ("bark", 4),    # bark base
    "m": ("bark", 3),    # bark ridge, shade
    "n": ("bark", 2),    # bark form shadow
    "E": ("hair", 5),    # lid and foot, lit
    "D": ("hair", 4),    # lid and foot base
    "d": ("hair", 3),    # lid edge
    "b": ("hair", 2),    # lid and foot in shade
    "C": ("silver", 4),  # bail glint
    "c": ("silver", 3),  # bail, lit
    "a": ("silver", 2),  # bail base
    "k": ("silver", 1),  # bail in shade
    "e": ("wall", 4),    # cut out, the dim inside beside the flame (ID8g)
    "y": ("wall", 5),    # cut out, the glow's deepest warm step (its edge)
    "Y": ("bloom", 2),   # cut out, glow (in the moon: the flame)
    "@": ("gold", 4),    # cut out, the core
}

GRAVESTONE = [  # 25 px: a pale slab, an arched top, a centred epitaph, moss, a sunk plinth
    ".....OOOOOOO....",  # 0 the arch
    "...OOHHHHHHsOO..",  # 1 the lit top edge
    "..OHHLLLLLLLsfO.",  # 2
    "..OHLLLLLLLLsfO.",  # 3
    "..OHLeeeeeeLsfO.",  # 4 a name line, engraved, centred
    "..OHLLHHHHHHsfO.",  # 5 the groove's lit lower lip
    "..OHLLLLLLLLsfO.",  # 6
    "..OHLLeeeeLLsfO.",  # 7 a short line
    "..OHLLLHHHHLsfO.",  # 8
    "..OHLLLLLLLLsfO.",  # 9
    "..OHLeeeeeeLsfO.",  # 10
    "..OHLLHHHHHHsfO.",  # 11
    "..OHLLLLLLLLsfO.",  # 12
    "..OHLLLLLLLbsfO.",  # 13 the form shadow gathers low right
    "..OLLLLLLLLbsfO.",  # 14
    "..OLLLLLLLbbsfO.",  # 15
    "..OLLLLLLbbbsfO.",  # 16
    "..OLGLLLbbbbsfO.",  # 17 a moss spot
    "..OGLLLbbbbbsfO.",  # 18
    "..OgGLbbbbbbsfO.",  # 19 moss creeping up from the foot
    "..OggGbbbbbsffO.",  # 20 sunk into the plinth
    ".OOOOOOOOOOOOOOO",  # 21
    ".OLPPPPPPPPPPpqO",  # 22 the plinth's lit top
    ".OppppppppppppqO",  # 23 its face
    ".OOOOOOOOOOOOOOO",  # 24
]

HAY_BALE = [  # 22 px: three upright straw bundles, two bands, a low board
    ".......OO.......",  # 0 the middle bundle's rounded top, a row higher
    "...OO.OWWO.OO...",  # 1
    "..OWTOTWTuOTtO..",  # 2 the outer bundles' tops, a dip between
    ".OWTtuTWTuTTtuO.",  # 3 strands, a highlight strand per bundle
    ".OTWtuTWtuTtTuO.",  # 4 the strands wander a pixel: straw, not staves
    "TOTWuuTtWuTtTuO.",  # 5 a stray wisp out the left side
    ".OTTuuTtWuTTtuO.",  # 6
    "..ODDDDDDDddbO..",  # 7 the upper band ties the bundles in
    ".OttuutuuuttuvO.",  # 8 its shadow on the straw
    ".OWTtuTTtuTWtuO.",  # 9
    ".OWTtuTWtuTTtuOu",  # 10 a wisp out the right side, in shade
    ".OTWtuTWuuTtTuO.",  # 11
    ".OTWuuTtWuTtTuO.",  # 12
    ".OTttuttuuttuvO.",  # 13
    "..ODDDDDDDddbO..",  # 14 the lower band
    ".OttuutuuuttuvO.",  # 15 its shadow
    ".OTtuuTtuuttuvO.",  # 16
    ".OtuuvtuuvtuvvO.",  # 17 the straw's foot, in the board's shadow
    "OOOOOOOOOOOOOOOO",  # 18
    "OHH444444444m32O",  # 19 the board's lit top
    "Om3333333333322O",  # 20 its face
    "OOOOOOOOOOOOOOOO",  # 21
]

KEEPSAKE_LANTERN = [  # 20 px: a paper lantern hung from the arm of a wooden crook
    "..OOOOOOOOOOOO..",  # 0
    "..OH444444443O..",  # 1 the arm, lit top
    "..O3333333343O..",  # 2 its underside
    "..OOOOOOOOO43O..",  # 3
    ".....O....O43O..",  # 4 the cord
    "...OCRcO..OH3O..",  # 5 the red top cap
    "...fgggf..OH3O..",  # 6 paper lit from inside: no outline
    "..fghYhgf.O43O..",  # 7 ID8g: a candle flame shows through the paper, its tip
    "..frhYhrf.O43O..",  # 8 a rib, broken by the flame's halo
    "..fgY@Ygf.O4mO..",  # 9 the flame at its widest, the core
    "..frhYhrf.O43O..",  # 10 a rib; the flame narrows to the wick
    "..fgggggf.O43O..",  # 11
    "...fgggf..O43O..",  # 12
    "...ORRcO..O43O..",  # 13 the bottom cap
    "....OcO...O43O..",  # 14 a tassel
    ".....O....O4mO..",  # 15
    "..........O43O..",  # 16
    ".........OO43OO.",  # 17 the foot
    "........OH44m32O",  # 18
    "........OOOOOOOO",  # 19
]

HOLLOW_LANTERN = [  # 20 px: a hollowed log, a moon and a star cut out, a lid, an iron bail
    "......OOOO......",  # 0
    ".....OCcakO.....",  # 1 the bail's arc, a glint top left
    "....OcOOOOkO....",  # 2
    "....OaO..OkO....",  # 3 its legs
    "...OOOOOOOOOO...",  # 4 the lid, a slice seen from above
    "..OEEDDDDDDdbO..",  # 5 its lit top
    "..ODddddddbbbO..",  # 6 its edge
    "..OOOOOOOOOOOO..",  # 7
    "...OmmmnmmnnO...",  # 8 the bark in the lid's shadow
    "...OHhYehhmnO...",  # 9 the moon, a crescent opening right; ID8g: a flame's tip
    "...OHYYmhhmnO...",  # 10 the flame's body
    "...OH@YmhhmnO...",  # 11 its core low in the moon
    "...OHhyehhmnO...",  # 12
    "...OHhhmhymnO...",  # 13 the star, a four point sparkle
    "...OHhhmY@YnO...",  # 14
    "...OHhhmhymnO...",  # 15
    "...OhhmmmmnnO...",  # 16
    "..OOOOOOOOOOOO..",  # 17 the foot
    "..OEDDDDDDDdbO..",  # 18
    "..OOOOOOOOOOOO..",  # 19
]

PIECES = {
    "farmdecor-gravestone": (GRAVESTONE, GRAVE),
    "farmdecor-ornamental-hay-bale": (HAY_BALE, HAY),
    "farmdecor-keepsake-lantern": (KEEPSAKE_LANTERN, KEEPSAKE),
    "farmdecor-hollow-lantern": (HOLLOW_LANTERN, HOLLOW),
}


def main():
    built = {n: h3.build(g, k) for n, (g, k) in PIECES.items()}
    for n, a in built.items():
        px.write_indexed(a, os.path.join(h3.TALL, n + ".png"))
    h3.paste(built)
    print("wrote and pasted", ", ".join(built))
    if "--review" in sys.argv:
        h5.REVIEW = REVIEW
        h5.review(built)
        print("review", REVIEW)


if __name__ == "__main__":
    main()
