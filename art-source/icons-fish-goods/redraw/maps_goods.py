"""IR5 specs for the 18 fish sheet goods and shellfish (note 115, icon drawing rules), drawn by
`draw_goods.py`. The water jellies, slime drops, crab shell, lobster and crayfish are hand-placed
role maps (IR5b); shape specs list parts back to front (see `draw_goods.py`); the three fish are
fish kit specs (`fishkit.py`), kept apart from the 52 fish by colour and one mark each.

What each item is (content data): brook, tide and glow jelly are water finds (`waterfinds.json`,
kind jelly); gloop jelly and gilded jelly drop from the gloops (`creatures.json`, gilded from the
Golden Gloop). Frostfin is the ice fishing prize fish (`ice-fishing.json`); lamp minnow and
midnight gar are Night Market pier fish (`market-pier.json`), as is the pearl. Shell drops from
the Rock Crab (`creatures.json`). The eight shellfish come from the shellfish pot (`pots.json`).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-fish", "redraw"))
from fishkit import GAR, TORPEDO, I, R, preset  # noqa: E402,F401


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def tube(*pts):
    return ("tube", list(pts))


ICONS = {
    # a round pearl, lilac white with a cool sheen
    "good-pearl": dict(
        parts=[dict(shape=ell(8, 8.4, 6.2, 6.2), ramp=("limewash", 1, 3, 4, 5, 6))],
        px=[(5, 5, ("cream", 4)), (6, 5, ("cream", 4)), (5, 6, ("cream", 4)),
            (11, 12, ("skin", 4)), (12, 11, ("skin", 4))],
    ),
    # ---- shellfish ----
    # crab: wide orange body, two raised claws, eyes on stalks, legs at the sides
    "shell-crab": dict(
        parts=[
            dict(shape=tube((3, 10, 0.7), (0.6, 13, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((4, 11, 0.7), (1.8, 14.6, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((13, 10, 0.7), (15.4, 13, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((12, 11, 0.7), (14.2, 14.6, 0.6)), ramp=("amber", 0, 1, 1, 2, 2)),
            dict(shape=tube((5, 8, 1.0), (3.2, 5, 1.0)), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=tube((11, 8, 1.0), (12.8, 5, 1.0)), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(8, 10.2, 6.6, 3.9), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(3, 3.2, 2.5, 2.6), ramp=("amber", 0, 1, 2, 3, 4)),
            dict(shape=ell(13, 3.2, 2.5, 2.6), ramp=("amber", 0, 1, 2, 3, 4)),
        ],
        px=[(3, 1, None), (3, 2, None), (13, 1, None), (13, 2, None), (3, 3, ("amber", 0)), (13, 3, ("amber", 0)),
            (6, 6, ("amber", 0)), (9, 6, ("amber", 0)), (6, 5, ("cream", 4)), (9, 5, ("cream", 4))],
    ),
}

ICONS.update({
    # spiny shrimp: a pink curled C, head at the top right, spines along the back, a tail fan
    "shell-spiny-shrimp": dict(
        parts=[
            dict(shape=("poly", [(8.6, 11.2), (12.8, 10.2), (14.0, 13.6), (12.6, 15.4), (9.0, 15.0)]),
                 ramp=("skin", 0, 2, 3, 4, 5)),
            dict(shape=tube((12.4, 4.6, 2.6), (8.6, 3.4, 2.8), (4.8, 4.8, 2.6), (3.4, 8.6, 2.3),
                            (4.8, 12.0, 1.9), (8.4, 13.0, 1.6)), ramp=("skin", 0, 2, 3, 4, 5)),
        ],
        lines=[([(8, 1), (8, 5)], ("skin", 1)), ([(4, 3), (6, 6)], ("skin", 1)), ([(1, 8), (5, 8)], ("skin", 1)),
               ([(3, 12), (6, 10)], ("skin", 1)), ([(14, 4), (15, 2)], ("skin", 0))],
        px=[(13, 3, ("skin", 0)), (13, 4, ("cream", 4)),
            (10, 0, ("skin", 0)), (6, 0, ("skin", 0)), (2, 2, ("skin", 0)), (0, 6, ("skin", 0)), (0, 10, ("skin", 0))],
    ),
    # river mussel: a long blue black shell on the diagonal, pointed end bottom left, growth rings
    "shell-river-mussel": dict(
        parts=[dict(shape=tube((1.6, 14.4, 1.3), (5.2, 10.6, 3.2), (9.8, 5.8, 3.9), (12.6, 3.2, 2.9)),
                    ramp=("shingle", 0, 1, 2, 3, 4), rings=[(1.4, 14.6, 2.6, 0.8, 1)])],
        px=[(4, 9, ("azure", 3)), (6, 7, ("azure", 3)), (8, 5, ("azure", 4)), (9, 4, ("azure", 4))],
    ),
    # ladle snail: a brown coiled shell on a pale foot, eye stalks to the left
    "shell-ladle-snail": dict(
        parts=[
            dict(shape=tube((1.4, 7.8, 0.6), (2.6, 11.4, 0.7)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=tube((3.6, 8.2, 0.6), (3.8, 11.4, 0.7)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=tube((2.2, 12.4, 1.8), (14.8, 13.6, 1.3)), ramp=("limewash", 1, 2, 3, 4, 5)),
            dict(shape=ell(9.6, 7.0, 5.6, 5.4), ramp=("bark", 1, 2, 3, 4, 5), spiral=[(10.0, 7.2, 2.6, 0.9, 2)]),
        ],
    ),
    # reef periwinkle: a bright coral top shell, a squat cone of four stepped whorls, teal spots
    # along each whorl, a pale mouth at the bottom right
    "shell-reef-periwinkle": dict(
        parts=[
            dict(shape=ell(8.0, 2.2, 1.5, 1.3), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 4.8, 3.1, 1.9), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 8.0, 5.0, 2.4), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(8.0, 11.6, 7.1, 3.0), ramp=("cloth", 0, 2, 3, 4, 5)),
            dict(shape=ell(11.4, 12.8, 2.6, 1.6), ramp=("linen", 1, 3, 3, 4, 4)),
            dict(shape=ell(11.6, 13.0, 1.4, 0.8), ramp=("cloth", 0, 0, 0, 1, 1), outline=False),
        ],
        px=[(9, 5, ("water", 5)), (6, 8, ("water", 5)), (10, 8, ("water", 5)),
            (4, 12, ("water", 5)), (8, 12, ("water", 5)), (6, 2, ("cream", 4))],
    ),
    # ---- fish goods: three fish kept apart from the 52 ----
    # frostfin, the ice fishing prize: a deep blue fish under white frost fins
    "good-frostfin": dict(
        body=preset(TORPEDO, L=11.0, hb=3.0, hl=2.7),
        back=R("azure", 0, 1, 2, 3, 4), belly=R("silver", 0, 2, 4, 5, 5), fin=R("limewash", 2, 4, 5, 6, 6),
        tail=("fork", 3.4, 2.8), fins=["dorsal", "anal"],
        glints=[(2, 2)], glintcol=("azure", 4),
    ),
    # lamp minnow, Night Market: a small night blue minnow with a glowing gold belly
    "good-lamp-minnow": dict(
        body=preset(TORPEDO, L=10.0, hb=2.8, hl=2.2), size=12,
        back=R("azure", 0, 1, 1, 2, 3), belly=R("gold", 1, 3, 4, 4, 4), fin=R("azure", 0, 1, 2, 3, 3),
        tail=("fork", 3.0, 2.4), fins=["dorsal"], glints=[(12, 12)],
    ),
    # midnight gar, Night Market: a long night blue gar with star speckles and a beak
    "good-midnight-gar": dict(
        body=preset(GAR, L=12.0, hb=2.4, hl=2.2), depth=0.4,
        back=R("shingle", 0, 0, 1, 2, 3), belly=R("azure", 0, 1, 2, 3, 4), fin=R("shingle", 0, 1, 2, 3, 4),
        tail=("round", 2.6, 2.2), fins=["dorsal_back", "anal"],
        marks=[("speckle", I("cream", 4), 0.1, 7, -0.2, 1.0)],
    ),
})

# ---- IR5b: hand-placed maps for the water jellies, the slime drops and the two long shellfish ----
from iconmap import legend  # noqa: E402

JELLYFISH = [  # a glossy bell lit at the top left, a light rim, the frill (o..s) and tentacles (1..5)
    "................",
    ".....OOOOOO.....",
    "...OOLSSLLLOO...",
    "..OLSWSLLLLMMO..",
    ".OLSSLLLLLLLMMO.",
    ".OSLLLLLLLLLMDO.",
    ".OLLLLLdmdLMMDO.",
    ".OslllmldlmlmdO.",
    "..O3O3lmld3O3O..",
    "..3..3lmd.3.3...",
    "...3.4.lmd4.3...",
    "...2..lmd..3....",
    "..3...mdd..3....",
    "..3....md...4...",
    "...4...d....4...",
    "...5.........5..",
]

SLIME = [  # a puddle dome on a squashed base, a big shine, a drip off the right of its foot
    "................",
    "................",
    "................",
    ".....OOOO.......",
    "...OOSWWLOO.....",
    "..OSWWWSLLMO....",
    ".OSWWSLLLLLMO...",
    ".OSSLLLLLLLMMO..",
    "OSLLLLLLLLMMMO..",
    "OLLLLLLLLMMMMDO.",
    "OLLLLLLLMMMMMDO.",
    "OMLLLLLMMMMMMDDO",
    "OMMMMMMMMMMMDDDO",
    ".ODMMMMMMMDOMLDO",
    "..OODDDDDDOOMSDO",
    "............OOO.",
]

ICONS.update({
    "good-brook-jelly": dict(map=JELLYFISH, legend=legend(("water", 2, 4, 5, 6, 7), ("needle", 2, 3, 4, 5, 6),
                                                         ("needle", 2, 3, 4, 5, 6), ("water", 1, 3, 6, 7)),
                             px=[(10, 4, ("cream", 4)), (9, 5, ("water", 4)), (12, 6, ("cream", 4)),
                                 (7, 4, ("water", 7)), (14, 1, ("water", 6)), (15, 2, ("water", 6))]),
    "good-tide-jelly": dict(map=JELLYFISH, legend=legend(("fruit", 0, 1, 2, 3, 4), ("skin", 0, 2, 3, 4, 5),
                                                        ("fruit", 0, 1, 2, 3, 4), ("linen", 2, 3, 4, 4)),
                            px=[(x, y, ("linen", 4)) for x, y in ((2, 6), (3, 5), (4, 5), (5, 5), (6, 6), (7, 6), (8, 6),
                                                                (9, 5), (10, 5), (11, 5), (12, 6), (13, 6))]),
    "good-glow-jelly": dict(map=JELLYFISH, legend=legend(("root", 0, 1, 2, 3, 4), ("root", 0, 2, 3, 4, 5),
                                                        ("root", 0, 1, 2, 3, 4), ("gold", 2, 3, 4, 4)),
                            px=[(5, 4, ("gold", 4)), (9, 3, ("gold", 4)), (11, 5, ("gold", 4)), (4, 6, ("gold", 3)),
                                (3, 15, ("gold", 4)), (13, 15, ("gold", 4))],
                            glints=[(1, 1), (15, 10)]),
    "good-gloop-jelly": dict(map=SLIME, legend=legend(("meadow", 0, 2, 3, 5, 6))),
    "shell-pearl-lobster": dict(map=[
        ".OO.OO..OO.oo.OO",
        "OSLOLMO.OLoWloMO",
        "OSLOMMO.OLolmdMO",
        ".OLLMDO.OLLooMDO",
        "..OLMDO..OLMMDO.",
        "...OMDOOOODMO...",
        "....OSLLLLMO....",
        "..O.OSLLLMMO.O..",
        "...OOLLLMMMDOO..",
        "..O.OMMMMDDO.O..",
        "....OLLMMMDO....",
        "....ODMMMDDO....",
        ".....OLMMDO.....",
        ".....ODDDDO.....",
        "..OSLOLMMOMDDO..",
        "..OOO.OOOO.OOO..",
    ], legend=legend(("cloth", 0, 1, 2, 3, 4), ("limewash", 2, 4, 5, 6, 6))),
    "shell-crayfish": dict(map=[
        "................",
        "................",
        "..OO.O....O.OO..",
        ".OSOLO....OLOMO.",
        ".OSLLO....OLMMO.",
        ".OLLMDO..OLMMDO.",
        "..OOMDOOOODMOO..",
        "....OSLLLLMO....",
        "..O.OLLLLMMO.O..",
        "...OOLLLMMDOO...",
        "..O.OLMMMMDO.O..",
        "....OLLMMMDO....",
        ".....OLMMDO.....",
        ".....ODMDDO.....",
        "...OSLOLMOMDO...",
        "...OOOOOOOOOO...",
    ], legend=legend(("post", 0, 1, 2, 3, 4))),
    # the Rock Crab's shell: an empty stony carapace seen from above, a spiked front edge with two
    # eye notches either side of the snout, grooves, and broken leg sockets along its sides
    "good-shell": dict(map=[
        "................",
        "................",
        "..O..O.OO.O..O..",
        ".OSO.OWLLMO.OMO.",
        ".OSSOSLLLLMOMMO.",
        ".OSLLLLLLLLMMMO.",
        "OmOSDLLLLLMDMOmO",
        "OdOLLDLLLMDMMOdO",
        ".OLLLSDDDDMMMDO.",
        "OmOLLDLLLMDMMOmO",
        "OdOLDLLMMMMDMOdO",
        ".OOMMMMMMMMMDOO.",
        "..OODMMMMMDDOO..",
        "....OODDDDOO....",
        "......OOOO......",
        "................",
    ], legend=legend(("wool", 0, 1, 2, 3, 4), ("wool", 0, 0, 2, 3, 4))),
    # marsh clam (IR6): a closed bivalve seen from the side, a wide fan with the hinge (umbo) at the
    # top centre, ribs radiating from it to a scalloped lip, the lower valve's lip showing below
    "shell-marsh-clam": dict(map=None, legend=legend(("shingle", 1, 3, 4, 5, 6), ("shingle", 1, 2, 3, 3, 3))),
    "good-gilded-jelly": dict(map=SLIME, legend=legend(("gold", 0, 1, 2, 3, 4)), glints=[(13, 2)]),
})



def clam_map():
    """The marsh clam's role map: a fan seen from the side, narrow at the umbo (top centre) and
    broad at the lip, lit from the left and the top; five ribs one step darker along straight rays
    from the umbo, each ending in a notch of the scalloped lip; the lower valve's darker lip shows
    as a band below, a pixel to the right."""
    span = {1: (7, 8), 2: (6, 9), 3: (4, 11), 4: (3, 12), 5: (2, 13), 6: (1, 14), 7: (1, 14), 8: (0, 15),
            9: (0, 15), 10: (0, 15), 11: (0, 15), 12: (1, 14)}
    ux, uy = 7.5, 1.5
    rays = [(1.5, 6), (4.6, 8), (7.5, 6), (10.4, 8), (13.5, 6)]  # where each rib meets the lip, first row
    ends = [int(e) for e, _ in rays]
    ribs = {(y, int(ux + (e - ux) * (y + 0.5 - uy) / (12.5 - uy))) for e, y0 in rays for y in range(y0, 13)}
    g = [["."] * 16 for _ in range(16)]
    for y, (x0, x1) in span.items():
        for x in range(x0, x1 + 1):
            p0, p1 = span.get(y - 1, (99, -1)), span.get(y + 1, (99, -1)) if y < 12 else (x0, x1)
            if x in (x0, x1) or not p0[0] <= x <= p0[1] or not p1[0] <= x <= p1[1]:
                g[y][x] = "O"
                continue
            lit = -0.13 * (x + 0.5 - ux) - 0.08 * (y - 6.5) + 0.4
            lv = 4 if lit > 0.8 else 3 if lit > 0.2 else 2 if lit > -0.75 else 1
            if (y, x) in ribs:
                lv = 1
            g[y][x] = "_DMLS"[lv]
    for x in range(1, 15):  # the scalloped lip: lobes between the ribs, notches at their ends
        if x in ends:
            g[12][x] = "O"
            g[13][x] = "d" if x > 6 else "m"
        else:
            g[13][x] = "O"
    for x in range(1, 16):  # the lower valve
        g[14][x] = "o" if x in (1, 15) else ("m" if x < 7 else "d")
        if 2 <= x <= 14:
            g[15][x] = "o"
    g[13][15] = "o"
    return ["".join(r) for r in g]


ICONS["shell-marsh-clam"]["map"] = clam_map()
ICONS = dict(sorted(ICONS.items()))
