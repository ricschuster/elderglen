"""YT1 (note 115): shape round for the young fruit trees, stages 0 to 3 per species, blockouts only.

The owner's rulings (note 115, "Young fruit trees (2026-12-12)"): each of the six species has its
own four young stages, growing towards its own approved grown tree (`art-source/plants/<sp>.png`):
its crown shape, its leaf greens, its trunk, so stage 3 reads as a smaller version of it. One look
all year: the species' summer leaf greens, no season pictures, no bare winter.

Method as PT1 and PT1b (`shapes_pt1.py`, `shapes_pt1b.py`, whose helpers are reused): a closed
`timber` 0 outline, three flat tones per material, light from the top left, no texture.
Stages 0 and 1 are hand drawn grids. Stages 2 and 3 are drafted the PT1b way: a hand drawn wood
grid (trunk, limbs, root flare) per species, then hand drawn leaf lump grids stamped at hand
picked spots, top to bottom, so each lower mass laps over the dark underside of the one above;
outline pixels inside the crown become the dark tone and any open edge gets the outline. Run
with `--dump` to print the composed grids, to paste as plain grids for the shape pass.

Cells and feet as PT1b: stages 0 to 2 in 16x32 (feet 8, 10, 10), stage 3 in 48x56 (foot 10).
Proportions and the stage progression follow the owner's saved Stardew wiki images (look only,
never copied, sampled or traced, ADR 0002); our grown trees set the scale and the target shapes.

Writes only the review image, never a sheet, json or game code:

    python3 art-source/plants/shapes_yt1.py [--dump]

`art-source/build/review/yt1-shapes.png`: at 4x on a light floor, one row per species (the
player, stages 0 to 3, the approved grown summer tree); then all 24 at 1x on grass. The game's
ground shadow under every standing sprite.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapes_pt1 as p1  # noqa: E402

dt, rs, k14, px = p1.dt, p1.rs, p1.k14, p1.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "yt1-shapes.png")

SPECIES = ("apple", "apricot", "cherry", "orange", "peach", "pomegranate")
CELL = {0: (16, 32), 1: (16, 32), 2: (16, 32), 3: (48, 56)}
FOOT = {0: 8, 1: 10, 2: 10, 3: 10}
LEAFY = set("Llk")

# The leaf greens of each species' approved grown summer picture (light, mid, dark), and its bark.
BARK = {"T": ("bark", 4), "t": ("bark", 3), "r": ("bark", 2)}
KEYS = {
    "apple": {"L": ("turf", 4), "l": ("turf", 3), "k": ("turf", 2)},
    "apricot": {"L": ("turf", 4), "l": ("turf", 3), "k": ("turf", 2),
                "T": ("bark", 5), "t": ("bark", 4), "r": ("bark", 3)},  # paler, open wood
    "cherry": {"L": ("turf", 4), "l": ("turf", 3), "k": ("turf", 2)},
    "orange": {"L": ("turf", 3), "l": ("turf", 2), "k": ("turf", 1)},
    "peach": {"L": ("meadow", 4), "l": ("turf", 4), "k": ("turf", 2)},
    "pomegranate": {"L": ("meadow", 5), "l": ("turf", 4), "k": ("meadow", 2)},
}

# Hand drawn leaf lumps: lit top left, a dark crescent bottom right.
LUMPS = {
    "tiny": [
        ".OOO.",
        "OLLlO",
        "OlkkO",
        ".OOO.",
    ],
    "s6": [
        ".OOOO.",
        "OLLllO",
        "OLllkO",
        "OlkkkO",
        ".OOOO.",
    ],
    "m8": [
        "..OOOO..",
        ".OLLLlO.",
        "OLLLlllO",
        "OLLlllkO",
        "OLlllkkO",
        ".OlkkkO.",
        "..OOOO..",
    ],
    "b10": [
        "..OOO.....",
        ".OLLLOOO..",
        "OLLLLLLlO.",
        "OLLLLLlllO",
        "OLLLLllllO",
        "OLLlllllkO",
        ".OllllkkkO",
        "..OkkkkkO.",
        "...OOOOO..",
    ],
    "xl12": [
        "...OOO......",
        "..OLLLOOOO..",
        ".OLLLLLLLlO.",
        ".OLLLLLllllO",
        "OLLLLLlllllO",
        "OLLLLllllkkO",
        "OLLlllllkkkO",
        ".OlllllkkkO.",
        ".OkkkkkkkO..",
        "..OOOOOOO...",
    ],
    "strand": [  # a hanging strand of leaves (peach)
        ".OO.",
        "OLlO",
        "OLlO",
        "OlkO",
        "OlkO",
        ".OkO",
        "..O.",
    ],
}

# Stages 0 and 1: whole hand drawn grids, bottom row on the cell floor.
HAND = {
    ("apple", 0): [  # two round leaves on a short stem
        ".....OOO.OOO....",
        "....OLLlOLLlO...",
        "....OLlkOlkkO...",
        ".....OOOtOOO....",
        ".......OtO......",
        ".......OtO......",
        "......OOOOO.....",
    ],
    ("apple", 1): [  # a round dense tuft, one side leaf
        "......OOOO......",
        "....OOLLLlOO....",
        "...OLLLLlllkO...",
        "...OLLLllllkO...",
        "...OLLlllkkkO...",
        "....OlllkkkO....",
        ".....OOkkOOOO...",
        ".......OtOLlkO..",
        ".......OtOlkkO..",
        ".......OtOOOO...",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OOOOOO....",
    ],
    ("apricot", 0): [  # two leaves angled up and apart, a slim stem
        "...OOO...OOO....",
        "...OLlO.OLlkO...",
        "....OlkOOlkO....",
        ".....OOOtOO.....",
        ".......OtO......",
        ".......OtO......",
        "......OOOOO.....",
    ],
    ("apricot", 1): [  # a fork of two leafy twigs, sky between, one low side leaf
        "..OOO......OOO..",
        ".OLLlO....OLLlO.",
        ".OLllkO..OLllkO.",
        "..OlkkOO.OlkkO..",
        "...OOOtO.OtOO...",
        "......OtOtO.....",
        ".......OtO......",
        ".......OtO......",
        "....OOOOtO......",
        "...OLlkOtO......",
        "....OOOOtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OOOOOO....",
    ],
    ("cherry", 0): [  # upright: a top leaf and two side leaves
        ".......OOO......",
        "......OLLlO.....",
        "......OLlkO.....",
        ".....OOOkOOO....",
        "....OLlOtOlkO...",
        ".....OOOtOOO....",
        ".......OtO......",
        "......OOOOO.....",
    ],
    ("cherry", 1): [  # tall and upright, a small top tuft, a curving stem
        "......OOO.......",
        ".....OLLlO......",
        ".....OLllkO.....",
        "....OOLlkkO.....",
        "...OLlOkkOO.....",
        "...OlkOtOOOO....",
        "....OOOtOLlkO...",
        "......OtOOlkO...",
        "......OtO.OO....",
        ".......OtO......",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OOOOOO....",
    ],
    ("orange", 0): [  # a small round dark tuft
        "......OOOO......",
        ".....OLLlkO.....",
        "....OLLllkkO....",
        "....OLlllkkO....",
        ".....OlkkkO.....",
        "......OOtOO.....",
        ".......OtO......",
        "......OOOOO.....",
    ],
    ("orange", 1): [  # a ball of leaves on a straight stem
        ".....OOOOO......",
        "....OLLLllO.....",
        "...OLLLlllkO....",
        "...OLLllllkO....",
        "...OLlllkkkO....",
        "...OllllkkkO....",
        "....OlkkkkO.....",
        ".....OOkkOO.....",
        ".......OtO......",
        ".......OtO......",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OOOOOO....",
    ],
    ("peach", 0): [  # tall and thin: one narrow top leaf, one side leaf
        "........OO......",
        ".......OLlO.....",
        "...OOO.OlkO.....",
        "...OLlOOtOO.....",
        "....OlkOtO......",
        ".....OOOtO......",
        ".......OtO......",
        ".......OtO......",
        "......OOOOO.....",
    ],
    ("peach", 1): [  # a thin stem leaning right, narrow drooping leaves along it
        ".........OO.....",
        "........OLlO....",
        "........OLlkO...",
        "......OOOlkOOO..",
        ".....OLlOtOlkkO.",
        "......OkOtOOkO..",
        ".......OOtO.OO..",
        "...OOO.OtO......",
        "..OLlkOOtO......",
        "...OkOOtO.......",
        "....OOOtO.......",
        "......OtO.......",
        "......OTtO......",
        "......OTtO......",
        ".....OOOOOO.....",
    ],
    ("pomegranate", 0): [  # low and wide: three small leaves
        "......OOO.......",
        "..OOO.OLlO.OOO..",
        ".OLlkOOlkOOLlkO.",
        "..OOOOOtOOOOO...",
        "......OTtO......",
        ".....OOOOOO.....",
    ],
    ("pomegranate", 1): [  # shrubby: two short stems, clumps low and wide
        "....OOO...OOO...",
        "...OLLlO.OLLlO..",
        "..OLLllkOOLllkO.",
        "..OLlkkOtOlkkO..",
        ".OOOOOOtOOOOOOO.",
        "OLLlkOOtOtOLLlkO",
        "OLlkkOOtOtOLlkkO",
        ".OOOO.OtOtO.OOO.",
        "......OtOtO.....",
        ".....OTtOTtO....",
        ".....OTtOTtO....",
        "....OOOOOOOOO...",
    ],
}

# Stages 2 and 3: (top row of the wood grid, wood grid, [(lump, x, y), ...] top to bottom).
COMPOSED = {
    ("apple", 2): (16, [  # a two limb fork into a wide lumpy crown, a stout flared stem
        ".....OtO.OtO....",
        ".....OtOOtO.....",
        "......OtOtO.....",
        "......OTttO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        "......OTtrO.....",
        ".....OTTtrO.....",
        ".....OTTtrrO....",
        "....OTTOtrrrO...",
        "...OOOOOOOOOOO..",
    ], [("b10", 1, 6), ("m8", 8, 7), ("m8", 0, 12), ("b10", 5, 14)]),
    ("apricot", 2): (11, [  # a V of two bare limbs, a clump at each tip, sky between
        "..OtO.....OtO...",
        "...OtO...OtO....",
        "....OtO.OtO.....",
        ".....OtOtO......",
        "......OttO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        ".....OTTtO......",
        ".....OTTtrO.....",
        "....OTOTtrO.....",
        "....OOOOOOOO....",
    ], [("s6", 1, 6), ("m8", 8, 4), ("tiny", 9, 16)]),
    ("cherry", 2): (18, [  # a curving stem under a tall crown
        "......OtO.......",
        "......OtO.......",
        ".......OtO......",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTtO......",
        "......OTtO......",
        "......OTtO......",
        "......OTTtO.....",
        "......OTTtO.....",
        ".....OTTtrO.....",
        ".....OTOTtrO....",
        "....OOOOOOOOO...",
    ], [("tiny", 6, 5), ("s6", 3, 8), ("s6", 8, 8), ("m8", 2, 11), ("m8", 7, 12)]),
    ("orange", 2): (16, [  # a compact ball on a long straight stem
        ".....OtO.OtO....",
        "......OtOtO.....",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OTTtrO....",
        ".....OOOOOOOO...",
    ], [("b10", 2, 5), ("m8", 8, 6), ("m8", 1, 10), ("b10", 5, 9)]),
    ("peach", 2): (6, [  # a slim stem leaning right, leaves and strands along it
        "..........OtO...",
        "..........OtO...",
        ".........OtO....",
        ".........OtO....",
        ".........OtO....",
        "........OtO.....",
        "........OtO.....",
        "........OtO.....",
        "........OtO.....",
        ".......OtO......",
        ".......OtO......",
        ".......OtO......",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtO.....",
        "......OTTtO.....",
        ".....OTTtrO.....",
        ".....OOOOOOO....",
    ], [("s6", 8, 4), ("s6", 5, 8), ("strand", 11, 8), ("s6", 9, 12), ("strand", 5, 12)]),
    ("pomegranate", 2): (22, [  # two short stems under a low crown, widest near the foot
        "....OtO..OtO....",
        ".....OtOOtO.....",
        ".....OtOOtO.....",
        "....OTtOOTtO....",
        "....OTtOOTtO....",
        "....OTtOOTtO....",
        "....OTtOOTtO....",
        "...OTTtOOTtrO...",
        "...OTTOOOOTtrO..",
        "..OOOOOOOOOOOO..",
    ], [("s6", 4, 9), ("s6", 8, 10), ("m8", 0, 13), ("m8", 8, 13), ("s6", 4, 15),
        ("m8", 0, 16), ("m8", 8, 17)]),
    ("apple", 3): (30, [  # a two limb fork, a thick slightly gnarled trunk, a root flare
        "................OtO.......OtO...................",
        ".................OtO.....OtO....................",
        "..................OtO...OtO.....................",
        "...................OTtOTtO......................",
        "...................OTtTtrO......................",
        "....................OTttrO......................",
        "....................OTttrO......................",
        "....................OTttrO......................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "....................OTOtrrO.....................",
        "....................OTTOtrO.....................",
        "....................OTTtOrO.....................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "...................OTTTtrrO.....................",
        "...................OTTTtrrrO....................",
        "..................OTTTTtrrrO....................",
        "..................OTOTTtrrrO....................",
        ".................OTTOTTtrrOrO...................",
        "................OTTOOTTtrrOrrO..................",
        "...............OTTOOTTTtrrOOrrO.................",
        "..............OOOOOOOOOOOOOOOOOOO...............",
    ], [("xl12", 14, 6), ("xl12", 23, 7), ("b10", 8, 12), ("xl12", 17, 12), ("b10", 29, 13),
        ("b10", 9, 20), ("xl12", 15, 20), ("b10", 27, 21), ("m8", 10, 27), ("m8", 29, 27)]),
    ("apricot", 3): (16, [  # three bare limbs, clumps at their tips and along them, sky between
        "........................OtO.....................",
        "........................OtO.....................",
        "...........OtO..........OtO.........OtO.........",
        "............OtO.........OtO........OtO..........",
        ".............OtO........OtO.......OtO...........",
        "..............OtO.......OtO......OtO............",
        "...............OtO......OtO.....OtO.............",
        "................OtO.....OtO....OtO..............",
        ".................OtO....OtO...OtO...............",
        "..................OtO...OtO..OtO................",
        "...................OtO..OtO.OtO.................",
        "....................OtO.OtOOtO..................",
        ".....................OtOOtOtO...................",
        "......................OtttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTOtrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTTOrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        ".....................OTTttrO....................",
        ".....................OTTttrrO...................",
        "....................OTTTttrrO...................",
        "...................OTTOTttrrOO..................",
        "..................OTTOOTttrrOrO.................",
        "..................OTTOOTTttrrOOrO................",
        "................OOOOOOOOOOOOOOOOOO..............",
    ], [("tiny", 8, 9), ("b10", 3, 12), ("xl12", 19, 8), ("b10", 34, 11), ("m8", 11, 21),
        ("b10", 27, 20), ("tiny", 26, 32)]),
    ("cherry", 3): (32, [  # a curving trunk under a tall crown
        "...................OtO..OtO.....................",
        "....................OtOOtO......................",
        "....................OTttrO......................",
        "....................OTttrO......................",
        ".....................OTttrO.....................",
        ".....................OTttrO.....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        ".....................OTttrO.....................",
        ".....................OTttrO.....................",
        "....................OTTtrrO.....................",
        "....................OTTtrrO.....................",
        "....................OTOtrrO.....................",
        "....................OTTOtrO.....................",
        "....................OTTtrrO.....................",
        "...................OTTTtrrO.....................",
        "...................OTTTtrrO.....................",
        "...................OTTTtrrrO....................",
        "..................OTOTTtrrrO....................",
        "..................OTTOTTtrrOO...................",
        ".................OTTOOTTtrrOrO..................",
        "................OTTOOTTTtrrrOrO.................",
        "...............OOOOOOOOOOOOOOOOO................",
    ], [("tiny", 21, 4), ("m8", 17, 6), ("m8", 23, 7), ("b10", 14, 11), ("b10", 23, 12),
        ("xl12", 10, 17), ("xl12", 21, 18), ("m8", 30, 20), ("b10", 12, 25), ("b10", 24, 26)]),
    ("orange", 3): (30, [  # three limbs into a ball, a long straight trunk
        ".................OtO....OtO....OtO..............",
        "..................OtO...OtO...OtO...............",
        "...................OtO..OtO..OtO................",
        "....................OtO.OtO.OtO.................",
        ".....................OtOOtOOtO..................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        "......................OTttrO....................",
        ".....................OTTttrO....................",
        ".....................OTTttrrO...................",
        "....................OTTTttrrO...................",
        "....................OTOTttrrrO..................",
        "...................OTTOTTtrrOrO.................",
        "..................OTTOOTTtrrOrrO................",
        ".................OOOOOOOOOOOOOOOOO..............",
    ], [("xl12", 13, 5), ("xl12", 23, 5), ("xl12", 9, 12), ("xl12", 19, 11), ("xl12", 28, 12),
        ("xl12", 12, 20), ("xl12", 24, 20), ("b10", 19, 23)]),
    ("peach", 3): (30, [  # a slim trunk leaning right under a narrow crown of strands
        "........................OtO..OtO................",
        ".........................OtOOtO.................",
        ".........................OTtrO..................",
        ".........................OTtrO..................",
        "........................OTtrO...................",
        "........................OTtrO...................",
        "........................OTtrO...................",
        ".......................OTtrO....................",
        ".......................OTtrO....................",
        ".......................OTtrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        "......................OTOtrO....................",
        "......................OTTOrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        "......................OTTtrO....................",
        ".....................OTTTtrO....................",
        ".....................OTTTtrrO...................",
        "....................OTOTTtrrO...................",
        "...................OTTOTTtrOrO..................",
        "..................OTTOOTTtrOOrO.................",
        ".................OOOOOOOOOOOOOOO................",
    ], [("tiny", 25, 4), ("m8", 20, 6), ("m8", 27, 7), ("b10", 15, 11), ("b10", 25, 11),
        ("m8", 33, 14), ("b10", 13, 17), ("b10", 22, 17), ("m8", 31, 18), ("strand", 13, 24),
        ("strand", 36, 22), ("strand", 19, 25), ("strand", 28, 25), ("strand", 24, 26)]),
    ("pomegranate", 3): (33, [  # two short stems under a low wide shrubby crown
        ".................OtO.......OtO..................",
        ".................OtO.......OtO..................",
        "..................OtO.....OtO...................",
        "..................OtO.....OtO...................",
        "..................OtO.....OtO...................",
        "..................OtO.....OtO...................",
        "..................OtO.....OtO...................",
        "..................OtO....OtO....................",
        "..................OtO....OtO....................",
        "...................OtO..OtO.....................",
        "...................OTtO.OTtO....................",
        "...................OTtO.OTtO....................",
        "...................OTtO.OTtO....................",
        "...................OTtOOTtrO....................",
        "...................OTtOOTtrO....................",
        "..................OTTtOOTtrO....................",
        "..................OTTtOOTtrO....................",
        "..................OTTtOOTtrO....................",
        ".................OTTTtOOTtrrO...................",
        ".................OTOTtOOTtrOrO..................",
        "................OTTOTtOOTtrOrrO.................",
        "...............OTTOOTtOOTtrOOrrO................",
        "..............OOOOOOOOOOOOOOOOOOOO..............",
    ], [("s6", 20, 12), ("m8", 24, 13), ("m8", 15, 14), ("b10", 10, 18), ("b10", 19, 17),
        ("b10", 28, 18), ("b10", 5, 24), ("xl12", 13, 23), ("xl12", 24, 23), ("b10", 34, 24),
        ("m8", 4, 31), ("b10", 10, 31), ("b10", 28, 31), ("m8", 36, 31)]),
}


def stamp(canvas, rows, x0, y0):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                canvas[y0 + dy][x0 + dx] = ch


def finish(canvas):
    """Outline pixels inside the crown become its dark tone; open edges get the outline."""
    h, w = len(canvas), len(canvas[0])

    def nb(y, x):
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            yield canvas[yy][xx] if 0 <= yy < h and 0 <= xx < w else "."

    seen = set()
    todo = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for y in (0, h - 1)
                                                             for x in range(w)]
    while todo:  # transparent pixels reached from the cell edge
        y, x = todo.pop()
        if (y, x) in seen or not (0 <= y < h and 0 <= x < w) or canvas[y][x] != ".":
            continue
        seen.add((y, x))
        todo += [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
    for y in range(h):  # small enclosed holes in the crown become its dark tone
        for x in range(w):
            if canvas[y][x] == "." and (y, x) not in seen and hole(canvas, y, x) <= 12:
                canvas[y][x] = "k"
    inner = [(y, x) for y in range(h) for x in range(w) if canvas[y][x] == "O"
             and "." not in nb(y, x) and LEAFY & set(nb(y, x))]
    for y, x in inner:
        canvas[y][x] = "k"
    close(canvas)


def hole(canvas, y, x):
    h, w = len(canvas), len(canvas[0])
    found, todo = set(), [(y, x)]
    while todo:
        y, x = todo.pop()
        if (y, x) in found or not (0 <= y < h and 0 <= x < w) or canvas[y][x] != ".":
            continue
        found.add((y, x))
        todo += [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
    return len(found)


def close(canvas):
    h, w = len(canvas), len(canvas[0])
    for y in range(h):
        for x in range(w):
            if canvas[y][x] in ".O":
                continue
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if not (0 <= yy < h and 0 <= xx < w):
                    canvas[y][x] = "O"
                elif canvas[yy][xx] == ".":
                    canvas[yy][xx] = "O"


def grid(sp, stage):
    w, h = CELL[stage]
    canvas = [["."] * w for _ in range(h)]
    if (sp, stage) in HAND:
        rows = HAND[(sp, stage)]
        stamp(canvas, rows, 0, h - len(rows))
        close(canvas)
    else:
        top, wood, lumps = COMPOSED[(sp, stage)]
        stamp(canvas, wood, 0, top)
        for name, x, y in lumps:
            stamp(canvas, LUMPS[name], x, y)
        finish(canvas)
    return ["".join(r) for r in canvas]


def picture(sp, stage):
    w, h = CELL[stage]
    rows = grid(sp, stage)
    return p1.build(rows, w, h, f"{sp}-{stage}", {**p1.KEY, **BARK, **KEYS[sp]})


def main():
    pal = px.variant_palette("home")
    light = (226, 218, 198, 255)
    player = (k14.player(), None, "player")
    rows, one, sizes = [], [], []
    for sp in SPECIES:
        items = [player]
        for st in range(4):
            a = picture(sp, st)
            ys, xs = np.nonzero(a)
            assert ys.max() == a.shape[0] - 1, (sp, st)
            sizes.append(f"{sp}-{st} {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}")
            item = (p1.rgba(a, pal), FOOT[st], f"{sp}-{st}")
            items.append(item)
            one.append(item)
        grown = Image.open(os.path.join(HERE, f"{sp}.png")).convert("RGBA")
        items.append((grown, 16, f"{sp} grown"))
        rows.append(p1.strip(items, 4, light, 8, True))
    rows.append(p1.strip([player] + one, 1, (120, 140, 70, 255), 6))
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
    print("sizes:", ", ".join(sizes))
    if "--dump" in sys.argv:
        for sp in SPECIES:
            for st in (2, 3):
                print(f"{sp}-{st}")
                print("\n".join(grid(sp, st)))


if __name__ == "__main__":
    main()
