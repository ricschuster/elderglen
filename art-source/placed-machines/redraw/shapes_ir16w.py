"""IR16w (note 115): a shape round for the working loops of all 17 tall machines.

Owner rulings 2026-12-09 ("Working loops for the tall machines" and "Owner rulings on IR16w"):
every tall machine gets a working loop of 2 to 4 drawn frames that shows what it does. Round 2:
moving parts may change the outline (a plunger pumps, a lever pulls, a paddle stirs); the still
frame keeps the approved silhouette. On top of the frames the game adds, in code, a gentle
whole-sprite squash pulse anchored at the feet (PULSE) and particles that may rise above the
cell (PARTICLES); the GIF previews both.

Frame 0 of each loop is the still grid, read from its source script: the c14 keg
(hand_keg_c14.py) and batch 1 (hand_ir16b1.py) in their finished colours, the other 12 as the
approved IR16a blockouts (shapes_ir16a.py) in flat tones. Every other frame is a hand drawn edit
of the still grid: whole rows retyped by hand, one character per pixel, no scripted shapes. The
extra characters for the moving parts are in EXTRA. `check` asserts the still frame is the
approved grid, 2 to 4 frames, the timing, and the feet on row 31 in every frame.

Writes only review images, never the sheet, the tall PNGs or src/:

    python3 art-source/placed-machines/redraw/shapes_ir16w.py

`art-source/build/review/ir16w-loops.png`: one row per machine in two columns, the frames side
by side at 4x on a light floor, each named, with the idea and the timing under it.
`art-source/build/review/ir16w-loops-batch1.gif`: the same for the player, the keg and batch 1
only. `art-source/build/review/ir16w-loops.gif`: the player and all 17 at 3x on grass on the game's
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
import hand_keg_c14 as hk  # noqa: E402
import review_shadow as rs  # noqa: E402
import shapes_ir16a as s16  # noqa: E402

px = dt.px
REVIEW = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops.png")
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops.gif")
GIF_B1 = os.path.join(dt.ROOT, "art-source", "build", "review", "ir16w-loops-batch1.gif")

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

LOOPS["keg"] = dict(
    still=hk.GRID, key=hk.KEY, ms=300,
    idea="a drip at the tap: a bead swells in the tip, hangs below it and falls away",
    frames=[
        {23: "O4mm3mm=mmm2333O"},  # the bead in the tap's tip
        {23: "O4mm3mm=mmm2333O",
         24: "O332m33*222m223O"},  # it hangs below the tip, catching the light
        {24: "O332m33=222m223O"},  # it lets go of the tip and falls
    ])

LOOPS["cask"] = dict(
    still=b1.CASK, key=b1.CASK_KEY, ms=300,
    idea="ferment bubbles on the dark lid: one rises across it and pops at the chime, "
         "a second follows",
    frames=[
        {7: ".O443323H233m3O."},   # a small bubble at the lid's front
        {6: ".O422232H32223O.",    # it swells as it rises
         7: ".O443H233233m3O."},   # a second one starts on the left
        {5: "..O4HH44H44m3O..",    # the first pops at the back chime
         6: ".O422H32232223O."},   # the second rises
    ])

LOOPS["dye-vat"] = dict(
    still=b1.DYE_VAT, key=b1.DYE_KEY, ms=300,
    idea="the paddle stirs, rocking from its lean to upright and back; ripples run out from it",
    frames=[
        {7: "...........OOO..",
         8: "..........O4mO..",
         13: ".O4XXXXXmQXXXmO.",
         14: ".O4PLPQXQLQQQmO."},  # the paddle steeper; a ring beside it
        {7: "..........OOO...",
         8: ".........O4mO...", 9: ".........O4mO...",
         13: ".O4XXXXXmXQXXmO.",
         14: ".O4PLPLXQQLQQmO."},  # upright; the ring widens both ways
        {7: "...........OOO..",
         8: "..........O4mO..",
         13: ".O4XXXXXmXXQXmO.",
         14: ".O4PPPQXQQQLQmO."},  # rocking back; the ring at the rim breaks the glint
    ])

LOOPS["worm-bin"] = dict(
    still=b1.WORM_BIN, key=b1.WORM_KEY, ms=300,
    idea="the lid lifts a pixel as a worm pushes up under it and looks out; the lid drops and "
         "a second worm peeks out on the right",
    frames=[
        {7: "......OOOO......", 8: "......OcaO......",  # the lid up 1 px, the gap dark
         9: "...OOOOOOOOOO...", 10: "..OEYYEEEMMNNO..",
         11: ".OEEYEEMMMMNNMO.", 12: ".OEEEEEEMMMNNMO.",
         13: ".OKKK&KKKKKKKKO."},  # a worm's head in the gap
        {7: "......OOOO......", 8: "......OcaO......",
         9: "...OOOOOOOOOO...", 10: "..OEYYEEEMMNNO..",
         11: ".OEEYEEMMMMNNMO.", 12: ".OEEE&EEMMMNNMO.",
         13: ".OKKK%KKKKKKKKO."},  # it rises over the lifted lid's lip
        {14: ".OMMNMMNNN&KKNO."},  # lid down; a second worm under the lip, right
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

LOOPS["cheese-press"] = dict(
    still=pad(s16.SHAPES["cheese-press"]), key=s16.KEY, ms=300,
    idea="the T handle turns: it foreshortens to end-on and back, the thread marks run down "
         "the screw",
    frames=[
        {3: ".....OOOOOO.....", 4: ".....OIIijO.....", 5: ".....OOIiOO.....",
         6: "......OiiO......", 9: "OWWWWWWiiWWWWWwO", 12: "OWwO..OiiO..OwvO"},
        {3: "......OOOO......", 4: "......OIjO......", 5: "......OIiO......",
         7: "......OiiO......", 10: "OwwwwwwiiwwwwwvO", 13: "OWwO..OiiO..OwvO"},
        {3: ".....OOOOOO.....", 4: ".....OjiIIO.....", 5: ".....OOIiOO.....",
         8: ".OOOOOOiiOOOOOO.", 11: "OWwOOOOiiOOOOwvO"},
    ])

LOOPS["charcoal-kiln"] = dict(
    still=pad(s16.SHAPES["charcoal-kiln"]), key=s16.KEY, ms=300,
    idea="the embers in the mouth flicker",
    frames=[
        {19: "OKKKkOjjyjOkkxxO", 20: "OKKKkOyYyyOkkxxO"},
        {19: "OKKKkOjyYjOkkxxO", 20: "OKKKkOYYYyOkkxxO"},
        {20: "OKKKkOyyYyOkkxxO", 21: "OkkkkO#yY#OkkxxO"},
    ])

LOOPS["mayonnaise-machine"] = dict(
    still=pad(s16.SHAPES["mayonnaise-machine"]), key=s16.KEY, ms=200,
    idea="the plunger pumps down two rows and back; the cream swirls clockwise in the window",
    frames=[
        {5: "................", 6: "......OOOO......", 7: ".....OIIijO.....",
         8: "......OOOO......",
         17: ".OWwOcCCCOwwvvO.", 18: ".OWwOcccCOwwvvO.", 19: ".OWwOecccOwwvvO."},
        {5: "................", 6: "................",
         8: ".....OIIijO.....", 9: "......OOOO......",
         17: ".OWwOcccCOwwvvO.", 18: ".OWwOeccCOwwvvO.", 19: ".OWwOecCCOwwvvO."},
        {5: "................", 6: "......OOOO......", 7: ".....OIIijO.....",
         8: "......OOOO......",
         17: ".OWwOccccOwwvvO.", 18: ".OWwOCcceOwwvvO.", 19: ".OWwOCCceOwwvvO."},
    ])

LOOPS["loom"] = dict(
    still=pad(s16.SHAPES["loom"]), key=s16.KEY, ms=300,
    idea="the shuttle crosses the warp, then the beater bar swings down onto the cloth",
    frames=[
        {15: "OWwOLWL.L.L.OwvO"},  # the shuttle enters on the left
        {15: "OWwOL.L.LWL.OwvO"},  # and crosses to the right
        {16: "OWwOL.L.L.L.OwvO",   # the beater down one row, the warp shows above it
         17: "OWwOOOOOOOOOOwvO",
         18: "OWwOWWWWWWwvOwvO",
         19: "OWwOOOOOOOOOOwvO"},  # pressing on the cloth's top row
    ])

LOOPS["geode-crusher"] = dict(
    still=pad(s16.SHAPES["geode-crusher"]), key=s16.KEY, ms=200,
    idea="the grindstone turns: a dark spoke swings round the hub; grit shows in the output "
         "slot",
    frames=[
        {13: "OiiOCCCeCcccOjjO", 14: "OiiOCCCeCcccOjjO",
         17: "OiiOCcccecceOjjO", 18: "OiiOcccceeeeOjjO"},
        {13: "OiiOCCCCCcecOjjO", 14: "OiiOCCCCCeccOjjO",
         17: "OiiOCcecccceOjjO", 18: "OiiOceccceeeOjjO",
         23: "OiiiOjIjjjjOijjO"},
        {15: "OiiOCeeOOcccOjjO", 16: "OiiOCCcOOeeeOjjO",
         23: "OiiiOjjjIjjOijjO"},
    ])

LOOPS["furnace"] = dict(
    still=pad(s16.SHAPES["furnace"]), key=s16.KEY, ms=300,
    idea="the fire in the mouth swells and settles",
    frames=[
        {18: "OIiiO+YYYyyOijjO", 19: "OIiiO+YYYyyOijjO", 21: "OIiiOYYYyy#OijjO"},
        {18: "OIiiO++YYYyOijjO", 19: "OIiiO++YYyyOijjO", 20: "OIiiO+YYYyyOijjO",
         21: "OIiiOYYYyy#OijjO", 23: "OIiiOYYyy##OijjO"},
        {18: "OIiiO+YYYyyOijjO"},
    ])

LOOPS["dehydrator"] = dict(
    still=pad(s16.SHAPES["dehydrator"]), key=s16.KEY, ms=300,
    idea="warm steam wisps rise off the vented cap, one at a time, left then right",
    frames=[
        {1: ".....:.........."},
        {0: ".....:..........", 1: ".....~....:....."},
        {0: "..........:.....", 1: "...........~...."},
    ])

LOOPS["crystalarium"] = dict(
    still=pad(s16.SHAPES["crystalarium"]), key=s16.KEY, ms=200,
    idea="a glint on the crystal: a point of light, a small star, then fading",
    frames=[
        {11: ".OGGgO+AasOggqO."},
        {11: ".OGGgOA+asOggqO.", 12: ".OGGgO+++sOggqO.", 13: ".OGGgOA+asOggqO."},
        {12: ".OGGgOA+asOggqO."},
    ])

LOOPS["seed-maker"] = dict(
    still=pad(s16.SHAPES["seed-maker"]), key=s16.KEY, ms=200,
    idea="the funnel jiggles right and left on its neck as a seed drops in; the tray's seeds "
         "shuffle along",
    frames=[
        {10: "....OOOOOOOOOO..", 11: "....OvvYvvvvvO..", 12: ".....OWWWWwwO..."},
        {20: ".OWwOyYyyy#OvvO."},
        {10: "..OOOOOOOOOO....", 11: "..OvvvvvvvvO....", 12: "...OWWWWwwO.....",
         20: ".OWwOyyYyy#OvvO."},
    ])

LOOPS["recycler"] = dict(
    still=pad(s16.SHAPES["recycler"]), key=s16.KEY, ms=300,
    idea="the lever pulls down two rows and springs back; scrap goes through the mouth",
    frames=[
        {10: "................", 11: "..........OOOO..", 12: "..........OIjO..",
         13: "..........OOOO..",
         18: ".OSOIjjjjjOZzzO."},
        {10: "................", 11: "................",
         13: "..........OIjO..", 14: ".OOOOOOOOOOOOOO.",
         18: ".OSOjjIijjOZzzO."},
        {10: "................", 11: "..........OOOO..", 12: "..........OIjO..",
         13: "..........OOOO..",
         18: ".OSOjjjjIiOZzzO."},
    ])

LOOPS["preserves-jar"] = dict(
    still=pad(s16.SHAPES["preserves-jar"]), key=s16.KEY, ms=300,
    idea="pale bubbles rise slowly through the fruit and vanish at the top",
    frames=[
        {19: ".OGGFFFFff?rrqO."},
        {17: ".OGGFFFFFf?frqO.", 20: ".OGgfffff?rrqqO."},
        {15: ".OGGFFFFFf?frqO.", 18: ".OGGFFFFFff?rqO."},
    ])

LOOPS["oil-maker"] = dict(
    still=pad(s16.SHAPES["oil-maker"]), key=s16.KEY, ms=300,
    idea="oil beads at the spout and drips down the box; a bubble rises in the flask",
    frames=[
        {22: "OwwwwwwO*OwwwvvO"},
        {16: ".OYy*y#O..OIjO..",
         22: "OwwwwwwO*OwwwvvO", 23: "Owwwwwww=wwwwvvO"},
        {14: ".OGY*yqO.OjjjjO.",
         24: "Owwwwwww=wwwwvvO"},
    ])

SOURCE = dict(
    {n: pad(s16.SHAPES[n]) for n in s16.SHAPES},
    **{"keg": hk.GRID, "cask": b1.CASK, "dye-vat": b1.DYE_VAT, "worm-bin": b1.WORM_BIN,
       "bee-house": b1.BEE_HOUSE})
ORDER = ["keg", "cask", "dye-vat", "worm-bin", "bee-house", "cheese-press", "charcoal-kiln",
         "mayonnaise-machine", "loom", "geode-crusher", "furnace", "dehydrator", "crystalarium",
         "seed-maker", "recycler", "preserves-jar", "oil-maker"]
TICK = 100

# The squash pulse the game adds (code, not frames): at the peak the whole sprite is `w` source
# px wider and `h` px taller (negative: shorter), resized nearest-neighbour from the bottom
# centre, easing in and out over `period` ms. None for the rest.
PULSE = {
    "keg": dict(w=2, h=-2, period=1200),
    "cask": dict(w=2, h=-2, period=1200),
    "preserves-jar": dict(w=2, h=-2, period=1200),
    "oil-maker": dict(w=2, h=-2, period=1200),
    "dye-vat": dict(w=1, h=-1, period=1200),
    "mayonnaise-machine": dict(w=2, h=-1, period=800),   # squashes with the plunger's stroke
    "cheese-press": dict(w=2, h=-1, period=1200),
    "worm-bin": dict(w=1, h=-1, period=1200),
}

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
    "preserves-jar": dict(kind="bubble", colour=("fruit", 4), size=1, spawn=[(7, 6), (10, 6)],
                          rise=12, life=1200, every=600),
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



def grids(m):
    """The loop's frames as lists of 32 row strings, the still one first."""
    still = list(m["still"])
    out = [still]
    for edit in m["frames"]:
        g = list(still)
        for y, row in edit.items():
            assert len(row) == dt.W, (y, len(row), row)
            assert row != still[y], (y, row)
            g[y] = row
        out.append(g)
    return out


def build(grid, key):
    a = np.zeros((dt.H, dt.W), np.uint8)
    assert len(grid) == dt.H, len(grid)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = dt.I(*key[ch])
    return a


def check(name, m, frames, source):
    """The rules: the still frame is the approved grid, 2 to 4 frames, the timing on the tick,
    and the feet on row 31 in every frame."""
    assert list(m["still"]) == list(source), (name, "still frame differs from the approved grid")
    assert 2 <= len(frames) <= 4, name
    assert 150 <= m["ms"] <= 400 and m["ms"] % TICK == 0, name
    for i, f in enumerate(frames):
        assert (f[dt.H - 1] == frames[0][dt.H - 1]).all() and f[dt.H - 1].any(), (name, i)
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


def review_png(built, pal):
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
    k, gap = 4, 8
    fw = 16 * k
    lines = {n: textwrap.wrap(
        f"{LOOPS[n]['idea']}. {len(built[n])} frames x {LOOPS[n]['ms']} ms; {describe(n)}", 50)
        for n in ORDER}
    cw = 4 * (fw + gap) + gap
    ch = 18 + 32 * k + 14 + 14 * max(len(v) for v in lines.values()) + gap
    cols = [ORDER[:9], ORDER[9:]]
    pad = 12
    out = Image.new("RGBA", (2 * cw + 3 * pad, 9 * (ch + pad) + pad), (60, 60, 60, 255))
    d = ImageDraw.Draw(out)
    light = (226, 218, 198, 255)
    for c, names in enumerate(cols):
        for r, n in enumerate(names):
            x0, y0 = pad + c * (cw + pad), pad + r * (ch + pad)
            d.rectangle((x0, y0, x0 + cw - 1, y0 + ch - 1), fill=light)
            d.text((x0 + gap, y0 + 3), n, fill=(40, 30, 25), font=bold)
            for i, a in enumerate(built[n]):
                fx = x0 + gap + i * (fw + gap)
                out.alpha_composite(rgba(a, pal, k), (fx, y0 + 18))
                d.text((fx + fw // 2 - 3, y0 + 18 + 32 * k), str(i), fill=(90, 80, 70),
                       font=font)
            for j, t in enumerate(lines[n]):
                d.text((x0 + gap, y0 + 18 + 32 * k + 14 + 14 * j), t, fill=(40, 30, 25),
                       font=font)
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    out.save(REVIEW)


def pulsed(f, n, t, pal, k):
    """The frame at scale k with the machine's squash pulse at time t, and its width at 1x."""
    im = rgba(f, pal)
    p = PULSE.get(n)
    if p:
        e = (1 - math.cos(2 * math.pi * t / p["period"])) / 2
        im = im.resize((dt.W + round(p["w"] * e), dt.H + round(p["h"] * e)), Image.NEAREST)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def particles(d, n, t, cycle, x0, y0, pal, k):
    """Draw machine n's particles alive at time t; (x0, y0) is the cell's top left."""
    q = PARTICLES.get(n)
    if not q:
        return
    rgb = tuple(int(c) for c in pal[dt.I(*q["colour"])][:3])
    for i in range(cycle // q["every"]):
        age = (t - i * q["every"]) % cycle
        if age >= q["life"]:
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


def review_gif(built, pal, rows=None, path=GIF):
    k, gap, top = 3, 12, 16
    grass = (120, 140, 70, 255)
    player = hk.player().resize((16 * k, 36 * k), Image.NEAREST)
    rows = rows or [[None] + ORDER[:8], ORDER[8:]]
    per = max(len(r) for r in rows)
    w = per * (16 * k + gap) + gap
    rh = (40 + top) * k
    cycle = 1
    for n in [n for r in rows for n in r if n]:
        cycle = math.lcm(cycle, LOOPS[n]["ms"] * len(built[n]))
        for spec in (PULSE.get(n), PARTICLES.get(n)):
            if spec:
                cycle = math.lcm(cycle, spec.get("period") or spec["every"])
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
                f = built[n][(t // LOOPS[n]["ms"]) % len(built[n])]
                rs.under(out, x + 8 * k, ground, rs.prop_size(16), "grass", k)
                im = pulsed(f, n, t, pal, k)
                out.alpha_composite(im, (x + 8 * k - im.width // 2, ground - im.height))
                particles(d, n, t, cycle, x, ground - 32 * k, pal, k)
        rgb = out.convert("RGB")
        if frames and np.array_equal(np.asarray(rgb), np.asarray(frames[-1])):
            durs[-1] += TICK
        else:
            frames.append(rgb)
            durs.append(TICK)
    sheet = Image.new("RGB", (w, frames[0].height * len(frames)))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * f.height))
    assert len(sheet.getcolors(256 * 256)) <= 256, "too many colours for one GIF palette"
    q = sheet.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    ims = [f.quantize(palette=q, dither=Image.Dither.NONE) for f in frames]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=durs, loop=0,
                optimize=False, disposal=1)
    return cycle, len(frames)


def main():
    pal = px.variant_palette("home")
    built = {}
    for n in ORDER:
        m = LOOPS[n]
        key = dict(m["key"])
        assert not set(key) & set(EXTRA), (n, set(key) & set(EXTRA))
        key.update(EXTRA)
        built[n] = [build(g, key) for g in grids(m)]
        changed = check(n, m, built[n], SOURCE[n])
        print(f"{n}: {len(built[n])} frames x {m['ms']} ms, changed px per frame {changed}")
    review_png(built, pal)
    print("review", REVIEW)
    cycle, nframes = review_gif(built, pal)
    print("gif", GIF, f"cycle {cycle} ms, {nframes} distinct frames")
    # The owner's next look: the keg and batch 1 only (the other 12 wait for their stills).
    cycle, nframes = review_gif(built, pal, [[None, "keg", "cask", "dye-vat", "worm-bin",
                                              "bee-house"]], GIF_B1)
    print("gif", GIF_B1, f"cycle {cycle} ms, {nframes} distinct frames")


if __name__ == "__main__":
    main()
