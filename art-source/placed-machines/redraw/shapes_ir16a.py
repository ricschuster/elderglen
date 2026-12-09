"""IR16a (note 115): shape sheet for the 16 tall machines, silhouette and mass only.

The c14 keg is the tall machine key. Before any finish work the owner judges all 16 machines as
blockouts in one look: a hand drawn grid per machine (one character per pixel, no scripted
shapes), a closed `timber` 0 outline and three flat tones per material (light, mid, dark), light
from the top left. No texture, seams, highlights or polish. Sizes follow the owner's reference
screenshots (look only, never copied or sampled, ADR 0002), measured against the farmer and kept
relative to our 31 px player; every machine stands in a 16x32 cell with its feet on row 31.

Writes only the review image, never the sheet or `art-source/placed-machines/tall/`:

    python3 art-source/placed-machines/redraw/shapes_ir16a.py

`art-source/build/review/ir16a-shapes.png`: two rows of 8 at 4x on a light floor, each named, the
c14 keg and the player at the start of each row; then all 16, the keg and the player at 1x on
grass and on a wood floor.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402
import hand_keg_c14 as k14  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16a-shapes.png")
KEG = os.path.join(dt.OUT, "machine-keg.png")

# Three flat tones per material: light, mid, dark. The outline is timber 0.
KEY = {
    "O": ("timber", 0),
    "W": ("hair", 5), "w": ("amber", 3), "v": ("amber", 2),     # honey wood (the keg's)
    "D": ("hair", 4), "d": ("hair", 3), "b": ("hair", 2),       # dark wood (the cask)
    "I": ("stone", 3), "i": ("stone", 2), "j": ("stone", 1),    # iron and stone
    "G": ("glass", 3), "g": ("glass", 2), "q": ("glass", 1),    # glass
    "K": ("roof", 4), "k": ("roof", 3), "x": ("roof", 2),       # fired clay (the kiln)
    "Y": ("gold", 4), "y": ("gold", 3), "#": ("wall", 2),       # fire glow, oil, seeds
    "C": ("cream", 4), "c": ("cream", 3), "e": ("cream", 2),    # cheese, mayonnaise, grindstone
    "T": ("thatch", 6), "t": ("thatch", 5), "u": ("thatch", 4),  # thatch (the bee house roof)
    "A": ("azure", 4), "a": ("azure", 3), "s": ("azure", 2),    # crystal
    "F": ("fruit", 4), "f": ("fruit", 3), "r": ("fruit", 2),    # fruit in the jar
    "L": ("linen", 4), "l": ("linen", 3), "n": ("linen", 2),    # warp threads
    "R": ("cloth", 4), "h": ("cloth", 3), "p": ("cloth", 2),    # red cloth
    "S": ("sage", 4), "Z": ("sage", 3), "z": ("sage", 2),       # sage paint (the recycler)
    "E": ("crop", 4), "M": ("crop", 3), "N": ("crop", 2),       # green paint (the worm bin)
    "P": ("root", 4), "Q": ("root", 3), "X": ("root", 2),       # purple dye
}

# Each grid is listed from its top row down to row 31; blank rows above are added.
SHAPES = {
    "cheese-press": [  # a screw press: T handle, crossbeam, two posts, a cheese wheel, a base
        "...OOOOOOOOOO...",  # 3
        "...OIIIIIiijO...",
        "...OOOOIiOOOO...",
        "......OIiO......",
        "......OIiO......",
        ".OOOOOOIiOOOOOO.",  # 8 the crossbeam
        "OWWWWWWIiWWWWWwO",
        "OwwwwwwIiwwwwwvO",
        "OWwOOOOIiOOOOwvO",
        "OWwO..OIiO..OwvO",
        "OWwO..OIiO..OwvO",
        "OWwOOOOOOOOOOwvO",  # 14 the press plate
        "OWwOWWWWWWWWOwvO",
        "OWwOwwwwwwwvOwvO",
        "OWwOOOOOOOOOOwvO",
        "OWwO.OOOOOO.OwvO",  # 18 the cheese wheel
        "OWwOOCCCCccOOwvO",
        "OWwOOccccceOOwvO",
        "OWwOOcccceeOOwvO",
        "OWwO.OOOOOO.OwvO",
        "OWwOOOOOOOOOOwvO",
        "OWWWWWWWWWWWWWwO",  # 24 the base
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOO",
        "OwvO........OwvO",
        "OOOO........OOOO",  # 31
    ],
    "charcoal-kiln": [  # a clay dome, a chimney to the right, a dark mouth with embers
        "..........OOOO..",  # 3
        "..........OKxO..",
        "..........OKxO..",
        ".....OOOOOOKxO..",
        "...OOKKKKKOKxO..",
        "..OKKKKKKKKkkxO.",
        ".OKKKKKKKKkkkxxO",
        ".OKKKKKKKkkkkxxO",
        "OKKKKKKKkkkkkxxO",
        "OKKKKKKkkkkkkxxO",
        "OKKKKKkkkkkkkxxO",
        "OKKKKkkkkkkkkxxO",
        "OKKKKkOOOOkkkxxO",  # 15 the mouth
        "OKKKkOjjjjOkkxxO",
        "OKKKkOjjjjOkkxxO",
        "OKKKkOjjjjOkkxxO",
        "OKKKkOjyyjOkkxxO",
        "OKKKkOyYYyOkkxxO",
        "OkkkkO#yy#OkkxxO",
        "OkkkkOOOOOOkkxxO",
        "OkkkkkkkkkkkkxxO",
        "OkxxxxxxxxxxxxxO",  # 24 the dome's underside
        "OOOOOOOOOOOOOOOO",
        "OIIIIIIIIIIIIIiO",  # 26 the stone footing
        "OiiiiiiiiiiiijjO",
        "OiiiiiiiiiiiijjO",
        "OiiiiiiiiiiiijjO",
        "OiiiiiiiiiiiijjO",
        "OOOOOOOOOOOOOOOO",  # 31
    ],
    "cask": [  # an upright barrel of dark wood, its lid seen from above, three hoops
        "...OOOOOOOOOO...",  # 4
        "..ODDDDDDDDddO..",
        ".ODDDDDDDDDddbO.",
        ".OOOOOOOOOOOOOO.",
        ".OIIIIIIIIiiijO.",  # 8 the top hoop
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "OIIIIIIIIIIIiijO",  # 15 the middle hoop
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "OIIIIIIIIIIIiijO",  # 24 the bottom hoop
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        "ODDdddddddddbbbO",
        ".ODddddddddbbbO.",
        ".ObbbbbbbbbbbbO.",
        "..OOOOOOOOOOOO..",  # 31
    ],
    "bee-house": [  # a hive box under a thatched peak, on two legs
        ".......OO.......",  # 1
        "......OTtO......",
        ".....OTTttO.....",
        "....OTTTtttO....",
        "...OTTTTttttO...",
        "..OTTTTTtttttO..",
        ".OTTTTTTttttttO.",
        "OTTTTTTTttttttuO",
        "OOOOOOOOOOOOOOOO",  # 9 the eave
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwOOOOwwvvO.",  # 18 the entrance slot
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OvvvvvvvvvvvvO.",
        ".OOOOOOOOOOOOOO.",
        "..OWvO....OwvO..",  # 24 the legs
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OOOO....OOOO..",  # 31
    ],
    "mayonnaise-machine": [  # a churn: plunger knob, lid, a round window of cream, two hoops
        "......OOOO......",  # 5
        ".....OIIijO.....",
        "......OOOO......",
        "......OIiO......",
        "......OIiO......",
        "...OOOOIiOOOO...",  # 10 the lid
        "..OWWWWIiWWwvO..",
        "..OOOOOOOOOOOO..",
        "..OWwwwwwwwvvO..",
        "..OWwwwwwwwvvO..",
        "..OIIIIIIIiijO..",
        ".OWwwOOOOwwwvvO.",  # 16 the window
        ".OWwOCCCcOwwvvO.",
        ".OWwOCcccOwwvvO.",
        ".OWwOccceOwwvvO.",
        ".OWwwOOOOwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OIIIIIIIIIiijO.",
        ".OWwwwwwwwwwvvO.",
        ".OvvvvvvvvvvvvO.",
        ".OOOOOOOOOOOOOO.",
        "..OwvO....OwvO..",
        "..OOOO....OOOO..",  # 31
    ],
    "loom": [  # an upright frame loom: top beam, warp threads, beater, red cloth, legs
        "OOOOOOOOOOOOOOOO",  # 6
        "OWWWWWWWWWWWWWwO",
        "OwwwwwwwwwwwwwvO",
        "OWwOOOOOOOOOOwvO",
        "OWwOL.L.L.L.OwvO",  # 10 the warp
        "OWwOL.L.L.L.OwvO",
        "OWwOL.L.L.L.OwvO",
        "OWwOL.L.L.L.OwvO",
        "OWwOL.L.L.L.OwvO",
        "OWwOL.L.L.L.OwvO",
        "OWwOOOOOOOOOOwvO",
        "OWwOWWWWWWwvOwvO",  # 17 the beater bar
        "OWwOOOOOOOOOOwvO",
        "OWwORRRRRhhpOwvO",  # 19 the woven cloth
        "OWwORRRRRhhpOwvO",
        "OWwORRRRhhppOwvO",
        "OWwOOOOOOOOOOwvO",
        "OWWWWWWWWWWWWWwO",  # 23 the cloth beam
        "OwvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOO",
        "OWwO........OwvO",
        "OWwO........OwvO",
        "OWwO........OwvO",
        "OWwO........OwvO",
        "OWwO........OwvO",
        "OOOO........OOOO",  # 31
    ],
    "geode-crusher": [  # an iron housing, a hopper on top, a grindstone wheel, an output slot
        "..OOOOOOOOOOOO..",  # 3 the hopper
        "..OjjjjjjjjjjO..",
        "...OIIIIIIiijO..",
        "....OIIIIiijO...",
        ".....OIIiijO....",
        "OOOOOOOOOOOOOOOO",
        "OIIIIIIIIIIIIiiO",
        "OiiiiiiiiiiiijjO",
        "OiiiiOOOOOOiijjO",  # 11 the grindstone
        "OiiiOCCCCccOijjO",
        "OiiOCCCCCcccOjjO",
        "OiiOCCCCCcccOjjO",
        "OiiOCCCOOcccOjjO",
        "OiiOCCcOOcceOjjO",
        "OiiOCcccccceOjjO",
        "OiiOccccceeeOjjO",
        "OiiiOcccceeOijjO",
        "OiiiiOOOOOOiijjO",
        "OiiiiiiiiiiiijjO",
        "OiiiOOOOOOOOijjO",  # 22 the output slot
        "OiiiOjjjjjjOijjO",
        "OiiiOOOOOOOOijjO",
        "OiiiiiiiiiiiijjO",
        "OiiiiiiiiiiiijjO",
        "OijjjjjjjjjjjjjO",
        "OOOOOOOOOOOOOOOO",
        "OijO........OijO",
        "OijO........OijO",
        "OOOO........OOOO",  # 31
    ],
    "furnace": [  # a stone body with a rounded top, a chimney stub, a glowing mouth
        "......OOOO......",  # 3
        "......OIiO......",
        "......OIiO......",
        "...OOOOIiOOOO...",
        "..OIIIIIIIIiiO..",
        ".OIIIIIIIIIiijO.",
        "OIIIIIIIIIIiijjO",
        "OIIIIIIIIIiiijjO",
        "OIIiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiOOOOOOiijjO",  # 16 the mouth
        "OIiiOYYYYyyOijjO",
        "OIiiOYYYyyyOijjO",
        "OIiiOYYYyyyOijjO",
        "OIiiOYYyyy#OijjO",
        "OIiiOYYyyy#OijjO",
        "OIiiOYyyy##OijjO",
        "OIiiOyyy###OijjO",
        "OIiiOy#####OijjO",
        "OIiiOOOOOOOOijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OijjjjjjjjjjjjjO",
        "OOOOOOOOOOOOOOOO",  # 31
    ],
    "dehydrator": [  # a wooden drying cabinet: a vented cap, a louvred door, short legs
        "...OOOOOOOOOO...",  # 2 the cap
        "..OWWWWWWWWwwO..",
        ".OWWWWWWWWWwwvO.",
        "OOOOOOOOOOOOOOOO",
        ".OWwwwwwwwwwvvO.",
        ".OWOOOOOOOOOvvO.",  # 7 the door
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOvvvvvvvOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOvvvvvvvOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOvvvvvvvOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWIOvvO.",  # 19 the knob
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOWWWWWWwOvvO.",
        ".OWOOOOOOOOOvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OvvvvvvvvvvvvO.",
        ".OOOOOOOOOOOOOO.",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OOOO....OOOO..",  # 31
    ],
    "crystalarium": [  # a glass dome with a blue crystal, on an iron base
        ".....OOOOOO.....",  # 5
        "...OOGGGGggOO...",
        "..OGGGGGgggggO..",
        ".OGGGGgggggggqO.",
        ".OGGGggOOggggqO.",  # 9 the crystal
        ".OGGggOAaOgggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAAasOggqO.",
        ".OGGgOAaasOggqO.",
        ".OGggOOOOOOggqO.",
        "OOOOOOOOOOOOOOOO",  # 19 the base
        "OIIIIIIIIIIIiijO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiAaiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OIiiiiiiiiiiijjO",
        "OijjjjjjjjjjjjjO",
        "OOOOOOOOOOOOOOOO",
        "OijO........OijO",
        "OijO........OijO",
        "OOOO........OOOO",  # 31
    ],
    "seed-maker": [  # a wooden box with a funnel on top and a tray of seeds, short legs
        "...OOOOOOOOOO...",  # 10 the funnel
        "...OvvvvvvvvO...",
        "....OWWWWwwO....",
        ".....OWwvO......",
        ".OOOOOOOOOOOOOO.",
        ".OWWWWWWWWWWwwO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwOOOOOOOwvvO.",  # 19 the seed tray
        ".OWwOYyyyy#OvvO.",
        ".OWwOOOOOOOwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OvvvvvvvvvvvvO.",
        ".OOOOOOOOOOOOOO.",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OWvO....OwvO..",
        "..OOOO....OOOO..",  # 31
    ],
    "recycler": [  # a sage painted box, a lever up the right, a wide mouth in front
        "..........OOOO..",  # 10 the lever's knob
        "..........OIjO..",
        "..........OOOO..",
        "...........OiO..",
        ".OOOOOOOOOOOiOO.",
        ".OSSSSSSSSSSZzO.",
        ".OSZZZZZZZZZZzO.",
        ".OSOOOOOOOOZzzO.",  # 17 the mouth
        ".OSOjjjjjjOZzzO.",
        ".OSOOOOOOOOZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OSZZZZZZZZZzzO.",
        ".OzzzzzzzzzzzzO.",
        ".OOOOOOOOOOOOOO.",
        "..OZzO....OZzO..",
        "..OZzO....OZzO..",
        "..OZzO....OZzO..",
        "..OOOO....OOOO..",  # 31
    ],
    "preserves-jar": [  # a big glass jar of fruit under a red cloth lid, on a wooden crate
        "....OOOOOOOO....",  # 6 the cloth lid
        "...ORRRRRRhpO...",
        "...OOOOOOOOOO...",
        "....OGggggqO....",
        "..OOGggggggqOO..",
        ".OGGgggggggggqO.",
        ".OGGgFFFFFffgqO.",  # 12 the fruit
        ".OGGFFFFFFfffqO.",
        ".OGGFFFFFfffrqO.",
        ".OGGFFFFFfffrqO.",
        ".OGGFFFFFfffrqO.",
        ".OGGFFFFFfffrqO.",
        ".OGGFFFFFfffrqO.",
        ".OGGFFFFffrrrqO.",
        ".OGgfffffrrrqqO.",
        "..OgggggggggqO..",
        "OOOOOOOOOOOOOOOO",  # 22 the crate
        "OWWWWWWWWWWWWWwO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOO",
        "OwvO........OwvO",
        "OOOO........OOOO",  # 31
    ],
    "oil-maker": [  # a wooden press box, a glass flask of oil and an iron funnel on top
        "...OOO..........",  # 10 the flask
        "...OGO..........",
        "..OGgqO.........",
        ".OGYyyqO.OOOOOO.",
        ".OGYyyqO.OjjjjO.",
        ".OYYyy#O..OIjO..",
        ".OYyyy#O..OIjO..",
        "OOOOOOOOOOOOOOOO",  # 17 the box
        "OWWWWWWWWWWWWWwO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwOIiOwwwvvO",  # 21 the spout
        "OwwwwwwOjOwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwwwwwwwwwwwwvvO",
        "OwvvvvvvvvvvvvvO",
        "OOOOOOOOOOOOOOOO",
        "OwvO........OwvO",
        "OOOO........OOOO",  # 31
    ],
    "worm-bin": [  # a low green painted wooden bin: a domed lid with a handle, side grips
        "......OOOO......",  # 8 the handle
        "......OEMO......",
        "...OOOOOOOOOO...",
        "..OEEEEEEEEMMO..",
        ".OEEEEEEEEEMMNO.",
        ".OOOOOOOOOOOOOO.",
        ".OEMMMMMMMMMNNO.",  # 14 the bin
        "OOEMMMMMMMMMNNOO",  # 15 the side grips
        "OEOMMMMMMMMMNONO",
        "OOEMMMMMMMMMNNOO",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEEEEEEEEEEMNO.",  # 20 a raised rib
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".OEMMMMMMMMMNNO.",
        ".ONNNNNNNNNNNNO.",
        ".OOOOOOOOOOOOOO.",
        "..OOOO....OOOO..",  # 31 two low feet
    ],
    "dye-vat": [  # a wooden tub open at the top: purple dye, a stained rim, a paddle
        "............OOO.",  # 7 the paddle
        "...........OWvO.",
        "..........OWvO..",
        ".........OWvO...",
        "..OOOOOOOWvOOO..",  # 11 the rim's back
        ".OWWWWWWOvOwwwO.",
        ".OWPPPPOvOQQQwO.",  # 13 the dye
        ".OWPPPOvOQQQXwO.",
        ".OOOOOOOOOOOOOO.",
        ".OPWWWwwwwPwvvO.",  # 16 the stained rim band
        ".OPwwwwwwwPwvvO.",
        ".OWwwwwwwwwwvvO.",
        ".OIIIIIIIIIiijO.",
        "..OWwwwwwwwvvO..",  # 20 the tub narrows
        "..OWwwwwwwwvvO..",
        "..OWwwwwwwwvvO..",
        "..OWwwwwwwwvvO..",
        "..OWwwwwwwwvvO..",
        "..OIIIIIIIiijO..",
        "..OWwwwwwwwvvO..",
        "..OWwwwwwwwvvO..",
        "..OvvvvvvvvvvO..",
        "..OOOOOOOOOOOO..",
        "...OwvO..OwvO...",
        "...OOOO..OOOO...",  # 31
    ],
}


def build(rows):
    assert len(rows) <= dt.H, len(rows)
    grid = ["." * dt.W] * (dt.H - len(rows)) + rows
    a = np.zeros((dt.H, dt.W), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == dt.W, (y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*KEY[ch])
    return a


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def strip(items, k, bg, gap, label=None):
    """Items (RGBA, 16 wide) at scale k, feet on one ground row, optional names under them."""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    lab = 16 if label else 0
    cw = max(16 * k, 84 if label else 0)
    out = Image.new("RGBA", (len(items) * (cw + gap) + gap, 38 * k + lab + 2 * gap), bg)
    d = ImageDraw.Draw(out)
    ground = gap + 37 * k
    for i, im in enumerate(items):
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        x = gap + i * (cw + gap)
        out.alpha_composite(im, (x + (cw - im.width) // 2, ground - im.height))
        if label:
            w = d.textlength(label[i], font=font)
            d.text((x + (cw - w) / 2, ground + 4), label[i], fill=(40, 30, 25), font=font)
    return out


def main():
    pal = px.variant_palette("home")
    built = {name: build(rows) for name, rows in SHAPES.items()}
    keg = Image.open(KEG).convert("RGBA")
    player = k14.player()
    names = list(built)
    ims = [rgba(built[n], pal) for n in names]
    light = (226, 218, 198, 255)
    rows = []
    for h in (0, 8):
        rows.append(strip([keg, player] + ims[h:h + 8], 4, light, 8,
                          ["keg (c14)", "player"] + names[h:h + 8]))
    one = [keg, player] + ims
    rows.append(strip(one, 1, (120, 140, 70, 255), 4))
    rows.append(strip(one, 1, (110, 80, 55, 255), 4))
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
    print("review", REVIEW)
    hs = []
    for n in names:
        ys = np.nonzero(built[n])[0]
        assert ys.max() == dt.H - 1, n
        hs.append(f"{n} {ys.max() - ys.min() + 1}")
    print("heights:", ", ".join(hs))


if __name__ == "__main__":
    main()
