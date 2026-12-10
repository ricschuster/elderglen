"""ID1 (note 115): shape sheet for the standing decor, silhouette and mass only.

The finished tall machines (the c14 keg first) are the family key. Before any finish work the
owner judges the 25 standing decor pieces of `art/placed/placed-decor.json` as blockouts in one
look: a hand drawn grid per piece (one character per pixel, no scripted shapes), a closed
`timber` 0 outline and three flat tones per material (light, mid, dark), light from the top left.
No texture, seams, highlights or polish. Heights follow the owner's reference screenshots (look
only, never copied or sampled, ADR 0002), measured against the farmer and scaled to our 31 px
player. Feet on the bottom row: one tile pieces in a 16x32 cell, the bird house in 16x48, the
2x2 doghouses and cat trees in 32x48.

Writes only the review image, never `art/placed/placed-decor.png` or its json:

    python3 art-source/decor/shapes_id1.py

`art-source/build/review/id1-shapes.png`: three rows at 4x on a light floor (lights, chests,
farm decor), each named, the c14 keg and the player at the start of each row; then all 25, the
keg and the player at 1x on grass and on a wood floor. Every standing sprite has the game's
ground shadow under it.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REDRAW = os.path.join(HERE, "..", "placed-machines", "redraw")
sys.path.insert(0, REDRAW)
import draw_machines_tall as dt  # noqa: E402
import hand_keg_c14 as k14  # noqa: E402
import review_shadow as rs  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "id1-shapes.png")
KEG = os.path.join(dt.OUT, "machine-keg.png")

# Three flat tones per material: light, mid, dark. The outline is timber 0.
KEY = {
    "O": ("timber", 0), "B": ("timber", 1),                     # outline; dark interiors, holes
    "W": ("hair", 5), "w": ("amber", 3), "v": ("amber", 2),     # honey wood (the keg's)
    "D": ("hair", 4), "d": ("hair", 3), "b": ("hair", 2),       # dark wood (the cask)
    "H": ("bark", 4), "h": ("bark", 3), "m": ("bark", 2),       # grey brown wood (dark variants)
    "I": ("stone", 3), "i": ("stone", 2), "j": ("stone", 1),    # stone, iron bands
    "P": ("stone", 4), "p": ("stone", 3), "n": ("stone", 2),    # pale stone (the gravestone)
    "N": ("silver", 3), "M": ("silver", 2), "L": ("silver", 1),  # dark iron
    "S": ("silver", 4), "s": ("silver", 3), "z": ("silver", 2),  # grey green metal (the rod)
    "Y": ("gold", 4), "y": ("gold", 3), "#": ("wall", 3),       # fire and glow
    "G": ("wall", 4), "g": ("wall", 3), "q": ("wall", 2),       # gourd rind
    "E": ("crop", 3), "F": ("crop", 2),                         # gourd stem
    "T": ("gold", 3), "t": ("gold", 2), "u": ("gold", 1),       # golden straw
    "K": ("roof", 4), "k": ("roof", 3), "x": ("roof", 2),       # clay tile roof
    "Z": ("shingle", 4), "V": ("shingle", 3), "X": ("shingle", 2),  # slate roof (dark doghouse)
    "C": ("cream", 4), "c": ("cream", 3), "e": ("cream", 2),    # cream carpet
    "A": ("wool", 4), "a": ("wool", 3), "r": ("wool", 2),       # grey carpet (dark cat tree)
    "R": ("cloth", 4), "f": ("cloth", 3), "o": ("cloth", 2),    # red cloth: toy, lantern caps
}

# Each grid is listed from its top row down to the feet row; blank rows above are added.
# Cell size per piece: (16, 32) unless named here.
CELL = {"farmdecor-bird-house": (16, 48), "farmdecor-doghouse": (32, 48),
        "farmdecor-dark-doghouse": (32, 48), "farmdecor-cat-tree": (32, 48),
        "farmdecor-dark-cat-tree": (32, 48)}

FLAME = [  # the shared fire on the braziers, six rows
    ".......OO.......",
    "......OYyO......",
    ".....OYYy#O.....",
    "....OYYYy##O....",
    "...OYYYYyy##O...",
    "..OYYYYyyy###O..",
]

SHAPES = {
    "light-torch": [  # a short stick with a flame and an iron collar
        ".......OO.......",
        "......OYyO......",
        ".....OYYy#O.....",
        ".....OYYy#O.....",
        "......O##O......",
        "......OIjO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OOOO......",
    ],
    "light-campfire": [  # crossed logs and a flame inside a ring of stones
        ".......OO.......",
        "......OYyO......",
        ".....OYYy#O.....",
        "..OO.OYYy#O.OO..",
        "..OWOOYYy#OOdO..",
        "...OWOYy##OdO...",
        "....OWOOOOdO....",
        "OOOOOOOOOOOOOOOO",
        "OIIiOIIiOIIiOIjO",
        "OIijOIijOiijOijO",
        "OijjOijjOijjOjjO",
        "OOOOOOOOOOOOOOOO",
    ],
    "light-wood-brazier": FLAME + [  # a wooden bowl on a post and a round foot
        ".OOOOOOOOOOOOOO.",
        ".OWWWWWWWWWWwvO.",
        "..OWwwwwwwwwvO..",
        "...OWwwwwwvvO...",
        "....OOOOOOOO....",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        ".....OOWvOO.....",
        "....OWWwwvvO....",
        "...OWwwwwwvvO...",
        "...OOOOOOOOOO...",
    ],
    "light-stone-brazier": FLAME + [  # a deep stone bowl on a thick stem and a stepped foot
        "OOOOOOOOOOOOOOOO",
        "OIIIIIIIIIIIIijO",
        "OIiiiiiiiiiiijjO",
        ".OIiiiiiiiiijjO.",
        ".OIiiiiiiiiijjO.",
        "..OIiiiiiiijjO..",
        "...OOOOOOOOOO...",
        ".....OIiijO.....",
        ".....OIiijO.....",
        ".....OIiijO.....",
        ".....OIiijO.....",
        ".....OIiijO.....",
        ".....OIiijO.....",
        "....OOIiijOO....",
        "...OIIiiiijjO...",
        "..OIIiiiiiijjO..",
        "..OijjjjjjjjjO..",
        "..OOOOOOOOOOOO..",
    ],
    "light-wood-lamp-post": [  # a lantern under a wooden cap on a wooden post
        ".......OO.......",
        "......OWvO......",
        "....OOOOOOOO....",
        "...OWWWWWwwvO...",
        "..OOOOOOOOOOOO..",
        "...OWOYYyyOvO...",
        "...OWOYYyyOvO...",
        "...OWOYYyyOvO...",
        "...OWOYyy#OvO...",
        "...OWOyy##OvO...",
        "..OOOOOOOOOOOO..",
        "...OWWWWwwwvO...",
        "....OOOOOOOO....",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        "......OWvO......",
        ".....OOWvOO.....",
        "....OWWwwvvO....",
        "....OWwwwvvO....",
        "....OOOOOOOO....",
    ],
    "light-iron-lamp-post": [  # a lantern under a pointed iron cap, a collared post, a stepped foot
        ".......OO.......",
        "......ONLO......",
        ".....ONNMLO.....",
        "....ONNNMMLO....",
        "...OOOOOOOOOO...",
        "...ONOYYyyOLO...",
        "...ONOYYyyOLO...",
        "...ONOYYyyOLO...",
        "...ONOYyy#OLO...",
        "...ONOyy##OLO...",
        "...OOOOOOOOOO...",
        "....ONNMMLLO....",
        ".....OOOOOO.....",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        ".....ONNMLO.....",
        "......ONLO......",
        "......ONLO......",
        "......ONLO......",
        ".....ONNMLO.....",
        "....ONNNMMLO....",
        "...ONNNNMMLLO...",
        "...OOOOOOOOOO...",
    ],
    "light-lightning-rod": [  # a spike and three stacked balls on a rod, on a wooden stand
        ".......OO.......",
        "......OSzO......",
        "......OSzO......",
        "......OSzO......",
        ".....OOOOOO.....",
        "....OSSsszzO....",
        "....OSsssszO....",
        ".....OOOOOO.....",
        "......OSzO......",
        "......OSzO......",
        "....OOOOOOOO....",
        "...OSSssssszO...",
        "...OSssssszzO...",
        "...OsssssszzO...",
        "....OOOOOOOO....",
        "......OSzO......",
        "......OSzO......",
        "...OOOOOOOOOO...",
        "..OSSssssssszO..",
        "..OSsssssssszO..",
        "..OSssssssszzO..",
        "..OsssssssszzO..",
        "...OOOOOOOOOO...",
        "......OSzO......",
        "......OSzO......",
        "......OSzO......",
        "....OOOOOOOO....",
        "...ODDDDDddbO...",
        "...OdbO..OdbO...",
        "...OOOO..OOOO...",
    ],
    "light-gourd-lantern": [  # a squat carved gourd, a glowing face, a curled stem
        "........OO......",
        ".......OEFO.....",
        "..OOOOOOEFOOOO..",
        ".OGGGGGGgggggqO.",
        "OGGGGGGgggggqqqO",
        "OGGYYGGggYYggqqO",
        "OGGYYGGggYYggqqO",
        "OGGGGGGgYggggqqO",
        "OGGYGYGYgYgYgqqO",
        "OGGYYYYYyyyygqqO",
        "OGGGYYYyyyggqqqO",
        "OgGGGGGgggggqqqO",
        ".OgggggggggqqqO.",
        "..OOOOOOOOOOOO..",
    ],
    "chest-chest": [  # a wooden box with a rounded lid, two iron bands, a brass lock
        "..OOOOOOOOOOOO..",
        ".OWIWWWWWWWWIwO.",
        "OWWIWWWWWWWWIwvO",
        "OWwIwwwwwwwwIvvO",
        "OwwIwwwwwwwwIvvO",
        "OOOOOOOOOOOOOOOO",
        "OWwIwwwOOwwwIvvO",
        "OWwIwwOYyOwwIvvO",
        "OWwIwwwOOwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OvvjvvvvvvvvjvvO",
        "OOOOOOOOOOOOOOOO",
    ],
    "chest-big-chest": [  # taller, with a domed lid
        "....OOOOOOOO....",
        "..OOWIWWWWIwOO..",
        ".OWWWIWWWWIwwvO.",
        "OWWWWIWWWWIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OwwwwIwwwwIwwvvO",
        "OwwwwIwwwwIwvvvO",
        "OOOOOOOOOOOOOOOO",
        "OWwwwIwOOwIwwvvO",
        "OWwwwIOYyOIwwvvO",
        "OWwwwIwOOwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OvvvvjvvvvjvvvvO",
        "OOOOOOOOOOOOOOOO",
    ],
    "chest-open-chest": [  # the lid upright behind the box, its inner face showing
        "..OOOOOOOOOOOO..",
        ".OvvjvvvvvvjvbO.",
        ".OwvjvvvvvvjvbO.",
        ".OwvjvvvvvvjvbO.",
        ".OwvjvvvvvvjvbO.",
        ".OwvjvvvvvvjvbO.",
        ".OOOOOOOOOOOOOO.",
        "OwBBBBBBBBBBBBvO",
        "OwBBBBBBBBBBBBvO",
        "OOOOOOOOOOOOOOOO",
        "OWwIwwwOOwwwIvvO",
        "OWwIwwOYyOwwIvvO",
        "OWwIwwwOOwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OWwIwwwwwwwwIvvO",
        "OvvjvvvvvvvvjvvO",
        "OOOOOOOOOOOOOOOO",
    ],
    "chest-open-big-chest": [
        "....OOOOOOOO....",
        "..OOvjvvvvjvOO..",
        ".OwvvjvvvvjvvbO.",
        "OwwvvjvvvvjvvbbO",
        "OwwvvjvvvvjvvbbO",
        "OwwvvjvvvvjvvbbO",
        "OwwvvjvvvvjvvbbO",
        "OwwvvjvvvvjvvbbO",
        "OOOOOOOOOOOOOOOO",
        "OwBBBBBBBBBBBBvO",
        "OwBBBBBBBBBBBBvO",
        "OOOOOOOOOOOOOOOO",
        "OWwwwIwOOwIwwvvO",
        "OWwwwIOYyOIwwvvO",
        "OWwwwIwOOwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OWwwwIwwwwIwwvvO",
        "OvvvvjvvvvjvvvvO",
        "OOOOOOOOOOOOOOOO",
    ],
    "farmdecor-gravestone": [  # a pale slab with rounded corners, engraved dashes, a sunk base
        "...OOOOOOOOOO...",
        "..OPPPPPPPPpnO..",
        "..OPPPPPPPPpnO..",
        "..OPpppppppnnO..",
        "..OPpnnnnnpnnO..",
        "..OPpppppppnnO..",
        "..OPppnnnppnnO..",
        "..OPpppppppnnO..",
        "..OPpnnnnppnnO..",
        "..OPpppppppnnO..",
        "..OPpnnnpppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        "..OPpppppppnnO..",
        ".OOOOOOOOOOOOOO.",
        ".OIIiiiiiiiijjO.",
        ".OijjjjjjjjjjjO.",
        ".OOOOOOOOOOOOOO.",
    ],
    "farmdecor-ornamental-hay-bale": [  # an upright sheaf tied at the waist, on a low board
        "....OO.OO.OO....",
        "...OTTOTtOttO...",
        "..OTTTTTttttuO..",
        ".OTTTTTTttttuuO.",
        ".OTTTTTTttttuuO.",
        "..OTTTTTtttuuO..",
        "...OTTTTttuuO...",
        "....OTTTttuO....",
        "...OOOOOOOOOO...",
        "...ODDDDddbbO...",
        "...OOOOOOOOOO...",
        "....OTTTttuO....",
        "...OTTTTttuuO...",
        "..OTTTTTtttuuO..",
        ".OTTTTTTttttuuO.",
        ".OTTTTTTttttuuO.",
        ".OTTTTTtttttuuO.",
        ".OtttttttttuuuO.",
        "OOOOOOOOOOOOOOOO",
        "OWWWWWWWWWWWWwvO",
        "OwvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOO",
    ],
    "farmdecor-bird-house": [  # a box under a pitched clay roof, a round hole, a tall post
        ".......OO.......",
        "......OKkO......",
        ".....OKKkkO.....",
        "....OKKKkkxO....",
        "...OKKKKkkxxO...",
        "..OKKKKKkkkxxO..",
        ".OOOOOOOOOOOOOO.",
        "...OWWWWwwvvO...",
        "...OWWwwwwvvO...",
        "...OWwwOOwvvO...",
        "...OWwOBBOvvO...",
        "...OWwOBBOvvO...",
        "...OWwwOOwvvO...",
        "...OWwwwwwvvO...",
        "...OWwwwwwvvO...",
        "...OvvvvvvvvO...",
        "...OOOOOOOOOO...",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        "......ODbO......",
        ".....OODbOO.....",
        "....ODDddbbO....",
        "....OOOOOOOO....",
    ],
    "farmdecor-doghouse": [  # a clay tile roof (side gable) over plank walls, a dark arched door
        "......OOOOOOOOOOOOOOOOOOOO......",
        "......OKKKKKKKKKKKKKKKKKkO......",
        "......OKKKKKKKKKKKKKKKKKkO......",
        ".....OKKKKKKKKKKKKKKKKKKkkO.....",
        ".....OKKKKKKKKKKKKKKKKKKkkO.....",
        ".....OKKKKKKKKKKKKKKKKKKkkO.....",
        "....OKKKKKKKKKKKKKKKKKKKkkkO....",
        "....OKKKKKKKKKKKKKKKKKKKkkkO....",
        "....OKKKKKKKKKKKKKKKKKKKkkkO....",
        "...OkkkkkkkkkkkkkkkkkkkkkxxxO...",
        "...OkkkkkkkkkkkkkkkkkkkkkxxxO...",
        "...OkkkkkkkkkkkkkkkkkkkkkxxxO...",
        "..OkkkkkkkkkkkkkkkkkkkkkkxxxxO..",
        "..OkkkkkkkkkkkkkkkkkkkkkkxxxxO..",
        "..OkkkkkkkkkkkkkkkkkkkkkkxxxxO..",
        ".OkkkkkkkkkkkkkkkkkkkkkkkkxxxxO.",
        ".OkkkkkkkkkkkkkkkkkkkkkkkkxxxxO.",
        ".OkkkkkkkkkkkkkkkkkkkkkkkkxxxxO.",
        "OxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwwwwwwwwwwwwwvvvO...",
        "...OWWwwwwwwwOOOOOOwwwwwwvvvO...",
        "...OWWwwwwwwOOBBBBOOwwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OWWwwwwwOBBBBBBBBOwwwwvvvO...",
        "...OvvvvvvvOBBBBBBBBOvvvvvvvO...",
        "...OOOOOOOOOOOOOOOOOOOOOOOOOO...",
    ],
    "farmdecor-cat-tree": [  # two carpet platforms on posts, a hanging toy, a cubby with a hole
        ".OOOOOOOOOOOOOOOO...............",
        "OCCCCCCCCCCCCCccO...............",
        "OCccccccccccccceO...............",
        "OeeeeeeeeeeeeeeeO...............",
        "OOOOOOOOOOOOOOOOO...............",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "...O...OWvO.....................",
        "..OOO..OWvO.....................",
        ".ORRfO.OWvO.....................",
        ".ORfoO.OWvO.....................",
        "..OOO..OWvO.....................",
        ".......OWvO.....................",
        ".......OWvO.....................",
        ".......OWvO....OOOOOOOOOOOOOOOO.",
        ".......OWvO...OCCCCCCCCCCCCCCccO",
        ".......OWvO...OCcccccccccccccceO",
        ".......OWvO...OeeeeeeeeeeeeeeeeO",
        ".......OWvO...OOOOOOOOOOOOOOOOOO",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".......OWvO...........OWvO......",
        ".OOOOOOOOOOOOOOOOOO...OWvO......",
        ".OCCCCCCCCCCCCCCccO...OWvO......",
        ".OCcccccccccccccceO...OWvO......",
        ".OCccccOOOOOccccceO...OWvO......",
        ".OCcccOBBBBBOcccceO...OWvO......",
        ".OCcccOBBBBBOcccceO...OWvO......",
        ".OCcccOBBBBBOcccceO...OWvO......",
        ".OCcccOBBBBBOcccceO...OWvO......",
        ".OCcccOBBBBBOcccceO...OWvO......",
        ".OCccccOOOOOccccceO...OWvO......",
        ".OCcccccccccccccceO...OWvO......",
        ".OCcccccccccccccceO...OWvO......",
        ".OCcccccccccccccceO...OWvO......",
        ".OeeeeeeeeeeeeeeeeO...OWvO......",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "OWWwwwwwwwwwwwwwwwwwwwwwwwwwwvvO",
        "OvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
    ],
    "farmdecor-keepsake-lantern": [  # a glowing paper lantern hung from a wooden crook
        "...OOOOOOOOOOO..",
        "...OWWWWWWWWvO..",
        "...OOOOOOOOWvO..",
        ".....O....OWvO..",
        "...ORRfO..OWvO..",
        "..OYYYyyO.OWvO..",
        ".OYYYYyy#OOWvO..",
        ".OYYYYyy#OOWvO..",
        ".OYYYyyy#OOWvO..",
        ".OYYyyy##OOWvO..",
        "..OYyy##O.OWvO..",
        "...OfooO..OWvO..",
        "....ORO...OWvO..",
        "..........OWvO..",
        "..........OWvO..",
        "..........OWvO..",
        "..........OWvO..",
        ".........OOWvOO.",
        "........OWWwwvvO",
        "........OOOOOOOO",
    ],
    "farmdecor-hollow-lantern": [  # a hollowed log with a moon and a star cut out, a bail handle
        ".....OOOOOO.....",
        "....OMO..OMO....",
        "....OMO..OMO....",
        "...OOOOOOOOOO...",
        "..ODDDDDDDddbO..",
        "..OOOOOOOOOOOO..",
        "...OHhhhhhmmO...",
        "...OHhYYhhmmO...",
        "...OHYYhhhmmO...",
        "...OHYYhhhmmO...",
        "...OHhYYhhmmO...",
        "...OHhhhhhmmO...",
        "...OHhhhhYmmO...",
        "...OHhhhYYYmO...",
        "...OHhhhhYmmO...",
        "...OHhhhhhmmO...",
        "...OmmmmmmmmO...",
        "..OOOOOOOOOOOO..",
        "..ODDDDDDDddbO..",
        "..OOOOOOOOOOOO..",
    ],
}

# Variants: the same hand drawn grid in another material (a recolour, not a new shape).
STONE = str.maketrans({"W": "I", "w": "i", "v": "j", "I": "M", "j": "L", "b": "L"})
DARK_HOUSE = str.maketrans({"W": "H", "w": "h", "v": "m", "K": "Z", "k": "V", "x": "X"})
DARK_TREE = str.maketrans({"W": "H", "w": "h", "v": "m", "C": "A", "c": "a", "e": "r"})
VARIANTS = {
    "chest-stone-chest": ("chest-chest", STONE),
    "chest-big-stone-chest": ("chest-big-chest", STONE),
    "chest-open-stone-chest": ("chest-open-chest", STONE),
    "chest-open-big-stone-chest": ("chest-open-big-chest", STONE),
    "farmdecor-dark-doghouse": ("farmdecor-doghouse", DARK_HOUSE),
    "farmdecor-dark-cat-tree": ("farmdecor-cat-tree", DARK_TREE),
}
for _name, (_src, _tr) in VARIANTS.items():
    SHAPES[_name] = [r.translate(_tr) for r in SHAPES[_src]]

ROWS = [
    ["light-torch", "light-campfire", "light-wood-brazier", "light-stone-brazier",
     "light-wood-lamp-post", "light-iron-lamp-post", "light-lightning-rod", "light-gourd-lantern"],
    ["chest-chest", "chest-stone-chest", "chest-big-chest", "chest-big-stone-chest",
     "chest-open-chest", "chest-open-stone-chest", "chest-open-big-chest",
     "chest-open-big-stone-chest"],
    ["farmdecor-gravestone", "farmdecor-ornamental-hay-bale", "farmdecor-keepsake-lantern",
     "farmdecor-hollow-lantern", "farmdecor-bird-house", "farmdecor-doghouse",
     "farmdecor-dark-doghouse", "farmdecor-cat-tree", "farmdecor-dark-cat-tree"],
]


def build(name):
    w, h = CELL.get(name, (16, 32))
    rows = SHAPES[name]
    assert len(rows) <= h, (name, len(rows))
    grid = ["." * w] * (h - len(rows)) + rows
    a = np.zeros((h, w), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == w, (name, y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*KEY[ch])
    return a


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def strip(items, k, bg, tint, gap, label=None):
    """(RGBA, is_person) items at scale k, feet on one ground row, game shadows under each."""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    lab = 16 if label else 0
    cws = [max(im.width * k, 124 if label else 0) for im, _ in items]
    out = Image.new("RGBA", (sum(cws) + gap * (len(items) + 1), 50 * k + lab + 2 * gap), bg)
    d = ImageDraw.Draw(out)
    ground = gap + 49 * k
    x = gap
    for i, (im, person) in enumerate(items):
        cw = cws[i]
        cx = x + cw // 2
        size = rs.figure_size() if person else rs.prop_size(im.width)
        rs.under(out, cx, ground, size, tint, k)
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        out.alpha_composite(big, (cx - big.width // 2, ground - big.height))
        if label:
            t = label[i].replace("farmdecor-", "").replace("light-", "").replace("chest-", "")
            w = d.textlength(t, font=font)
            d.text((x + (cw - w) / 2, ground + 4), t, fill=(40, 30, 25), font=font)
        x += cw + gap
    return out


def main():
    pal = px.variant_palette("home")
    built = {n: build(n) for n in SHAPES}
    keg = (Image.open(KEG).convert("RGBA"), False)
    player = (k14.player(), True)
    ims = {n: (rgba(built[n], pal), False) for n in built}
    light = (226, 218, 198, 255)
    rows = []
    for names in ROWS:
        rows.append(strip([keg, player] + [ims[n] for n in names], 4, light, "grass", 8,
                          ["keg (c14)", "player"] + names))
    one = [keg, player] + [ims[n] for names in ROWS for n in names]
    rows.append(strip(one, 1, (120, 140, 70, 255), "grass", 4))
    rows.append(strip(one, 1, (110, 80, 55, 255), "dirt", 4))
    pad = 16
    w = max(r.width for r in rows) + 2 * pad
    h = sum(r.height + pad for r in rows) + pad
    out = Image.new("RGBA", (w, h), (60, 60, 60, 255))
    y = pad
    for r in rows:
        out.alpha_composite(r, (pad, y))
        y += r.height + pad
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)
    print("review", REVIEW, out.size)
    hs = []
    for names in ROWS:
        for n in names:
            ys = np.nonzero(built[n])[0]
            assert ys.max() == built[n].shape[0] - 1, n
            hs.append(f"{n} {ys.max() - ys.min() + 1}")
    print("heights:", ", ".join(hs))


if __name__ == "__main__":
    main()
