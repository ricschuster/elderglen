"""PT1b (note 115): second shape round for the fruit trees and the tea bush, blockouts only.

The owner's look on PT1 (note 115, 2026-12-11): lumpy leaf masses on a flared, slightly gnarled
trunk; an own crown and season colours per species (apple round and dense, apricot airy and open,
cherry tall, orange round and dark, peach tall, pomegranate low and shrubby); the full 5 tiles,
about 78 px in the 48x80 cell; one bare winter tree for all six, no snow; each `fruit-on-<id>` one
small fruit placed by code at up to three spots per crown (`FRUIT_SPOTS`). The tea bush gets a
jagged leafy outline.

Method as PT1 (`shapes_pt1.py`, whose stages 0 to 2, fruit grids and helpers are reused): a hand
drawn grid per piece, one character per pixel, a closed `timber` 0 outline, three flat tones per
material, light from the top left, no texture. The crowns were drafted by stamping hand drawn leaf
lump grids at hand picked spots (enclosed gaps made dark, inner outline pixels made the dark tone),
then pasted here as whole grids; these grids are the source from now on. Looks follow the owner's
saved Stardew wiki images (look only, never copied, sampled or traced, ADR 0002).

A grown tree is its species crown grid (with the trunk fork at its foot), then the shared stem
rows (plain, a gnarl near the foot), then the shared root flare: 78 rows in all.

Writes only the review image, never a sheet, json or game code:

    python3 art-source/plants/shapes_pt1b.py

`art-source/build/review/pt1b-shapes.png`: at 4x on a light floor, one row per species (player
and our grown summer oak, then spring, summer, fall, summer with three fruit, the fruit), one row
of growth stages and the winter tree, one of the tea bush; then everything at 1x on grass. The
game's ground shadow under every standing sprite.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapes_pt1 as p1  # noqa: E402

dt, rs, k14, px = p1.dt, p1.rs, p1.k14, p1.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "pt1b-shapes.png")

KEY = {**p1.KEY, "W": ("linen", 4), "Y": ("gold", 4)}  # W Y: orange blossom petals and eye

SPECIES = ("apple", "apricot", "cherry", "orange", "peach", "pomegranate")


def tones(light, mid, dark):
    return {"L": light, "l": mid, "k": dark}


# Crown tones per species and season: (light, mid, dark), read into the grid's L l k.
SEASONS = {
    "apple": {
        "spring": tones(("leaf", 6), ("leaf", 5), ("leaf", 4)),
        "summer": tones(("leaf", 5), ("leaf", 4), ("leaf", 3)),
        "fall": tones(("gold", 3), ("meadow", 5), ("meadow", 4)),
    },
    "apricot": {
        "spring": tones(("leaf", 5), ("leaf", 4), ("leaf", 3)),
        "summer": tones(("leaf", 4), ("leaf", 3), ("leaf", 2)),
        "fall": tones(("amber", 3), ("amber", 2), ("amber", 1)),
    },
    "cherry": {
        "spring": tones(("root", 5), ("root", 4), ("root", 3)),
        "summer": tones(("leaf", 5), ("leaf", 4), ("leaf", 3)),
        "fall": tones(("cloth", 2), ("cloth", 1), ("cloth", 0)),
    },
    "orange": {
        "spring": tones(("crop", 3), ("crop", 2), ("crop", 1)),
        "summer": tones(("leaf", 4), ("leaf", 3), ("leaf", 2)),
        "fall": tones(("meadow", 6), ("meadow", 5), ("meadow", 4)),
    },
    "peach": {
        "spring": tones(("leaf", 6), ("leaf", 5), ("leaf", 4)),
        "summer": tones(("leaf", 6), ("leaf", 5), ("leaf", 4)),
        "fall": tones(("cloth", 4), ("cloth", 3), ("cloth", 2)),
    },
    "pomegranate": {
        "spring": tones(("leaf", 5), ("leaf", 4), ("crop", 2)),
        "summer": tones(("lawn", 5), ("lawn", 4), ("lawn", 3)),
        "fall": tones(("gold", 3), ("gold", 2), ("amber", 2)),
    },
}

# Orange blossom: a white five pixel flower, placed on the summer crown only (cell coords of the
# flower's top left). Placed on leaf pixels only.
BLOSSOM = [".W.", "WYW", ".W."]
BLOSSOM_SPOTS = [(14, 8), (25, 5), (34, 13), (8, 21), (21, 18), (30, 27), (15, 33), (37, 34),
                 (24, 40)]

# One fruit at up to three spots per crown (top left of the fruit in the 48x80 cell); the first
# is used alone. Each sits on a lit lump of that species' crown.
FRUIT_SPOTS = {
    "apple": [(31, 20), (7, 25), (17, 35)],
    "apricot": [(32, 12), (4, 26), (27, 28)],
    "cherry": [(19, 8), (30, 26), (19, 39)],
    "orange": [(16, 9), (33, 22), (10, 26)],
    "peach": [(23, 9), (12, 28), (30, 40)],
    "pomegranate": [(20, 22), (35, 30), (18, 43)],
}

# The shared trunk below each crown: stem rows (P plain, B bent one left, K a knot), then the
# root flare. The gnarl sits just above the flare.
STEM = {
    "P": "....................OTTttrrO....................",
    "B": "...................OTTttrrO.....................",
    "K": "...................OTTtOtrO.....................",
    "R": ".....................OTTttrrO...................",
}
GNARL = "RRPBBKBP"
FLARE = [
    "...................OTTTttrrO....................",
    "...................OTTTtttrrO...................",
    "..................OTTTTtttrrO...................",
    "..................OTTTTtttrrrO..................",
    ".................OTTOTTTtttrrrO.................",
    "................OTTTOTTTtttrrOrO................",
    "...............OTTTOOTTTtttrrrOrrO..............",
    "..............OTTTOOTTTTtttrrrOOrrO.............",
    ".............OTTOOOOTTTTtttrrrOOOrrO............",
    "...........OOOOOOOOOOOOOOOOOOOOOOOOOOO..........",
]
STEM_ROWS = {"apple": 16, "apricot": 16, "cherry": 10, "orange": 20, "peach": 12,
             "pomegranate": 8, "winter": 16}

CROWNS = {  # each species' crown, the trunk fork at its foot
    "apple": [  # round and dense: four big masses, a fork of two limbs, trunk drawn in
        "....................O...........................",
        "................O..OLO..O..OO..OO...............",
        "................OLOLLLOOLOOLLOOLLOO.............",
        "...............OLLLLLLLLLLLLLLLLlllO............",
        "..............OkLLLLLLLLLLLLLlllllllO...........",
        "...............OLLLLLLLLLllllllllllllO..........",
        "..............OLLLLLLLlllllllllllllllO..........",
        "............OOLLLLLllllllllllllllllllO..........",
        "...........OLLLLlllllllllllllllllllllkO.........",
        "..........OkLllllllllkkkklllllllllllllkO........",
        "...........OlllklllllkkkkkkllllllllkkkkkO.......",
        "..........OkklkLkllkkkkkkkklllllkkkkkkkkkO......",
        "..........OkLkLLLkkLkkkkOkkklkkkkkkkkkkkkO......",
        "..........OLLLLLLLLLLkkO.OkkkkkkkkkkkkkkkO......",
        "........OOkLLLLLLLLLllllOkkkkkkkkkkkkkkkkO......",
        "......OOLLkLLLLLLLllllllllkkkkkkkkkkkkkkO.......",
        ".....OLLLLLLLLLLLllllllllllkkkkkkkkkkkkkkO......",
        "....OLLLLLLLLLLlllllllllllllkkkkkLLkkLLkO.......",
        "...OkLLLLLLLLllllllllllllllkkkkLLLLLLLLLLO......",
        "....OLLLLLLllllllllllllllllkkkLLLLLLLLLLllO.....",
        "...OkLLLLLlllllllllllllllllkOkLLLLLLLLLllllO....",
        "...OkLLLllllllllllllllllllkO.OLLLLLLLLlllllO....",
        "....OklllllllllllllllllllkkkOkLLLLLLLllllllO....",
        "...OkkkllllllllllllllllllkkOOkLLLLLllllllllO....",
        "....OkkllllllllllllllllkkkO..OLLLLlllllllllO....",
        ".....OkllllllllllllllkkkkO..OkLLLlllllllllllO...",
        "......OllllllllllllkkkkkkO...OLlllllllllllllkO..",
        ".....OllllllllllllkkkkkkkO..OkllllllllllllllO...",
        "....OkllllllllllkkkkkkkkkO.OLlllllllllllllllkO..",
        ".....OllllllllkkkkkkkkkkkOOkllllllllllllllkkkO..",
        "....OkllllllkkkkkkkkkkkkO..OlllllllllllllkkkO...",
        "....OklllllkkkkkkkkkkkkO..OkklllllllllllkkkkkO..",
        ".....OkllkkkkkkkLLkkLLkO..OkkkklllllllkkkkkkO...",
        "....OkkkkkkkkkLLLLLLLLLLO..OkkkllllllkkkkkkO....",
        ".....OkkkkkkkLLLLLLLLLLllO..OkklllllkkkkkkkkO...",
        "......OkkkkkLLLLLLLLllllllO..OkllllkkkkkkkkkO...",
        ".......OkkkLLLLLLllllllllllOOlkllkkkkkkkkkkkO...",
        "........OLLLLllllllllllllllllllkkkkkkkkkkkkkO...",
        ".......OkLllllllllllllllllllllkkkkkkkkkkkkkO....",
        "........OllllllllllllllllllkkkkkkkkkkkkkkkkkO...",
        ".......OkklllllllkkkllllkkkkkkkkkkkkkkkkkkkO....",
        ".......OkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkO.....",
        "........OkkkkkkkkkkkkkkkkkkkkkkkkOOkOOOOOO......",
        ".........OkkkkkkkOOkkkkkkkkkkkkkOtrO............",
        "..........OOOOOOOtrOkkkkkkkkkkkOTtrO............",
        "................OTtrOkkkkkkkkkOTtrO.............",
        ".................OTtrOOOOOOOkOTtrO..............",
        ".................OTtrO......OTtrO...............",
        "..................OTtrO....OTtrO................",
        "...................OTtrO...OTtrO................",
        "....................OTtrOOOTtrO.................",
        ".....................OTtrtTtrO..................",
        ".....................OTTtTtrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
    ],
    "apricot": [  # airy and open: separate clumps on bare limbs, sky between
        ".........................O......................",
        ".....................O..OLO..O..................",
        "...............OO.O..OLOLLLOOLO.................",
        ".............OOLLOLOOLLLLLLLLLlO................",
        "............OLLLLLlkLLLLLLLLLlllO...............",
        "............OLLLLllkkLLLLLLLllkO................",
        ".............OLLlllkkLLLLLLlllkkO...............",
        "............OLlllkkkkLLLLlllllkkO...............",
        ".............OkkkkkkkLLllllllkkO..OO.OO.........",
        "..............OkkOkklLlllllkkkkkOOLLOLLOO.......",
        "............OO.OOTOLkkllllkkkkkkLLLLLLLlO.......",
        "..........OOLLOLLOLLLkkkkkkkkkkLLLLLLLllkO......",
        ".........OLLLLLLkLLLLLkkkkkkkkkkLLLLLlllkO......",
        "........OLLLLLLLlkLLLLLLLlllllkkLLLlllllkO......",
        ".........OLLLLLlkLLLLLLLllllllkkLllllllkkO......",
        "........OLLLLlllkLLLLLLlllllkkkOlllllkkkkO......",
        "........OLLllllllkLLLllllllkkkOtOkkkkkkkO.......",
        ".........OlllllkklLllllllllkkkkOkOOOOOOO........",
        "..........OkkkkkkkllllllkkkkkkOtO...............",
        "...........OkOOkOOOkkkkkkkkkkOTtO.......O.......",
        "............OTtO...OOkOkOOkOOOTtO.....OOTOO.....",
        "............OTtO...OTO.OTtO..OTtO...OOLLOLLOO...",
        "......OO.OOOTtO....OTO.OTtO..OTtO..OLLLLLLLlO...",
        "....OOLLOLLkOtO....OTO.OTtO..OTtO.OLLLLLLLllkO..",
        "...OLLLLLLLlOtO.....OTOOTtO..OTtO..OLLLLLlllkO..",
        "..OLLLLLLLllkOO.....OTOOTtO..OOtO.OLLLLlllllkO..",
        "...OLLLLLlllkkO.....OTOTtO.OOLLOLOOLLllllllkkO..",
        "..OLLLLlllllkkO.OO.OOTOTtOOLLLLLlOTOlllllkkkkO..",
        "..OLLllllllkkkkOLLOLkOTTtOOLLLLllkO.OkkkkkkkO...",
        "...OlllllkkkkkLLLLLlkOTTtO.OLLlllkkOTOkOOOOO....",
        "....OkkkkkkkOOLLLLllkOTTtOOLlllkkkkOTtO.........",
        ".....OOOkOOOTtOLLlllkkOTtO.OkkkkkkOTOO.O........",
        "........OTtOTOLlllkkkOOTtO..OOkOOkkOLLOLO.......",
        "........OTtTtOOkkkkkO.OTtO....OTtOLLLLLlO.......",
        ".....OO.OOTTtO.OOOOO..OTtO....OTtOLLLLllkO......",
        "...OOLLOLOTTtO........OTtO....OTtTOLLlllkO......",
        "..OLLLLLlkOTtO........OTtO....OTtOLlllkkkO......",
        "..OLLLLllkOTtO........OTtO....OTttOkkkkkO.......",
        "...OLLlllkkOTtO.......OTtO....OTtO.OOOOO........",
        "..OLlllkkkOOTtO......OTtO.....OTtO..............",
        "...OkkkkkO..OTtO.....OTtO....OTtO...............",
        "....OOOOO...OTtO.....OTtO....OTtO...............",
        ".............OTtO....OTtO...OTtO................",
        ".............OTtO....OTtO...OTtO................",
        "..............OTO....OTtO..OTOO.................",
        "...............OTO...OTtO.OTrO..................",
        "...............OTTO..OTtOOTrO...................",
        "................OTTO..OOOTtrO...................",
        ".................OTTO..OTtrO....................",
        "..................OTTOOTttrO....................",
        "...................OTTTTtrrO....................",
        "....................OTTttrrO....................",
    ],
    "cherry": [  # tall, tapering to a rounded ragged top: four masses, two limbs, trunk drawn in
        "....................O.OO........................",
        "...................OLOLLO.......................",
        "..................OLLLLLLO..O...................",
        ".................OkLLLLLLLOOLO..O...............",
        "..................OLLLLLLLkLllOOlO..............",
        ".................OkLLLLLLLLlllllllO.............",
        ".................OkLLLLLLlllllllllkO............",
        ".................OkLLLLLllllllllllO.............",
        "...............OOLLLLLlllllllllllllO............",
        "..............OLLLLLLllllllllllllllO............",
        ".............OkLLLLllllllllllllllllO............",
        "..............OLLLlllllllllklllllllO............",
        ".............OkklllllllllllklllllkkO............",
        ".............OkkkkkkkllllllkllllkkkO............",
        "..............OkkkkkkllllllkllkkkkkO............",
        "...........O.OkkkkkkkllllllllkkkkkkO............",
        "..........OLOLLkkOOkkllllllkkkkkkkkO............",
        ".........OLLLLLLO..OklllllkkkkkLkLLO............",
        "........OkLLLLLLLO.OklllkkkkkkLLLLLLO...........",
        ".........OLLLLLLLkOkkllkkkkkkkLLLLLLLO..........",
        "........OkLLLLLLlkllkkkkkkkkkkLLLLLLLO..........",
        "........OkLLLLlllllllkkkkkkkkLLLLLLllO..........",
        ".........OLLLlllllllllkkkkLkLLLLLLlllO..........",
        "........OkLLllllllllllkkkLLLLLLLlllllO..........",
        ".......OkkLlllllllllllkkkLLLLLLllllllO..........",
        ".......OLkllllllllllllkkkLLLLllllllllO..........",
        "......OLLlllllllllllllkkkLLLlllllllllO..........",
        ".....OkLlllllllllllllkkOkLlllllllllllO..O.......",
        "......OlllllllllllllkkO.OlllllllllllllOOlO......",
        ".....OklllllllllllkkkkLOklklllllllllllllkkO.....",
        ".....OkllllllllllkkLkLLLkkLkllllllllllkkkkkO....",
        "......OkllllllllkkLLLLLLLLLLklkkllllkkkkkkO.....",
        ".....OkklllllllkkkLLLLLLLLLLkkkklllkkkkkkkkO....",
        "......OkllllllkkkkLLLLLLLLLlkkkklkkkkkkkkkkO....",
        ".......OlllllkkkkkLLLLLLLlllkkkkkkkkkkkkkkkkO...",
        "......OkllllkkkkkkLLLLllllllkOOkkkkkkkkkkkkkO...",
        ".......OlllkkkkkkkkLlllllllkO..OkkkkkkkkkkkkO...",
        "......OkkkkkkkkkkkkllllllllkkO..OkkkkkkkkkkkO...",
        "......OkkkkkkkkkkkkllllllllkO....OkkkkkkkkkkO...",
        ".......OkkkkkkklkkkllllllllkO.....OkkkkkkkkO....",
        "........OkkklklllkkllllllllllOO..OlkkkkkOOO.....",
        ".........OklllllllllllllllllllklOkkkkkkO........",
        ".........OklllllllllllllllllllkkkkkkkkkkO.......",
        "..........OlllllllllllllllllkkkkkkkkkkkkkO......",
        ".........OkllllllllllllllkkkkkkkkkkkkkkkO.......",
        ".........OklllllllllllkkkkkkkkkkkkkkkkkkkO......",
        "..........OkllllllllkkkkkkkkkkkkkkkkkkkkkO......",
        ".........OkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkO.......",
        "..........OkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkO......",
        "...........OkkkkkkkkkkkkkkkkkOkkkkkkkkkkO.......",
        "............OOOOOOkOOOkOOOOOO.OkkkkkkkkO........",
        "..................OTtrO......OTOkOOOOOO.........",
        "...................OTtrO....OTtrO...............",
        "....................OTtrO..OTtrO................",
        ".....................OTtrOOOTtrO................",
        "......................OTtrtTtrO.................",
        "......................OTTtTtrrO.................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
    ],
    "orange": [  # round and dark: three masses in a ball, three limbs on a long trunk, trunk drawn in
        "..................OO.OO....O....................",
        "................OOLLOLLOO.OLO..O................",
        "...............OLLLLLLLLLOLLLOOLO...............",
        "..............OkLLLLLLLLLLLLLLLllO.OO...........",
        "...............OLLLLLLLLLLLLllllllOllOO.........",
        "..............OLLLLLLLLLLlllllllllllllO.........",
        "..............OLLLLLLLlllllllllllllllllO........",
        "..............OLLLLllllllllllllllllllllO........",
        ".............OLLllllllllllllllllllllllkO........",
        "............OklllllllllllllllllllllkkkkO........",
        ".............OllllllllllllllllllkkkkkkkO........",
        "............OkllllllllllllllllkkkkkkkkkO........",
        "............OklllllllllllllkkkkkkkkkkkkO........",
        ".............OklllllllllkkkkkkkkkkkkkkkO........",
        "........OO..OkkkkkkkkkkkkkkkkkkkkkkkkkO.........",
        "......OOLLOOLLkkkkkkkkkkkkkkkkkkkkkkkkkO........",
        ".....OLLLLLLLLLLkkkkkkkkkkkkkkkkkkLLkkLLOO......",
        "....OLLLLLLLLLLLLkkkkLlkllkkkkkkLLLLLLLLllO.....",
        "...OkLLLLLLLLLLLLLkLlllllllkkkkLLLLLLLLllllO....",
        "....OLLLLLLLLLLLLLklllllllllkkkLLLLLLlllllllO...",
        "...OkLLLLLLLLLLLllklllllllllkkkLLLLLlllllllkO...",
        "...OkLLLLLLLLLlllllllllllllkkLLLLLlllllllllkO...",
        "....OkLLLLLLlllllllllllkkkkkkLLLLllllllllllkO...",
        "...OkkkLLLllllllllllllkkkkkkkLLlllllllllllkO....",
        "....OkkLllllllllllllllkkkkkkLLllllllllllllkkO...",
        ".....OklllllllllllllllkOOkkkllllllllllllllkO....",
        "......OlllllllllllllllO..OkkllkkllllllllllO.....",
        ".....OklllllllllllllllkO..OkllkkllllllllllkO....",
        "......OllllllllllllllkO....OllkkllllllllkkkkO...",
        ".....OkklllllllllllkkkkO..OkllkklllllllkkkkO....",
        ".....OkkkklllllllkkkkkkkOOlllllllllllkkkkkkkO...",
        "......OkkkkllllkkkkkkkkkklllllllllllkkkkkkkkO...",
        ".......OkkkllkkkkkkkkkkkklllllllllkkkkkkkkkO....",
        "........OOkkkkkkkkkkkkkkkllllllllkkkkkkkkkkkO...",
        "..........OkkkkkkkkkkkkkkllllllkkkkkkkkkkkkO....",
        ".........OkkkkkkkkkkkkkkklllllkkkkkkkkkkkkO.....",
        "..........OkkkkkkkkkkkkkkkllkkkkkkkkkkkOOO......",
        "...........OkkkkkkkkkkOOkkkkkkkkkkkkkkO.........",
        "............OOOkOOOkOO..OkkkkkkkkkkkkO..........",
        "...............OTtrO....OOkkkkkkkkkkO...........",
        "................OTtrOO..OTOkOkOOOkOO............",
        ".................OTtrrO.OTtO.OTtrO..............",
        "..................OOTtrOOTtO.OTtrO..............",
        "....................OTtrOTtOOTtrO...............",
        ".....................OTtrTtOTtrO................",
        "......................OTtTtTtrO.................",
        "......................OTTtTtrrO.................",
        "......................OTTTttrrO.................",
        "......................OTTTttrrO.................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        ".....................OTTTttrrO..................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
    ],
    "peach": [  # tall and narrow, leaning right: four masses of hanging strands, trunk drawn in
        ".......................O.OO.....................",
        "......................OLOLLO..O.OO..............",
        ".....................OLLLLLLOOLOllO.............",
        ".................O.OOkLLLLLLLLlllllO............",
        "................OLOLLkLLLLLLllllllllO...........",
        "...............OLLLLLLLLLLLlllllllllO...........",
        "..............OkLLLLLLLLLlllllllllllO...........",
        "...............OLLLLLLLlllllllllllllO...........",
        "..............OkLLLLLLllllllllllllllO...........",
        "..............OkLLLLllllllllllllllllO...........",
        "...............OLLllllllllllllllllllO...........",
        "..............OkllllllllllllllllllkkO...........",
        "..............OkllllllllllllllllkkkkO...........",
        "...............OklllllllllllllkkkkkkO...........",
        "..............OkkkkkllllllllkkkkkkkkO...........",
        "...............OkkkklllllllkkkLkLLkkO...........",
        ".............O.OkkkkkllllkkkkLLLLLLO............",
        "............OLOLLkkkkllkkLkLLLLLLLLLO...........",
        "...........OLLLLLLkkklkkLLLLLLLLLLLlkOO.........",
        "..........OkLLLLLLLkkkkkLLLLLLLLLlllkllO........",
        "...........OLLLLLLLkkkkkLLLLLLLLllllllllO.......",
        "..........OkLLLLLLLkkkkkLLLLLLLllllllllllO......",
        "..........OkLLLLLLlkllkkLLLLLllllllllllllO......",
        "...........OLLLLLllllllkLLLLlllllllllllllO......",
        "..........OkLLLLllllllllkLlllllllllllllllO......",
        "..........OkLLLlllllllllklllllllllllllllkO......",
        "...........OLlllllllllllklllllllllllllkkkO......",
        "..........OkllllllllllllkkkklllllllllkkkkO......",
        "...........OllllllllllllkkkkklllllllkkkkkO......",
        "..........OllllllllllllkkkkkklllllkkkkkkkO......",
        ".........OklllllllllllkkkkkOkllllkkkkkkkO.......",
        "..........OllllllllllkkkkkO.OllkkkkkkkkO........",
        ".........OkllllllllkkkkkkkkOklkkkkkkkOO.........",
        ".........OklllllllkkkkkkkkkOkkkkkkkkO...........",
        "..........OllllllkkkkkkkkkO.OkkkkkkkO...........",
        ".........OklllllkkkkkkkkkkkOkkkkkkkkO...........",
        ".........OkllllkLkLLkkkkkkO.OkkLkLLO............",
        "..........OkllkLLLLLLkkkkkO..OLLLLLLO...........",
        ".........OkkkkkLLLLLLLkkkkO.OkLLLllllO..........",
        "..........OkkkkLLLLLLLkLkLLO.OlllllllO..........",
        "...........OkkkLLLLLLLLLLLLlOklllllllO..........",
        "............OOkLLLLLLLLLlllllklllllllO..........",
        "..............OLLLLLLllllllllklllllllO..........",
        ".............OkLLLlllllllllllklllllllO..........",
        ".............OkllllllllllllllklllllllkOO........",
        "..............OkllllkklllllllkkllllkkkkkOO......",
        ".............OkkkkkkkklllllllkkkkkkkkkkkkO......",
        "..............OkkkkkkkllllllkkkkkkkkkkkkkkO.....",
        "...............OkkkkkkklllkkkkOkkkkkkkkkkkO.....",
        "................OOOOOkkkkkkkkO.OkkkkkkkkkkO.....",
        ".....................OkkkkkkO..OkkkkkkkkkkO.....",
        "......................OkkkkO....OkkkkkkkkkO.....",
        ".......................OOOOO.....OkkkkkkkO......",
        ".......................OTtrO....OTOkOOOOO.......",
        "........................OTtrO..OTtrO............",
        ".........................OTtrOOOTtrO............",
        "..........................OTtrtTtrO.............",
        ".........................OTTTtTtrO..............",
        ".........................OTTTttrrO..............",
        "........................OTTTttrrO...............",
        ".......................OTTTttrrO................",
        ".......................OTTTttrrO................",
        "......................OTTTttrrO.................",
        "......................OTTTttrrO.................",
        ".....................OTTTttrrO..................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTTttrrO....................",
    ],
    "pomegranate": [  # low and shrubby: five masses of small lumps, widest near the foot, short trunk, trunk drawn in
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        ".....................OO.O.......................",
        "...................OOLLOLOOO.OO.................",
        "..................OkLLLLLkLLOLLOO...............",
        "..................OkLLLLLLLLllllkO.O............",
        "...................OLLLLLlllllllllOlO...........",
        ".................OOkLLllllllllllllllO...........",
        "...............OOLLkllllklllllllllllkO..........",
        "..............OLllllllllkkkllllllllkkO..........",
        ".............OklllllllllkkklllllkkkkkO..........",
        "..............OlllllllllkkkllkkkkkkkO...........",
        ".............OkklllllllkkkkkkkkkkkkkO...........",
        ".............OkkkkkkkkkkkkkkkkkkkkkkO...........",
        "..............OkkkkkkkkkkkkkkkkkkkkkO...........",
        "...............OkkkkLLkkLLkkkkkkkkkkO...........",
        ".........OO.OO..OkLLLLLLLLLLkkkkkkkkkO.OO.......",
        ".......OOLLOLLOOkLLLLLLLLLLllkkOOkkkLLOLLOO.....",
        "......OLLLLLLLLkkLLLLLLLLLllllO..OLLLLLLLLO.....",
        ".....OkLLLLLLLLLkLLLLLLLlllllkO.OkLLLLLLLLLO....",
        "......OLLLLLLLLlkkLLLLLllllllkO..OLLLLLLLLlO....",
        ".....OkkLLLLLlllllkkLLlllllllkO.OkkLLLLLLllO....",
        ".....OkkLkLLlllllllkLlllllllkO..OkkLLLLLlllO....",
        "......OkLkLlllllllllklllllllkkO.OkkLLLLllllkO...",
        ".....OkkLkklllllllllklllllllkO..OLkLLllllllklO..",
        "...OOLLklkkklllllllkklllllllO..OLLLLlllllllllO..",
        "..OkLLLllkkkkkllkllkklllllllO.OkLLLllllllllllkO.",
        "..OkLllllkkkkkllkllkkllllllkkO.OLLllllllllkkkkO.",
        "...OkkklkkkOkkllkllkllllllkkkkOkLlllllllllkkkkO.",
        "..OkkkklkkO.OkllklkkklllkkkkkkkkllllllllllkkkO..",
        "...OkkklkO.OlllllkkkkllkkkkkkkkkklllllllllkkO...",
        "...OkkklO.OllllkkkkkkkkkkkkkkkkkkkkkkllllllkkO..",
        "...OlklllOklllkkkkkkkkkkkkkkkkkOkkkkklllllkkkO..",
        "..OllllllllllkkkkkkkkkkkkkkkkkO.OkkkkllllkkkkkO.",
        ".OkllllllllkkkkkkkkkkkkkkkkkkkkO.OkkklllkkkkkkO.",
        "..OlllllllkkkkkkkkkkkkLkkkkkkkLLOLLkkklkkkkkkkO.",
        ".OkllllllkkkkkkkkkkLkLLLkkLkLLLLLLLLkkkkkkkkkkO.",
        ".OkllllkkkkkkkOOkkLLLLLLLLLLLLLllllllkkkkkkkkkO.",
        "..OkllkkkkkkkO..OkLLLLLLLLLllllllllllkkkkkkkkkO.",
        ".OkkkkkkkkkkkkO.OkLLLLlllllllllllllllkkOkkkkkkkO",
        "..OkkkkkkkkkkO..OLllllllllllllllllllllO.OkkkkkkO",
        "...OkkkkkLLkLlOOlllllllllllllllllllllllOklkkkkkO",
        "....OkkLLllllllllllllllllllllllllllllllllkkkkkO.",
        ".....OkllllllllllllllllllllllllllllllkkkkkkkOO..",
        "......OlllllllllllllllllllllllllkkkkkkkkkkkO....",
        ".....OkklllllllkllllllllllllkkkkkkkkkkkkkkkkO...",
        ".....OkkkkkkkkkkkllllllkkkkkkkkkkkkkkkkkkkkkO...",
        "......OkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkO....",
        ".......OkkkkkkkOkkkkkkkkkkkkkkkkkkkkkkkkkkkkO...",
        "........OOOOOkOrOkkkkkkkkOkkkkkkkkkkkkkkkkkO....",
        ".............OTtrOOkOOOkOtOOOOOkOOkkkkkkkkO.....",
        "..............OTtrrO...OTtO....OTtOOOOOOOO......",
        "...............OOTtrO..OTtO..OOTtrO.............",
        ".................OTtrOOOTtO.OTTtrO..............",
        "..................OTtrrOTtOOTtrOO...............",
        "...................OOTtrTtTTtrO.................",
        ".....................OTtrTtrrO..................",
        ".....................OTTTttrrO..................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
        "...................OTTTttrrO....................",
    ],
}

WINTER = [  # the bare tree for all six species: limbs, forks and a few twigs, no snow
    ".................O...........O..................",
    ".................O...O......O...................",
    "..................O..O......O...................",
    "..................O.O......OO...................",
    "..........O.......O.O.....OOOO.....O............",
    "..........O........OO.....OTtO....O.............",
    "...........O....O.OOtO...OTtOO....O.............",
    "...........O....O.OTtO...OTtOO....O.............",
    ".......O...O...O...OTtO..OTtO.O..O..............",
    ".......O....O..O...OTtO..OTtO.O.O......O........",
    "..O...O.....O.O....OTtO..OTtO.O.O......O.....O..",
    ".OO...O.....O.O....OTtO.OTtO...OO.......O....O..",
    "OTO...O.....O.O.....OTtOOTtO..OOtO......O...O.O.",
    ".OTO..O......OO.....OTtOOTtO..OTtO......O...OOTO",
    ".OTO.O......OOtO....OTtOTtO....OTtO......O..OTO.",
    ".OTO.O......OTtO.....OTtTtO....OTtO......O.OTO..",
    "..OTOO.....OTtO......OTtTtO....OTtO......O.OTO..",
    "...OkO.....OTtO......OTtTtO....OTtO.......OTO...",
    "...OOtO....OTtO......OTtTtO.....OTtO.....OOtO...",
    "...OTtO...OTtO........OTtO......OTtO.....OTtO...",
    "O...OTtO..OTtO........OTtO......OTtO....OTtO....",
    ".OO.OTtO..OTtO........OTtO.......OTtO..OTtO.....",
    "...OOTtO.OTtO.........OTtO.......OTtO..OTtO..OO.",
    "....OOTtOOTtO.........OTtO.......OTtO..OTtOOO...",
    ".....OOtOOTtO.........OTtO.......OTtO.OTtOO.....",
    ".....OTtOOTtO.........OTtO........OTtOTOO.......",
    "..O...OTtTtO..........OTtO........OTtOTtO.......",
    "...OO.OTtTtO..........OTtO........OTtOTtO.......",
    ".....OOTtTtO..........OTtO........OTtTtO..OOO...",
    "......OOTtO...........OTtO.........OTtOOOO......",
    ".......OOtO...........OTtO.........OOOO.........",
    ".......OTtO...........OTtO........OTtO..........",
    "........OTtO..........OTtO........OTtO..........",
    ".........OTtO........OTtO........OTtO...........",
    ".........OTtO........OTtO........OTtO...........",
    ".........OTtO........OTtO.......OTtO............",
    "..........OTtO.......OTtO.......OTtO............",
    "...........OTtO......OTtO......OTtO.............",
    "...........OTtO......OTtO.....OTtO..............",
    "...........OTtO......OTtO.....OTtO..............",
    "............OTtO.....OTtO....OTtO...............",
    ".............OTtO....OTtO....OTtO...............",
    ".............OTtO....OTtO...OTtO................",
    ".............OTtO....OTtO...OTtO................",
    "..............OTO....OTtO..OTOO.................",
    "...............OTO...OTtO.OTrO..................",
    "...............OTTO..OTtOOTrO...................",
    "................OTTO..OOOTtrO...................",
    ".................OTTO..OTtrO....................",
    "..................OTTOOTttrO....................",
    "...................OTTTTtrrO....................",
    "....................OTTttrrO....................",
]

TREE3 = [  # fruit-tree-3, a young tree: clumps on three limbs, about 53 px
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "......................O.........................",
    "..................O..OLO..O.....................",
    "..................OLOLLLOOLO....................",
    ".................OLLLLLLLLLlO...................",
    "................OLLLLLLLLLlllO..................",
    ".................OLLLLLLLllkO...................",
    "................OLLLLLLLlllkkO..................",
    "................OLLLLLlllllkkO..................",
    ".................OLLllllllkkO...................",
    "................OlLlllllkkkkkO..OO.OO...........",
    ".................OkllllkkkkkO.OOLLOLLOO.........",
    "...........OO.OO..OkkkkkkkkO.OLLLLLLLlO.........",
    ".........OOLLOLLOO.OkkkkOkO.OLLLLLLLllkO........",
    "........OLLLLLLLlO..OkkOtO...OLLLLLlllkO........",
    ".......OLLLLLLLllkOOLLkLOO..OLLLLlllllkO........",
    "........OLLLLLlllkLLLLLlkO..OLLllllllkkO........",
    ".......OLLLLlllllkLLLLllkO...OlllllkkkkO........",
    ".......OLLllllllkkkLLlllkO....OkkkkkkkO.........",
    "........OlllllkkkkLlllkkkO.....OOkOOOO..........",
    ".........OkkkkkkkOOkkkkkOO....OTtO..............",
    "..........OOOOkOO..OOOkOtO...OTtO...............",
    "..............OTtO....OTtO...OTtOO.O............",
    "...............OTtO...OTtO..OTOOLLOLO...........",
    "............OO.OTtO...OTtO.OTOLLLLLlO...........",
    "..........OOLLOLOTtO..OTtO.OTOLLLLllkO..........",
    ".........OLLLLLlkOTtO.OTtOOTtOkLLlllkO..........",
    ".........OLLLLllkOTtOOTTtOOTtOLlllkkkO..........",
    "..........OLLlllkkOTtOTttOTtO.OkkkkkO...........",
    ".........OLlllkkkOOTtOTttTtO...OOOOO............",
    "..........OkkkkkO..OTtTttTtO....................",
    "...........OOOOO....OTttTtO.....................",
    "....................OTtttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
    ".....................OTttO......................",
]

TEA = {  # the tea bush, jagged: pointed leaf blades standing out of the outline
    "tea-bush-0": [  # a cutting: a fan of five pointed leaves
        ".......O........",
        "..O...OCO...O...",
        "..OCO.OCcO.OqO..",
        "...OCOOCcOOcqO..",
        ".OOOCCOcqOcqOOO.",
        "OCCCCcOcqOcqqqqO",
        ".OccqqcqqqcqqqO.",
        "..OOqqqqqqqqqO..",
        "....OOOOOOOOO...",
    ],
    "tea-bush-1": [  # a young bush: leaf blades on three clumps
        "......O..O......",
        "..O..OCOOCO..O..",
        "..OCOOCcOCcOOqO.",
        "...OCCOccOcqOqO.",
        ".OCOOCCccOcqqqO.",
        ".OCCOCcccOcqqOqO",
        "OCCcOCcqqcqqqOqO",
        "OCccOccqqqqqOcqO",
        ".OccqOcqqqqOccqO",
        "OCccqqcqqqqcqqqO",
        "OccqqqqqqqqqqqqO",
        ".OcqqqqqqqqqqqO.",
        "..OOqqqqqqqqOO..",
        "....OOOOOOOO....",
    ],
    "tea-bush-2": [  # grown: a tall jagged bush the width of its tile
        "....O....O..O...",
        "...OCO..OCOOqO..",
        ".O.OCcO.OCcOqO..",
        ".OOOCcOOCccOqOO.",
        "..OCCcOCCcqOqqO.",
        ".OCCOcOCccqOcqO.",
        "OCCcOOCCcqOccqOO",
        ".OCcqOCcqqOcqqqO",
        "OCCcqOCcqOCcqqO.",
        "OCccqqOqqOCcqqqO",
        ".OcqqOCCcOCccqqO",
        "OCcqOCCcqqOcqqO.",
        "OCcqOCccqqOcqqqO",
        "OccqqOcqqqcqqqqO",
        ".OcqqqOqqqqqqqO.",
        "OCcqqqqqqqqqqqqO",
        "OccqqqqqqqqqqqqO",
        ".OcqqqqqqqqqqqO.",
        "..OOqqqqqqqqOO..",
        "....OOOOOOOO....",
    ],
    "tea-bush-bearing": [  # grown, with pale fresh leaf blades standing on top: the leaf to pick
        "...O...O...O....",
        "..OPO.OPO.OPO...",
        "..OPpOOPpOOPpO..",
        ".OOPpOPPpOPpOO..",
        "OPPOpOPpOPpOPPO.",
        ".OPpPOPpPpOPpO..",
        "..OCCcOCCcqOqqO.",
        ".OCCOcOCccqOcqO.",
        "OCCcOOCCcqOccqOO",
        ".OCcqOCcqqOcqqqO",
        "OCCcqOCcqOCcqqO.",
        "OCccqqOqqOCcqqqO",
        ".OcqqOCCcOCccqqO",
        "OCcqOCCcqqOcqqO.",
        "OCcqOCccqqOcqqqO",
        "OccqqOcqqqcqqqqO",
        ".OcqqqOqqqqqqqO.",
        "OCcqqqqqqqqqqqqO",
        "OccqqqqqqqqqqqqO",
        ".OcqqqqqqqqqqqO.",
        "..OOqqqqqqqqOO..",
        "....OOOOOOOO....",
    ],
}

SHAPES = {n: p1.SHAPES[n] for n in ("fruit-tree-0", "fruit-tree-1", "fruit-tree-2")}
SHAPES["fruit-tree-3"] = TREE3 + [  # the young tree's foot
    "....................OTTttrO.....................",
    "...................OTTTtrrrO....................",
    "...................OOOOOOOOO....................",
]
SHAPES.update(TEA)
CELL = {"fruit-tree-3": (48, 56)}
FOOT = {"fruit-tree-0": 8, "fruit-tree-1": 10, "fruit-tree-2": 10, "fruit-tree-3": 10}


def tree_rows(crown, stem_rows):
    if len(crown) + len(FLARE) >= 78:  # the trunk is drawn into the crown grid
        return crown + FLARE
    stem = [STEM["P"]] * (stem_rows - len(GNARL)) + [STEM[c] for c in GNARL]
    return crown + stem + FLARE


def grown(sp, season, pal, blossom=True):
    rows = tree_rows(CROWNS[sp], STEM_ROWS[sp])
    a = p1.build(rows, 48, 80, sp, {**KEY, **SEASONS[sp][season]})
    if sp == "orange" and season == "summer" and blossom:
        leaf = {dt.I(*t) for t in SEASONS[sp][season].values()}
        for bx, by in BLOSSOM_SPOTS:
            for dy, r in enumerate(BLOSSOM):
                for dx, ch in enumerate(r):
                    if ch != "." and a[by + dy, bx + dx] in leaf:
                        a[by + dy, bx + dx] = dt.I(*KEY[ch])
    return a


def winter(pal):
    return p1.build(tree_rows(WINTER, STEM_ROWS["winter"]), 48, 80, "winter", KEY)


def piece(name):
    w, h = CELL.get(name, (16, 32))
    return p1.build(SHAPES[name], w, h, name, KEY)


def with_fruit(tree, sp, pal):
    out = tree.copy()
    f = p1.fruit_img(sp, pal)
    for x, y in FRUIT_SPOTS[sp]:
        out.alpha_composite(f, (x, y))
    return out


def main():
    pal = px.variant_palette("home")
    img = lambda a: p1.rgba(a, pal)  # noqa: E731
    oak = Image.open(os.path.join(p1.TREES, "trees-summer.png")).convert("RGBA").crop((0, 0, 48, 80))
    scale = [(k14.player(), None, "player"), (oak, 16, "oak (grown)")]
    light = (226, 218, 198, 255)
    rows, one = [], list(scale)
    for sp in SPECIES:
        r = [(img(grown(sp, s, pal)), 16, f"{sp} {s}") for s in ("spring", "summer", "fall")]
        bare = img(grown(sp, "summer", pal, blossom=False))  # fruit hangs once the blossom is over
        r.append((with_fruit(bare, sp, pal), 16, f"{sp} 3 fruit"))
        r.append((p1.fruit_img(sp, pal), False, f"fruit-on-{sp}"))
        rows.append(p1.strip(scale + r, 4, light, 8, True))
        one += r[:4]
    win = (img(winter(pal)), 16, "grown winter (all)")
    stages = [(img(piece(f"fruit-tree-{i}")), FOOT[f"fruit-tree-{i}"], f"fruit-tree-{i}")
              for i in range(4)]
    old3 = p1.rgba(p1.piece("fruit-tree-3", pal), pal)
    rows.append(p1.strip(scale + stages + [win, (old3, 10, "PT1 fruit-tree-3")], 4, light, 8,
                         True))
    tea = [(img(piece(n)), 8 if n == "tea-bush-0" else rs.prop_size(16)[0] - 2, n)
           for n in ("tea-bush-0", "tea-bush-1", "tea-bush-2", "tea-bush-bearing")]
    rows.append(p1.strip(scale + tea, 4, light, 8, True))
    one += stages + [win] + tea
    rows.append(p1.strip(one, 1, (120, 140, 70, 255), 6))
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
    sizes = [(sp, grown(sp, "summer", pal)) for sp in SPECIES] + [("winter", winter(pal))]
    sizes += [(n, piece(n)) for n in SHAPES]
    hs = []
    for n, a in sizes:
        ys, xs = np.nonzero(a)
        assert ys.max() == a.shape[0] - 1, n
        hs.append(f"{n} {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}")
    print("sizes:", ", ".join(hs))


if __name__ == "__main__":
    main()
