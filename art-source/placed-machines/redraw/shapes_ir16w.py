"""IR16w (note 115): a shape round for the working loops of all 17 tall machines.

Owner ruling 2026-12-09 ("Working loops for the tall machines"): every tall machine gets a
working loop of 2 to 4 frames that shows what it does, changing only a small moving part; the
outline, silhouette and height stay the still frame's, so the machine never jumps. Smoke, steam,
sparks and bees may go up to 2 px outside the still silhouette, inside the 16x32 cell.

Frame 0 of each loop is the still grid, read from its source script: the c14 keg
(hand_keg_c14.py) and batch 1 (hand_ir16b1.py) in their finished colours, the other 12 as the
approved IR16a blockouts (shapes_ir16a.py) in flat tones. Every other frame is a hand drawn edit
of the still grid: whole rows retyped by hand, one character per pixel, no scripted shapes. The
extra characters for the moving parts are in EXTRA. `check` asserts the rules above per frame.

Writes only review images, never the sheet, the tall PNGs or src/:

    python3 art-source/placed-machines/redraw/shapes_ir16w.py

`art-source/build/review/ir16w-loops.png`: one row per machine in two columns, the frames side
by side at 4x on a light floor, each named, with the idea and the timing under it.
`art-source/build/review/ir16w-loops.gif`: the player and all 17 at 3x on grass on the game's
ground shadows, each looping at its own timing, composed on the common 100 ms tick.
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

# The moving parts' own colours, shared by every machine (no clash with any source key).
EXTRA = {
    "~": ("stone", 4),   # smoke and steam, the light puff
    "-": ("stone", 3),   # smoke thinning
    ":": ("glass", 3),   # steam from the dehydrator
    "*": ("gold", 4),    # a bright bead, a spark, a bee in the light
    "=": ("gold", 3),    # a bead of drink or oil falling, a cooling spark
    "@": ("stone", 0),   # a bee against the wood
    "+": ("cream", 4),   # the crystal's glint
    "?": ("linen", 3),   # a bubble in the jam
    "&": ("fruit", 4),   # the worm
    "%": ("fruit", 3),   # the worm's shaded body
}


def pad(rows):
    return ["." * dt.W] * (dt.H - len(rows)) + list(rows)


# Each machine: the still grid, its key, ms per frame, the idea, whether particles may leave the
# silhouette, and the frames after the still one as {row: the row retyped by hand}.
LOOPS = {}

LOOPS["keg"] = dict(
    still=hk.GRID, key=hk.KEY, ms=300, particles=False,
    idea="a drip at the tap: a bead swells in the tip, hangs below it and falls away",
    frames=[
        {23: "O4mm3mm=mmm2333O"},  # the bead in the tap's tip
        {23: "O4mm3mm=mmm2333O",
         24: "O332m33*222m223O"},  # it hangs below the tip, catching the light
        {24: "O332m33=222m223O"},  # it lets go of the tip and falls
    ])

LOOPS["cask"] = dict(
    still=b1.CASK, key=b1.CASK_KEY, ms=300, particles=False,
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
    still=b1.DYE_VAT, key=b1.DYE_KEY, ms=300, particles=False,
    idea="ripples run out from the paddle across the dye; the glint dims as they reach it",
    frames=[
        {13: ".O4XXXXXmQXXXmO.",
         14: ".O4PLPQXQLQQQmO."},  # a ring beside the paddle
        {13: ".O4XXXXXmXQXXmO.",
         14: ".O4PLPLXQQLQQmO."},  # it widens both ways
        {13: ".O4XXXXXmXXQXmO.",
         14: ".O4PPPQXQQQLQmO."},  # at the rim; the glint broken by the ripple
    ])

LOOPS["worm-bin"] = dict(
    still=b1.WORM_BIN, key=b1.WORM_KEY, ms=300, particles=False,
    idea="a worm peeks out under the lid's lip, raises its head, looks round and ducks back",
    frames=[
        {14: ".OMMN&MNNNNKKNO."},  # the tip shows under the lip
        {13: ".OEEE&EEMMMNNMO.",
         14: ".OMMN%MNNNNKKNO."},  # the head up over the lip
        {13: ".OEEEE&EMMMNNMO.",
         14: ".OMMN%MNNNNKKNO."},  # it leans to the right, then ducks back
    ])

LOOPS["bee-house"] = dict(
    still=b1.BEE_HOUSE, key=b1.BEE_KEY, ms=200, particles=True,
    idea="bees: one walks the landing board to the slot, two fly round the box and under it",
    frames=[
        {17: ".O444mmm44mmm3O*",   # a bee beside the box
         20: ".O44@HHHHHHmm3O."},  # a bee lands on the board
        {15: ".Ommmmmmmm3332O*",   # the flier rises
         20: ".O44HH@HHHHmm3O.",   # the walker heads for the slot
         24: "..O42O.*..O23O.."},  # one comes in under the box
        {13: "*O444HHH44mmm3O.",   # the flier round to the left
         18: ".O444HHH4@mmm3O.",   # the walker goes up past the slot
         25: "..O42O..*.O23O.."},
    ])

LOOPS["cheese-press"] = dict(
    still=pad(s16.SHAPES["cheese-press"]), key=s16.KEY, ms=400, particles=False,
    idea="the screw turns: the light runs along the T handle and the thread marks run down "
         "the screw",
    frames=[
        {4: "...OiIIIIIijO...",
         6: "......OiiO......", 7: "......OIjO......",
         9: "OWWWWWWiiWWWWWwO", 10: "OwwwwwwIjwwwwwvO",
         12: "OWwO..OiiO..OwvO", 13: "OWwO..OIjO..OwvO"},
        {4: "...OiiIIIIIjO...",
         7: "......OiiO......", 8: ".OOOOOOIjOOOOOO.",
         10: "OwwwwwwiiwwwwwvO", 11: "OWwOOOOIjOOOOwvO",
         13: "OWwO..OiiO..OwvO"},
    ])

LOOPS["charcoal-kiln"] = dict(
    still=pad(s16.SHAPES["charcoal-kiln"]), key=s16.KEY, ms=300, particles=True,
    idea="a puff of smoke leaves the chimney and drifts off; the embers in the mouth flicker",
    frames=[
        {2: "...........~~...",
         19: "OKKKkOjjyjOkkxxO", 20: "OKKKkOyYyyOkkxxO"},
        {1: "...........~~...", 2: "...........-~~..",
         19: "OKKKkOjyYjOkkxxO", 20: "OKKKkOYYYyOkkxxO"},
        {1: "............-~~.", 2: ".............-..",
         20: "OKKKkOyyYyOkkxxO", 21: "OkkkkO#yY#OkkxxO"},
    ])

LOOPS["mayonnaise-machine"] = dict(
    still=pad(s16.SHAPES["mayonnaise-machine"]), key=s16.KEY, ms=200, particles=False,
    idea="the cream churns in the window: the light curd swirls round clockwise "
         "(plunger kept still, see note)",
    frames=[
        {17: ".OWwOcCCCOwwvvO.", 18: ".OWwOcccCOwwvvO.", 19: ".OWwOecccOwwvvO."},
        {17: ".OWwOcccCOwwvvO.", 18: ".OWwOeccCOwwvvO.", 19: ".OWwOecCCOwwvvO."},
        {17: ".OWwOccccOwwvvO.", 18: ".OWwOCcceOwwvvO.", 19: ".OWwOCCceOwwvvO."},
    ])

LOOPS["loom"] = dict(
    still=pad(s16.SHAPES["loom"]), key=s16.KEY, ms=300, particles=False,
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
    still=pad(s16.SHAPES["geode-crusher"]), key=s16.KEY, ms=200, particles=False,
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
    still=pad(s16.SHAPES["furnace"]), key=s16.KEY, ms=300, particles=True,
    idea="the fire in the mouth swells and settles; a spark rises from the chimney and cools",
    frames=[
        {18: "OIiiO*YYYyyOijjO", 19: "OIiiO*YYYyyOijjO", 21: "OIiiOYYYyy#OijjO"},
        {3: "........*.......",
         18: "OIiiO**YYYyOijjO", 19: "OIiiO**YYyyOijjO", 20: "OIiiO*YYYyyOijjO",
         21: "OIiiOYYYyy#OijjO", 23: "OIiiOYYyy##OijjO"},
        {2: ".......=........",
         18: "OIiiO*YYYyyOijjO"},
    ])

LOOPS["dehydrator"] = dict(
    still=pad(s16.SHAPES["dehydrator"]), key=s16.KEY, ms=300, particles=True,
    idea="warm steam wisps rise off the vented cap, one at a time, left then right",
    frames=[
        {1: ".....:.........."},
        {0: ".....:..........", 1: ".....~....:....."},
        {0: "..........:.....", 1: "...........~...."},
    ])

LOOPS["crystalarium"] = dict(
    still=pad(s16.SHAPES["crystalarium"]), key=s16.KEY, ms=200, particles=False,
    idea="a glint on the crystal: a point of light, a small star, then fading",
    frames=[
        {11: ".OGGgO+AasOggqO."},
        {11: ".OGGgOA+asOggqO.", 12: ".OGGgO+++sOggqO.", 13: ".OGGgOA+asOggqO."},
        {12: ".OGGgOA+asOggqO."},
    ])

LOOPS["seed-maker"] = dict(
    still=pad(s16.SHAPES["seed-maker"]), key=s16.KEY, ms=300, particles=False,
    idea="a seed drops into the funnel, then the seeds in the tray shuffle along",
    frames=[
        {11: "...OvvYvvvvvO..."},
        {20: ".OWwOyYyyy#OvvO."},
        {20: ".OWwOyyYyy#OvvO."},
    ])

LOOPS["recycler"] = dict(
    still=pad(s16.SHAPES["recycler"]), key=s16.KEY, ms=300, particles=False,
    idea="scrap goes through the mouth left to right; the lever knob rattles "
         "(lever kept up, see note)",
    frames=[
        {18: ".OSOIjjjjjOZzzO."},
        {11: "..........OjIO..", 18: ".OSOjjIijjOZzzO."},
        {18: ".OSOjjjjIiOZzzO."},
    ])

LOOPS["preserves-jar"] = dict(
    still=pad(s16.SHAPES["preserves-jar"]), key=s16.KEY, ms=300, particles=False,
    idea="pale bubbles rise slowly through the fruit and vanish at the top",
    frames=[
        {19: ".OGGFFFFff?rrqO."},
        {17: ".OGGFFFFFf?frqO.", 20: ".OGgfffff?rrqqO."},
        {15: ".OGGFFFFFf?frqO.", 18: ".OGGFFFFFff?rqO."},
    ])

LOOPS["oil-maker"] = dict(
    still=pad(s16.SHAPES["oil-maker"]), key=s16.KEY, ms=300, particles=False,
    idea="oil beads at the spout and drips down the box; a bubble rises in the flask",
    frames=[
        {22: "OwwwwwwO*OwwwvvO"},
        {16: ".OYy*y#O..OIjO..",
         22: "OwwwwwwO*OwwwvvO", 23: "Owwwwwww=wwwwvvO"},
        {14: ".OGY*yqO.OjjjjO.",
         24: "Owwwwwww=wwwwvvO"},
    ])

ORDER = ["keg", "cask", "dye-vat", "worm-bin", "bee-house", "cheese-press", "charcoal-kiln",
         "mayonnaise-machine", "loom", "geode-crusher", "furnace", "dehydrator", "crystalarium",
         "seed-maker", "recycler", "preserves-jar", "oil-maker"]
TICK = 100


def grids(m):
    """The loop's frames as lists of 32 row strings, the still one first."""
    still = list(m["still"])
    out = [still]
    for edit in m["frames"]:
        g = list(still)
        for y, row in edit.items():
            assert len(row) == dt.W, (y, len(row), row)
            diff = sum(a != b for a, b in zip(row, still[y]))
            assert 0 < diff <= 8, (y, diff, row, still[y])  # a moving part, not a moved row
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


def outside(a):
    """Transparent pixels joined to the cell's edge (4-connected): what is not the machine."""
    out = np.zeros(a.shape, bool)
    stack = [(y, x) for y in range(dt.H) for x in range(dt.W)
             if (y in (0, dt.H - 1) or x in (0, dt.W - 1)) and a[y, x] == 0]
    while stack:
        y, x = stack.pop()
        if out[y, x] or a[y, x] != 0:
            continue
        out[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= y + dy < dt.H and 0 <= x + dx < dt.W:
                stack.append((y + dy, x + dx))
    return out


def check(name, m, frames):
    """The rules: 2 to 4 frames, 150 to 400 ms, the outline and silhouette kept, and only
    particles leave it, at most 2 px from it."""
    assert 2 <= len(frames) <= 4, name
    assert 150 <= m["ms"] <= 400 and m["ms"] % TICK == 0, name
    still = frames[0]
    out0 = outside(still)
    solid = ~out0
    near = np.pad(out0, 1, constant_values=True)
    edge = solid & (near[:-2, 1:-1] | near[2:, 1:-1] | near[1:-1, :-2] | near[1:-1, 2:])
    ys, xs = np.nonzero(solid)
    changed = []
    for i, f in enumerate(frames[1:], 1):
        assert (f[edge] == still[edge]).all(), (name, i, "outline changed")
        new = (f != 0) & out0
        for y, x in zip(*np.nonzero(new)):
            assert m["particles"], (name, i, "pixel outside the silhouette", y, x)
            dist = np.min(np.maximum(abs(ys - y), abs(xs - x)))
            assert dist <= 2, (name, i, "particle too far", y, x, dist)
        assert (outside(f) == (out0 & ~new)).all(), (name, i, "silhouette changed")
        changed.append(int(np.count_nonzero(f != still)))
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
        f"{LOOPS[n]['idea']}. {len(built[n])} frames x {LOOPS[n]['ms']} ms", 50)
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


def review_gif(built, pal):
    k, gap = 3, 12
    grass = (120, 140, 70, 255)
    player = hk.player().resize((16 * k, 36 * k), Image.NEAREST)
    rows = [[None] + ORDER[:8], ORDER[8:]]
    per = 9
    w = per * (16 * k + gap) + gap
    rh = 40 * k
    cycle = 1
    for n in ORDER:
        cycle = math.lcm(cycle, LOOPS[n]["ms"] * len(built[n]))
    frames, durs = [], []
    for t in range(0, cycle, TICK):
        out = Image.new("RGBA", (w, 2 * rh + gap), grass)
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
                out.alpha_composite(rgba(f, pal, k), (x, ground - 32 * k))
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
    ims[0].save(GIF, save_all=True, append_images=ims[1:], duration=durs, loop=0,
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
        changed = check(n, m, built[n])
        print(f"{n}: {len(built[n])} frames x {m['ms']} ms, changed px per frame {changed}")
    review_png(built, pal)
    print("review", REVIEW)
    cycle, nframes = review_gif(built, pal)
    print("gif", GIF, f"cycle {cycle} ms, {nframes} distinct frames")


if __name__ == "__main__":
    main()
