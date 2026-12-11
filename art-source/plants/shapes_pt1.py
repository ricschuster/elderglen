"""PT1 (note 115): shape sheet for the fruit trees, their fruit and the tea bush, blockouts only.

The owner's plants round rulings (note 115, 2026-12-11): a grown fruit tree is a big tree picture
in a 48x80 cell (3 tiles wide, 5 tall) standing on its one tile, like our version 10 wild trees
(`art/trees/trees-<season>.png`); green in spring and summer, yellowing in fall, bare in winter;
up to three fruit on the crown. The tea bush is a one tile bush (about 16x24 in a 16x32 cell).

Method as ID1 (`art-source/decor/shapes_id1.py`): a hand drawn grid per piece (one character
per pixel, no scripted shapes), a closed `timber` 0 outline, three flat tones per material
(light, mid, dark), light from the top left, no texture, seams or highlights. Proportions and the
stage progression follow the owner's saved Stardew wiki images (look only, never copied, sampled
or traced, ADR 0002). Feet on the bottom row of each cell.

Growth: `stageOf` in `src/core/fruittrees.ts` shows stages 0 to 4 (7 days each, grown at 28);
stage 4 is the grown tree. Tea bush stages 0 to 2 (10 days each, mature at 20) and bearing.

Writes only the review image, never a sheet, json or game code:

    python3 art-source/plants/shapes_pt1.py

`art-source/build/review/pt1-shapes.png`: four rows at 4x on a light floor (growth stages,
seasons, fruit, tea bush), each starting with the player and our grown summer oak, every piece
named; then everything at 1x on grass. The game's ground shadow under every standing sprite.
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
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "pt1-shapes.png")
TREES = os.path.join(dt.ROOT, "art", "trees")

# Three flat tones per material: light, mid, dark. The outline is timber 0.
KEY = {
    "O": ("timber", 0),
    "T": ("bark", 4), "t": ("bark", 3), "r": ("bark", 2),       # fruit tree bark
    "L": ("leaf", 5), "l": ("leaf", 4), "k": ("leaf", 3),       # crown, summer tones
    "C": ("crop", 4), "c": ("crop", 3), "q": ("crop", 2),       # tea leaves, darker blue green
    "P": ("emerald", 1), "p": ("emerald", 0),                   # pale fresh tea tips
    "h": ("bark", 3), "E": ("leaf", 4),                         # fruit stem and leaf
}

# The crown's season tones: the same grid, its L l k letters read from another ramp.
SEASON = {
    "spring": {"L": ("leaf", 6), "l": ("leaf", 5), "k": ("leaf", 4)},
    "summer": {},
    "fall": {"L": ("gold", 3), "l": ("gold", 2), "k": ("amber", 2)},
}

# The fruit: A a x are the fruit's own light, mid and dark.
FRUIT_TONES = {
    "apple": {"A": ("cloth", 4), "a": ("cloth", 3), "x": ("cloth", 2)},
    "apricot": {"A": ("gold", 4), "a": ("gold", 3), "x": ("amber", 3)},
    "cherry": {"A": ("cloth", 3), "a": ("cloth", 2), "x": ("cloth", 1)},
    "orange": {"A": ("amber", 4), "a": ("wall", 4), "x": ("wall", 3)},
    "peach": {"A": ("fruit", 4), "a": ("fruit", 3), "x": ("fruit", 2)},
    "pomegranate": {"A": ("fruit", 2), "a": ("fruit", 1), "x": ("fruit", 0)},
}

TRUNK = [  # the grown tree's trunk below the crown, shared by all four seasons
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "...................OTTTttrrrO...................",
    "...................OTTTttrrrO...................",
    "..................OTTTTttrrrrO..................",
    ".................OOTTTTttrrrrOO.................",
    "................OTOTTTTttrrrOrO.................",
    "...............OTTOTTTttrrrrOrrO................",
    "..............OOOOOOOOOOOOOOOOOOO...............",
]

CROWN = [  # the grown tree's leafy crown: lumps lit top left, dark crescents under each
    "..................OOOOOO...OOOOO................",
    "................OOLLLLLlOOOLLLllkO..............",
    "..............OOLLLLLLLllkLLLLLlllkO............",
    ".............OLLLLLLLLLllkLLLLllllkkO...........",
    ".........OOOOOLLLLLLLLlllkLLLlllllkkOOO.........",
    "........OLLLLkLLLLLLLllllkLLllllllkkLLLlO.......",
    ".......OLLLLLkLLLLLLlllllkLlllllllkkLLlllO......",
    "......OLLLLLLkLLLLLllllllkllllllllkkLLllkO......",
    ".....OLLLLLllkLLLLlllllllkllllllkkkLllllkkO.....",
    ".....OLLLLlllklllllkkkkkkkkkkkkkkkkkllllkkO.....",
    "....OLLLLllllkkkkLLLLLLLLLLLLLLLLkkkllllkkkO....",
    "....OLLLllllkkkLLLLLLLLLLLLLlllllkkklllkkkkO....",
    "...OLLlllllkkkLLLLLLLLLLLllllllllkkkllkkkkkkO...",
    "...OlkkkkkkkkLLLLLLLLLLllllllllllkkkkkkkkkkkO...",
    "...OLLLLLLLLLkLLLLLLlllllllllllkkLLLLLLlllllO...",
    "..OLLLLLLLlllkLLLLLllllllllllllkkLLLLLlllllkkO..",
    "..OLLLLLLllllkLLLLlllllllllllllkkLLLLlllllkkkO..",
    "..OLLLLLlllllkkLLLllllllllllllkkkLLLllllllkkkO..",
    "..OLLLLllllllkkLLlllllllllllllkkkLLlllllllkkkO..",
    "...OLLllllllkkkLlllllllllllkkkkkLllllllllkkkO...",
    "..OLLLllllllkkklllllllllllkkkkkkklllllllkkkkkO..",
    "..OLLllllllkkkkkllllllllkkkkkkkkkllllllkkkkkkO..",
    "..OlllllkkkkkkkLLLLLLLLlllkkkkkkkllllkkkkkkkkO..",
    "..OkkkkkkkkkkkLLLLLLLLLLllllllllllkkkkkkkkkkkO..",
    "..OLLLLLLLLLLLkLLLLLLLlllllllllkkLLLLLLlllkkkO..",
    "...OLLLLLLLlllkLLLLLllllllllllkkkLLLLllllkkkO...",
    "...OLLLLLlllllkLLLLlllllllllllkkkLLLlllllkkkO...",
    "....OLLLlllllkkLLLllllllllllllkkkLLllllllkkO....",
    "...OLLLlllllkkkLLllllllllllllkkkLllllllllkkkO...",
    "...OLLllllllkkkLlllllllllllllkkkllllllllkkkkO...",
    "....OLllllllkkkkllllllllllllkkkkklllllkkkkkO....",
    "....OlllllllkkkklllllllllllkkkkkkllllkkkkkkO....",
    ".....OlllllkkkkkklllllllllkkkkkkklllkkkkkkO.....",
    "......OllllkkkkkkkllllllllkkkkkkkllkkkkkkO......",
    ".......OlllkkkkkkkklllllllkkkkkkklkkkkkkO.......",
    "........OkkkkkkkOkkkkkkkkkkkkkkOkkkkkkkO........",
    "..........OOOOOOOkkkkkkkkkkkkkkOOOOOOOO.........",
    "..................OOkkkkkkkkOO..................",
    "....................OTOOOOrO....................",
    "....................OTTOOtrO....................",
    "....................OTTtOtrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
    "....................OTTttrrO....................",
]

WINTER = [  # the grown tree bare: limbs and twigs from the same trunk, about the crown's spread
    "....................O...O...O...................",
    ".....................O..O..O....................",
    "..................O..O..O..O....................",
    "........O.........O...O.O.O..............O......",
    ".........O.......O.....OTO...O..O.......O.......",
    ".........O.......O.....OTO..O...O.......O.......",
    "..........O.....O......OTO..O....O.....O........",
    "..........O.....O..O...OTO.O.....O.....O........",
    "...........O...O..O.O..OTOO.......O...O.........",
    "............OTO...O.O..OTO.........OTO..........",
    "...O........OTO..O...O.OTO.........OTO......O...",
    "....O.......OTO.O.....OOTtO........OTO...O.O....",
    "....O....O..OTOO.......OTtO........OTO...O.O....",
    ".....O...O..OTO........OTtO........OTO..O.O.....",
    "......O.O...OTO........OTtO........OTO..OO......",
    ".......OO...OTO........OTtrO......OTO...O.......",
    "........O...OTO........OTtrO......OTO.OO........",
    ".........OO.OTtO.......OTtrO......OTOO..........",
    "...........OOTtO.......OTtrO......OTO...........",
    "............OTtO.......OTtrrO.....OTO...........",
    "............OTtO.......OTtrrO.....OTO...........",
    "............OTtO.......OTtrrO....OTO............",
    "............OTtO.......OTtrrO....OTO............",
    "............OTTtrO.....OTtrrrO...OTO............",
    ".............OTTtrO....OTtrrrO...OTO............",
    "..............OTTtrO...OTtrrrO...OO.............",
    "...............OTTtrO..OTtrrrO..OTO.............",
    "................OTTtrO.OTtrrrO.OTO..............",
    ".................OTTtrOOTtrrrOOTrO..............",
    "..................OTTtrOTtrrrOTrO...............",
    "...................OTTtrTtrrrTrO................",
    "....................OTTttrrrrrO.................",
    "....................OTTttrrrrO..................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrrO...................",
    "....................OTTttrrO....................",
]

SHAPES = {
    "fruit-tree-0": [  # a sprout in its tile: a stem and two first leaves
        "................",
        "......OO.OO.....",
        ".....OLlOLlO....",
        "......OlOlkO....",
        ".......OtO......",
        ".......OtO......",
        "......OOOOO.....",
    ],
    "fruit-tree-1": [  # a sapling: a thin stem with a small leaf tuft
        ".......OOO......",
        "......OLLlO.....",
        ".....OLLllkO....",
        "....OLLOlkkO....",
        ".....OOkOtO.....",
        "......OlkOtOO...",
        "......OOOOtlkO..",
        ".........OtOO...",
        ".........OtO....",
        "........OTtO....",
        "........OTtO....",
        "........OTtO....",
        "........OTtO....",
        ".......OOOOOO...",
    ],
    "fruit-tree-2": [  # a leafy sapling: two side shoots and a top tuft
        "......OOOO......",
        ".....OLLLlO.....",
        "....OLLLllkO....",
        "....OLLlllkO....",
        ".....OLlkkO.....",
        "..OOO.OOtOOOO...",
        ".OLLlO.OtOLLlO..",
        "OLLllkOOtOLlkkO.",
        "OLlllkOTtOOlkkO.",
        ".OlkkOOTtOlOOO..",
        "..OOO.OTtO.Ok...",
        ".......OTtOtO...",
        "......OTOtOOO...",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        ".......OTtO.....",
        "......OTTtrO....",
        "......OTTtrO....",
        "......OTTtrO....",
        ".....OOOOOOOO...",
    ],
    "fruit-tree-3": [  # a young tree: an open crown of leaf clumps on bare limbs
        "............OOOOO......OOOO.....",
        "..........OOLLLLlO...OOLLLlO....",
        ".........OLLLLLlllO.OLLLLllkO...",
        "........OLLLLLlllkkOLLLLlllkkO..",
        "........OLLLLllllkkOLLLllllkkO..",
        "....OOO.OLLLllllkkkOOLlllkkkO...",
        "...OLLLOOOLllllkkkO.OOkkkkkO....",
        "..OLLLLlOOOkkkkkOO...OOOOOO.....",
        "..OLLLllkOOOOOOOO......OO.......",
        "..OLLllkkO..OtO.OO....OtO.......",
        "...OlkkkO....OtOtO...OtO........",
        "....OOOOtO...OtOtO..OtO..OOOO...",
        "........OtO..OtOtO.OtO.OOLLlkO..",
        ".........OtO.OtOtOOtO.OLLlllkkO.",
        "..........OtOOtOtOtO..OLLllkkkO.",
        "...........OtOtOtOtO..OLlllkkkO.",
        "............OtOtOtO..OOOkkkkkO..",
        "............OTtOtOO.OtO.OOOOO...",
        ".............OTtOtO.OtO.........",
        ".............OTtOtOOtO..........",
        ".............OTtOttOtO..........",
        ".............OTTttrtO...........",
        ".............OTTttrO............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        "..............OTtrO.............",
        ".............OTTtrrO............",
        ".............OTTtrrO............",
        "............OTTTtrrrO...........",
        "............OOOOOOOOO...........",
    ],
    "fruit-tree-4": CROWN + TRUNK,
    "tree-winter": WINTER + TRUNK,
    "tea-bush-0": [  # a cutting: a small tuft of dark leaves
        "......OOO.......",
        ".....OCCcO......",
        "...OOOCccOOO....",
        "..OCCOccqOccO...",
        "..OCccOqOcqqO...",
        "...OcqqOqqqO....",
        "....OOOOOOO.....",
    ],
    "tea-bush-1": [  # a young bush: three leafy clumps
        ".....OOOO.......",
        "....OCCCcO......",
        "...OCCCccqO.....",
        "..OOCCcccqOOO...",
        ".OCCOCcccqOccO..",
        "OCCCcOcqqOcccqO.",
        "OCCccOqqOccccqO.",
        "OCccqqOOcccqqqO.",
        "OccqqqqcccqqqqO.",
        ".OcqqqqqqqqqqO..",
        "..OqqqqqqqqqO...",
        "...OOOOOOOOO....",
    ],
    "tea-bush-2": [  # grown: a round dense bush the width of its tile, clumps lit top left
        ".....OOOOOO.....",
        "....OCCCCccO....",
        "..OOCCCCcccqOO..",
        ".OCCOCCcccqOccO.",
        ".OCCCOCccqOcccO.",
        "OCCCcqOqqOCcccqO",
        "OCCccqqOOCCccqqO",
        "OCcccqqqCCcccqqO",
        "OCccqqqCCcccqqqO",
        "OcccqqCCcccqqqqO",
        "OOccqqCccccqqqOO",
        "OCOqqqcccccqqOcO",
        "OCcOqqqcccqqqOqO",
        "OccqOOqqqqqOOqqO",
        "OcccqqOOOOOqqqqO",
        ".OccqqqqqqqqqqO.",
        ".OcqqqqqqqqqqqO.",
        "..OqqqqqqqqqqO..",
        "...OOOOOOOOOO...",
    ],
    "tea-bush-bearing": [  # grown, with pale fresh leaves standing on top: the leaf to pick
        "...OO..OO..OO...",
        "..OPpO.OPO.OPO..",
        "..OPpOOPpOOPpO..",
        "..OPpPPPpPpPpO..",
        ".OPPpppPppppppO.",
        ".OCCOCCcccqOccO.",
        ".OCCCOCccqOcccO.",
        "OCCCcqOqqOCcccqO",
        "OCCccqqOOCCccqqO",
        "OCcccqqqCCcccqqO",
        "OCccqqqCCcccqqqO",
        "OcccqqCCcccqqqqO",
        "OOccqqCccccqqqOO",
        "OCOqqqcccccqqOcO",
        "OCcOqqqcccqqqOqO",
        "OccqOOqqqqqOOqqO",
        "OcccqqOOOOOqqqqO",
        ".OccqqqqqqqqqqO.",
        ".OcqqqqqqqqqqqO.",
        "..OqqqqqqqqqqO..",
        "...OOOOOOOOOO...",
    ],
}

FRUIT = {  # one fruit; the code shows up to three on the crown (FRUIT_SPOTS)
    "apple": [  # round, a stem and a leaf
        "..O.OO",
        ".OhOEO",
        ".OOOO.",
        "OAAaaO",
        "OAaaaO",
        "OaaaxO",
        ".OOOO.",
    ],
    "apricot": [  # small and round, a short stem
        "...O..",
        ".OOhO.",
        "OAAaaO",
        "OAaaaO",
        "OaaaxO",
        ".OOOO.",
    ],
    "cherry": [  # a pair on a forked stem
        "...O...",
        "..OhO..",
        ".OhOhO.",
        "OOOOOOO",
        "OAaOAaO",
        "OaxOaxO",
        ".OO.OO.",
    ],
    "orange": [  # larger and round, a leaf on top
        "...OO..",
        ".OOEEO.",
        "OAAaaaO",
        "OAaaaaO",
        "OAaaaxO",
        "OaaaxxO",
        ".OOOOO.",
    ],
    "peach": [  # round with a crease and a leaf
        "..OOO.",
        ".OOEEO",
        "OAAxaO",
        "OAAxaO",
        "OAaxaO",
        ".OOOO.",
    ],
    "pomegranate": [  # deep red, a little crown on top
        "..OOO..",
        "..OxO..",
        ".OOOOO.",
        "OAAaaaO",
        "OAaaaxO",
        "OaaaxxO",
        ".OOOOO.",
    ],
}

# Top left corner of each fruit in the 48x80 grown tree cell; the first is used alone.
FRUIT_SPOTS = [(29, 27), (12, 34), (21, 45)]

# Cell size per piece: (16, 32) unless named here.
CELL = {"fruit-tree-3": (32, 48), "fruit-tree-4": (48, 80), "tree-winter": (48, 80)}
# Shadow foot: the game's 10 for fruit trees, the flare for the grown tree (a finish call).
FOOT = {"fruit-tree-0": 8, "fruit-tree-1": 10, "fruit-tree-2": 10, "fruit-tree-3": 10,
        "fruit-tree-4": 16, "tree-winter": 16, "oak": 16}


def build(rows, w, h, name, key):
    assert len(rows) <= h, (name, len(rows))
    grid = ["." * w] * (h - len(rows)) + rows
    a = np.zeros((h, w), np.uint8)
    for y, row in enumerate(grid):
        assert len(row) == w, (name, y, len(row), row)
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


def rgba(a, pal):
    return Image.fromarray(px.to_rgba(a, pal), "RGBA")


def piece(name, pal, season="summer"):
    w, h = CELL.get(name, (16, 32))
    return build(SHAPES[name], w, h, name, {**KEY, **SEASON.get(season, {})})


def fruit_img(fid, pal):
    rows = FRUIT[fid]
    return rgba(build(rows, len(rows[0]), len(rows), fid, {**KEY, **FRUIT_TONES[fid]}), pal)


def with_fruit(tree, fid, n, pal):
    out = tree.copy()
    f = fruit_img(fid, pal)
    for x, y in FRUIT_SPOTS[:n]:
        out.alpha_composite(f, (x, y))
    return out


def strip(items, k, bg, gap, label=None):
    """(RGBA, foot or None for a person, name) items at scale k, feet on one ground row."""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    lab = 16 if label else 0
    top = max(im.height for im, _, _ in items)
    cws = [max(im.width * k, 104 if label else 0) for im, _, _ in items]
    out = Image.new("RGBA", (sum(cws) + gap * (len(items) + 1), top * k + lab + 2 * gap), bg)
    d = ImageDraw.Draw(out)
    ground = gap + top * k
    x = gap
    for i, (im, foot, name) in enumerate(items):
        cw = cws[i]
        cx = x + cw // 2
        if foot is not False:
            size = rs.figure_size() if foot is None else rs.prop_size(foot / 0.7)
            rs.under(out, cx, ground, size, "grass", k)
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        out.alpha_composite(big, (cx - big.width // 2, ground - big.height))
        if label:
            w = d.textlength(name, font=font)
            d.text((x + (cw - w) / 2, ground + 4), name, fill=(40, 30, 25), font=font)
        x += cw + gap
    return out


def main():
    pal = px.variant_palette("home")
    ims = {n: rgba(piece(n, pal), pal) for n in SHAPES}
    oak = Image.open(os.path.join(TREES, "trees-summer.png")).convert("RGBA").crop((0, 0, 48, 80))
    scale = [(k14.player(), None, "player"), (oak, 16, "oak (grown)")]
    stages = [(ims[f"fruit-tree-{i}"], FOOT[f"fruit-tree-{i}"], f"fruit-tree-{i}")
              for i in range(5)]
    seasons = [(rgba(piece("fruit-tree-4", pal, s), pal), 16, f"grown {s}")
               for s in ("spring", "summer", "fall")]
    seasons.append((ims["tree-winter"], 16, "grown winter"))
    summer = ims["fruit-tree-4"]
    fruit = [(with_fruit(summer, "apple", 1, pal), 16, "1 apple"),
             (with_fruit(summer, "apple", 3, pal), 16, "3 apples"),
             (with_fruit(summer, "orange", 3, pal), 16, "3 oranges")]
    fruit += [(fruit_img(f, pal), False, f"fruit-on-{f}") for f in FRUIT]
    tea = [(ims[n], rs.prop_size(16)[0] - 2 if n != "tea-bush-0" else 8, n)
           for n in ("tea-bush-0", "tea-bush-1", "tea-bush-2", "tea-bush-bearing")]
    light = (226, 218, 198, 255)
    rows = [strip(scale + r, 4, light, 8, True) for r in (stages, seasons, fruit, tea)]
    one = scale + stages + seasons + fruit[:3] + tea
    rows.append(strip(one, 1, (120, 140, 70, 255), 6))
    big = [(im.resize((im.width * 8, im.height * 8), Image.NEAREST), False, n)
           for im, _, n in fruit[3:]]
    rows.append(strip(big, 1, light, 8, True))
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
    for n in SHAPES:
        a = piece(n, pal)
        ys, xs = np.nonzero(a)
        assert ys.max() == a.shape[0] - 1, n
        hs.append(f"{n} {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}")
    print("sizes:", ", ".join(hs))


if __name__ == "__main__":
    main()
