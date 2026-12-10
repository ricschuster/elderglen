"""IR16w (note 115): the working loops of all 17 tall machines.

Owner rulings 2026-12-09 (note 115, "Working loops for the tall machines", "Owner rulings on
IR16w" and the looks after rounds 2 to 5): every tall machine gets a working loop of drawn
frames that shows what it does; moving parts may change the outline; the still frame keeps the
approved silhouette. For the keg and batch 1 the squash pulse is drawn into the frames by hand
(`drop` rows out, `bulge` the sides, `post` rows retyped), never resampled; the keg and cask
work in 20 px cells so they can bulge 2 px a side, the still frame centred and unchanged.
Batch 2 (cheese press, mayonnaise machine, seed maker, oil maker) is drawn the same way on its
finished IR16b2 grids (IR16w-b2); a bulge may also list the columns to repeat. Batch 3
(charcoal kiln, furnace, geode crusher, crystalarium) is drawn on its finished IR16b3 grids
(IR16w-b3): stone and iron, so the silhouette never changes (asserted), only parts, light and
particles move. Batch 4 (loom, dehydrator, recycler, preserves jar) is drawn on its finished
IR16b4 grids (IR16w-b4): nothing bulges or widens; the loom, the dehydrator and the jar keep
the still's silhouette, the recycler's box jolts at most 1 row under its pumping lever. Particles
(PARTICLES) are code for all. A loop plays its frames in `seq` order, each for `ms`, or for its
own entry in `durs` (eased timing).

Frame 0 of each loop is the still grid, read from its source script: the c14 keg
(hand_keg_c14.py), batch 1 (hand_ir16b1.py) and batch 2 (hand_ir16b2.py) in their finished
colours, batch 3 (hand_ir16b3.py) and batch 4 (hand_ir16b4.py) too. Every
other frame is a hand drawn edit of the still grid, one character per pixel. The extra
characters for the moving parts are in EXTRA. `check` asserts the still frame is the approved grid centred in its cell, every row fits
the cell, up to 12 drawn and 18 played frames, the timing on the 100 ms tick, the feet on row 31
in every frame, and for the keg and batches 1 and 2 no silhouette jump of more than 1 px between
frames.

Writes only review images (with `--export`: only the working sheet and src/content/machine-loops.json
for the five approved machines, IR16w-A; batch 2 waits for the owner's look), never the tall
sheet, the tall PNGs or src/:

    python3 art-source/placed-machines/redraw/shapes_ir16w.py

`art-source/build/review/ir16w-loops.png`: one row per machine in two columns, the frames side
by side at 4x on a light floor, each named, with the idea and the timing under it.
`art-source/build/review/ir16w-loops-batch1.gif`: a farm corner of the player, 3 kegs, 2
casks, the dye vat, the worm bin and 2 bee houses, each at its own tile phase and speed, 5 s.
`art-source/build/review/ir16w-loops-batch2.gif`: the same for batch 2, the player and 3 of each
of the four. `art-source/build/review/ir16w-loops-batch2.png`: batch 2's frames at 4x, named.
`art-source/build/review/ir16w-loops-batch3.gif` and `ir16w-loops-batch3.png`: the same for
batch 3; `ir16w-loops-batch4.gif` and `ir16w-loops-batch4.png` for batch 4.
`art-source/build/review/ir16w-loops.gif`: the player and all 17 at 3x on grass on the game's
ground shadows, a margin above each for particles, each looping at its own timing with its
pulse and particles, composed on the common 100 ms tick.
"""
import math
import os
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines_tall as dt  # noqa: E402
import hand_ir16b1 as b1  # noqa: E402
import hand_ir16b2 as b2  # noqa: E402
import hand_ir16b3 as b3  # noqa: E402
import hand_ir16b4 as b4  # noqa: E402
import hand_keg_c14 as hk  # noqa: E402
import review_shadow as rs  # noqa: E402
import shapes_ir16a as s16  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops.png")
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops.gif")
GIF_B1 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch1.gif")
GIF_B2 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch2.gif")
REVIEW_B2 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch2.png")
GIF_B3 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch3.gif")
REVIEW_B3 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch3.png")
GIF_B4 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch4.gif")
REVIEW_B4 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch4.png")

# The moving parts' own colours, shared by every machine (no clash with any source key).
EXTRA = {
    "~": ("stone", 4),   # smoke and steam, the light puff
    "-": ("stone", 3),   # smoke thinning
    ":": ("glass", 3),   # steam from the dehydrator
    "*": ("gold", 4),    # a bright bead, a spark
    "=": ("gold", 3),    # a bead of drink or oil falling, a bee's body in the air
    "@": ("stone", 0),   # a bee against the wood
    "+": ("cream", 4),   # the crystal's glint, a bee's wing
    "?": ("linen", 3),   # a bubble in the jam
    "&": ("fruit", 4),   # the worm
    "%": ("fruit", 3),   # the worm's shaded body
}


def pad(rows):
    return ["." * dt.W] * (dt.H - len(rows)) + list(rows)


# Each machine: the still grid, its key, ms per frame, the idea, and the frames after the still
# one as {row: the row retyped by hand}.
LOOPS = {}

# Round 4 (keg and batch 1): the pulse is drawn, not resampled. A squashed frame is the grid
# with hand chosen plain body rows dropped (`drop`, everything above them moves down a pixel,
# hoops and lid with it), then rows retyped by hand where the form widens (`post`, in the
# squashed frame's rows). `edits` are the moving part, in the still grid's rows, drawn before
# the drop. `seq` plays the frames in order, holding at the extremes.

# The keg: one row out of hoop one, then one out of hoop two; the top's curve widens a pixel a
# side as it comes down.
KEG_S1 = {2: "...OOOOOOOOOO...", 3: ".OO44HH44mm33OO.", 4: "O44HHccaaaam323O"}
KEG_S2 = {3: "..OOOOOOOOOOOO..", 4: ".O44HH444mm332O.", 5: "O44HHccaaaam323O"}
KEG_D1 = {23: "O4mm3mm=mmm2333O"}                                  # the bead in the tap's tip
KEG_D2 = {23: "O4mm3mm=mmm2333O", 24: "O332m33*222m223O"}          # hanging, catching light
KEG_D3 = {24: "O332m33=222m223O"}                                  # it lets go and falls

# The side bulge (rounds 5 and 6), in the squashed frame's rows: {row: px out on each side},
# 2 px a side at the peak over the middle, tapering through 1 px to none at the top's curve and
# at the stand. Round 6 grows it one step a frame: 1 px over the middle (B1), 2 px at the core,
# 2 px spreading outward, then the 1 px span lengthening (B2).
KEG_B1 = {y: 1 for y in range(9, 21)}
KEG_BC = KEG_B1 | {y: 2 for y in range(12, 18)}
KEG_BM = KEG_B1 | {y: 2 for y in range(10, 20)}
KEG_B2 = {y: 1 for y in range(7, 23)} | {y: 2 for y in range(10, 20)}

# Round 6: one change a frame, the height and width steps interleaved, eased by per frame ms
# (`durs`, one per played frame): rest, 1 row down, bulge 1 px, 2nd row down, 2 px at the core,
# 2 px spreading, the 1 px span widening, held at the peak while the tap bead swells and hangs;
# then back in reverse, the bead falling on the first step out.
LOOPS["keg"] = dict(
    still=hk.GRID, key=hk.KEY, ms=200, cell=20,
    seq=[0, 1, 2, 3, 4, 5, 6, 7, 8, 4, 3, 2, 1, 0],
    durs=[400, 200, 100, 100, 100, 200, 300, 400, 200, 100, 100, 100, 200, 300],
    idea="it breathes slowly, one step a frame: the top comes down a row, the body bulges 1 px a "
         "side, the second row, 2 px at the middle, spreading, the bulge lengthening; a bead "
         "swells at the tap while it is squashed and falls as it rises",
    frames=[
        dict(edits={}, drop=[5], post=KEG_S1),                          # 1 one row down
        dict(edits={}, drop=[5], post=KEG_S1, bulge=KEG_B1),            # 2 bulge 1 px
        dict(edits={}, drop=[5, 9], post=KEG_S2, bulge=KEG_B1),         # 3 the second row
        dict(edits={}, drop=[5, 9], post=KEG_S2, bulge=KEG_BC),         # 4 2 px at the core
        dict(edits={}, drop=[5, 9], post=KEG_S2, bulge=KEG_BM),         # 5 2 px spreading
        dict(edits=KEG_D1, drop=[5, 9], post=KEG_S2, bulge=KEG_B2),     # 6 the peak, a bead
        dict(edits=KEG_D2, drop=[5, 9], post=KEG_S2, bulge=KEG_B2),     # 7 it hangs
        dict(edits=KEG_D3, drop=[5, 9], post=KEG_S2, bulge=KEG_BM),     # 8 out: it falls
    ])

# The cask: rows out of the plain staves under hoops one and two; the lid's chime widens a
# pixel a side on the way down.
CASK_S1 = {5: "..OOOOOOOOOOOO..", 6: ".O44HH44444m33O."}
CASK_S2 = {6: "..OOOOOOOOOOOO..", 7: ".O44HH44444m33O."}

CASK_B1 = {y: 1 for y in range(14, 25)}
CASK_BC = CASK_B1 | {y: 2 for y in range(17, 22)}
CASK_BM = CASK_B1 | {y: 2 for y in range(15, 24)}
CASK_B2 = {y: 1 for y in range(12, 27)} | {y: 2 for y in range(15, 24)}
CASK_F = {7: ".O443323H233m3O."}                                   # a bubble at the front
CASK_R = {6: ".O422232H32223O.", 7: ".O443H233233m3O."}             # it rises and swells

LOOPS["cask"] = dict(
    still=b1.CASK, key=b1.CASK_KEY, ms=200, cell=20,
    seq=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 2, 1, 0],
    durs=[400, 200, 100, 100, 100, 200, 300, 400, 200, 100, 100, 100, 200, 300],
    idea="it breathes like the keg, one step a frame, the lid coming down 2 px and the body "
         "bulging 2 px a side; ferment bubbles cross the lid and pop at the chime while it is "
         "squashed",
    frames=[
        dict(edits={}, drop=[14], post=CASK_S1),                            # 1 one row down
        dict(edits={}, drop=[14], post=CASK_S1, bulge=CASK_B1),             # 2 bulge 1 px
        dict(edits=CASK_F, drop=[14, 21], post=CASK_S2, bulge=CASK_B1),     # 3 the second row
        dict(edits=CASK_F, drop=[14, 21], post=CASK_S2, bulge=CASK_BC),     # 4 2 px at the core
        dict(edits=CASK_R, drop=[14, 21], post=CASK_S2, bulge=CASK_BM),     # 5 2 px spreading
        dict(edits=CASK_R, drop=[14, 21], post=CASK_S2, bulge=CASK_B2),     # 6 the peak
        dict(edits={6: ".O422H32232223O."}, drop=[14, 21], bulge=CASK_B2,   # 7 the second rises
             post={6: "..OOOOOOOOOOOO..", 7: ".O44HH44H44m33O."}),         #   the first pops
        dict(edits={6: ".O422H32232223O."}, drop=[14, 21], post=CASK_S2,   # 8 out, it lingers
             bulge=CASK_BM),
        dict(edits={}, drop=[14, 21], post=CASK_S2, bulge=CASK_BC),         # 9 gone
        dict(edits={}, drop=[14, 21], post=CASK_S2, bulge=CASK_B1),         # 10
    ])

DYE_P1 = {7: "...........OOO..", 8: "..........O4mO.."}                     # the paddle steeper
DYE_P2 = {7: "..........OOO...", 8: ".........O4mO...", 9: ".........O4mO..."}  # upright

LOOPS["dye-vat"] = dict(
    still=b1.DYE_VAT, key=b1.DYE_KEY, ms=300, seq=[0, 1, 2, 3, 4, 0],
    idea="the paddle rocks from its lean to upright and back, ripples running out from it; the "
         "tub settles 1 px (a row out of its narrow part) and rises again",
    frames=[
        dict(edits=DYE_P1 | {13: ".O4XXXXXmQXXXmO.", 14: ".O4PLPQXQLQQQmO."},
             drop=[], post={}),
        dict(edits=DYE_P2 | {13: ".O4XXXXXmXQXXmO.", 14: ".O4PLPLXQQLQQmO."},
             drop=[22], post={}),
        dict(edits=DYE_P1 | {13: ".O4XXXXXmXXQXmO.", 14: ".O4PPPQXQQQLQmO."},
             drop=[22], post={}),
        dict(edits={}, drop=[22], post={}),
    ])

WORM_LIFT = {7: "......OOOO......", 8: "......OcaO......", 9: "...OOOOOOOOOO...",
             10: "..OEYYEEEMMNNO..", 11: ".OEEYEEMMMMNNMO."}  # the lid up 1 px

GAP = {12: ".OEEEEEEMMMNNMO.", 13: ".OKKKKKKKKKKKKO."}  # the lid up, the dark gap empty

# Round 5: a longer loop, 16 played frames x 200 ms (3.2 s), the bin settling 1 px (drop 26)
# on and off throughout. Frames: 1 a head in the gap, 2 up over the lip, 3 looking left, 4
# looking right, 5 the bin settled at rest, 6 the gap empty, 7 the same settled, 8 the second
# worm's head in the gap on the right, 9 it rises over the lip.
LOOPS["worm-bin"] = dict(
    still=b1.WORM_BIN, key=b1.WORM_KEY, ms=200,
    seq=[0, 5, 0, 1, 2, 3, 3, 4, 4, 1, 6, 7, 8, 9, 8, 6],
    idea="the bin breathes 1 px; the lid lifts, a worm rises over the lip, looks left, looks "
         "right and ducks back; a rest with the lid up; a second worm peeks on the right and "
         "ducks; the lid settles",
    frames=[
        dict(edits=WORM_LIFT | {12: ".OEEEEEEMMMNNMO.", 13: ".OKKK&KKKKKKKKO."},
             drop=[], post={}),                                   # a head in the gap
        dict(edits=WORM_LIFT | {12: ".OEEE&EEMMMNNMO.", 13: ".OKKK%KKKKKKKKO."},
             drop=[26], post={}),                                 # up over the lip
        dict(edits=WORM_LIFT | {12: ".OEE&EEEMMMNNMO.", 13: ".OKKK%KKKKKKKKO."},
             drop=[26], post={}),                                 # looking left
        dict(edits=WORM_LIFT | {12: ".OEEEE&EMMMNNMO.", 13: ".OKKK%KKKKKKKKO."},
             drop=[26], post={}),                                 # looking right
        dict(edits={}, drop=[26], post={}),                       # at rest, settled
        dict(edits=WORM_LIFT | GAP, drop=[], post={}),            # the gap empty
        dict(edits=WORM_LIFT | GAP, drop=[26], post={}),          # the same, settled
        dict(edits=WORM_LIFT | {12: ".OEEEEEEMMMNNMO.", 13: ".OKKKKKKKK&KKKO."},
             drop=[], post={}),                                   # the second worm's head
        dict(edits=WORM_LIFT | {12: ".OEEEEEEMM&NNMO.", 13: ".OKKKKKKKK%KKKO."},
             drop=[26], post={}),                                 # it rises over the lip
    ])

LOOPS["bee-house"] = dict(
    still=b1.BEE_HOUSE, key=b1.BEE_KEY, ms=200,
    idea="bees (a body and a light wing above it): one walks the landing board to the slot, "
         "two fly round the box and under it",
    frames=[
        {16: ".OHHHHHHH4mmm3O+", 17: ".O444mmm44mmm3O=",   # a bee beside the box
         19: ".O44+4OOOO4mm3O.", 20: ".O44@HHHHHHmm3O."},  # a bee lands on the board
        {14: ".O44444444mmm3O+", 15: ".Ommmmmmmm3332O=",   # the flier rises
         19: ".O4444+OOO4mm3O.", 20: ".O44HH@HHHHmm3O.",   # the walker heads for the slot
         24: "..O42O.+..O23O..", 25: "..O42O.=..O23O.."},  # one comes in under the box
        {12: "+O4H4mmm44mmm3O.", 13: "=O444HHH44mmm3O.",   # the flier round to the left
         17: ".O444mmm4+mmm3O.", 18: ".O444HHH4@mmm3O.",   # the walker goes up past the slot
         25: "..O42O..+.O23O..", 26: "..O42O..=.O23O.."},
    ])

# Batch 2 (IR16w-b2, on the finished IR16b2 grids): the pulse drawn into the frames as for the
# keg, one change a frame, eased `durs`, holds at rest and at the peak. A bulge may also be a
# list of the still row's columns to repeat once each (an even count, half a side), for rows
# whose outline is not at cols 0 and 15 or whose inside should widen (the cheese, the window).

# The cheese press (round 2, owner: no side bulge): the T handle turns half round (full, 3/4,
# half, end-on and back), the screw's thread marks running with it; the press settles a row, the
# plate presses a pixel down and the wheel loses a row (its dark top corners fill); a drop of
# whey shows at the wheel's foot and runs down; the plate lifts, then the press rises.
CH1 = {3: ".....OOOOOO.....", 4: "....OiccaakO....", 5: ".....OOcaOO....."}
CH2 = {3: "......OOOO......", 4: ".....OicakO.....", 5: "......OcaO......"}
CH3 = {4: "......OiiO......", 5: "......OOOO......"}            # end-on: the bar's lit end
CT1 = {6: "......OakO......", 7: "......OcaO......",              # the thread marks move
       12: "O4mO..OcaO..O23O", 13: "O4mO..OakO..O23O"}


def cheese_plate(t):
    """The plate down a pixel (the screw shows above it) and the wheel squashed a row, its top
    corners filled; t is the thread phase so the screw's marks keep alternating."""
    return {14: "O4mO..OakO..O23O" if t == 0 else "O4mO..OcaO..O23O",
            15: "O4mOOOOOOOOOO23O", 16: "O4mOHH4444m3O23O", 17: "O4mOm3333322O23O",
            18: "O4mOOOOOOOOOO23O", 19: "O4mOYWYYYYYyO23O"}


WHEY1 = {22: "O4mOGzzzzzZOO23O"}                                    # whey at the wheel's foot
WHEY2 = {23: "O4mOGOOOOOOOO23O"}                                    # it runs down

LOOPS["cheese-press"] = dict(
    still=b2.CHEESE_PRESS, key=b2.KEY, ms=200,
    seq=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0],
    durs=[400, 200, 100, 100, 200, 200, 300, 400, 200, 200, 300],
    idea="the T handle turns half round (end-on in the middle), the thread runs; the press "
         "settles a row and the plate presses a pixel into the wheel, whey running out under "
         "it; the plate lifts and the press rises (no side bulge)",
    frames=[
        dict(edits=CH1 | CT1, drop=[], post={}),                             # 1 the turn starts
        dict(edits=CH2, drop=[26], post={}),                                 # 2 settles a row
        dict(edits=CH3 | CT1 | cheese_plate(1), drop=[26], post={}),         # 3 end-on, pressed
        dict(edits=CH2 | cheese_plate(0), drop=[26], post={}),               # 4 turning back
        dict(edits=CH1 | CT1 | cheese_plate(1), drop=[26], post={}),         # 5
        dict(edits=cheese_plate(0) | WHEY1, drop=[26], post={}),             # 6 full, whey
        dict(edits=cheese_plate(0) | WHEY2, drop=[26], post={}),             # 7 held, it runs
        dict(edits=cheese_plate(0), drop=[26], post={}),                     # 8 the whey gone
        dict(edits={}, drop=[26], post={}),                                  # 9 the plate up
    ])

# The mayonnaise machine (round 2, owner: no side bulge, settle at most a row): the plunger
# pumps down two rows (knob onto the lid), the churn settles a row and the cream turns in the
# window; then back up.
MP1 = {5: "................", 6: "......OOOO......", 7: ".....OicakO.....",
       8: "......OOOO......"}
MP2 = {5: "................", 6: "................", 8: ".....OicakO.....",
       9: "......OOOO......", 10: "...OOOOOOOOOO..."}
MS1 = {18: ".OHHOCWWWO3223O.", 20: ".O44OCCeCO3223O."}                 # the cream turns
MS2 = {18: ".OHHOWCWWO3223O.", 19: ".O44OCWWCO3223O."}

LOOPS["mayonnaise-machine"] = dict(
    still=b2.MAYONNAISE_MACHINE, key=b2.MAYO_KEY, ms=200,
    seq=[0, 1, 2, 3, 4, 5, 4, 3, 2, 1],
    durs=[300, 200, 100, 200, 200, 400, 200, 200, 100, 200],
    idea="the plunger pumps down two rows onto the lid; the churn settles a row and the cream "
         "turns in the window at the low point; then back up (no side bulge)",
    frames=[
        dict(edits=MP1, drop=[], post={}),                                   # 1 plunger down 1
        dict(edits=MP1, drop=[23], post={}),                                 # 2 body down 1
        dict(edits=MP2, drop=[23], post={}),                                 # 3 plunger down 2
        dict(edits=MP2 | MS1, drop=[23], post={}),                           # 4 the cream turns
        dict(edits=MP2 | MS2, drop=[23], post={}),                           # 5 the low point
    ])

# The seed maker: no ferment, so no bulge; a shaker. The tin funnel jiggles a pixel right, the
# box shivers down a row, the funnel left, a seed shows in the slot, then the tray's seeds
# jostle; the same again, and the tray shuffles back.
FR = {10: "....OOOOOOOOOO..", 11: "....OckYy#YkaO..", 12: ".....OicccakO..."}
FL = {10: "..OOOOOOOOOO....", 11: "..Ock#YyYkaO....", 12: "...OicccakO....."}
S1 = {19: ".O44m2222Y22m3O."}                                       # a seed in the slot
P1 = {20: ".O442#Yy#Yy223O."}                                       # the tray jostled

LOOPS["seed-maker"] = dict(
    still=b2.SEED_MAKER, key=b2.SEED_KEY, ms=200,
    durs=[400, 100, 100, 100, 200, 400, 100, 100, 100, 200],
    idea="a shaker: the funnel jiggles right, the box shivers down a row, the funnel left, a seed "
         "drops into the slot and the tray's seeds jostle; again, and they shuffle back",
    frames=[
        dict(edits=FR, drop=[], post={}),                                    # 1 funnel right
        dict(edits={}, drop=[24], post={}),                                  # 2 box shivers
        dict(edits=FL, drop=[24], post={}),                                  # 3 funnel left
        dict(edits=S1, drop=[], post={}),                                    # 4 a seed drops
        dict(edits=P1, drop=[], post={}),                                    # 5 tray jostled
        dict(edits=FR | P1, drop=[], post={}),                               # 6
        dict(edits=P1, drop=[24], post={}),                                  # 7
        dict(edits=FL | P1, drop=[24], post={}),                             # 8
        dict(edits=S1 | P1, drop=[], post={}),                               # 9 a seed, then back
    ])

# The oil maker (round 2, owner: a little bulge, at most 1 px a side, settle at most a row):
# the box settles a row (row 20 out) and bulges 1 px over the nozzle rows, then a little wider,
# tapering to none at the top and the underside; the oil sloshes in the flask; the bead
# stretches at the nozzle, hangs bright at the peak, falls down the strap and forms again.
SL = {12: "..OYgqO.........", 13: ".OGYyyqO.OOOOOO."}                  # oil up the left
SR = {12: "..OGgzO.........", 13: ".OGgyyzO.OOOOOO."}                  # oil up the right
B_STRETCH = {24: "O4444m4=443m223O"}
B_HANG = {23: "O4444m4y443m223O", 24: "O4444m4*443m223O"}
B_FALL = {23: "O4444m44443m223O", 25: "Occcccc=ccccaaaO"}
B_GONE = {23: "O4444m44443m223O", 26: "O3333m3=333m223O"}
B_FORM = {23: "O4444m4z443m223O"}
OBA = {y: 1 for y in range(22, 25)}                                 # the nozzle rows (drop 20)
OBB = {y: 1 for y in range(21, 27)}                                 # a little wider, tapered

LOOPS["oil-maker"] = dict(
    still=b2.OIL_MAKER, key=b2.OIL_KEY, ms=200, cell=20,
    seq=[0, 1, 2, 3, 4, 5, 6, 7, 8, 0],
    durs=[400, 200, 100, 200, 300, 400, 200, 100, 200, 300],
    idea="it settles a row and bulges 1 px a side over the nozzle rows; the oil sloshes in the "
         "flask; the bead stretches at the nozzle, hangs bright at the peak and falls down the "
         "strap, then forms again",
    frames=[
        dict(edits=SL, drop=[20], post={}),                                  # 1 one row down
        dict(edits={}, drop=[20], post={}, bulge=OBA),                       # 2 1 px, nozzle
        dict(edits=SR, drop=[20], post={}, bulge=OBB),                       # 3 1 px, wider
        dict(edits=SL | B_STRETCH, drop=[20], post={}, bulge=OBB),           # 4 peak, bead
        dict(edits=B_HANG, drop=[20], post={}, bulge=OBB),                   # 5 it hangs
        dict(edits=SR | B_FALL, drop=[20], post={}, bulge=OBA),              # 6 out: it falls
        dict(edits=B_GONE, drop=[20], post={}),                              # 7 past the strap
        dict(edits=B_FORM, drop=[20], post={}),                              # 8 forming again
    ])

# Batch 3 (IR16w-b3, on the finished IR16b3 grids): stone and iron, so nothing bulges, widens
# or settles; the silhouette is the still's in every frame (asserted). The motion is in parts,
# light and particles.

# The charcoal kiln: the embers in the mouth flicker, the hot point wandering; the glow rises
# into the mouth and lights the clay under the sill at its brightest; a spark lifts off the
# embers and goes out. Smoke from the chimney is the particle.
LOOPS["charcoal-kiln"] = dict(
    still=b3.CHARCOAL_KILN, key=b3.KILN_KEY, ms=300,
    durs=[400, 300, 300, 300, 400, 300, 400],
    idea="the embers flicker, the hot point wandering; the glow rises into the mouth and lights "
         "the clay under the sill; a spark lifts off the embers and goes out; smoke from the "
         "chimney",
    frames=[
        {19: "OKKkkOdeedOkxxkO", 20: "OKkkkOeYEeOkxxkO", 21: "OkkkkOeDEeOkxxkO"},  # 1 dim, left
        {18: "OKKKkODDDDOkxxkO", 19: "OKKkkOdEEdOkxxkO", 20: "OKkkkOEYYeOkxxkO",   # 2 the glow
         21: "OkkkkOeEeEOkxxkO", 23: "OkkkkkKKKkkxxxkO"},
        {18: "OKKKkOdD*dOkxxkO", 21: "OkkkkOeeeEOkxxkO",                         # 3 a spark
         23: "OkkkkkkKkkkxxxkO"},
        {17: "OKKKkOd*DdOkxxkO", 19: "OKKkkOdeddOkxxkO", 20: "OKkkkOeeEeOkxxkO",   # 4 it lifts
         21: "OkkkkOeDeeOkxxkO"},
        {19: "OKKkkOddEdOkxxkO", 20: "OKkkkOeEEeOkxxkO"},                        # 5 gone, low
        {20: "OKkkkOeYYeOkxxkO"},                                                # 6 brightening
    ])

# The furnace: the fire swells, a near white core (`+`) at the peak, the sill stone lit under
# the mouth, a spark rising in the dark of the mouth; then it settles low. Sparks from the
# chimney are the particle.
LOOPS["furnace"] = dict(
    still=b3.FURNACE, key=b3.FURNACE_KEY, ms=300,
    durs=[400, 300, 300, 400, 400, 300, 300],
    idea="the fire swells to a near white core and settles; its light on the sill stone; a "
         "spark rises in the mouth; sparks from the chimney",
    frames=[
        {22: "OLLBOdDeEDdObwbO", 23: "OBBbODeEYEDOwWbO", 24: "ObbbOeEYYEeOwWbO"},  # 1 it stirs
        {21: "ObbbOddDeDdOwWbO", 22: "OLLBOdDEYEdObwbO", 23: "OBBbODEYYEDOwWbO",   # 2 rising
         24: "ObbbOeYYYEeOwWbO", 26: "OBBwLLLBBBBBwWbO"},
        {18: "ObbbOdd*dddOwWbO", 20: "OBBbOdDDeDdOwWbO", 21: "ObbbOdDeEDdOwWbO",   # 3 the core
         22: "OLLBOdEY+EdObwbO", 23: "OBBbODY++YDOwWbO", 24: "ObbbOeYYYEeOwWbO",
         26: "OBBwLLLLLBBBwWbO"},
        {17: "OBBBwOd*ddOBwWbO", 20: "OBBbOdDDeDdOwWbO", 21: "ObbbOdDEeDdOwWbO",   # 4 held
         22: "OLLBOdEY+YdObwbO", 23: "OBBbODY+YEDOwWbO", 24: "ObbbOeYYYEeOwWbO",
         26: "OBBwLLLLLBBBwWbO"},
        {21: "ObbbOddDeDdOwWbO", 22: "OLLBOdDEYEdObwbO", 23: "OBBbODeYYEDOwWbO",   # 5 settling
         26: "OBBwLLLBBBBBwWbO"},
        {23: "OBBbODeEEeDOwWbO", 24: "ObbbOeEYEeeOwWbO"},                        # 6 low
    ])

# The geode crusher: the wheel turns 60 degrees a frame (a full turn in 1.2 s): its furrows
# (shade pixels) step clockwise round the hub, and a dressing notch runs down the thick edge;
# a geode drops down the chute behind the wheel, the hopper's geodes jostle, and grit and the
# chip slide along the output slot.
LOOPS["geode-crusher"] = dict(
    still=b3.GEODE_CRUSHER, key=b3.CRUSHER_KEY, ms=200,
    idea="the heavy wheel turns, its furrows stepping round the hub and a notch running down "
         "its edge; a geode drops down the chute; grit and a chip slide out along the slot",
    frames=[
        {10: "OIiiiOjGjOiiijjO", 9: "ORRIIOjjjOIIIjjO",                          # 1 it drops
         14: "OiOPqqppppQOijjO", 15: "OiOPppIjqqqQOIjO", 16: "OiOpppjjpqqQOjjO",
         17: "OiOppqpppqqQOjjO"},
        {4: "..OjjGgjjjgjjO..", 9: "ORRIIOjjjOIIIjjO", 10: "OIiiiOjjjOiiijjO",   # 2 crushed
         13: "OiiOPPqppqOiijjO", 15: "OiOPpqIjpqQQOIjO", 16: "OiOpppjjpqqQOjjO",
         17: "OiOpppppqqqQOjjO", 24: "OiiiOjqvjjjOijjO"},
        {4: "..OjjGgjjjgjjO..", 9: "ORRIIOjjjOIIIjjO", 10: "OIiiiOjjjOiiijjO",   # 3 grit
         14: "OiOPppqppqqOijjO", 15: "OiOPppIjqqqQOIjO", 16: "OiOpppjjpqQQOjjO",
         17: "OiOpppqppqqQOjjO", 24: "OiiiOjjqvjjOijjO"},
        {10: "OIiiiOjjjOiiijjO",                                                 # 4 the next
         14: "OiOPppppqpqOijjO", 17: "OiOpppppqQQQOjjO", 24: "OiiiOjjjqjvOijjO"},
        {14: "OiOPpqppppqOijjO", 16: "OiOpppjjqqqQOjjO", 17: "OiOpppqppqqQOjjO",  # 5
         18: "OiiOqppqqqjQOjjO", 24: "OiiiOjjjjqjOijjO"},
    ])

# The crystalarium: a glint runs up the lit facet (a point of light, `+`), opens into a small
# star at the crystal's tip, its light faintly on the glass, and fades; then a long rest.
LOOPS["crystalarium"] = dict(
    still=b3.CRYSTALARIUM, key=b3.CRYSTAL_KEY, ms=200,
    seq=[0, 1, 2, 3, 4, 5, 0, 0, 0],
    durs=[400, 100, 100, 100, 300, 200, 400, 400, 400],
    idea="a glint runs up the crystal's lit facet, opens into a small star at the tip, its "
         "light faintly on the glass, and fades; a long rest",
    frames=[
        {16: ".OggqS+assSqqgO."},                                                # 1 low
        {14: ".OGggS+aasSqqgO."},                                                # 2 rising
        {12: ".OGggS+AasSqqgO."},                                                # 3 near the tip
        {9: ".OGGggg+SggqqgO.", 10: ".OGggg+++SgqqgO.", 11: ".OGggSA+asSqqgO.",  # 4 the star
         12: ".OGgGSAAasSgqgO.", 13: ".OGgGSAaasSgqgO."},
        {9: ".OGGgggGSggqqgO.", 10: ".OGgggG+GSgqqgO.",                         # 5 fading
         12: ".OGgGSAAasSqqgO."},
    ])

BLANK = b4.BLANK

# Batch 4 (IR16w-b4, on the finished IR16b4 grids). The owner's loop lesson: only what ferments
# or breathes bulges, so none of these four bulge or widen. The loom's frame, the dehydrator
# and the glass jar keep the still's silhouette exactly (the dehydrator's steam above the cap
# aside); the recycler's box may jolt 1 row and its lever moves (asserted).

# The loom: the shuttle slides out to the right behind the post, trailing the new red weft
# across the warp in the shed; the beater swings down a row onto the cloth and beats it in (the
# weft gone into the fell), comes back, and the shuttle is thrown back from the right. The cloth
# keeps its length, so the loop has no reset step.
LOOM_BEAT = {13: "OBbOLdLdLdldObxO", 15: "OBbOLdLdLdldObxO", 16: "OBbOOOOOOOOOObxO",
             17: "OBbOWWBBBBBbObxO", 18: "OBbOpPpPpPpPObxO", 19: "OBbORRrrrrrpObxO"}
LOOPS["loom"] = dict(
    still=b4.LOOM, key=b4.LOOM_KEY, ms=300,
    durs=[400, 200, 200, 300, 200, 400, 300, 400],
    idea="the shuttle slides out across the warp trailing the red weft, the beater swings down "
         "onto the cloth and beats it in, and the shuttle is thrown back",
    frames=[
        {13: "OBbOLr3HHH44ObxO"},                                                # 1 sliding
        {13: "OBbOLrLrL3HHObxO"},                                                # 2 nearly out
        {13: "OBbOLrLrLrlrObxO"},                                                # 3 the weft
        LOOM_BEAT,                                                               # 4 the beat
        {13: "OBbOLdLdLdldObxO"},                                                # 5 beaten in
        {13: "OBbOLdLdL3HHObxO"},                                                # 6 thrown back
        {13: "OBbOLd3HHH44ObxO"},                                                # 7 nearly in
    ])

# The dehydrator: warm steam wisps leave the cap's vents, left then right then the middle; with
# each puff a warm glow climbs the louvres' faces from the tray to the cap, and the fruit's lit
# tops darken a step as it dries for the second half. Nothing shakes. Rising steam is the
# particle.
DRY_DARK = {18: ".OBxffxggxrfxbO."}
GLOW16 = {16: ".OBkxb3m3m3bxbO."}
GLOW14 = {14: ".OBxxb3b3m3bkbO."}
GLOW12 = {12: ".OBxxbb3b3bbxbO."}
GLOW10 = {10: ".OBkxbbb3bbbxbO."}
LOOPS["dehydrator"] = dict(
    still=b4.DEHYDRATOR, key=b4.DRY_KEY, ms=300,
    idea="warm steam wisps leave the cap's vents, left, right, then the middle; a warm glow "
         "climbs the louvres with each puff; the fruit on the tray darkens a step as it dries",
    frames=[
        {1: "....:..........."} | GLOW16,                                        # 1 left vent
        {0: ".....:..........", 1: "....:..........."} | GLOW14,                 # 2 rising
        {0: ".....~.........."} | GLOW12 | GLOW10,                               # 3 thinning
        {1: "..........:....."} | DRY_DARK | GLOW16,                             # 4 right vent
        {0: "...........:....", 1: "..........:....."} | DRY_DARK | GLOW14,      # 5 rising
        {0: "...........~...."} | DRY_DARK | GLOW12 | GLOW10,                    # 6 thinning
        {1: ".......:........"} | DRY_DARK | GLOW16,                             # 7 the middle
    ])

# The recycler: the lever pumps down a row, two rows (the knob on the box's top), the box jolts
# a row and rises, the lever springs back; the bottle is drawn in up the mouth and the paper
# lifts with the pull, then the bottle slides back out and the paper's corner swings.
REC_DOWN1 = {10: BLANK, 11: "...........OO...", 12: "..........OcaO..", 13: "..........OakO.."}
REC_DOWN2 = {10: BLANK, 11: BLANK, 12: "...........OO...", 13: "..........OcaO..",
             14: ".OOOOOOOOOOOOOO."}  # the knob pressed onto the top, its outline clean
REC_IN = {18: ".OSddddGddddszO.", 19: ".OSdddGgddddszO.", 21: ".OHHHHHHLLlHszO.",
          22: ".OzzzzzzzLlzszO."}                                       # the bottle drawn in
REC_LIFT = {18: ".OSddddGddddszO.", 19: ".OSdddGgLLldszO.", 21: ".OHHHHHHLLlHszO.",
            22: ".OzzzzzzzzLzszO.", 23: ".OSSSSSSSSSSszO."}             # and the paper lifts
LOOPS["recycler"] = dict(
    still=b4.RECYCLER, key=b4.RECYCLE_KEY, ms=300,
    seq=[0, 1, 2, 3, 2, 4, 0],
    durs=[400, 300, 300, 300, 300, 400, 400],
    idea="the lever pumps down two rows and the box jolts a row; the bottle is drawn up the "
         "mouth and the paper lifts, then the bottle slides out again and the paper swings",
    frames=[
        REC_DOWN1 | REC_IN,                                                      # 1 the pull
        REC_DOWN2 | REC_LIFT,                                                    # 2 bottomed
        dict(edits=REC_DOWN2 | REC_LIFT, drop=[24], post={}),                    # 3 the jolt
        REC_DOWN1 | {22: ".OzkqzzzzLLlszO.", 23: ".OSSSSSSSSSlszO."},            # 4 the swing
    ])

# The preserves jar: slow bubbles rise through the syrup between the fruit, the lowest fruit
# bobs up a pixel and settles, and the cloth lid's light spreads a pixel as it puffs. The glass
# never moves; no pulse.
JAR_BOB = {16: ".OGyyFFfyrryqgO.", 17: ".OGYFFffryyyqgO.", 18: ".OGyyrrryyyyqgO.",
           19: ".OgyyyyyyyyyqgO."}
JAR_LID = {7: "...ORRRRCCCpO..."}
LOOPS["preserves-jar"] = dict(
    still=b4.PRESERVES_JAR, key=b4.JAR_KEY, ms=300,
    idea="slow bubbles rise through the syrup between the fruit, the low fruit bobs up a pixel, "
         "the cloth lid puffs",
    frames=[
        {19: ".Ogyyrrr?yyyqgO."},                                                # 1 a bubble
        {18: ".OGyFFffr?yyqgO."},                                                # 2 rising
        JAR_BOB | {17: ".OGYFFffr?yyqgO."},                                      # 3 fruit up
        JAR_BOB | JAR_LID | {16: ".OGyyFFf?rryqgO.", 20: ".Ogy?yyyyyyyqqO."},     # 4 a second
        JAR_BOB | JAR_LID | {15: ".OGYrry?ffrFqgO.", 19: ".Og?yyyyyyyyqgO."},     # 5
        {14: ".OGffrr?FFffqgO.", 18: ".OG?FFffryyyqgO."},                        # 6 fruit down
        {13: ".OGFFffy?FFyqgO.", 17: ".OGY?FFfyyyyqgO."},                        # 7 near the top
    ])

SOURCE = dict(
    {n: pad(s16.SHAPES[n]) for n in s16.SHAPES},
    **{"keg": hk.GRID, "cask": b1.CASK, "dye-vat": b1.DYE_VAT, "worm-bin": b1.WORM_BIN,
       "bee-house": b1.BEE_HOUSE, "cheese-press": b2.CHEESE_PRESS,
       "mayonnaise-machine": b2.MAYONNAISE_MACHINE, "seed-maker": b2.SEED_MAKER,
       "oil-maker": b2.OIL_MAKER, "charcoal-kiln": b3.CHARCOAL_KILN, "furnace": b3.FURNACE,
       "geode-crusher": b3.GEODE_CRUSHER, "crystalarium": b3.CRYSTALARIUM,
       "loom": b4.LOOM, "dehydrator": b4.DEHYDRATOR, "recycler": b4.RECYCLER,
       "preserves-jar": b4.PRESERVES_JAR})
ORDER = ["keg", "cask", "dye-vat", "worm-bin", "bee-house", "cheese-press", "charcoal-kiln",
         "mayonnaise-machine", "loom", "geode-crusher", "furnace", "dehydrator", "crystalarium",
         "seed-maker", "recycler", "preserves-jar", "oil-maker"]
TICK = 100

# The squash pulse the game adds (code, not frames): at the peak the whole sprite is `w` source
# px wider and `h` px taller (negative: shorter), resized nearest-neighbour from the bottom
# centre, easing in and out over `period` ms. None for the rest.
PULSE = {}  # none left: the drawn loops carry it (the jar's went with IR16w-b4, no bulge)

# Particles the game adds (code, not frames). Spawn points are cell pixels (x, y), used in turn;
# each particle rises `rise` px over `life` ms (y may go up to 16 px above the cell), a new one
# every `every` ms. `size` px square; smoke and steam shrink by 1 px in the last third of their
# life; smoke, steam and bees sway sideways; a bee is its body with a `wing` pixel above it.
PARTICLES = {
    "keg": dict(kind="bubble", colour=("gold", 4), size=1, spawn=[(7, 1), (9, 1), (6, 2)],
                rise=14, life=1200, every=400),
    "cask": dict(kind="bubble", colour=("amber", 4), size=1, spawn=[(8, 5), (5, 5)],
                 rise=12, life=1200, every=600),
    "dye-vat": dict(kind="bubble", colour=("root", 5), size=1, spawn=[(5, 13), (11, 13)],
                    rise=10, life=1000, every=600),
    "bee-house": dict(kind="bee", colour=("gold", 3), wing=("cream", 4), size=1,
                      spawn=[(8, 19), (9, 19)],
                      rise=14, life=1600, every=800),
    "charcoal-kiln": dict(kind="smoke", colour=("stone", 4), size=2, spawn=[(11, 2), (12, 2)],
                          rise=16, life=1600, every=800),
    "furnace": dict(kind="spark", colour=("gold", 4), size=1, spawn=[(7, 3), (8, 3)],
                    rise=12, life=600, every=800),
    "dehydrator": dict(kind="steam", colour=("glass", 3), size=1, spawn=[(5, 1), (10, 1)],
                       rise=10, life=1200, every=600),
}


def describe(n):
    """The pulse and particles of one machine, for the review text."""
    p, q = PULSE.get(n), PARTICLES.get(n)
    a = f"pulse {p['w']:+d} w {p['h']:+d} h / {p['period']} ms" if p else "no pulse"
    b = (f"{q['kind']} {q['size']} px, rise {q['rise']} px / {q['life']} ms, every "
         f"{q['every']} ms" if q else "no particles")
    return f"{a}; {b}"



def squash(grid, drop):
    """Drop the given rows (hand chosen plain body rows); what is above moves down."""
    kept = [r for y, r in enumerate(grid) if y not in drop]
    return ["." * dt.W] * len(drop) + kept


def cell(m):
    """The working cell's width: 16, or wider for the machines that bulge at the sides."""
    return m.get("cell", dt.W)


def widen(row, w, n):
    """A 16 px row centred in a w px cell, bulged n px a side: the outline moves out, the lit
    edge column repeats on the left; on the right the form shadow widens 1 px and, at 2 px, the
    mid tone before it 1 px too, so the reflected light stays at the edge and the shadow band
    does not grow heavy. Whole pixels are copied, nothing is resampled."""
    s = (w - dt.W) // 2
    if isinstance(n, list):
        # Each listed column of the 16 px row repeats once; half the count goes to a side.
        assert len(n) % 2 == 0 and len(n) // 2 <= s and row[n[0]] != ".", (row, n)
        out = "".join(ch * (1 + n.count(x)) for x, ch in enumerate(row))
        return "." * (s - len(n) // 2) + out + "." * (s - len(n) // 2)
    if n:
        assert row[0] == row[-1] == "O" and n <= s, row
        row = "O" + row[1] * n + row[1:12] + row[11] * (n - 1) + row[12:14] + row[13] + row[14:]
    return "." * (s - n) + row + "." * (s - n)


def grids(m):
    """The loop's distinct frames as lists of 32 row strings, the still one first."""
    still = list(m["still"])
    out = [[widen(r, cell(m), 0) for r in still]]
    for spec in m["frames"]:
        if "drop" not in spec:
            spec = dict(edits=spec, drop=[], post={})
        g = list(still)
        for y, row in spec["edits"].items():
            assert len(row) == dt.W, (y, len(row), row)
            assert row != still[y], (y, row)
            g[y] = row
        g = squash(g, spec["drop"])
        for y, row in spec["post"].items():
            assert len(row) == dt.W, (y, len(row), row)
            g[y] = row
        g = [widen(r, cell(m), spec.get("bulge", {}).get(y, 0)) for y, r in enumerate(g)]
        out.append(g)
    return out


def seq(n):
    return LOOPS[n].get("seq") or list(range(len(LOOPS[n]["frames"]) + 1))


def durs(n):
    """ms for each played frame: the loop's own `durs` (eased), or `ms` for every frame."""
    return LOOPS[n].get("durs") or [LOOPS[n]["ms"]] * len(seq(n))


def loop_ms(n):
    return sum(durs(n))


def build(grid, key):
    a = np.zeros((dt.H, len(grid[0])), np.uint8)
    assert len(grid) == dt.H and len({len(r) for r in grid}) == 1, len(grid)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


ROUND4 = ["keg", "cask", "dye-vat", "worm-bin", "bee-house"]
BATCH2 = ["cheese-press", "mayonnaise-machine", "seed-maker", "oil-maker"]
BATCH3 = ["charcoal-kiln", "furnace", "geode-crusher", "crystalarium"]
BATCH4 = ["loom", "dehydrator", "recycler", "preserves-jar"]
STEAM = ":~-"  # drawn wisps, allowed outside the still's silhouette
LEVER = (16, 10, 14)  # the recycler's lever: rows above 16, columns 10 to 13


def near(a, b):
    """Every pixel of mask a lies within 1 px (also diagonally) of a pixel of mask b."""
    p = np.pad(b, 1)
    grown = np.zeros_like(b)
    h, w = b.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grown |= p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
    return bool((a <= grown).all())


def check(name, m, frames, source, rows):
    """The rules: the still frame is the approved grid, 2 to 10 frames (up to 16 played), the timing on the tick,
    the feet on row 31 in every frame, nothing past the working cell (16 px, or 20 for the keg and
    cask, whose still frame sits centred in it); for the keg and batch 1, between consecutive frames of
    the loop the silhouette's edge moves by at most 1 px: every pixel of each lies within 1 px
    of the other (nothing jumps, the side bulge included). Bees and beads (`@ = + *`) are left out, they fly."""
    assert list(m["still"]) == list(source), (name, "still frame differs from the approved grid")
    s = (cell(m) - dt.W) // 2
    assert rows[0] == ["." * s + r + "." * s for r in source], (name, "still not centred")
    assert all(len(r) == cell(m) <= 20 for g in rows for r in g), (name, "past the cell")
    order = seq(name)
    assert 2 <= len(frames) <= 12 and 2 <= len(order) <= 18 and order[0] == 0, name
    assert sorted(set(order)) == list(range(len(frames))), name
    assert 150 <= m["ms"] <= 400 and m["ms"] % TICK == 0, name
    assert len(durs(name)) == len(order), name
    assert all(100 <= d <= 400 and d % TICK == 0 for d in durs(name)), name
    for i, f in enumerate(frames):
        assert (f[dt.H - 1] == frames[0][dt.H - 1]).all() and f[dt.H - 1].any(), (name, i)
    if name in ROUND4 + BATCH2:
        masks = [np.array([[c not in ".@=+*" for c in r] for r in g]) for g in rows]
        for a, b in zip(order, order[1:] + order[:1]):
            assert near(masks[a], masks[b]) and near(masks[b], masks[a]), (name, a, b, "jump")
    if name in BATCH3:
        # Stone and iron (owner): no bulge, widening or settle; every frame keeps the still's
        # silhouette exactly, the motion only in parts, light and particles; 4 to 10 frames.
        assert 4 <= len(frames) <= 10 and cell(m) == dt.W, name
        sil = [[c != "." for c in r] for r in rows[0]]
        for i, g in enumerate(rows):
            assert [[c != "." for c in r] for r in g] == sil, (name, i, "silhouette changed")
        assert 2400 % loop_ms(name) == 0, (name, "does not divide the 2400 ms cycle")
    if name in BATCH4:
        # Farm crafts (owner): nothing bulges or widens. The loom, the dehydrator and the jar
        # keep the still's silhouette exactly (steam wisps above the cap aside); the recycler's
        # box may jolt at most 1 row (one plain row out) and only its lever moves above the box.
        assert 4 <= len(frames) <= 10 and cell(m) == dt.W, name
        assert 2400 % loop_ms(name) == 0, (name, "does not divide the 2400 ms cycle")
        still = rows[0]

        def sil(g):
            return np.array([[c != "." and not (c in STEAM and still[y][x] == ".")
                              for x, c in enumerate(r)] for y, r in enumerate(g)])
        masks = [sil(g) for g in rows]
        if name == "recycler":
            ly, lx0, lx1 = LEVER
            keep = np.ones((dt.H, dt.W), bool)
            keep[:ly, lx0:lx1] = False
            # Outside the lever's band the frame is the still or the still with one row out.
            options = [sil(still)] + [sil(squash(still, [d])) for d in range(ly, dt.H - 4)]
            for i, mk in enumerate(masks):
                assert any((mk[keep] == o[keep]).all() for o in options), (name, i, "settle")
        else:
            for i, mk in enumerate(masks):
                assert (mk == masks[0]).all(), (name, i, "silhouette changed")
        for a, b in zip(order, order[1:] + order[:1]):
            assert near(masks[a], masks[b]) and near(masks[b], masks[a]), (name, a, b, "jump")
    for spec in (PULSE.get(name), PARTICLES.get(name)):
        if spec:
            assert (spec.get("period") or spec["every"]) % TICK == 0, name
    q = PARTICLES.get(name)
    if q:
        assert all(y - q["rise"] >= -16 for _, y in q["spawn"]), name
    changed = [int(np.count_nonzero(f != frames[0])) for f in frames[1:]]
    assert all(changed), (name, changed)
    return changed


def rgba(a, pal, k=1):
    im = Image.fromarray(px.to_rgba(a, pal), "RGBA")
    return im.resize((a.shape[1] * k, a.shape[0] * k), Image.NEAREST)


def review_png(built, pal, names=ORDER, path=REVIEW):
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
    k, gap = 4, 8
    fw = 20 * k  # the widest working cell; narrower frames sit centred in it
    lines = {n: textwrap.wrap(
        f"{LOOPS[n]['idea']}. {len(built[n])} frames, played "
        f"{' '.join(f'{i}/{d}' for i, d in zip(seq(n), durs(n)))} ms ({loop_ms(n)} ms); "
        f"{describe(n)}", 4 * (fw + gap) // 6)
        for n in names}
    cw = max(len(built[n]) for n in names) * (fw + gap) + gap
    ch = 18 + 32 * k + 14 + 14 * max(len(v) for v in lines.values()) + gap
    per = 9 if len(names) > 9 else len(names)
    cols = [names[i:i + per] for i in range(0, len(names), per)]
    pad = 12
    out = Image.new("RGBA", (len(cols) * (cw + pad) + pad, per * (ch + pad) + pad),
                    (60, 60, 60, 255))
    d = ImageDraw.Draw(out)
    light = (226, 218, 198, 255)
    for c, names in enumerate(cols):
        for r, n in enumerate(names):
            x0, y0 = pad + c * (cw + pad), pad + r * (ch + pad)
            d.rectangle((x0, y0, x0 + cw - 1, y0 + ch - 1), fill=light)
            d.text((x0 + gap, y0 + 3), n, fill=(40, 30, 25), font=bold)
            for i, a in enumerate(built[n]):
                fx = x0 + gap + i * (fw + gap)
                out.alpha_composite(rgba(a, pal, k), (fx + (20 - a.shape[1]) * k // 2, y0 + 18))
                d.text((fx + fw // 2 - 3, y0 + 18 + 32 * k), str(i), fill=(90, 80, 70),
                       font=font)
            for j, t in enumerate(lines[n]):
                d.text((x0 + gap, y0 + 18 + 32 * k + 14 + 14 * j), t, fill=(40, 30, 25),
                       font=font)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)


def pulsed(f, n, t, pal, k):
    """The frame at scale k with the machine's squash pulse at time t, and its width at 1x."""
    im = rgba(f, pal)
    p = PULSE.get(n)
    if p:
        e = (1 - math.cos(2 * math.pi * t / p["period"])) / 2
        im = im.resize((im.width + round(p["w"] * e), dt.H + round(p["h"] * e)), Image.NEAREST)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def particles(d, n, t, x0, y0, pal, k):
    """Draw machine n's particles alive at its local time t (ms, any value); (x0, y0) is the
    cell's top left. Particle i spawns at i * every, from spawn point i in turn."""
    q = PARTICLES.get(n)
    if not q:
        return
    rgb = tuple(int(c) for c in pal[dt.I(*q["colour"])][:3])
    for i in range(math.floor((t - q["life"]) / q["every"]) + 1, math.floor(t / q["every"]) + 1):
        age = t - i * q["every"]
        if not 0 <= age < q["life"]:
            continue
        u = age / q["life"]
        sx, sy = q["spawn"][i % len(q["spawn"])]
        y = sy - round(q["rise"] * u)
        size = q["size"]
        if q["kind"] in ("smoke", "steam"):
            sx += round(math.sin(2 * math.pi * u) + 2 * u)
            if u > 2 / 3:
                size = max(1, size - 1)
        elif q["kind"] == "bee":
            sx += round(2 * math.sin(2 * math.pi * age / 500) + 3 * u * (1 if i % 2 else -1))
        d.rectangle((x0 + sx * k, y0 + y * k, x0 + (sx + size) * k - 1, y0 + (y + size) * k - 1),
                    fill=rgb)
        if "wing" in q:
            wing = tuple(int(c) for c in pal[dt.I(*q["wing"])][:3])
            d.rectangle((x0 + sx * k, y0 + (y - 1) * k, x0 + (sx + 1) * k - 1, y0 + y * k - 1),
                        fill=wing)


def tile_hash(tx, ty):
    """A fixed 32 bit hash of a tile (for the game: the same integer mix in TypeScript)."""
    h = ((tx * 0x8DA6B343) ^ (ty * 0xD8163841)) & 0xFFFFFFFF
    h ^= h >> 16
    h = (h * 0x85EBCA6B) & 0xFFFFFFFF  # murmur3's 32 bit finaliser
    h ^= h >> 13
    h = (h * 0xC2B2AE35) & 0xFFFFFFFF
    return h ^ (h >> 16)


def tile_phase(n, tx, ty):
    """A placed machine's loop offset (ms, 0 up to its loop length) and speed (0.9 to 1.1)."""
    h = tile_hash(tx, ty)
    loop = loop_ms(n)
    return h % loop, 0.9 + 0.2 * ((h >> 8) & 0xFF) / 255


def frame_at(built, n, local):
    """The frame machine n shows at its local time (ms)."""
    t = local % loop_ms(n)
    for i, d in zip(seq(n), durs(n)):
        if t < d:
            return built[n][i]
        t -= d
    return built[n][seq(n)[-1]]


def save_gif(frames, durs, path):
    sheet = Image.new("RGB", (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * f.height))
    assert len(sheet.getcolors(256 * 256)) <= 256, "too many colours for one GIF palette"
    q = sheet.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    ims = [f.quantize(palette=q, dither=Image.Dither.NONE) for f in frames]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=durs, loop=0,
                optimize=False, disposal=1)


def add_frame(frames, durs, im, ms):
    rgb = im.convert("RGB")
    if frames and np.array_equal(np.asarray(rgb), np.asarray(frames[-1])):
        durs[-1] += ms
    else:
        frames.append(rgb)
        durs.append(ms)


# The owner's next look: a farm corner of the keg and batch 1, each on its own tile, so each
# runs at its own phase and speed. (name, tile x, tile y); None is the player.
FARM = [(None, 1, 3), ("keg", 3, 2), ("keg", 4, 2), ("keg", 5, 2), ("bee-house", 9, 2),
        ("bee-house", 10, 2), ("cask", 3, 4), ("cask", 4, 4), ("dye-vat", 6, 4),
        ("worm-bin", 7, 4)]
FARM_MS, FARM_TICK = 5000, 50
# Batch 2's look: the player, 3 cheese presses and 3 mayonnaise machines, 3 oil makers and 3
# seed makers.
FARM2 = [(None, 1, 3), ("cheese-press", 3, 2), ("cheese-press", 4, 2), ("cheese-press", 5, 2),
         ("mayonnaise-machine", 7, 2), ("mayonnaise-machine", 8, 2),
         ("mayonnaise-machine", 9, 2), ("oil-maker", 3, 4), ("oil-maker", 4, 4),
         ("oil-maker", 5, 4), ("seed-maker", 7, 4), ("seed-maker", 8, 4), ("seed-maker", 9, 4)]
# Batch 3's look: the player, 3 charcoal kilns, 3 furnaces, 3 geode crushers, 3 crystalariums.
FARM3 = [(None, 1, 3), ("charcoal-kiln", 3, 2), ("charcoal-kiln", 4, 2), ("charcoal-kiln", 5, 2),
         ("furnace", 7, 2), ("furnace", 8, 2), ("furnace", 9, 2), ("geode-crusher", 3, 4),
         ("geode-crusher", 4, 4), ("geode-crusher", 5, 4), ("crystalarium", 7, 4),
         ("crystalarium", 8, 4), ("crystalarium", 9, 4)]
# Batch 4's look: the player, 3 looms, 3 dehydrators, 3 recyclers, 3 preserves jars.
FARM4 = [(None, 1, 3), ("loom", 3, 2), ("loom", 4, 2), ("loom", 5, 2), ("dehydrator", 7, 2),
         ("dehydrator", 8, 2), ("dehydrator", 9, 2), ("recycler", 3, 4), ("recycler", 4, 4),
         ("recycler", 5, 4), ("preserves-jar", 7, 4), ("preserves-jar", 8, 4),
         ("preserves-jar", 9, 4)]


def farm_gif(built, pal, farm=FARM, path=GIF_B1):
    k, margin = 3, 32
    grass = (120, 140, 70, 255)
    player = hk.player().resize((16 * k, 36 * k), Image.NEAREST)
    w, h = 12 * 16 * k, (margin + 6 * 16) * k
    frames, durs = [], []
    for t in range(0, FARM_MS, FARM_TICK):
        out = Image.new("RGBA", (w, h), grass)
        d = ImageDraw.Draw(out)
        for n, tx, ty in sorted(farm, key=lambda p: p[2]):
            x, ground = tx * 16 * k, (margin + (ty + 1) * 16) * k
            if n is None:
                rs.under(out, x + 8 * k, ground, rs.figure_size(), "grass", k)
                out.alpha_composite(player, (x, ground - player.height))
                continue
            phase, speed = tile_phase(n, tx, ty)
            local = phase + t * speed
            rs.under(out, x + 8 * k, ground, rs.prop_size(16), "grass", k)
            f = frame_at(built, n, local)  # a wide cell centred on the 16 px spot, over the gap
            out.alpha_composite(rgba(f, pal, k), (x - (f.shape[1] - dt.W) * k // 2, ground - 32 * k))
            particles(d, n, local, x, ground - 32 * k, pal, k)
        add_frame(frames, durs, out, FARM_TICK)
    save_gif(frames, durs, path)
    return len(frames)


def review_gif(built, pal, rows=None, path=GIF):
    """All 17 in step (phase 0, speed 1), on one cycle."""
    k, gap, top = 3, 12, 16
    grass = (120, 140, 70, 255)
    player = hk.player().resize((16 * k, 36 * k), Image.NEAREST)
    rows = rows or [[None] + ORDER[:8], ORDER[8:]]
    per = max(len(r) for r in rows)
    w = per * (16 * k + gap) + gap
    rh = (40 + top) * k
    cycle = 1
    for n in [n for r in rows for n in r if n]:
        cycle = math.lcm(cycle, loop_ms(n))
        for spec in (PULSE.get(n), PARTICLES.get(n)):
            if spec:
                cycle = math.lcm(cycle, spec.get("period") or spec["every"])
    cycle = min(cycle, 4800)  # the loops no longer share a short cycle; 4.8 s shows each
    frames, durs = [], []
    for t in range(0, cycle, TICK):
        out = Image.new("RGBA", (w, len(rows) * (rh + gap) - gap), grass)
        d = ImageDraw.Draw(out)
        for r, names in enumerate(rows):
            ground = r * (rh + gap) + rh - 2 * k
            for i, n in enumerate(names):
                x = gap + i * (16 * k + gap)
                if n is None:
                    rs.under(out, x + 8 * k, ground, rs.figure_size(), "grass", k)
                    out.alpha_composite(player, (x, ground - player.height))
                    continue
                f = frame_at(built, n, t)
                rs.under(out, x + 8 * k, ground, rs.prop_size(16), "grass", k)
                im = pulsed(f, n, t, pal, k)
                out.alpha_composite(im, (x + 8 * k - im.width // 2, ground - im.height))
                particles(d, n, t, x, ground - 32 * k, pal, k)
        add_frame(frames, durs, out, TICK)
    save_gif(frames, durs, path)
    return cycle, len(frames)


EXPORT = ["keg", "cask", "dye-vat", "worm-bin", "bee-house",  # the approved five (IR16w-A)
          "cheese-press", "mayonnaise-machine", "seed-maker", "oil-maker",  # batch 2
          "charcoal-kiln", "furnace", "geode-crusher", "crystalarium",  # batch 3
          "loom", "dehydrator", "recycler", "preserves-jar"]  # batch 4
CELL_W = 20


def export(built, pal):
    """Write the approved machines' working frames into art/placed/placed-machines-working
    (20 by 32 cells, 16 to a row, `home` palette, 16 px frames centred) and the loop table
    src/content/machine-loops.json. Names: machine-<id>-work-<n>, frame 0 the still frame.
    Particle spawn points are converted from the 16 px tile spot to cell pixels (+2 in x)."""
    import json
    cells, names, loops = [], [], {}
    for n in EXPORT:
        for i, a in enumerate(built[n]):
            c = np.zeros((dt.H, CELL_W), np.uint8)
            o = (CELL_W - a.shape[1]) // 2
            c[:, o:o + a.shape[1]] = a
            cells.append(c)
            names.append(f"machine-{n}-work-{i}")
        q = PARTICLES.get(n)
        particle = None
        if q:
            particle = {k: v for k, v in q.items() if k not in ("colour", "wing", "spawn")}
            particle["colour"] = [int(c) for c in pal[dt.I(*q["colour"])][:3]]
            if "wing" in q:
                particle["wing"] = [int(c) for c in pal[dt.I(*q["wing"])][:3]]
            ox = (CELL_W - dt.W) // 2
            particle["spawn"] = [[x + ox, y] for x, y in q["spawn"]]
        loops[n] = dict(frames=len(built[n]), order=seq(n), durs=durs(n), cellWidth=CELL_W,
                        particles=particle)
    cols = 16
    rows = -(-len(cells) // cols)
    sheet = np.zeros((rows * dt.H, cols * CELL_W, 4), np.uint8)
    for k, c in enumerate(cells):
        x, y = (k % cols) * CELL_W, (k // cols) * dt.H
        sheet[y:y + dt.H, x:x + CELL_W] = px.to_rgba(c, pal)
    out = os.path.join(dt.ROOT, "art", "placed", "placed-machines-working")
    Image.fromarray(sheet, "RGBA").save(out + ".png", optimize=False)
    with open(out + ".json", "w") as f:
        json.dump({"cell": [CELL_W, dt.H], "names": names}, f, indent=2)
        f.write("\n")
    with open(os.path.join(dt.ROOT, "src", "content", "machine-loops.json"), "w") as f:
        json.dump(loops, f, indent=2)
        f.write("\n")
    print("exported", len(names), "frames of", len(EXPORT), "machines")


def main():
    pal = px.variant_palette("home")
    built = {}
    for n in ORDER:
        m = LOOPS[n]
        key = dict(m["key"])
        assert not set(key) & set(EXTRA), (n, set(key) & set(EXTRA))
        key.update(EXTRA)
        rows = grids(m)
        built[n] = [build(g, key) for g in rows]
        changed = check(n, m, built[n], SOURCE[n], rows)
        print(f"{n}: {len(built[n])} frames, seq {seq(n)}, ms {durs(n)} = {loop_ms(n)}, "
              f"changed px {changed}")
    if "--export" in sys.argv:
        export(built, pal)
        return
    review_png(built, pal)
    print("review", REVIEW)
    cycle, nframes = review_gif(built, pal)
    print("gif", GIF, f"cycle {cycle} ms, {nframes} distinct frames")
    # The owner's next look: the keg and batch 1 only (the other 12 wait for their stills).
    print("gif", GIF_B1, f"{FARM_MS} ms, {farm_gif(built, pal)} distinct frames")
    review_png(built, pal, BATCH2, REVIEW_B2)
    print("review", REVIEW_B2)
    print("gif", GIF_B2, f"{FARM_MS} ms, {farm_gif(built, pal, FARM2, GIF_B2)} distinct frames")
    review_png(built, pal, BATCH3, REVIEW_B3)
    print("review", REVIEW_B3)
    print("gif", GIF_B3, f"{FARM_MS} ms, {farm_gif(built, pal, FARM3, GIF_B3)} distinct frames")
    review_png(built, pal, BATCH4, REVIEW_B4)
    print("review", REVIEW_B4)
    print("gif", GIF_B4, f"{FARM_MS} ms, {farm_gif(built, pal, FARM4, GIF_B4)} distinct frames")
    for n, tx, ty in FARM + FARM2 + FARM3 + FARM4:
        if n:
            ph, sp = tile_phase(n, tx, ty)
            print(f"  {n} at ({tx}, {ty}): phase {ph} ms, speed {sp:.2f}")


if __name__ == "__main__":
    main()
